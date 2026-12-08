"""Simulación de eventos discretos del día y propagación de bloqueos por andén."""

import heapq
import math
from collections import defaultdict, deque
from dataclasses import dataclass
from functools import cache, lru_cache

import numpy as np
import simpy

from .costo import CANTIDADES_ID, km_real
from .datos import (CAPACIDADES, CONFIGURACIONES, DESTINOS_IP, GRUPOS, POLITICAS, PROPUESTA,
                    SALIDA_POR_GRUPO, SALIDAS_VIALES, TERMINALES, base_parametros, salidas_id)
from .interprovincial import planificar

INICIO = 300
FIN = 1440
PASO = 5
NOCHE = 960
ID = "interdepartamental"
IP = "interprovincial"


@dataclass(frozen=True, slots=True)
class Servicio:
    hora: float
    grupo: str
    destino: str
    empresa: str
    salida: str
    adicional: bool = False
    proyectado: bool = False
    km_carretera: int = 0
    llegadas_pax: np.ndarray | None = None


class Terminal:
    def __init__(self, env, capacidad, frente):
        self.andenes = simpy.Resource(env, capacity=capacidad)
        self.libres = list(range(1, capacidad + 1))
        self.frente = frente
        self.fila = deque()
        self.maximo = 0
        self.ultimo = INICIO
        self.min_fila = 0.0
        self.min_fuera = 0.0

    def registrar(self, ahora):
        cantidad = len(self.fila)
        duracion = ahora - self.ultimo
        self.min_fila += min(cantidad, self.frente) * duracion
        self.min_fuera += max(0, cantidad - self.frente) * duracion
        self.ultimo = ahora


def factor_evento(evento, t, grupo):
    if evento == "E2" and t >= NOCHE:
        return 2.0
    if evento == "E3" and t >= NOCHE:
        return 2.5
    if evento == "E4":
        return 2.0 if grupo == "ID-Sur" else 1.3
    return 1.0


def cantidades_evento(evento):
    if evento in {"E1", "E5", "E6"}:
        return CANTIDADES_ID
    return np.array([sum(factor_evento(evento, t, g) for t, grupo, *_ in salidas_id() if g == grupo)
                     for g in GRUPOS[:3]])


def despacho_efectivo(despacho, evento):
    return despacho and evento != "E6"


def andenes_configurados(p):
    return {t: p[CAPACIDADES[t]] for t in TERMINALES}


@cache
def parametros_usados():
    """Registra las lecturas reales de una jornada, contando las ramas de contingencia y políticas."""
    leidos = set()

    class ParametrosObservados(dict):
        def __getitem__(self, id_):
            valor = super().__getitem__(id_)
            leidos.add(id_)
            return valor

    p = ParametrosObservados(base_parametros())
    andenes = andenes_configurados(p)
    for politica in POLITICAS:
        config = "A0" if politica == "horario_operador" else PROPUESTA
        _, _, asignacion, despacho, via_sur = CONFIGURACIONES[config]
        entrada = dict(configuracion=config, evento="E1", asignacion=dict(zip(GRUPOS, asignacion)),
                       despacho=despacho, via_sur=via_sur, andenes=andenes, parametros=p,
                       bloqueos=[dict(salida_vial="S", inicio=1140, duracion=180)],
                       politica_interprovincial=politica, semilla=11)
        servicios, pendientes = plan(entrada, 1, np.random.default_rng([11, 1]), np.random.default_rng([11, 2]))
        corrida(entrada, servicios, pendientes, np.random.default_rng(11), trazar=True)
    return frozenset(leidos)


def ruta_terminal(entrada, grupo, adicional=False):
    terminal = entrada["asignacion"][grupo]
    if entrada["evento"] == "E5" and terminal == "DEP":
        return "NUE" if entrada["configuracion"] == "D" and grupo == "ID-Sur" else "INT"
    if entrada["configuracion"] == "D" and entrada["despacho"] and adicional and grupo == "ID-Sur":
        return "NUE"
    return terminal


