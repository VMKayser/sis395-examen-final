"""Comprobaciones reproducibles de la defensa con las semillas del trabajo."""

import shutil
import subprocess
from functools import cache
from threading import Lock
from time import perf_counter

import numpy as np

from . import costo, territorial
from .datos import CONFIGURACIONES, GRUPOS, RAIZ, base_parametros, leer_json
from .legado import modelos
from .transicion import anios_t1, factor, fases

RESULTADOS = "resultados/"
BLOQUEO_CACHE = {rapido: Lock() for rapido in (False, True)}


def archivo(nombre):
    return leer_json(f"{RESULTADOS}{nombre}.json")


def fuente(nombre, seccion):
    return f"{RESULTADOS}{nombre}.json · Documento, sección {seccion}"


# Nombres legibles para las claves crudas de los archivos de resultados (la interfaz los muestra tal cual).
LEGIBLE = {
    "Total": "Costo total", "Acceso": "Viaje de los pasajeros a la terminal", "Operacion": "Recorrido urbano de los buses",
    "Externalidad": "Externalidad urbana", "Transbordos": "Transbordos", "Fijos": "Costos fijos de las terminales",
    "Sistema": "Sistema de despacho", "Andenes": "Penalidad por falta de andenes",
    "Att 2021 pax dia rango": "Rango ATT 2021 de pasajeros por día", "Factor implicito": "Factor implícito de calibración",
    "Modelo pax salen dia": "Pasajeros que salen por día (modelo)", "Poblacion sucre 2012 2024": "Crecimiento de la población de Sucre 2012–2024",
    "Nacional 2014 2019": "Crecimiento nacional 2014–2019", "Nacional 2016 2019": "Crecimiento nacional 2016–2019",
    "acceso medio km": "distancia media a la terminal", "acceso p80 km": "distancia del 20 % más lejano",
    "acceso p95 km": "distancia del 5 % más lejano", "cambio medio km": "cambio medio de distancia",
    "pct a menos de 3km": "ciudad a menos de 3 km", "pct gana mas 1km": "ciudad que queda más de 1 km más cerca",
    "pct pierde mas 1km": "ciudad que queda más de 1 km más lejos",
    "ahorro dia Bs": "ahorro por día", "costo dia Bs": "costo por día", "costo por pasajero Bs": "costo por pasajero",
    "espera media min": "espera media", "espera p95 min": "espera del 5 % que más espera", "ocupacion pct": "ocupación",
    "salidas dia": "salidas por día", "atraso medio min": "atraso medio", "bus min en calle": "buses esperando en la calle",
    "bus min fila frontal": "espera en los puestos del frente", "bus min fila frontal dep": "espera en los puestos del frente",
    "bus min fuera fila frontal": "espera fuera de los puestos del frente", "cola max calle": "cola máxima en la calle",
    "cola max fuera fila frontal": "cola máxima fuera de los puestos del frente", "cola max p95": "cola máxima (percentil 95)",
    "corrimiento max min": "mayor corrimiento de horario", "corrimiento medio abs min": "corrimiento medio de horario",
    "salidas corridas pct": "salidas con horario corrido", "salidas atrasadas 5min": "salidas con más de 5 min de atraso",
    "pax min extra acceso": "minutos extra de viaje de los pasajeros", "pico 40min": "pico con 40 min en andén",
    "capex": "inversión (CAPEX)", "opex anual": "costo anual de operación (OPEX)", "van 10 anios": "valor actual a 10 años",
    "normal": "día normal", "alta": "temporada alta",
}


def legible(nombre):
    return " · ".join(LEGIBLE.get(parte, parte) for parte in nombre.split(" · "))


