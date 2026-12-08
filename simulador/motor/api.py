"""Funciones del contrato. Cada función trabaja con diccionarios sin depender de HTTP."""

import math
from copy import deepcopy
from functools import cache, lru_cache
from time import perf_counter

import numpy as np
import simpy

from . import montecarlo as incertidumbre
from . import operacion, procesos as procesos_bpmn, sensibilidad as analisis, territorial
from .costo import escalar_demanda, presupuesto, un_costo
from .datos import (
    CAPACIDADES, CATEGORIAS, CONFIGURACIONES, CRECIMIENTOS, EVENTOS, GRUPOS, PARAMETROS_PROCESOS, POLITICAS,
    PROPUESTA, SALIDAS_VIALES, TERMINALES, base_parametros, grupos_catalogo, leer_json, parametros,
)
from .geometria import geometria
from .transicion import factor as factor_demanda

ENTEROS = {"asientos", "andenes_dep", "andenes_int", "andenes_nue", "andenes_d3", "puestos_frente_dep", "pr_puestos_tasa"}
PROPORCIONES = {"ocup_id", "ocup_ip", "s_ravelo", "transb_ip_id", "transb_id_id", "aviso_bloqueo",
                "informados_ip_hoy", "informados_ip_rol", "ocup_meta_ip", "pr_p_sin_asiento",
                "pr_compra_anticipada", "pr_p_excepcional", "pr_p_revision", "pr_p_docs_mal", "pr_p_reasignar"}


class EntradaInvalida(ValueError):
    """Error que puede devolverse a la interfaz con HTTP 400."""


def objeto(valor, nombre):
    if not isinstance(valor, dict):
        raise EntradaInvalida(f"{nombre} debe ser un objeto con nombres y valores.")
    return valor


def opcion(valor, opciones, nombre):
    if not isinstance(valor, str) or valor not in opciones:
        raise EntradaInvalida(f"{nombre} debe ser uno de estos valores: {', '.join(opciones)}.")
    return valor


def numero(valor, minimo, maximo, nombre, entero=False):
    if type(valor) not in (int, float) or not minimo <= valor <= maximo:
        raise EntradaInvalida(f"{nombre} debe estar entre {minimo:g} y {maximo:g}.")
    if entero:
        if int(valor) != valor:
            raise EntradaInvalida(f"{nombre} debe ser un número entero.")
        return int(valor)
    return valor


def bandera(valor, nombre):
    if type(valor) is not bool:
        raise EntradaInvalida(f"{nombre} debe ser verdadero o falso.")
    return valor


def limites_parametro(ficha):
    maximo = ficha["alto"] * 2
    if ficha["id"] in PROPORCIONES:
        maximo = min(maximo, 1)
    return ficha["bajo"] / 2, maximo


def validar_parametros(cambios):
    res = {}
    for k, v in objeto(cambios, "Los parámetros").items():
        if k not in parametros():
            raise EntradaInvalida(f"El parámetro «{k}» no existe.")
        ficha = parametros()[k]
        res[k] = numero(v, *limites_parametro(ficha), ficha["nombre"], k in ENTEROS)
    return res


def validar_semilla(valor):
    return numero(valor, 0, 2**32 - 1, "La semilla", True)


def validar_bloqueos(bloqueos):
    if not isinstance(bloqueos, list) or len(bloqueos) > 32:
        raise EntradaInvalida("Los bloqueos deben ser una lista de hasta 32 intervalos.")
    salida = []
    for item in bloqueos:
        item = objeto(item, "Cada bloqueo")
        salida.append(dict(salida_vial=opcion(item.get("salida_vial"), SALIDAS_VIALES, "La salida del bloqueo"),
                           inicio=numero(item.get("inicio"), 0, 1440, "El minuto de inicio del bloqueo"),
                           duracion=numero(item.get("duracion"), 0.1, 2880, "La duración del bloqueo en minutos")))
    return sorted(salida, key=lambda b: b["inicio"])