def plan_interdepartamental(entrada, factor_anual, rng):
    p, evento = entrada["parametros"], entrada["evento"]
    factor = p["factor_salidas_id"] * factor_anual
    servicios = []
    for t, g, destino, empresa in salidas_id():
        cantidad = int(factor) + int(rng.random() < factor % 1)
        multiplicador = factor_evento(evento, t, g)
        extra = cantidad * (multiplicador - 1)
        adicionales = int(extra) + int(rng.random() < extra % 1)
        for i in range(cantidad + adicionales):
            salida = SALIDA_POR_GRUPO[g]
            if g == "ID-La Paz" and rng.random() < p["s_ravelo"]:
                salida = "NO"
            servicios.append(Servicio(t, g, destino, empresa, salida, adicional=i >= cantidad, proyectado=i > 0))
    return servicios


def plan(entrada, factor_anual, rng, rng_ip):
    p = entrada["parametros"]
    servicios = plan_interdepartamental(entrada, factor_anual, rng)
    viajes, pendientes = planificar(p, entrada["politica_interprovincial"], factor_anual, rng_ip)
    for t, grupo, tipo, km, pax in viajes:
        servicios.append(Servicio(t, grupo, DESTINOS_IP[grupo][tipo], "Operador interprovincial (didáctico)",
                                  SALIDA_POR_GRUPO[grupo], km_carretera=km, llegadas_pax=pax))
    return sorted(servicios, key=lambda s: s.hora), pendientes


@lru_cache(maxsize=2048)
def turnos(horas, capacidad, permanencia, max_corr):
    """Primera franja libre, por orden de magnitud del corrimiento."""
    opciones = sorted(range(-max_corr, max_corr + 1, 5), key=lambda c: (abs(c), c))
    ocupacion = [0] * max(FIN + 180, math.ceil(max(horas, default=0)) + max_corr + 1)
    res, faltantes = [], 0
    for hora in horas:
        t = int(hora)
        for c in opciones:
            a, b = t + c - permanencia, t + c
            if a >= 0 and max(ocupacion[a:b]) < capacidad:
                ocupacion[a:b] = [x + 1 for x in ocupacion[a:b]]
                res.append(hora + c)
                break
        else:
            res.append(hora)
            faltantes += 1
    return tuple(res), faltantes


def horarios(servicios, terminales, entrada):
    horas = [s.hora for s in servicios]
    if entrada["despacho"]:
        p = entrada["parametros"]
        max_corr = 5 * int(p["max_corrimiento"] / 5)
        for t in TERMINALES:
            indices = [i for i, term in enumerate(terminales) if term == t and servicios[i].llegadas_pax is None]
            if indices:
                asignadas, _ = turnos(tuple(horas[i] for i in indices), entrada["andenes"][t],
                                      round(p["perm_despacho"]), max_corr)
                for i, h in zip(indices, asignadas):
                    horas[i] = h
    return horas


def buscar_bloqueo(bloqueos, salida, cruce):
    for inicio, fin in bloqueos.get(salida, ()):
        if inicio <= cruce < fin:
            return inicio, fin
        if inicio > cruce:
            break
    return None


def unir_bloqueos(lista):
    por_salida = defaultdict(list)
    for b in sorted(lista, key=lambda b: b["inicio"]):
        intervalos = por_salida[b["salida_vial"]]
        inicio, fin = b["inicio"], b["inicio"] + b["duracion"]
        if intervalos and intervalos[-1][1] >= inicio:
            inicio, fin = intervalos[-1][0], max(fin, intervalos.pop()[1])
        intervalos.append((inicio, fin))
    return por_salida