class Informe:
    def __init__(self):
        self.checks = []

    def agregar(self, id_, grupo, nombre, fuente_, esperado, obtenido, tolerancia=0, unidad="", nota=""):
        nombre = legible(nombre)
        if isinstance(obtenido, np.generic):
            obtenido = obtenido.item()
        if type(esperado) in (int, float) and type(obtenido) in (int, float):
            coincide = abs(esperado - obtenido) <= tolerancia + 1e-12
        else:
            coincide = esperado == obtenido
        if not coincide and not nota:
            nota = "La ejecución con los datos y la semilla del trabajo produjo un valor distinto al registrado en la fuente."
        self.checks.append(dict(id=id_, grupo=grupo, nombre=nombre, fuente=fuente_, esperado=esperado,
                                obtenido=obtenido, tolerancia=tolerancia, unidad=unidad, ok=coincide, nota=nota))


def asignacion(config):
    return dict(zip(GRUPOS, CONFIGURACIONES[config][2]))


def eficiencia(informe, p, legado):
    grupo = "Costo social"
    original = archivo("optimizacion")["tres_terminales"]
    gemelo = leer_json("trabajo_final/gemelo/datos.json")["ref"]
    componentes = ("acceso", "operacion", "externalidad", "transbordos", "fijos", "sistema", "andenes")
    referencias = {k[:2]: (v, gemelo[k]) for k, v in original["escenarios"].items()}
    referencias["D"] = (original["top"][0], gemelo["opt"])
    resultados = {}
    for c, (_, _, _, despacho, via) in CONFIGURACIONES.items():
        total, comp, exceso = costo.un_costo(p, asignacion(c), despacho, via)
        esperado, ref_gemelo = referencias[c]
        resultados[c] = dict(total=round(total), **{k: round(v) for k, v in zip(componentes, comp.values())})
        ref = fuente("optimizacion", "6.4.1") + " · trabajo_final/gemelo/datos.json"
        informe.agregar(f"costo_{c}", grupo, f"Costo social de {c}", ref, ref_gemelo, round(total), unidad="Bs/día")
        for k, v in resultados[c].items():
            informe.agregar(f"costo_{c}_{k}", grupo, f"{c} · {k.capitalize()}", fuente("optimizacion", "6.4.1"),
                            esperado[k], v, unidad="Bs/día")
        informe.agregar(f"andenes_faltantes_{c}", grupo, f"Andenes faltantes de {c}", fuente("optimizacion", "6.4.1"),
                        esperado["andenes_faltantes"], round(exceso, 1), unidad="andenes")
    o = legado["optimizar"]
    a, d, v = o.configuraciones(False)
    totales, _, _ = costo.evaluar(p, a, d, v)
    b = int(totales[0].argmin())
    elegido = o.nombre(a[b], d[b], v[b])
    informe.agregar("optimo_configuracion", grupo, "Mejor asignación entre las tres terminales",
                    fuente("optimizacion", "6.4.1"), original["top"][0]["config"], elegido)
    informe.agregar("optimo_total_config", grupo, "Configuraciones evaluadas", fuente("optimizacion", "6.4.1"),
                    original["n_config"], len(a))
    informe.agregar("resumen_ahorro_anual", "Resumen ejecutivo", "Ahorro social anual aproximado de D",
                    "Documento, resumen ejecutivo", 5.6, round((resultados["A0"]["total"] - resultados["D"]["total"]) * 365 / 1e6, 1),
                    unidad="millones de Bs/año")
    return resultados, (a, d, v)