def normalizar(entrada):
    entrada = objeto(entrada, "La entrada")
    config = opcion(entrada.get("configuracion"), CONFIGURACIONES, "La configuración")
    _, _, asignacion, despacho, via = CONFIGURACIONES[config]
    asignacion = dict(zip(GRUPOS, asignacion))
    evento = opcion(entrada.get("evento", "E1"), EVENTOS, "El evento")
    for g, t in objeto(entrada.get("asignacion", {}), "La asignación").items():
        opcion(g, GRUPOS, "El grupo de rutas")
        asignacion[g] = opcion(t, TERMINALES, f"La terminal de {g}")
    p = {k: v for k, v in base_parametros().items() if k not in PARAMETROS_PROCESOS}
    p.update(validar_parametros(entrada.get("parametros", {})))
    andenes = operacion.andenes_configurados(p)
    for t, n in objeto(entrada.get("andenes", {}), "Los andenes").items():
        opcion(t, TERMINALES, "La terminal de los andenes")
        id_ = CAPACIDADES[t]
        andenes[t] = p[id_] = validar_parametros({id_: n})[id_]
    politica = opcion(entrada.get("politica_interprovincial", "horario_operador"), POLITICAS, "La política interprovincial")
    despacho = bandera(entrada.get("despacho", despacho), "El despacho")
    return dict(configuracion=config, asignacion=asignacion, evento=evento,
                despacho=operacion.despacho_efectivo(despacho, evento), despacho_configurado=despacho,
                via_sur=bandera(entrada.get("via_sur", via), "La vía sur"),
                parametros=p, andenes=andenes, bloqueos=validar_bloqueos(entrada.get("bloqueos", [])),
                politica_interprovincial=politica,
                anio=numero(entrada.get("anio", 2026), 1900, 2100, "El año", True),
                crecimiento=opcion(entrada.get("crecimiento", "base"), CRECIMIENTOS, "El escenario de crecimiento"),
                replicas=numero(entrada.get("replicas", 200), 1, 1000, "Las réplicas", True),
                semilla=validar_semilla(entrada.get("semilla", 11)))


def salud(entrada=None):
    return dict(ok=True, version="1.0.0", simpy=simpy.__version__)


@cache
def _mapa():
    f = leer_json("mapa_datos.json")
    return dict(bbox=f["bbox"], capas=f["layers"], atribucion="Datos © colaboradores de OpenStreetMap (ODbL)")


def mapa(entrada=None):
    return deepcopy(_mapa())


@cache
def _catalogo():
    p = base_parametros()
    datos = leer_json("modelo/distancias.json")
    ensayos = leer_json("trabajo_final/gemelo/datos.json")["ref"]
    costos = {k.split()[0] if k != "opt" else "D": v for k, v in ensayos.items()}
    nombres_t = (("Terminal departamental", "Departamental"), ("Terminal interprovincial", "Interprovincial"),
                 ("Terminal de Caza y Pesca (detrás del Churuquella)", "Caza y Pesca"))
    terminales = [dict(id=t, nombre=nombre, corto=corto, xy=datos["terminales"][t], andenes_base=p[CAPACIDADES[t]],
                       puestos_frente=p["puestos_frente_dep"] if t == "DEP" else 0,
                       estado=parametros()[CAPACIDADES[t]]["estado"], fuente=parametros()[CAPACIDADES[t]]["fuente"])
                  for t, (nombre, corto) in zip(TERMINALES, nombres_t)]
    nombres_p = dict(plaza=("Plaza 25 de Mayo", "referencia"),
                     sicasica=("Parada informal de Sica Sica", "parada_informal"),
                     tarabuco_parada=("Parada informal a Tarabuco", "parada_informal"),
                     potolo1=("Parada informal a Potolo (1)", "parada_informal"),
                     potolo2=("Parada informal a Potolo (2)", "parada_informal"),
                     churuquella=("Cerro Churuquella", "referencia"),
                     aeropuerto_jza=("Ex aeropuerto Juana Azurduy", "referencia"),
                     mercado_central=("Mercado Central", "referencia"),
                     lajastambo=("Lajastambo", "referencia"), azari=("Azari", "referencia"))
    return dict(
        terminales=terminales,
        salidas_viales=[dict(id=s, nombre=nombre, lleva_a=lleva, xy=datos["salidas"][s],
                            estado="reportado", fuente="modelo/distancias.json y modelo/redes.py")
                        for s, (nombre, lleva) in SALIDAS_VIALES.items()],
        puntos=[dict(id=k, nombre=nombre, xy=leer_json("mapa_datos.json")["pts"][k], tipo=tipo,
                     estado="reportado", fuente="mapa_datos.json")
                for k, (nombre, tipo) in nombres_p.items()],
        grupos=list(grupos_catalogo()),
        configuraciones=[dict(id=k, nombre=nombre, descripcion=desc, asignacion=dict(zip(GRUPOS, a)),
                              despacho=d, via_sur=v, es_propuesta=k == PROPUESTA, reserva=k == "D",
                              costo_documento_bs_dia=costos[k], estado="estimado", fuente="resultados/optimizacion.json")
                         for k, (nombre, desc, a, d, v) in CONFIGURACIONES.items()],
        eventos=[dict(id=k, nombre=nombre, descripcion=desc, fuente=fuente, estado="reportado" if k == "E1" else "supuesto")
                 for k, (nombre, desc, fuente) in EVENTOS.items()],
        politicas_interprovincial=[dict(id=k, nombre=v, estado="supuesto", fuente="modelo/interprovincial.py" if k != "por_llenado" else "Simulador didáctico")
                                   for k, v in POLITICAS.items()],
        parametros=list(parametros().values()),
        zonas=[dict(id=i, xy=xy, peso=w, estado="estimado", fuente="modelo/redes.py")
               for i, (xy, w) in enumerate(zip(datos["zonas_xy"], datos["zonas_peso_m"]))],
        geometria=geometria(), categorias_parametros=list(CATEGORIAS))


