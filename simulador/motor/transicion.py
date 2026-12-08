"""Hoja de ruta y proyección anual de los disparadores de la sección 8.5."""

import math

import numpy as np

from .datos import CAPACIDADES, CRECIMIENTOS, leer_json, salidas_id
from .legado import modelos
from .operacion import NOCHE, ocupacion_teorica, turnos

UMBRAL_T1 = 1.35
REPLICAS_ANUALES = 8
FASES = (
    ("Acuerdo y datos", "A0", "Convenio, Mesa, unidad técnica y mediciones de campo.", "Gobernación y Alcaldía",
     "Convenio firmado, salidas y permanencia en andén medidas.", "Mantener la operación actual hasta completar el convenio y las mediciones."),
    ("Piloto en la departamental", "A1", "Registro de salidas, turnos, pantallas y bahía de espera con tres empresas voluntarias.",
     "Unidad técnica y administración",
     "Cuatro semanas con menos de 10 bus-min en calle, al menos 90 % de salidas a ±5 min y 70 % de satisfacción de choferes.",
     "Volver al rol en papel del piloto y ajustar la coordinación."),
    ("Complejo noreste integrado", "D", "Compartir andenes por franja, conectar a pie las terminales y pilotear el rol interprovincial.",
     "Mesa y Federación", "Temporada alta sin buses en calle y ocupación interprovincial de al menos 45 % en destinos piloto.",
     "Mantener el piloto de la departamental hasta recuperar la capacidad del complejo."),
    ("Reserva activa y datos abiertos", "D", "Habilitar servicios provisionales en Caza y Pesca, ensayar el cierre de DEP y publicar GTFS.",
     "Gobernación y unidad técnica", "Corredor sur operando en menos de dos horas en el simulacro y GTFS publicado.",
     "Mantener el complejo noreste; repetir el simulacro antes de activar salidas en la reserva."),
    ("Activación plena", "D", "Construir accesos, equipar Caza y Pesca y abrirla al corredor sur.", "Gobernación y Alcaldía",
     "T1, T2 o T3 verificado por la Mesa, con accesos y servicios habilitados.",
     "Volver a la reserva activa si el edificio no puede sostener un servicio seguro y regular."),
)


def fases(p):
    presupuesto = modelos()["capex_opex"]
    salida = []
    for indice, ((inicio, fin, ids), fase) in enumerate(zip(presupuesto.FASES.values(), FASES)):
        nombre, config, hace, resp, avance, reversion = fase
        costos = {"accesos": p["capex_accesos"], "equip_cyp": p["capex_equip"]}
        costo = sum(costos.get(id_, presupuesto.PARTIDAS[id_][2]) for id_ in ids)
        salida.append(dict(id=f"F{indice}", nombre=nombre, plazo=f"Meses {inicio}-{fin}" if inicio is not None else "Por disparadores",
                           desde_mes=inicio, hasta_mes=fin, configuracion=config, que_se_hace=hace,
                           responsable=resp, costo_bs=round(costo * (1 + presupuesto.CONTINGENCIA)),
                           criterio_avance=avance, criterio_reversion=reversion, estado="estimado",
                           estado_criterio_reversion="supuesto",
                           fuente="Documento, secciones 8.3 y 8.5"))
    return salida


def factor(anio, crecimiento):
    return (1 + CRECIMIENTOS[crecimiento]) ** (anio - 2026)


def anios_t1():
    return {g: 2026 + math.ceil(math.log(UMBRAL_T1) / math.log1p(tasa)) if tasa > 0 else None
            for g, tasa in CRECIMIENTOS.items()}


def temporada(f, rng):
    """Se escala la oferta publicada y se duplica la nocturna a partir de las 16:00."""
    grupos = {g: [] for g in ("ID-Sur", "ID-La Paz", "ID-Norte")}
    for h, grupo, *_ in salidas_id():
        multiplicador = f * (2 if h >= NOCHE else 1)
        cantidad = int(multiplicador) + int(rng.random() < multiplicador % 1)
        grupos[grupo].extend([h] * cantidad)
    return grupos


def repartir_temporada(grupos):
    sur, paz, norte = grupos.values()
    sur = sorted(sur)
    return {
        "A0": {"DEP": sorted(sur + paz + norte)},
        "D": {"DEP": sorted(sur + paz), "INT": sorted(norte)},
        "D+reserva": {"DEP": sorted(sur[::2] + paz), "INT": sorted(norte), "NUE": sur[1::2]},
    }