def accesibilidad(informe, p):
    grupo = "Territorio"
    valores = archivo("territorial")
    ref = fuente("territorial", "6.4.1") + " · Resumen ejecutivo"
    claves = {k: v for k, v in zip(("A0", "D", "B1", "B2", "C1", "D3"), (x for x in valores if not x.startswith("_")))}
    nombres = dict(acceso_medio_km="acceso_medio_km", p80_km="acceso_p80_km", p95_km="acceso_p95_km",
                   pct_pierde_mas_de_1km="pct_pierde_mas_1km", pct_gana_mas_de_1km="pct_gana_mas_1km",
                   pct_a_menos_de_3km="pct_a_menos_de_3km", cambio_medio_km="cambio_medio_km")
    resultados, acceso_medio = {}, {}
    for c, clave in claves.items():
        a = dict(zip(GRUPOS, ("D3",) * 3 + ("INT",) * 4)) if c == "D3" else asignacion(c)
        medidas, _ = territorial.medir(p, a)
        acceso_medio[c] = medidas["acceso_medio_km"]
        resultados[c] = {}
        for publicacion, motor in nombres.items():
            unidad = "%" if "pct" in motor else "km"
            obtenido = round(medidas[motor], 1 if unidad == "%" else 2)
            resultados[c][publicacion] = obtenido
            informe.agregar(f"territorio_{c}_{motor}", grupo, f"{c} · {motor.replace('_', ' ')}", ref,
                            valores[clave][publicacion], obtenido, unidad=unidad)
    traslado = territorial.traslado_interdepartamental()
    informe.agregar("territorio_pierde", grupo, "Zonas ponderadas que quedan más lejos al mudar el interdepartamental",
                    "Documento, resumen ejecutivo · Figura de modelo/territorial.py", 86, round(traslado["pct_pierde"]), unidad="%")
    informe.agregar("territorio_cerca_nueva", grupo, "Zonas ponderadas más cerca de Caza y Pesca que del complejo",
                    ref, valores["_zonas_mas_cerca_de_caza_y_pesca_pct"], round(traslado["pct_mas_cerca"], 1), unidad="%")
    for c, esperado in (("A0", 5.5), ("B1", 7.6)):
        informe.agregar(f"resumen_acceso_{c}", "Resumen ejecutivo", f"Acceso medio de {c} redondeado a un decimal",
                        "Documento, resumen ejecutivo", esperado, round(acceso_medio[c], 1), unidad="km")
    return resultados


def inversiones(informe, p):
    claves = {k.split()[0]: k for k in archivo("capex_opex")["alternativas"]}
    presupuestos = {}
    ref = fuente("capex_opex", "8.3")
    esperado = archivo("capex_opex")
    for c in CONFIGURACIONES:
        valores = costo.presupuesto(c, p)
        presupuestos[c] = valores
        ficha = esperado["alternativas"][claves["A" if c == "A1" else c]]
        for k, v in zip(("capex", "opex_anual", "van_10_anios"), valores):
            informe.agregar(f"{k}_{c}", "Presupuesto", f"{c} · {k.replace('_', ' ')}", ref, ficha[k], v, unidad="Bs")
    for publicado, calculado in zip(esperado["fases_D"].values(), fases(p)):
        informe.agregar(f"presupuesto_{calculado['id']}", "Presupuesto", f"Inversión de {calculado['nombre']}",
                        ref, publicado["capex"], calculado["costo_bs"], unidad="Bs")
    return presupuestos


def horarios(informe, legado):
    sa, sens = legado["simular_andenes"], legado["sensibilidad_csv"]
    ref = fuente("simulacion_andenes", "6.4.2")
    salidas = [t for t, _ in sa.SAL]
    curva = sa.ocupacion(salidas, 40)
    curva_sistema = sa.ocupacion(sa.turnos(salidas, 12)[0], 25)
    for id_, nombre, esperado, obtenido, unidad in [
        ("pico_asis", "Demanda máxima simultánea AS-IS", 17, max(curva), "buses"),
        ("hora_pico_asis", "Inicio del pico AS-IS (19:20)", 1160, curva.index(max(curva)) + 840, "min"),
        ("pico_despacho", "Demanda máxima simultánea con despacho", 11, max(curva_sistema), "buses"),
        ("salidas_publicadas", "Salidas interdepartamentales listadas", 53, len(salidas), "salidas"),
    ]:
        informe.agregar(id_, "Andenes (SimPy)", nombre, ref, esperado, obtenido, unidad=unidad)
    lecturas = (sens.FILAS, sens.fusionar(sens.FILAS, True), sens.fusionar(sens.FILAS, False),
                sens.con_empresa(sens.FILAS, sens.TB))
    for i, (filas, original) in enumerate(zip(lecturas, archivo("sensibilidad_csv")["lecturas"])):
        for k, v in (("salidas", len(filas)), ("pico_40min", sens.pico(filas))):
            informe.agregar(f"csv_{i}_{k}", "Sensibilidad del horario", f"{original['lectura']} · {k.replace('_', ' ')}",
                            fuente("sensibilidad_csv", "6.4.2"), original[k], v, unidad="buses")
    return lecturas