def catalogo(entrada=None):
    return deepcopy(_catalogo())


def procesos(entrada=None):
    return deepcopy(procesos_bpmn.catalogo())


def resumir(replicas):
    medias, intervalos = {}, {}
    for k, valor in replicas[0].items():
        if isinstance(valor, dict):
            medias[k], intervalos[k] = resumir([r[k] for r in replicas])
        else:
            observaciones = np.array([r[k] for r in replicas], dtype=float)
            media = float(observaciones.mean())
            margen = 1.96 * float(observaciones.std(ddof=1)) / math.sqrt(len(replicas)) if len(replicas) > 1 else 0
            medias[k] = media
            intervalos[k] = [max(0, media - margen), media + margen]
    return medias, intervalos


def indicadores_analiticos(e, factor):
    p, c = e["parametros"], e["configuracion"]
    cantidades = operacion.cantidades_evento(e["evento"])
    ps = escalar_demanda(p, factor)
    costo, desglose, exceso = un_costo(ps, e["asignacion"], e["despacho"], e["via_sur"], cantidades)
    territorio, zonas = territorial.medir(ps, e["asignacion"], cantidades)
    capex, opex, _ = presupuesto(c, p, e["asignacion"], e["despacho_configurado"], e["via_sur"])
    variante = dict(zip(GRUPOS, ("D3",) * 3 + ("INT",) * 4))
    costo_d3, _, falta = un_costo(ps, variante, True, False, cantidades)
    a = dict(costo_social_bs_dia=round(costo), desglose_costo=desglose, andenes=e["andenes"].copy(),
             andenes_disponibles={t: 0 if t == "DEP" and e["evento"] == "E5" else n for t, n in e["andenes"].items()},
             capex_pendiente_bs=capex, opex_anual_bs=opex, andenes_faltantes=exceso,
             variante_d3=dict(costo_social_bs_dia=costo_d3, andenes_faltantes=falta, estado="estimado",
                              fuente="Variante D-3 de modelo/optimizar.py"))
    return a | territorio, zonas