def ocupacion_teorica(horas, permanencia):
    cambios = defaultdict(int)
    for hora in horas:
        cambios[max(INICIO, hora - permanencia)] += 1
        cambios[hora] -= 1
    pico = cantidad = 0
    hora_pico = INICIO
    for t, cambio in sorted(cambios.items()):
        cantidad += cambio
        if cantidad > pico:
            pico, hora_pico = cantidad, t
    return pico, hora_pico


def sumar_intervalos(array, inicios, fines, pesos=1):
    a = np.clip(np.ceil((np.asarray(inicios) - INICIO) / PASO).astype(int), 0, len(array) - 1)
    b = np.clip(np.ceil((np.asarray(fines) - INICIO) / PASO).astype(int), 0, len(array) - 1)
    np.add.at(array, a, pesos)
    np.add.at(array, b, -pesos)


def maximo_simultaneo(intervalos):
    if not intervalos:
        return 0
    tiempos, cambios = np.asarray(intervalos).T
    orden = np.lexsort((cambios, tiempos))
    return int(np.cumsum(cambios[orden]).max())


def corrida(entrada, servicios, pendientes, rng, trazar=False):
    p = entrada["parametros"]
    despacho = entrada["despacho"]
    capacidad = round(p["asientos"])
    puestos = round(p["puestos_frente_dep"])
    env = simpy.Environment(initial_time=INICIO)
    terminales = {t: Terminal(env, n, puestos if t == "DEP" else 0)
                  for t, n in entrada["andenes"].items() if not (t == "DEP" and entrada["evento"] == "E5")}
    destinos = [ruta_terminal(entrada, s.grupo, s.adicional) for s in servicios]
    asignadas = horarios(servicios, destinos, entrada)
    bloqueos = unir_bloqueos(entrada["bloqueos"])
    duraciones = {}
    for t in terminales:
        for s in SALIDAS_VIALES:
            km, ruta = km_real(t, s, entrada["via_sur"], p["factor_via"])
            duraciones[t, s] = (60 * km / p["velocidad_bus_urbana"], km, ruta)

    n = len(servicios)
    modo = p["perm_despacho"] if despacho else p["perm_id"]
    a, b = (20 / 25, 35 / 25) if despacho else (25 / 40, 60 / 40)
    dur_id = rng.triangular(a * modo, modo, b * modo, n)
    modo_ip = p["perm_ip"] * (0.5 if despacho else 1)
    dur_ip = rng.triangular(modo_ip * 0.6, modo_ip, modo_ip * 1.35, n)
    min_emb = p["embarque_min"]
    embarques = rng.triangular(min_emb * 12 / 18, min_emb, min_emb * 25 / 18, n)
    cargas = rng.binomial(capacidad, p["ocup_id"], n)
    vehiculos, eventos, varados, estancias = [], [], [], []
    metricas = defaultdict(float)
    esperas_ip = []
    for salida, intervalos in bloqueos.items():
        for inicio, fin in intervalos:
            if trazar:
                nombre = SALIDAS_VIALES[salida][0]
                eventos.extend([dict(t=inicio, tipo="bloqueo_inicio", salida_vial=salida, texto=f"Bloqueo en {nombre}"),
                                dict(t=fin, tipo="bloqueo_fin", salida_vial=salida, texto=f"Se reabre {nombre}")])

    def bus(i, servicio, habitual, asignada):
        s = servicio
        es_ip = s.llegadas_pax is not None
        duracion = dur_ip[i] if es_ip else dur_id[i]
        embarque = embarques[i] * (0.45 if es_ip else 1)
        n_pax = len(s.llegadas_pax) if es_ip else int(cargas[i])
        llegada = max(INICIO, asignada - duracion)
        terminal = habitual
        objetivo = asignada
        reserva = False
        garaje = []
        fila = []
        minutos_retenido = 0.0
        reprogramado = False
        cancelado = False
        emp = None
        liberado = None
        cruza = None
        bloque = None
        hora_bloqueo = None

        def reprogramar(intervalo, desde):
            nonlocal terminal, reserva, objetivo, reprogramado, hora_bloqueo
            inicio, fin = intervalo
            if hora_bloqueo is None:
                hora_bloqueo = inicio
            if entrada["configuracion"] == "D" and s.grupo == "ID-Sur" and s.salida == "S":
                terminal, reserva = "NUE", True
            reprogramado = True
            regreso = max(fin, desde)
            garaje.append([desde, regreso])
            objetivo = max(objetivo, regreso + embarque)
            return regreso

        if despacho:
            viaje, _, _ = duraciones[terminal, s.salida]
            bloque = buscar_bloqueo(bloqueos, s.salida, max(objetivo, llegada + embarque) + viaje)
            if bloque:
                llegada = reprogramar(bloque, llegada)
        yield env.timeout(llegada - env.now)

        while True:
            local = terminales[terminal]
            llega = env.now
            frente = [None]
            viajando, km, ruta = duraciones[terminal, s.salida]
            desviar = None
            with local.andenes.request() as turno:
                espera = not turno.triggered
                if espera:
                    local.registrar(env.now)
                    local.fila.append(frente)
                    local.maximo = max(local.maximo, len(local.fila))
                    if len(local.fila) <= local.frente:
                        frente[0] = env.now
                    if trazar and len(local.fila) == local.frente + 1:
                        eventos.append(dict(t=env.now, tipo="desborde", terminal=terminal,
                                            texto=f"{len(local.fila)} buses esperan en la calle"))
                yield turno
                emp = env.now
                if espera:
                    local.registrar(emp)
                    local.fila.popleft()
                    if local.frente and len(local.fila) >= local.frente:
                        local.fila[local.frente - 1][0] = emp
                    fila.append((terminal, llega, emp, frente[0]))
                anden = heapq.heappop(local.libres)
                sale_sin_bloqueo = max(objetivo, emp + embarque)
                bloque = buscar_bloqueo(bloqueos, s.salida, sale_sin_bloqueo + viajando)
                if bloque and despacho:
                    # La cola pudo cambiar el cruce previsto desde el garaje.
                    desviar = reprogramar(bloque, emp)
                else:
                    liberado = sale_sin_bloqueo
                    if bloque:
                        hora_bloqueo = bloque[0]
                        limite = sale_sin_bloqueo + p["retencion_max_bloqueo"]
                        while bloque:
                            liberado = min(bloque[1], limite)
                            if liberado < bloque[1]:
                                cancelado = True
                                break
                            bloque = buscar_bloqueo(bloqueos, s.salida, liberado + viajando)
                        minutos_retenido = liberado - sale_sin_bloqueo
                    yield env.timeout(liberado - env.now)
                heapq.heappush(local.libres, anden)
            if desviar is None:
                break
            yield env.timeout(desviar - env.now)

        if not cancelado:
            cruza = liberado + viajando
            yield env.timeout(viajando)
            metricas["pasajeros_dia"] += n_pax
            metricas["salidas_dia"] += 1
            metricas["bus_km_urbanos_dia"] += km
            atraso = max(0, liberado - s.hora)
            metricas["atraso_total"] += atraso
            metricas["salidas_atrasadas_5min"] += atraso > 5
        retenido = hora_bloqueo is not None and not despacho
        if retenido:
            metricas["buses_retenidos"] += 1
            metricas["bus_min_retenidos_en_anden"] += minutos_retenido
        if hora_bloqueo is not None:
            metricas["salidas_reprogramadas"] += not cancelado
            metricas["salidas_a_reserva"] += reserva and not cancelado
            metricas["salidas_canceladas"] += cancelado
        elif bloqueos and s.salida not in bloqueos:
            metricas["bus_min_calle_otros_corredores"] += sum(b - a for _, a, b, _ in fila)

        if trazar or es_ip or hora_bloqueo is not None:
            if es_ip:
                pax = s.llegadas_pax
            else:
                modo_pax = p["llegada_pax_id"]
                pax = np.maximum(INICIO, asignada - rng.triangular(modo_pax * 0.2, modo_pax, modo_pax * 1.8, n_pax))
            if hora_bloqueo is not None:
                n_aviso = round(n_pax * p["aviso_bloqueo"]) if despacho else 0
                sin_aviso = pax[n_aviso:]
                for t in np.maximum(sin_aviso, max(s.hora, hora_bloqueo)):
                    if t < liberado:
                        varados.extend(((t, 1), (liberado, -1)))
                if despacho:
                    avisados = np.maximum(garaje[-1][1], liberado - rng.uniform(5, 20, n_aviso))
                    pax = np.r_[avisados, sin_aviso]
                    if terminal != habitual and trazar:
                        estancias.append((habitual, sin_aviso, llega))
                        pax = np.r_[avisados, np.maximum(sin_aviso, llega)]
            if es_ip:
                esperas_ip.append(np.maximum(0, (1740 if cancelado else liberado) - pax))
                metricas["ip_salidas"] += not cancelado
                metricas["ip_pax"] += n_pax if not cancelado else 0
                metricas["ip_km"] += 2 * s.km_carretera if not cancelado else 0
            if trazar:
                estancias.append((terminal, pax, liberado))

        if trazar:
            estado = ("cancelado" if cancelado else "a_reserva" if reserva else "retenido_bloqueo" if retenido
                      else "atrasado" if liberado - s.hora > 5 else "corrido" if asignada != s.hora else "normal")
            vehiculos.append(dict(id=f"v{i + 1:03}", tipo=IP if es_ip else ID, grupo=s.grupo,
                                  destino=s.destino, empresa=s.empresa, terminal=terminal, salida_vial=s.salida,
                                  hora_programada=s.hora, hora_asignada=objetivo, llega_terminal=llega,
                                  inicio_anden=emp, anden=anden, sale_anden=liberado, cruza_salida_vial=cruza,
                                  espera_calle_min=sum(b - a for _, a, b, _ in fila),
                                  en_fila_frontal=any(f is not None for _, _, _, f in fila),
                                  pasajeros=n_pax, capacidad=capacidad, estado=estado, ruta_bus=ruta,
                                  terminal_programada=habitual, hora_asignada_inicial=asignada,
                                  tramos_calle=[dict(terminal=t, inicio=a, fin=b, inicia_fila_frontal=f)
                                                for t, a, b, f in fila if b > a],
                                  tramos_garaje=garaje, politica=entrada["politica_interprovincial"] if es_ip else None,
                                  reprogramado_bloqueo=reprogramado or retenido and not cancelado,
                                  inicio_retencion_anden=liberado - minutos_retenido if retenido else None,
                                  bus_min_retenido_anden=minutos_retenido,
                                  estado_dato="supuesto" if es_ip or s.proyectado else "reportado"))
            if reprogramado or retenido:
                tipo = "cancelacion" if cancelado else "a_reserva" if reserva else "salida_reprogramada"
                eventos.append(dict(t=liberado, tipo=tipo, terminal=terminal, salida_vial=s.salida,
                                    texto=f"{s.destino}: " + {"cancelacion": "servicio cancelado", "a_reserva": "salida desde la reserva",
                                                             "salida_reprogramada": "salida reprogramada"}[tipo]))

    for i, (s, t, h) in enumerate(zip(servicios, destinos, asignadas)):
        env.process(bus(i, s, t, h))
    env.run()

    for grupo, pax in pendientes:
        esperas_ip.append(1740 - pax)
        if trazar:
            estancias.append((ruta_terminal(entrada, grupo), pax, FIN))
    espera = np.concatenate(esperas_ip) if esperas_ip else np.empty(0)
    frontal = sum(t.min_fila for t in terminales.values())
    fuera = sum(t.min_fuera for t in terminales.values())
    kent = {t: ocupacion_teorica([h for s, term, h in zip(servicios, destinos, asignadas)
                                if term == t and s.llegadas_pax is None], modo) for t in TERMINALES}
    _, hora_pico = max(kent.values(), key=lambda v: (v[0], -v[1]))
    km, salidas = metricas["bus_km_urbanos_dia"], metricas["salidas_dia"]
    ip_salidas, ip_pax = metricas["ip_salidas"], metricas["ip_pax"]
    bloque = {k: metricas[k] for k in ("buses_retenidos", "bus_min_retenidos_en_anden", "salidas_reprogramadas",
                                       "salidas_a_reserva", "salidas_canceladas", "bus_min_calle_otros_corredores")}
    bloque["pasajeros_varados_max"] = maximo_simultaneo(varados)
    kpis = dict(bus_min_en_calle=frontal + fuera, bus_min_fila_frontal=frontal, bus_min_fuera_fila_frontal=fuera,
                cola_max_calle=max(t.maximo for t in terminales.values()),
                salidas_atrasadas_5min=metricas["salidas_atrasadas_5min"], atraso_medio_min=metricas["atraso_total"] / max(1, salidas),
                pico_buses_anden={t: kent[t][0] for t in TERMINALES}, hora_pico=hora_pico,
                bus_km_urbanos_dia=km, co2_kg_dia=(km * p["consumo_bus"] +
                    (frontal + fuera + metricas["bus_min_retenidos_en_anden"]) * p["consumo_ralenti"] / 60) * p["co2_diesel"],
                pasajeros_dia=metricas["pasajeros_dia"], salidas_dia=salidas, bloqueo=bloque,
                interprovincial=dict(salidas=ip_salidas, ocupacion_pct=100 * ip_pax / max(1, ip_salidas * capacidad),
                                    espera_media_min=float(espera.mean()) if espera.size else 0,
                                    espera_p95_min=float(np.percentile(espera, 95)) if espera.size else 0,
                                    costo_por_pasajero_bs=metricas["ip_km"] * p["diesel"] * p["consumo_bus"] * 0.75 *
                                    p["otros_bus"] / max(1, ip_pax)))
    traza = construir_traza(vehiculos, eventos, estancias, env.now, entrada["semilla"]) if trazar else None
    return kpis, traza