def andenes(informe, legado, lecturas):
    sa, es = legado["simular_andenes"], legado["estres"]
    ref = fuente("simulacion_andenes", "6.4.2")
    todo = [(es.TODOS, 12, 3)]
    complejo = [(sa.GRUPOS_DEP_PROPUESTA, 12, 3), (sa.GRUPOS_INT_PROPUESTA, 8, 0)]
    for c, terminales, despacho, publicado in zip(("asis", "despacho", "complejo"), (todo, todo, complejo),
                                                  (False, True, True), archivo("simulacion_andenes")["escenarios"]):
        ejecutado = sa.correr(publicado["escenario"], terminales, despacho)
        for k, esperado in publicado.items():
            if k != "escenario":
                informe.agregar(f"andenes_{c}_{k}", "Andenes (SimPy)", f"{publicado['escenario']} · {k.replace('_', ' ')}",
                                ref, esperado, ejecutado[k], unidad=unidad_operacion(k))
    for i, (filas, original) in enumerate(zip(lecturas, archivo("sensibilidad_csv")["lecturas"])):
        informe.agregar(f"csv_{i}_espera", "Sensibilidad del horario", f"{original['lectura']} · espera fuera de andén",
                        fuente("sensibilidad_csv", "6.4.2"), original["bus_min_fuera_de_anden_asis"],
                        legado["sensibilidad_csv"].espera_asis(filas), unidad="bus-min")


def unidad_operacion(k):
    if k.startswith("bus_min"):
        return "bus-min"
    if k.startswith("pax_min"):
        return "persona-min"
    if k.endswith("_pct"):
        return "%"
    if k.endswith("_min"):
        return "min"
    return "buses"


def estres(informe, legado):
    es = legado["estres"]

    def noreste(s):
        return es.propuesta(s)

    def reserva(s):
        return es.propuesta(s, contingencia_sur=True)

    def cierre(s):
        return es.propuesta(s, dep_cerrada=True)

    asis, a1, d, r = (es.asis, False), (es.asis, True), (noreste, True), (reserva, True)
    escenarios = (
        (es.normal, (asis, a1, d)),
        (es.temporada(2.0), (asis, a1, d, r)),
        (es.temporada(2.5), (asis, a1, d, r)),
        (es.post_bloqueo, (asis, a1, d, r)),
        (es.normal, ((es.asis_dep_cerrada, False), (cierre, True))),
        (es.normal, (asis, (noreste, False))),
    )
    for escenario, (generar, configs) in zip(archivo("estres")["escenarios"], escenarios):
        nombre = escenario["escenario"]
        esperado = escenario["configuraciones"]
        obtenido = es.escenario(nombre, generar, dict(zip(esperado, configs)))["configuraciones"]
        for j, (cfg, indicadores) in enumerate(esperado.items()):
            for k, v in indicadores.items():
                informe.agregar(f"estres_{nombre[:2]}_{j}_{k}", "Escenarios de estrés", f"{nombre[:2]} · {cfg} · {k.replace('_', ' ')}",
                                fuente("estres", "6.4.3"), v, obtenido[cfg][k], unidad=unidad_operacion(k))