def simular(entrada):
    inicio = perf_counter()
    e = normalizar(entrada)
    ref = e | dict(configuracion="A0", asignacion=dict(zip(GRUPOS, CONFIGURACIONES["A0"][2])),
                   despacho=False, via_sur=False, despacho_configurado=False)
    factor = factor_demanda(e["anio"], e["crecimiento"])
    muestras, referencias = [], []
    for i in range(e["replicas"]):
        semilla = e["semilla"] + i
        servicios, pendientes = operacion.plan(e, factor, np.random.default_rng([semilla, 1]),
                                               np.random.default_rng([semilla, 2]))
        kpis, detalle = operacion.corrida(e, servicios, pendientes, np.random.default_rng(semilla), trazar=i == 0)
        muestras.append(kpis)
        if i == 0:
            traza = detalle
        if ref == e:
            referencias.append(kpis)
        else:
            kr, _ = operacion.corrida(ref, servicios, pendientes, np.random.default_rng(semilla))
            referencias.append(kr)
    medias, ic95 = resumir(muestras)
    medias_ref, _ = resumir(referencias)
    analiticos, zonas = indicadores_analiticos(e, factor)
    analiticos_ref, _ = indicadores_analiticos(ref, factor)
    for k in (medias, medias_ref):
        k["interprovincial"].update(politica=e["politica_interprovincial"], estado="supuesto")
        k["bloqueo"]["estado"] = "supuesto"
    avisos = ["Los viajes interprovinciales son didácticos, con horarios y destinos de ejemplo.",
              "El pico de andenes representa la demanda interdepartamental simultánea del horario; la serie representa la ocupación efectiva."]
    if e["politica_interprovincial"] == "por_llenado":
        avisos.append("Política didáctica por llenado: sale al ocupar todos los asientos o al vencer la espera máxima desde el primer pasajero, más la demora operativa que corresponda.")
    if any(v["terminal"] == "NUE" for v in traza["vehiculos"]) or e["configuracion"] == "D":
        avisos.append("Caza y Pesca no tiene accesos construidos: su uso supone una ruta provisional.")
    if e["via_sur"]:
        avisos.append("La vía directa al sur es una obra hipotética.")
    if e["bloqueos"]:
        avisos.append("El bloqueo durante el día es un escenario supuesto. El costo social y el acceso territorial describen la configuración regular.")
    if e["evento"] == "E6":
        avisos.append("El despacho digital está fuera de servicio y se usa el rol en papel.")
    return dict(entrada=e, kpis=analiticos | medias, kpis_ic95=ic95, referencia=dict(configuracion="A0", kpis=analiticos_ref | medias_ref),
                traza=traza, territorial=zonas, avisos=avisos, estado="estimado",
                tiempo_calculo_ms=round((perf_counter() - inicio) * 1000))


def validar_configuraciones(entrada):
    configs = entrada.get("configuraciones", list(CONFIGURACIONES))
    if not isinstance(configs, list) or not configs or len(configs) > len(CONFIGURACIONES):
        raise EntradaInvalida("Indique entre una y siete configuraciones.")
    for c in configs:
        opcion(c, CONFIGURACIONES, "La configuración")
    if len(set(configs)) != len(configs):
        raise EntradaInvalida("Las configuraciones no pueden repetirse.")
    return configs


def contexto_analitico(entrada):
    return dict(evento=opcion(entrada.get("evento", "E1"), EVENTOS, "El evento"),
                parametros=validar_parametros(entrada.get("parametros", {})),
                anio=numero(entrada.get("anio", 2026), 1900, 2100, "El año", True),
                crecimiento=opcion(entrada.get("crecimiento", "base"), CRECIMIENTOS, "El escenario de crecimiento"))


def impactos_contingencia(resultado):
    impactos = []
    for config, k in (("A0", resultado["referencia"]["kpis"]), ("D", resultado["kpis"])):
        b = k["bloqueo"]
        impactos.append(dict(configuracion=config, bus_min_en_calle=k["bus_min_en_calle"],
                             **{id_: b[id_] for id_ in ("pasajeros_varados_max", "salidas_canceladas",
                                                        "buses_retenidos", "bus_min_retenidos_en_anden")}))
    return impactos


@lru_cache(maxsize=32)
def _impactos_contingencia(contingencia, anio, crecimiento, semilla, cambios):
    evento = procesos_bpmn.CONTINGENCIAS[contingencia][0]
    bloqueos = procesos_bpmn.BLOQUEO_SUR if contingencia == "bloqueo" else []
    # La referencia A0 se simula con la misma programación; coincide con el pedido A0.
    resultado = simular(dict(configuracion="D", evento=evento, bloqueos=bloqueos, semilla=semilla,
                             anio=anio, crecimiento=crecimiento, parametros=dict(cambios)))
    return impactos_contingencia(resultado)