def construir_traza(vehiculos, eventos, estancias, fin, semilla):
    fin = PASO * math.ceil(max(FIN, fin, max((e["t"] for e in eventos), default=FIN)) / PASO)
    tiempos = list(range(INICIO, fin + 1, PASO))
    nombres = ("en_anden", "en_calle", "pasajeros_en_terminal")
    series = {k: {t: np.zeros(len(tiempos) + 1, dtype=int) for t in TERMINALES} for k in nombres}
    for v in vehiculos:
        sumar_intervalos(series["en_anden"][v["terminal"]], v["inicio_anden"], v["sale_anden"])
        for tramo in v["tramos_calle"]:
            sumar_intervalos(series["en_calle"][tramo["terminal"]], tramo["inicio"], tramo["fin"])
    for terminal, pax, salida in estancias:
        sumar_pasajeros(series["pasajeros_en_terminal"][terminal], pax, salida)
    serie = {k: {t: np.cumsum(valores[:-1]).tolist() for t, valores in por_terminal.items()}
             for k, por_terminal in series.items()}
    serie.update(t=tiempos, paso=PASO)
    return dict(inicio=INICIO, fin=fin, semilla=semilla, vehiculos=sorted(vehiculos, key=lambda v: v["id"]),
                serie=serie, eventos=sorted(eventos, key=lambda e: e["t"]))


def sumar_pasajeros(serie, pax, salida):
    if len(pax):
        inicios = np.minimum(pax, salida)
        sumar_intervalos(serie, inicios, np.full(len(pax), salida))