def interprovincial(informe, legado):
    ip = legado["interprovincial"]
    archivo_ref = archivo("interprovincial")
    politicas = [(0.3, 0.3), (0.3, 0.7), *((x, 0.7) for x in ip.OCUP_GRID)]
    ref = fuente("interprovincial", "6.4.4")
    unidades = {"salidas_dia": "salidas", "ocupacion_pct": "%", "espera_media_min": "min", "espera_p95_min": "min",
                "costo_dia_Bs": "Bs/día", "ahorro_dia_Bs": "Bs/día", "costo_por_pasajero_Bs": "Bs/pasajero"}
    costo_asis = None
    for i, (pol, (oc, informado)) in enumerate(zip(archivo_ref["total"], politicas)):
        resultados = []
        demandas = []
        for j, (tipo, datos) in enumerate(ip.TIPOS.items()):
            medicion = ip.resumen(lambda rng, pax: ip.simular(rng, pax, oc, informado), datos["pax"], datos["km"])
            resultados.append(medicion)
            demandas.append(datos["pax"])
            for k, v in archivo_ref["tipos"][tipo][pol].items():
                informe.agregar(f"interprovincial_{i}_{j}_{k}", "Interprovincial",
                                f"{pol} · {tipo} · {k.replace('_', ' ')}", ref, v, medicion[k], unidad=unidades[k])
        salidas = sum(r["salidas_dia"] for r in resultados)
        costo_dia = sum(r["costo_dia_Bs"] for r in resultados)
        if costo_asis is None:
            costo_asis = costo_dia
        total = dict(salidas_dia=salidas, ocupacion_pct=round(100 * sum(demandas) / (salidas * ip.ASIENTOS), 1),
                     espera_media_min=round(sum(r["espera_media_min"] * pax for r, pax in zip(resultados, demandas)) / sum(demandas), 1),
                     costo_dia_Bs=costo_dia, ahorro_dia_Bs=costo_asis - costo_dia)
        for k, v in archivo_ref["total"][pol].items():
            informe.agregar(f"interprovincial_{i}_{k}", "Interprovincial", f"{pol} · {k.replace('_', ' ')}",
                            ref, v, total[k], unidad=unidades[k])


def demanda(informe, legado, rapido):
    d = legado["demanda"]
    original = archivo("demanda")
    grupo = "Demanda y disparadores"
    ref = fuente("demanda", "6.4.5 y 8.5")
    for k, esperado in original["tendencias_pct_anual"].items():
        informe.agregar(f"demanda_{k}", grupo, k.replace("_", " ").capitalize(), ref, esperado, d.tend[k], unidad="% anual")
    for k, crecimiento in zip(original["indice_demanda_2026_100"], ("bajo", "base", "alto")):
        for a, v in original["indice_demanda_2026_100"][k].items():
            informe.agregar(f"demanda_{crecimiento}_{a}", grupo, f"Demanda {crecimiento} en {a}",
                            ref, v, round(100 * factor(int(a), crecimiento)), unidad="índice")
    for k in ("modelo_pax_salen_dia", "att_2021_pax_dia_rango", "factor_implicito"):
        informe.agregar(f"demanda_{k}", grupo, k.replace("_", " ").capitalize(), ref,
                        original["calibracion"][k], d.cal[k])
    if not rapido:
        for i, (k, v) in enumerate(original["factor_saturacion"].items()):
            informe.agregar(f"demanda_saturacion_{i}", grupo, k, ref, v, d.factor_saturacion(k), unidad="factor",
                            nota="El ensayo con reserva activa buscó hasta 4 veces la demanda de un día normal." if v is None else "")
    proyeccion = original["anio_saturacion"][list(d.CONFIGS)[1]]["temporada alta (x2 en la noche)"]
    cruces = anios_t1()
    for original_nombre, g in zip(d.ESC, cruces):
        anio = proyeccion[original_nombre]
        esperado = anio if isinstance(anio, int) else None
        informe.agregar(f"demanda_t1_{g}", grupo, f"T1 · primer cruce con crecimiento {g}", ref, esperado,
                        cruces[g], unidad="año", nota="La confirmación de dos temporadas seguidas ocurre un año después del primer cruce.")