def simular_procesos(entrada, *, simulacion_operativa=None):
    inicio = perf_counter()
    entrada = objeto(entrada, "La entrada")
    par = opcion(entrada.get("par"), procesos_bpmn.PARES, "El par de procesos")
    e = contexto_analitico(entrada)
    contingencia = entrada.get("contingencia")
    if par == "contingencias":
        contingencia = opcion(contingencia, procesos_bpmn.CONTINGENCIAS, "La contingencia")
        evento = procesos_bpmn.CONTINGENCIAS[contingencia][0]
        if "evento" in entrada and e["evento"] != evento:
            raise EntradaInvalida(f"El evento de esta contingencia debe ser {evento}.")
        e["evento"] = evento
    elif contingencia is not None:
        raise EntradaInvalida("Indique una contingencia solo en el par de gestión de contingencias.")
    replicas = numero(entrada.get("replicas", procesos_bpmn.REPLICAS[par]), 1, 1000, "Las réplicas", True)
    semilla = validar_semilla(entrada.get("semilla", 11))
    impactos = None
    if contingencia:
        if simulacion_operativa is not None:
            impactos = impactos_contingencia(simulacion_operativa)
        else:
            cambios = tuple(sorted((k, v) for k, v in e["parametros"].items()
                                   if k in operacion.parametros_usados()))
            impactos = _impactos_contingencia(contingencia, e["anio"], e["crecimiento"], semilla, cambios)
    e.update(par=par, contingencia=contingencia, replicas=replicas, semilla=semilla,
             parametros=base_parametros() | e["parametros"])
    r = procesos_bpmn.ejecutar(e, factor_demanda(e["anio"], e["crecimiento"]), resumir, impactos)
    return dict(entrada=e, **r, tiempo_calculo_ms=round((perf_counter() - inicio) * 1000), estado="estimado")


def comparar(entrada):
    inicio = perf_counter()
    entrada = objeto(entrada, "La entrada")
    e = contexto_analitico(entrada)
    resultado = analisis.comparar(e, validar_configuraciones(entrada))
    resultado["tiempo_calculo_ms"] = round((perf_counter() - inicio) * 1000)
    return resultado


def sensibilidad(entrada):
    inicio = perf_counter()
    entrada = objeto(entrada, "La entrada")
    e = contexto_analitico(entrada)
    puntos = numero(entrada.get("puntos", 81), 2, 1001, "La cantidad de puntos", True)
    limites = {}
    for id_, ficha in parametros().items():
        minimo, maximo = limites_parametro(ficha)
        limites[id_] = (math.ceil(minimo), math.floor(maximo)) if id_ in ENTEROS else (minimo, maximo)
    resultado = analisis.barrer(e, limites, ENTEROS, puntos)
    resultado["tiempo_calculo_ms"] = round((perf_counter() - inicio) * 1000)
    return resultado


def montecarlo(entrada):
    entrada = objeto(entrada, "La entrada")
    configs = validar_configuraciones(entrada)
    n = numero(entrada.get("n", 1000), 1, 50000, "La cantidad de muestras", True)
    return incertidumbre.ejecutar(configs, n, validar_semilla(entrada.get("semilla", 7)),
                                  validar_parametros(entrada.get("parametros_fijos", {})))


def transicion(entrada):
    from .transicion import proyectar
    entrada = objeto(entrada, "La entrada")
    crecimiento = opcion(entrada.get("crecimiento", "base"), CRECIMIENTOS, "El escenario de crecimiento")
    desde = numero(entrada.get("desde", 2026), 1900, 2100, "El año inicial", True)
    hasta = numero(entrada.get("hasta", max(desde, 2050)), desde, 2100, "El año final", True)
    p = base_parametros() | validar_parametros(entrada.get("parametros", {}))
    favorable = bandera(entrada.get("evaluacion_sur_favorable", False), "La evaluación del corredor sur")
    return proyectar(crecimiento, p, desde, hasta, favorable)


def verificar(entrada=None):
    from .verificar import ejecutar
    rapido = bool(entrada and entrada.get("rapido") in (True, 1, "1"))
    return deepcopy(ejecutar(rapido))