def medir_anio(anio, crecimiento, p, completo):
    """Muestra de temporadas altas con las mismas realizaciones para las tres alternativas."""
    sa = modelos()["simular_andenes"]
    rng = np.random.default_rng([23, anio])
    rng_operacion = np.random.default_rng([11, anio])
    f = factor(anio, crecimiento) * p["factor_salidas_id"]
    capacidad = {t: p[CAPACIDADES[t]] for t in ("DEP", "INT", "NUE")}
    corrimiento = 5 * int(p["max_corrimiento"] / 5)
    perm = p["perm_despacho"]
    min_emb = p["embarque_min"]
    espera = {"A0": 0.0, "D": 0.0, "D+reserva": 0.0}
    razon = 0.0
    sin_turno = 0
    for _ in range(REPLICAS_ANUALES):
        configuraciones = repartir_temporada(temporada(f, rng))
        if completo:
            razon += max(ocupacion_teorica(horas, perm)[0] / capacidad[t]
                         for t, horas in configuraciones["D"].items())
        for cfg, operacion in configuraciones.items():
            if not completo and cfg != "D+reserva":
                continue
            for t, horas in operacion.items():
                if not horas:
                    continue
                if cfg == "A0":
                    perm_tri = tuple(x * p["perm_id"] / 40 for x in sa.PERM)
                else:
                    horas, faltan = turnos(tuple(horas), capacidad[t], round(perm), corrimiento)
                    if cfg == "D+reserva":
                        sin_turno += faltan
                    perm_tri = tuple(x * perm / 25 for x in sa.PERM_SIS)
                if completo:
                    espera[cfg] += sum(espera_anden(horas, capacidad[t], perm_tri, min_emb, rng_operacion))
    return (razon / REPLICAS_ANUALES, {c: d / REPLICAS_ANUALES for c, d in espera.items()},
            sin_turno / REPLICAS_ANUALES)


def espera_anden(horas, andenes, perm_tri, min_emb, rng):
    """Calcula el mismo servicio FIFO por hora de llegada para la proyección anual."""
    import heapq

    llegadas = sorted((max(300, h - rng.triangular(*perm_tri)), i, h) for i, h in enumerate(horas))
    libres = [300.0] * andenes
    for llega, _, programada in llegadas:
        inicia = max(llega, libres[0])
        embarque = rng.triangular(min_emb * 12 / 18, min_emb, min_emb * 25 / 18)
        heapq.heapreplace(libres, max(programada, inicia + embarque))
        yield inicia - llega


def proyectar(crecimiento, p, desde, hasta, evaluacion_sur_favorable=False):
    anios = list(range(desde, hasta + 1))
    escenarios = {g: [factor(a, g) for a in anios] for g in CRECIMIENTOS}
    primer_cruce = anios_t1()
    confirmacion = {g: a + 1 if a is not None else None for g, a in primer_cruce.items()}
    t2 = dict.fromkeys(CRECIMIENTOS)
    fondos, costo_via = p["financiamiento_via_sur"], p["capex_via_sur"]
    t3 = fondos >= costo_via
    anual = {}
    for g in CRECIMIENTOS:
        previo = False
        for a in range(min(2026, desde), hasta + 1):
            completo = g == crecimiento and a >= desde
            if g != crecimiento and t2[g] is not None:
                break
            presion, espera, faltan = medir_anio(a, g, p, completo)
            recurrente = a >= 2026 and faltan >= 1 and previo
            t2_activo = a >= desde and evaluacion_sur_favorable or recurrente
            previo = a >= 2026 and faltan >= 1
            if t2_activo and t2[g] is None:
                t2[g] = a
            if completo:
                t1_activo = confirmacion[g] is not None and a >= confirmacion[g]
                anual[a] = dict(anio=a, factor=factor(a, g), pico_temporada_vs_andenes=presion,
                                bus_min_en_calle_temporada=espera, salidas_sin_turno_refuerzo=faltan,
                                t1_supera_umbral=a >= 2026 and factor(a, g) > UMBRAL_T1,
                                t1_confirmado=t1_activo, t2_falta_recurrente=recurrente,
                                t2_evaluacion_sur_favorable=evaluacion_sur_favorable,
                                t3_financiamiento_bs=fondos, t3_presupuesto_bs=costo_via,
                                disparador_cumplido=[id_ for id_, activo in
                                                     (("T1", t1_activo), ("T2", t2_activo), ("T3", t3)) if activo])
    disparadores = [
        dict(id="T1", nombre="Activación del sur en temporada alta", umbral=UMBRAL_T1,
             condicion="Superar el 135 % de la demanda de la temporada alta de 2026 durante dos años seguidos.",
             anio_estimado=primer_cruce, anio_confirmacion=confirmacion, estado="estimado"),
        dict(id="T2", nombre="Evaluar la activación plena", umbral=1,
             condicion="Al menos una salida media sin turno en dos temporadas consecutivas con refuerzo, o una nueva evaluación favorable del sur.",
             anio_estimado=t2, estado="supuesto"),
        dict(id="T3", nombre="Vía directa al sur financiada", umbral=costo_via,
             condicion="El financiamiento confirmado alcanza el presupuesto de la vía directa al sur.",
             anio_estimado={g: desde if t3 else None for g in CRECIMIENTOS}, estado="supuesto"),
    ]
    return dict(anios=anios, factor_demanda=escenarios[crecimiento], escenarios_crecimiento=escenarios, fases=fases(p),
                disparadores=disparadores, por_anio=[anual[a] for a in anios], estado="estimado",
                fuente="modelo/demanda.py y Documento, secciones 6.4.5, 8.3 y 8.5",
                replicas_por_anio=REPLICAS_ANUALES)