def viaje_completo(informe, legado):
    v = legado["viaje_completo"]
    esperado = archivo("viaje_completo")["resultados"]
    campos = {
        "espera_destino": ("Espera total en destino", "bus-min"),
        "espera_destino_sucre": ("Espera en destino de buses de Sucre", "bus-min"),
        "calle": ("Buses que esperan más de 10 minutos", "buses"),
        "conex_sin_aviso": ("Pasajeros que pierden la conexión sin aviso", "pasajeros"),
        "conex_con_aviso": ("Pasajeros que pierden la conexión con aviso", "pasajeros"),
        "siguiente_atrasada": ("Siguientes salidas atrasadas más de 15 minutos", "salidas"),
        "siguiente_atraso_min": ("Atraso acumulado de las siguientes salidas", "min"),
        "avisados_siguiente": ("Siguientes salidas atrasadas con aviso", "salidas"),
        "buses_sucre": ("Buses que salen de Sucre", "buses"),
    }
    nombres = {"HOY": "Hoy", "LOCAL": "Despacho en Sucre", "RED": "Coordinación en red"}
    ref = "resultados/viaje_completo.json · Defensa, viaje completo · trabajo_final/defensa/comprobar.js"
    for c, datos in v.CORREDORES.items():
        for alta in (False, True):
            temporada = "alta" if alta else "normal"
            clave = f"{c}_{temporada}"
            actual = v.resumen(c, alta)
            for pol, indicadores in esperado[clave].items():
                for k, valor in indicadores.items():
                    nombre, unidad = campos[k]
                    informe.agregar(f"viaje_{clave}_{pol}_{k}", "Viaje completo",
                                    f"{datos['nombre']} · {temporada} · {nombres[pol]} · {nombre}",
                                    ref, valor, actual[pol][k], 0.01, unidad)


def multicriterio(informe, legado, costos, territorio, presupuesto):
    m = legado["multicriterio"]
    _, pesos, _, _, _ = m.ahp(m.SUP, len(m.CRIT))
    simulacion = {a: m.simular_alt(a) for a in m.CORTO}
    a_alternativa = {"A": "A1"}
    med = []
    for a in m.CORTO:
        c = costos[a_alternativa.get(a, a)]
        t = territorio["A0" if a == "A" else "C1" if a == "C2" else a]
        s = simulacion[a]
        litros = c["operacion"] / (17.95 * 1.5) + s["normal"]["bus_min_calle"] / 60 * 2
        med.append([c["acceso"], c["operacion"], c["externalidad"], s["normal"]["bus_min_calle"],
                    s["normal"]["cola_max"], t["pct_pierde_mas_de_1km"], t["p95_km"],
                    presupuesto[a_alternativa.get(a, a)][2], m.INSTITUCIONAL[a][0], s["pico"]["bus_min_calle"],
                    s["caida"]["bus_min_calle"], round(litros * 2.68)])
    acceso, operacion, externalidad, calle, cola, pierde, p95, van, rubrica, pico, caida, co2 = np.array(med).T
    s = m.puntaje
    matriz = np.vstack([s(acceso), (s(calle) + s(operacion)) / 2, (s(externalidad) + s(cola)) / 2,
                        (s(pierde) + s(p95)) / 2, s(van), rubrica, (s(pico) + s(caida)) / 2, s(co2)])
    ref = "resultados/multicriterio.json · Documento, resumen ejecutivo y evaluación multicriterio"
    original = archivo("multicriterio")
    for c, valor in zip(m.CORTO, pesos @ matriz):
        informe.agregar(f"ahp_{c}", "Multicriterio", f"Puntaje de {c}", ref, original["total"][c],
                        round(float(valor), 2), unidad="puntos")
    rng = np.random.default_rng(9)
    for k, alfa in (("pesos_cercanos_al_equipo", pesos * 40), ("pesos_totalmente_al_azar", np.ones(len(m.CRIT)))):
        ganadores = np.argmax(rng.dirichlet(alfa, 20000) @ matriz, axis=1)
        for j, c in enumerate(m.CORTO):
            informe.agregar(f"ahp_{k}_{c}", "Multicriterio", f"{c} gana con {k.replace('_', ' ')}", ref,
                            original["sensibilidad"][k][c], round(100 * float((ganadores == j).mean()), 1), unidad="%")


def incertidumbre_historica(informe, legado, configuraciones):
    o = legado["optimizar"]
    a, d, v = configuraciones
    original = archivo("optimizacion")["tres_terminales"]["montecarlo"]
    rng = np.random.default_rng(7)
    total = 0
    n = original["corridas"]
    con_nueva = (a == 2).any(axis=1)
    for inicio in range(0, n, 48):
        filas, repartos = [], []
        for _ in range(min(48, n - inicio)):
            filas.append({k: (rng.uniform(lo, hi) if k == "s_ravelo" else rng.triangular(lo, b, hi) if lo < hi else b)
                          for k, (b, lo, hi, *_) in o.P.items()})
            repartos.append(rng.dirichlet(o.REPARTO_IP * 20))
        p = {k: np.array([fila[k] for fila in filas]) for k in o.P}
        costos, _, _ = costo.evaluar(p, a, d, v, reparto_ip=np.array(repartos))
        total += int(con_nueva[costos.argmin(axis=1)].sum())
    informe.agregar("resumen_montecarlo_nueva", "Resumen ejecutivo", "Óptimos que usan Caza y Pesca en las 3.000 muestras",
                    fuente("optimizacion", "6.4.1") + " · Resumen ejecutivo", original["pct_optimo_usa_nueva"],
                    round(total / n * 100, 1), unidad="%")


def capacidad_nueva(informe, p, configuraciones):
    a, d, v = configuraciones
    original = archivo("caza_y_pesca")
    for n, esperado in original["tamanos"].items():
        totales, _, _ = costo.evaluar(p | {"andenes_nue": int(n)}, a, d, v)
        b = int(totales[0].argmin())
        ref = "resultados/caza_y_pesca.json · Defensa, prueba de capacidad de Caza y Pesca"
        informe.agregar(f"caza_pesca_{n}_optimo", "Capacidad de Caza y Pesca", f"Costo óptimo con {n} andenes",
                        ref, esperado["mejor_bs_dia"], round(float(totales[0, b])), unidad="Bs/día")
        informe.agregar(f"caza_pesca_{n}_usa", "Capacidad de Caza y Pesca", f"El óptimo usa Caza y Pesca con {n} andenes",
                        ref, esperado["mejor_usa_nueva"], bool((a[b] == 2).any()))


def comprobar_node(informe):
    node = shutil.which("node")
    if node is None:
        return dict(disponible=False, salida="Node.js no está disponible en este entorno.")
    try:
        res = subprocess.run([node, "trabajo_final/defensa/comprobar.js"], cwd=RAIZ, capture_output=True,
                             text=True, encoding="utf-8", timeout=30, check=False)
        salida = (res.stdout + res.stderr).strip()
        codigo = res.returncode
    except (OSError, subprocess.TimeoutExpired) as error:
        salida = str(error)
        codigo = None
    informe.agregar("defensa_node", "Viaje completo", "Comprobación independiente de la defensa con Node.js",
                    "trabajo_final/defensa/comprobar.js", 0, codigo, unidad="código de salida", nota=salida)
    return dict(disponible=True, salida=salida, codigo=codigo)


@cache
def _ejecutar(rapido):
    inicio = perf_counter()
    informe = Informe()
    p, legado = base_parametros(), modelos()
    costos, configuraciones = eficiencia(informe, p, legado)
    territorios = accesibilidad(informe, p)
    presupuestos = inversiones(informe, p)
    lecturas = horarios(informe, legado)
    demanda(informe, legado, rapido)
    capacidad_nueva(informe, p, configuraciones)
    node = None
    if not rapido:
        andenes(informe, legado, lecturas)
        estres(informe, legado)
        interprovincial(informe, legado)
        viaje_completo(informe, legado)
        multicriterio(informe, legado, costos, territorios, presupuestos)
        incertidumbre_historica(informe, legado, configuraciones)
        node = comprobar_node(informe)
    return dict(total=len(informe.checks), ok=sum(c["ok"] for c in informe.checks),
                duracion_ms=round((perf_counter() - inicio) * 1000), checks=informe.checks,
                rapido=rapido, node=node)


def ejecutar(rapido=False):
    with BLOQUEO_CACHE[rapido]:
        return _ejecutar(rapido)


if __name__ == "__main__":
    import argparse
    import json

    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--rapido", action="store_true", help="Solo las comprobaciones rápidas")
    args = argumentos.parse_args()
    respuesta = ejecutar(args.rapido)
    print(json.dumps(respuesta, ensure_ascii=False, indent=2))
    raise SystemExit(respuesta["ok"] != respuesta["total"])
