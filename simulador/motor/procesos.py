"""Simulación por casos de los procesos AS-IS y TO-BE."""

from functools import cache

import numpy as np

from . import bpmn_lector, interprovincial, operacion
from .datos import (CATEGORIA_CONTINGENCIAS, CATEGORIA_DESPACHO, CATEGORIA_IP, CATEGORIA_VENTA,
                    CONFIGURACIONES, GRUPOS)
from .procesos_metricas import CLASES, Caso, Jornada, Sorteos

PARES = {
    "venta": ("P10", "P21", "Venta de pasaje y embarque", "pasajero", CATEGORIA_VENTA,
              "¿Cuánto tarda un pasajero desde que decide viajar hasta subir al bus?",
              "Sigue a los pasajeros del horario del día, incluida la compra anticipada. Mide tiempos y colas desde la búsqueda hasta el embarque, con la misma hora de salida en los dos procesos."),
    "despacho": ("P11", "P20", "Recepción y despacho de buses", "bus", CATEGORIA_DESPACHO,
                 "¿Cuánto tarda un bus en salir y cuánto espera fuera del andén?",
                 "Compara los buses interdepartamentales desde el ingreso o llamado hasta la salida. Incluye el control de los documentos y el embarque excepcional al frente."),
    "interprovincial": ("P12", "P22", "Salida interprovincial", "pasajero", CATEGORIA_IP,
                         "¿Cuánto espera un pasajero y cuántas salidas necesita cada horario?",
                         "El mismo conjunto de viajeros usa el horario de hoy o el rol compartido. Los horarios y la espera hasta el viaje salen del modelo interprovincial del trabajo."),
    "contingencias": (None, "P23", "Gestión de contingencias", "contingencia", CATEGORIA_CONTINGENCIAS,
                      "¿Cuánto demora la respuesta y cuál es el costo de la contingencia?",
                      "El proceso mide desde la alerta hasta el cierre. El impacto en pasajeros y buses usa la operación de la jornada y el ahorro anual corresponde a una contingencia de este tipo al año."),
}
NOMBRES = {
    "P10": "Venta de pasaje y embarque interdepartamental (hoy)", "P21": "Venta e información integradas (propuesta)",
    "P11": "Recepción y despacho de buses en la punta nocturna (hoy)", "P20": "Despacho coordinado con turno de andén (propuesta)",
    "P12": "Salida interprovincial (hoy)", "P22": "Rol interprovincial compartido (propuesta)",
    "P23": "Gestión de contingencias con Caza y Pesca (propuesta)",
}
CONTINGENCIAS = {
    "bloqueo": ("E1", "Bloqueo de ruta (RN5 sur, 19:00 a 22:00)", "t2", 1140, 1320),
    "complejo": ("E5", "Complejo no disponible (E5)", "t3", 300, 1440),
    "temporada": ("E2", "Temporada alta (E2)", "t4", 960, 1440),
}
BLOQUEO_SUR = [dict(salida_vial="S", inicio=1140, duracion=180)]

# Clase, recurso y supuesto de duración. Las esperas hasta una hora usan el horario de la jornada.
TAREAS = {
    "P10": {
        "t1": ("espera", None, "pr_t_info_hoy"), "t2": ("espera", None, "pr_t_recorrer"),
        "t3": ("espera", None, "pr_t_otra_salida"), "t4": ("valor", "ventanilla", "pr_t_venta"),
        "t5": ("control", "ventanilla", "pr_t_planilla"), "t6": ("control", "tasa", "pr_t_tasa"),
        "t7": ("espera", None, None), "t8": ("control", None, None),
        "t9": ("valor", None, "pr_t_buscar_bus"), "t10": ("valor", "embarque", "pr_t_embarque_pax"),
    },
    "P21": {
        "t1": ("valor", None, "pr_t_info_sistema"), "t2": ("valor", None, None),
        "t3": ("espera", None, None), "t4": ("valor", "embarque", "pr_t_ir_anden"),
        "t5": ("valor", "ventanilla", "pr_t_venta"), "t6": ("control", None, None),
        "t7": ("valor", None, None),
    },
    "P11": {
        "t1": ("valor", None, None), "t2": ("espera", "frente", None),
        "t3": ("control", "control", "pr_t_asignar"), "t4": ("valor", "anden", "pr_t_estacionar"),
        "t5": ("valor", "empresa", "embarque_min"), "t6": ("control", "revision", "pr_t_revision"),
        "t7": ("control", "empresa", "pr_t_corregir"), "t8": ("control", "control", "pr_t_autorizar"),
        "t9": ("valor", None, None),
    },
    "P20": {
        "t1": ("control", None, None), "t2": ("control", None, None), "t3": ("valor", None, None),
        "ti": ("espera", None, None), "t4": ("control", None, None), "t5": ("valor", "anden", "pr_t_estacionar"),
        "t6": ("control", None, None), "t7": ("valor", "empresa", "embarque_min"),
        "t8": ("control", "despachador", "pr_t_autorizar_tableta"), "t9": ("valor", None, None),
        "t10": ("control", None, None), "t11": ("valor", None, None), "d1": ("control", None, None),
        "d3": ("control", None, None), "d2": ("control", None, None),
    },
    "P12": {
        "t1": ("valor", None, None), "t2": ("espera", None, "pr_t_preguntar"),
        "t3": ("valor", "voceador", "pr_t_pago_ip"), "t4": ("espera", None, None),
        "t5": ("control", None, None), "ti": ("espera", None, "pr_espera_voceo"), "t6": ("valor", None, None),
    },
    "P22": {
        "t1": ("control", None, None), "t2": ("control", None, None), "t3": ("control", None, None),
        "t4": ("valor", None, None), "ti": ("espera", None, None), "t5": ("valor", "anden_ip", None),
        "ti2": ("espera", None, None), "t6": ("valor", None, None), "t7": ("control", None, None),
    },
    "P23": {
        "t1": ("control", "comite", "pr_t_evaluar"), "t2": ("control", "comite", "pr_t_reprogramar"),
        "t3": ("control", "reserva", "pr_t_abrir_cyp"), "t4": ("control", "reserva", "pr_t_abrir_andenes"),
        "t5": ("control", None, "pr_t_avisar"), "t6": ("valor", None, None),
        "t7": ("control", "comite", "pr_t_cerrar"),
    },
}
SUPUESTOS = {
    "venta": ("asientos", "ocup_id", "factor_salidas_id", "s_ravelo", "llegada_pax_id", "embarque_min",
              "pr_compra_anticipada", "pr_margen_compra_hoy", "pr_margen_compra_prop", "pr_p_sin_asiento", "pr_puestos_tasa"),
    "despacho": ("asientos", "ocup_id", "factor_salidas_id", "s_ravelo", "perm_id", "perm_despacho", "max_corrimiento",
                 "andenes_dep", "andenes_int", "puestos_frente_dep", "pr_p_excepcional", "pr_p_revision",
                 "pr_p_docs_mal", "pr_p_reasignar", "consumo_ralenti", "diesel"),
    "interprovincial": ("asientos", "salidas_ip", "ocup_ip", "informados_ip_hoy", "informados_ip_rol", "ocup_meta_ip",
                        "perm_ip", "pr_t_info_sistema", "consumo_ralenti", "diesel"),
    "contingencias": ("pr_t_reaccion_hoy", "aviso_bloqueo", "retencion_max_bloqueo", "factor_salidas_id", "s_ravelo",
                      "andenes_dep", "andenes_int", "andenes_nue", "puestos_frente_dep", "asientos", "ocup_id",
                      "perm_id", "perm_despacho", "perm_ip", "embarque_min", "max_corrimiento", "velocidad_bus_urbana",
                      "salidas_ip", "ocup_ip", "informados_ip_hoy", "llegada_pax_id", "consumo_ralenti", "diesel"),
}


@cache
def diagrama(id_):
    if id_ is None:
        return None
    d = bpmn_lector.leer(id_)
    return d | {"nodos": [n | dict(zip(("clase", "recurso", "parametro"), TAREAS[id_].get(n["id"], (None, None, None))))
                          for n in d["nodos"]]}


@cache
def catalogo():
    pares = []
    for id_, (hoy, propuesta, nombre, caso, categoria, pregunta, _) in PARES.items():
        if hoy:
            as_is = dict(id=hoy, nombre=NOMBRES[hoy], diagrama=diagrama(hoy))
        else:
            as_is = dict(id=None, nombre="Hoy: sin protocolo; cada empresa decide", diagrama=None,
                         descripcion="Cada empresa decide cómo responder a la alerta. Los pasajeros se enteran de cambios o suspensiones al llegar a la terminal.")
        contingencias = [dict(id=k, nombre=v[1]) for k, v in CONTINGENCIAS.items()] if hoy is None else None
        pares.append(dict(id=id_, nombre=nombre, pregunta=pregunta, caso=caso, unidad_caso=caso,
                          categoria_parametros=categoria, contingencias=contingencias, as_is=as_is,
                          to_be=dict(id=propuesta, nombre=NOMBRES[propuesta], diagrama=diagrama(propuesta))))
    return dict(pares=pares, clases=CLASES.copy())


def horario(servicio):
    minutos = int(servicio.hora)
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def muestra(llegadas, cantidad, noche=False):
    if noche:
        indices = [i for i, t in enumerate(llegadas) if 1080 <= t < 1380]
    else:
        indices = list(range(len(llegadas)))
    if not indices:
        indices = list(range(len(llegadas)))
    indices.sort(key=llegadas.__getitem__)
    if len(indices) > cantidad:
        indices = [indices[i * len(indices) // cantidad] for i in range(cantidad)]
    return set(indices)


def plan_del_dia(e, factor, semilla):
    return sorted(operacion.plan_interdepartamental(e, factor, np.random.default_rng([semilla, 1])),
                  key=lambda s: s.hora)


def ejecutar_venta(e, p, factor, semilla, trazar):
    servicios = plan_del_dia(e, factor, semilla)
    empresas = [s.empresa if s.empresa != "Sin empresa publicada" else f"Ventanilla sin identificar ({s.destino})"
                for s in servicios]
    rng = np.random.default_rng([semilla, 31])
    anticipacion = p["llegada_pax_id"]
    pasajeros = [(bus, s.hora - float(minutos))
                 for bus, s in enumerate(servicios)
                 for minutos in rng.triangular(anticipacion * 0.2, anticipacion, anticipacion * 1.8,
                                               rng.binomial(p["asientos"], p["ocup_id"]))]
    azar = Sorteos(semilla, len(pasajeros), p)
    es_anticipada = [u < p["pr_compra_anticipada"] for u in azar.probabilidad("compra anticipada")]
    margenes = (p["pr_margen_compra_hoy"], p["pr_margen_compra_prop"])
    llegadas_hoy, llegadas_prop = ([llega if anticipada else llega - margen
                                   for (_, llega), anticipada in zip(pasajeros, es_anticipada)] for margen in margenes)
    indices = muestra(llegadas_hoy, 200, noche=True) if trazar else set()
    sin_asiento = azar.probabilidad("sin asiento")
    tiempos = {k: azar.duracion(k) for k in ("pr_t_recorrer", "pr_t_otra_salida", "pr_t_venta", "pr_t_planilla",
                                            "pr_t_tasa", "pr_t_embarque_pax", "pr_t_buscar_bus", "pr_t_ir_anden")}
    for k in ("pr_t_info_hoy", "pr_t_info_sistema"):
        tiempos[k] = azar.duracion(k, "información")
    segundo_recorrido = azar.duracion("pr_t_recorrer", "segunda búsqueda")

    def modelo(propuesta, llegadas):
        codigo = "P21" if propuesta else "P10"
        j = Jornada(codigo, p, inicio=min(operacion.INICIO, min(llegadas, default=operacion.INICIO)))
        env = j.env
        duracion_info = tiempos["pr_t_info_sistema" if propuesta else "pr_t_info_hoy"]
        ventanilla = j.recurso("ventanilla", "Ventanillas de las empresas", dict.fromkeys(empresas, 1))
        embarque = j.recurso("embarque", "Choferes o ayudantes de los buses", dict.fromkeys(range(len(servicios)), 1))
        tasa = None if propuesta else j.recurso("tasa", "Puestos de cobro de la tasa", cantidad=p["pr_puestos_tasa"])
        despues_de_hora = []

        def pasajero(i, bus, llegada_terminal):
            yield env.timeout(llegada_terminal - env.now)
            llega = env.now
            s = servicios[bus]
            ventanilla_bus = empresas[bus]
            llamado = s.hora - p["embarque_min"]
            mostrar = i in indices
            etiqueta = f"Pasajero a {s.destino}, {horario(s)}" if mostrar else None
            caso = Caso(j, f"c{i}" if mostrar else None, "pasajero", etiqueta, f"{codigo}_pool0" if mostrar else None)
            # La consulta ocurre fuera de la terminal y termina al llegar, antes de solicitar recursos.
            inicio = llega - duracion_info[i]
            if mostrar:
                caso.registro("s", inicio, inicio, inicio, contar=False)
            caso.registro("t1", inicio, inicio, llega)
            anticipada = es_anticipada[i]
            if propuesta:
                j.automaticas["t2"] += 1
                caso.instante("t2")
                j.mensaje("t2", "bs", mostrar)
                if mostrar:
                    empresa = Caso(j, f"empresa{i}", "empresa", ventanilla_bus, "P21_pool1")
                    empresa.instante("bs")
                else:
                    empresa = caso
                if anticipada:
                    empresa.instante("t5")
                else:
                    yield from empresa.tarea("t5", tiempos["pr_t_venta"][i], ventanilla, ventanilla_bus)
                if mostrar:
                    empresa.instante("be")
                    caso.tiempos[0] += empresa.tiempos[0]
                    caso.tiempos[2] += empresa.tiempos[2]
                    caso.cola += empresa.cola
                    caso.personal += empresa.personal
                j.mensaje("be", "cs", mostrar)
                j.automaticas["t6"] += 1
                j.automaticas["t7"] += 1
                if mostrar:
                    plataforma = Caso(j, f"plataforma{i}", "plataforma", "Actualización del viaje", "P21_pool2")
                    plataforma.instante("cs", "t6")
                antes = env.now
                if llamado > antes:
                    yield env.timeout(llamado - antes)
                if mostrar:
                    plataforma.instante("t7", "ce")
                j.mensaje("t7", "t3", mostrar)
                caso.registro("t3", antes, antes, env.now)
                antes = env.now
                caminar = tiempos["pr_t_ir_anden"][i]
                yield env.timeout(caminar)
                recurso = embarque.unidades[bus]
                llega_embarque = env.now
                with recurso.request() as puesto:
                    cola = len(recurso.queue)
                    if not puesto.triggered:
                        yield puesto
                    inicia = env.now
                    yield env.timeout(tiempos["pr_t_embarque_pax"][i])
                    embarque.usar(llega_embarque, inicia, env.now, cola)
                demora = inicia - llega_embarque
                caso.registro("t4", antes, antes, env.now, cola, personal=True, pausa=demora,
                              cola_interna=demora, minutos_personal=tiempos["pr_t_embarque_pax"][i])
            else:
                yield from caso.tarea("t2", tiempos["pr_t_recorrer"][i])
                caso.instante("g1")
                multiplicador = operacion.factor_evento(e["evento"], s.hora, s.grupo)
                if not anticipada and sin_asiento[i] < 1 - (1 - p["pr_p_sin_asiento"]) ** multiplicador:
                    yield from caso.tarea("t3", tiempos["pr_t_otra_salida"][i])
                    yield from caso.tarea("t2", segundo_recorrido[i])
                    caso.instante("g1")
                if anticipada:
                    caso.instante("t4", "t5")
                else:
                    # La misma ventanilla mantiene el turno hasta terminar el registro.
                    local = ventanilla.unidades[ventanilla_bus]
                    llega_venta = env.now
                    with local.request() as turno:
                        cola = len(local.queue)
                        if not turno.triggered:
                            yield turno
                        inicia = env.now
                        yield env.timeout(tiempos["pr_t_venta"][i])
                        fin_venta = env.now
                        caso.registro("t4", llega_venta, inicia, fin_venta, cola, personal=True)
                        yield env.timeout(tiempos["pr_t_planilla"][i])
                        caso.registro("t5", fin_venta, fin_venta, env.now, personal=True)
                        ventanilla.usar(llega_venta, inicia, env.now, cola)
                yield from caso.tarea("t6", tiempos["pr_t_tasa"][i], tasa)
                yield from caso.tarea("t7", max(0, llamado - env.now))
                j.automaticas["t8"] += 1
                caso.instante("t8")
                yield from caso.tarea("t9", tiempos["pr_t_buscar_bus"][i])
                yield from caso.tarea("t10", tiempos["pr_t_embarque_pax"][i], embarque, bus)
            caso.instante("e")
            despues_de_hora.append(env.now > s.hora)
            caso.terminar(env.now - inicio)

        for i, ((bus, _), llega) in enumerate(zip(pasajeros, llegadas)):
            env.process(pasajero(i, bus, llega))
        env.run()
        j.extra = dict(embarques_despues_de_hora=sum(despues_de_hora))
        return j

    return modelo(False, llegadas_hoy), modelo(True, llegadas_prop)


def ejecutar_despacho(e, p, factor, semilla, trazar):
    servicios = plan_del_dia(e, factor, semilla)
    azar = Sorteos(semilla, len(servicios), p)
    tiempos = {k: azar.duracion(k) for k in ("embarque_min", "pr_t_asignar", "pr_t_estacionar", "pr_t_revision",
                                            "pr_t_corregir", "pr_t_autorizar", "pr_t_autorizar_tableta")}
    carga = azar.generador("carga del bus").binomial(p["asientos"], p["ocup_id"], len(servicios)).tolist()
    excepciones = azar.probabilidad("embarque al frente")
    revisiones = azar.probabilidad("revisión")
    errores = azar.probabilidad("documentos incorrectos")
    reasignaciones = azar.probabilidad("reasignación")
    permanencias = [azar.duracion(k, "permanencia") for k in ("perm_id", "perm_despacho")]
    selec = muestra([s.hora - d for s, d in zip(servicios, permanencias[0])], 290, noche=True) if trazar else set()

    def modelo(propuesta):
        id_ = "P20" if propuesta else "P11"
        j = Jornada(id_, p)
        env = j.env
        config = "A1" if propuesta else "A0"
        entrada = e | dict(configuracion=config, asignacion=dict(zip(GRUPOS, CONFIGURACIONES[config][2])),
                           despacho=operacion.despacho_efectivo(propuesta, e["evento"]),
                           andenes=operacion.andenes_configurados(p))
        terminales = [operacion.ruta_terminal(entrada, s.grupo) for s in servicios]
        objetivos = operacion.horarios(servicios, terminales, entrada)
        andenes = j.recurso("anden", "Andenes de salida", {t: entrada["andenes"][t] for t in sorted(set(terminales))}, personal=False)
        libres = {t: set(range(1, local.capacity + 1)) for t, local in andenes.unidades.items()}
        empresa = j.recurso("empresa", "Personal de embarque y documentación",
                            dict.fromkeys(range(len(servicios)), 1))
        if propuesta:
            control = j.recurso("despachador", "Despachador con tableta")
        else:
            control = j.recurso("control", "Control de andén")
            revision = j.recurso("revision", "Control ATT o Tránsito")
            frente = j.recurso("frente", "Puestos de espera frente a la terminal", cantidad=p["puestos_frente_dep"],
                               personal=False)
        atrasos, calle, cambios_anden = [], [], []
        fuera_fila = []

        def bus(i, s, terminal, objetivo):
            duracion = permanencias[propuesta and entrada["despacho"]][i]
            llegada = max(300, objetivo - duracion)
            yield env.timeout(llegada - env.now)
            mostrar = i in selec
            etiqueta = f"Bus a {s.destino}, {horario(s)}"
            caso = Caso(j, f"b{i}", "bus", etiqueta, f"{id_}_pool0" if mostrar else None)
            caso.instante("s")
            if propuesta:
                for nodo in ("t1", "t2", "t3", "t4"):
                    j.automaticas[nodo] += 1
                caso.instante("t1", "t2", "t3", "ti", "t4")
            else:
                caso.instante("t1", "m", "g1")

            excepcional = False
            puesto = None
            llega_frente = entra_frente = None
            local = andenes.unidades[terminal]
            turno = local.request()
            cola = len(local.queue)
            espero = not turno.triggered
            if espero:
                if not propuesta and terminal == "DEP":
                    local_frente = frente.unidades[None]
                    llega_frente = env.now
                    puesto = local_frente.request()
                    cola_frente = len(local_frente.queue)
                    yield turno | puesto
                    if puesto.triggered:
                        entra_frente = env.now
                        excepcional = (not turno.triggered and s.hora >= operacion.NOCHE
                                       and excepciones[i] < p["pr_p_excepcional"])
                    if excepcional:
                        turno.cancel()
                    else:
                        if not turno.triggered:
                            yield turno
                        if puesto.triggered:
                            frente.usar(llega_frente, entra_frente if entra_frente is not None else env.now,
                                        env.now, cola_frente)
                            local_frente.release(puesto)
                        else:
                            puesto.cancel()
                        puesto = None
                else:
                    yield turno
            entra = env.now
            demora = entra - llegada
            calle.append(demora)
            fuera_fila.append((entra_frente if entra_frente is not None else entra) - llegada)

            if not propuesta and espero:
                caso.registro("t2", llegada, llegada, entra, cola)
                caso.cola += demora
                caso.instante("g3")
                if not excepcional:
                    caso.instante("m", "g1")

            if propuesta:
                # La unidad reservada se identifica al entrar. Ante una incidencia se toma
                # el libre más cercano, sin cambiar la hora ni la capacidad de la terminal.
                preferido = min(libres[terminal])
                alterno = reasignaciones[i] < p["pr_p_reasignar"]
                opciones = libres[terminal] - {preferido} if alterno else libres[terminal]
                anden = min(opciones, default=preferido)
                libres[terminal].remove(anden)
                cambios_anden.append(alterno)
                yield from caso.tarea("t5", tiempos["pr_t_estacionar"][i])
                if demora:
                    caso.tiempos[2] += demora
                    caso.cola += demora
                    if mostrar:
                        caso.pasos[-1]["llega"] = llegada
                    j.tareas["t5"][1] += demora
                    j.tareas["t5"][3] = max(j.tareas["t5"][3], cola)
                caso.instante("g1")
                if alterno:
                    j.automaticas["t6"] += 1
                    caso.instante("t6")
            elif not excepcional:
                yield from caso.tarea("t3", tiempos["pr_t_asignar"][i], control)
                yield from caso.tarea("t4", tiempos["pr_t_estacionar"][i])

            yield from caso.tarea("t7" if propuesta else "t5", tiempos["embarque_min"][i], empresa, i)
            a_bordo = env.now
            if not propuesta:
                if revisiones[i] < p["pr_p_revision"]:
                    yield from caso.tarea("t6", tiempos["pr_t_revision"][i], revision)
                    caso.instante("g2")
                    if errores[i] < p["pr_p_docs_mal"]:
                        yield from caso.tarea("t7", tiempos["pr_t_corregir"][i], empresa, i)
                else:
                    caso.instante("t6", "g2")

            autorizar = tiempos["pr_t_autorizar_tableta" if propuesta else "pr_t_autorizar"][i]
            yield from caso.espera(objetivo - autorizar)
            yield from caso.tarea("t8", autorizar, control)
            j.automaticas["t9"] += 1
            caso.instante("t9")
            if excepcional:
                frente.usar(llega_frente, entra_frente, env.now, cola_frente)
                local_frente.release(puesto)
            else:
                if propuesta:
                    libres[terminal].add(anden)
                andenes.usar(llegada, entra, env.now, cola)
                local.release(turno)

            atrasos.append(max(0., env.now - s.hora))
            if propuesta:
                for nodo in ("t10", "t11", "d1", "d2"):
                    j.automaticas[nodo] += 1
                caso.instante("t10")
                if mostrar:
                    j.mensaje("t10", "ds", True)
                    destino = Caso(j, f"destino{i}", "destino", s.destino, "P20_pool1")
                    destino.instante("ds", "d1", "gx", "d2", "de")
                    j.mensaje("d2", "t11", True)
                caso.instante("t11")
            caso.instante("e")
            caso.terminar((env.now - a_bordo) * carga[i], demora)

        for i, (s, t, h) in enumerate(zip(servicios, terminales, objetivos)):
            env.process(bus(i, s, t, h))
        env.run()
        j.extra = dict(bus_min_fuera_de_anden=sum(calle), bus_min_fuera_fila_frontal=sum(fuera_fila) if not propuesta else sum(calle),
                       salidas_atrasadas=sum(x > 5 for x in atrasos), atraso_medio_min=sum(atrasos) / max(1, len(atrasos)))
        if propuesta:
            j.extra["turnos_reasignados"] = sum(cambios_anden)
        return j

    return modelo(False), modelo(True)


def ejecutar_interprovincial(e, p, factor, semilla, trazar):
    planes = [interprovincial.planificar(p, pol, factor, np.random.default_rng(semilla), identificar=True)
              for pol in ("horario_operador", "rol_compartido")]
    n = sum(len(x[-1]) for x in planes[0][0]) + sum(len(pax) for _, pax in planes[0][1])
    azar = Sorteos(semilla, n, p)
    preguntar = azar.duracion("pr_t_preguntar", "consultar IP")
    consultar = azar.duracion("pr_t_info_sistema", "consultar IP")
    pagar = azar.duracion("pr_t_pago_ip")

    def modelo(propuesta, viajes, pendientes):
        id_ = "P22" if propuesta else "P12"
        j = Jornada(id_, p)
        env = j.env
        todos = list(viajes) + [(1740, g, None, None, pax) for g, pax in pendientes]
        duracion = Sorteos(semilla, len(todos), p).duracion("perm_ip")
        indices_bus = muestra([v[0] for v in viajes], 60) if trazar else set()
        llegadas = {int(i): float(t) for *_, pax in todos for i, t in pax}
        ids = muestra([llegadas[i] for i in range(n)], 450) if trazar and not propuesta else set()
        if propuesta:
            andenes = j.recurso("anden_ip", "Andenes por tipo de servicio", dict.fromkeys(range(3), 1), personal=False)
        else:
            voceador = j.recurso("voceador", "Voceadores de los buses en carga", dict.fromkeys(range(len(todos)), 1))
        espera_plan = sum(float((h - pax[:, 1]).sum()) for h, *_, pax in todos)
        minutos_bus = []

        def pasajero(i, llega, giro, apertura, listo, salida):
            yield env.timeout(llega - env.now)
            caso = Caso(j, f"c{i}", "pasajero", f"Pasajero interprovincial {i + 1}", "P12_pool0" if i in ids else None)
            if propuesta:
                yield env.timeout(consultar[i])
                caso.tiempos[0] += consultar[i]
                listo.succeed()
                yield salida
                caso.tiempos[2] += env.now - llega - consultar[i]
            else:
                j.automaticas["t1"] += 1
                caso.instante("s", "t1")
                yield from caso.tarea("t2", preguntar[i])
                yield from caso.espera(apertura)
                j.mensaje("t3", "t5", i in ids)
                yield from caso.tarea("t3", pagar[i], voceador, giro)
                j.mensaje("t5", "t4", i in ids)
                listo.succeed()
                previo = env.now
                yield salida
                caso.registro("t4", previo, previo, env.now)
                caso.instante("e")
            caso.terminar(env.now - llega)

        def bus(giro, h, grupo, tipo, pax, apertura, listos, salida):
            yield env.timeout(apertura - env.now)
            mostrar = giro in indices_bus
            nombre = f"Bus {grupo.removeprefix('IP-')}, {int(h)//60:02d}:{int(h)%60:02d}"
            caso = Caso(j, f"b{giro}", "bus", nombre, f"{id_}_pool{int(not propuesta)}" if mostrar else None)
            hora = env.timeout(h - env.now)
            listos = env.all_of(listos)
            lleno = len(pax) >= p["asientos"]
            if propuesta:
                for nodo in ("t1", "t2", "t3", "t4", "t6", "t7"):
                    j.automaticas[nodo] += 1
                caso.instante("s", "t1", "t2", "t3", "t4", "ti")
                local = andenes.unidades[tipo]
                with local.request() as turno:
                    cola = len(local.queue)
                    if not turno.triggered:
                        yield turno
                    inicia = env.now
                    # El tramo de carga termina con el último pasajero o en la hora publicada.
                    fin_carga = min(h, max(inicia, float(pax[:, 1].max()))) if len(pax) else inicia
                    if fin_carga > env.now:
                        yield env.timeout(fin_carga - env.now)
                    caso.registro("t5", apertura, inicia, env.now, cola)
                    caso.instante("g1")
                    sale_lleno = lleno and listos.triggered and env.now < h
                    if not sale_lleno:
                        if lleno and not listos.triggered:
                            yield hora | listos
                            sale_lleno = listos.triggered and env.now < h
                        if not sale_lleno:
                            if h > env.now:
                                yield hora
                            j.automaticas["ti2"] += 1
                            caso.instante("ti2")
                    yield listos
                    andenes.usar(apertura, inicia, env.now, cola)
                caso.instante("t6", "t7", "e")
            else:
                caso.instante("bs")
                rng = azar.generador(f"voceo {giro}")
                bajo, modo, alto = azar.limites("pr_espera_voceo")
                while True:
                    j.automaticas["t5"] += 1
                    caso.instante("m", "t5", "g1")
                    if env.now >= h or (lleno and listos.triggered):
                        break
                    previo = env.now
                    lapso = min(h - previo, rng.triangular(bajo, modo, alto) if bajo < alto else modo)
                    espera = env.timeout(lapso)
                    if lleno and not listos.triggered:
                        yield espera | listos
                    else:
                        yield espera
                    # El reloj se dibuja al cumplirse; la espera es el intervalo previo.
                    caso.registro("ti", previo, previo, env.now, evento=True)
                yield listos
                j.automaticas["t6"] += 1
                caso.instante("t6", "be")
            minutos_bus.append(env.now - apertura)
            salida.succeed()

        for giro, (h, grupo, tipo, _, pax) in enumerate(todos):
            apertura = max(300, h - duracion[giro] * (0.5 if propuesta else 1))
            salida = env.event()
            listos = [env.event() for _ in pax]
            for (i, llega), listo in zip(pax, listos):
                env.process(pasajero(int(i), float(llega), giro, apertura, listo, salida))
            if tipo is None:
                # Los viajeros sin lugar toman el primer servicio del día siguiente.
                def siguiente(evento, pagos, hora):
                    yield env.timeout(hora - env.now)
                    yield env.all_of(pagos)
                    evento.succeed()
                env.process(siguiente(salida, listos, h))
            else:
                env.process(bus(giro, h, grupo, tipo, pax, apertura, listos, salida))
        env.run()
        costo_bus = sum(minutos_bus) * p["consumo_ralenti"] * p["diesel"] / (60 * max(1, n))
        j.resultados = [(*fila[:-1], costo_bus) for fila in j.resultados]
        j.extra = dict(salidas_dia=len(viajes),
                       ocupacion_media=sum(len(pax) for *_, pax in viajes) / max(1, len(viajes) * p["asientos"]),
                       espera_pasajero_min=espera_plan / max(1, n))
        return j

    return tuple(modelo(propuesta, *plan) for propuesta, plan in enumerate(planes))


def ejecutar_contingencias(e, p, factor, semilla, trazar, impactos):
    _, nombre, rama, inicio, fin = CONTINGENCIAS[e["contingencia"]]
    empresas = sorted({s.empresa for s in plan_del_dia(e, factor, semilla)
                      if s.empresa != "Sin empresa publicada"
                      and (e["contingencia"] != "bloqueo" or s.salida == "S" and inicio <= s.hora < fin)})

    def modelo(propuesta, impacto):
        j = Jornada("P23" if propuesta else None, p, inicio)
        env = j.env
        caso = Caso(j, "c0", "contingencia", nombre, "P23_pool0" if propuesta and trazar else None)
        azar = Sorteos(semilla, max(1, len(empresas)), p)
        # El pico de varados aumenta y luego se vacía durante la contingencia.
        minutos_personas = impacto["pasajeros_varados_max"] * (fin - inicio) / 2
        minutos_bus = impacto["bus_min_en_calle"] + impacto["bus_min_retenidos_en_anden"]

        def simular():
            if propuesta:
                comite = j.recurso("comite", "Comité de operaciones")
                caso.instante("s")
                yield from caso.tarea("t1", azar.duracion("pr_t_evaluar", "evaluar alerta")[0], comite)
                caso.instante("g1")
                equipo = comite if rama == "t2" else j.recurso("reserva", "Administración de Caza y Pesca")
                yield from caso.tarea(rama, azar.duracion(TAREAS["P23"][rama][2])[0], equipo)
                caso.instante("m")
                yield from caso.tarea("t5", azar.duracion("pr_t_avisar")[0])
                respuesta = env.now - inicio
                yield from caso.tarea("t6", max(0, fin - env.now))
                yield from caso.tarea("t7", azar.duracion("pr_t_cerrar")[0], comite)
                caso.instante("e")
            else:
                gestion = j.recurso("empresa", "Personal de las empresas", dict.fromkeys(empresas or ["Empresas"], 1))
                demora = azar.duracion("pr_t_reaccion_hoy", "evaluar alerta")

                def reaccion(id_, minutos):
                    local = gestion.unidades[id_]
                    with local.request() as turno:
                        yield turno
                        yield env.timeout(minutos)
                        gestion.usar(inicio, inicio, env.now)
                yield env.all_of(env.process(reaccion(id_, d)) for id_, d in zip(gestion.unidades, demora))
                caso.tiempos[2] += env.now - inicio
                caso.personal = sum(demora)
                respuesta = caso.personal / len(demora)
                if fin > env.now:
                    queda = fin - env.now
                    yield env.timeout(queda)
                    caso.tiempos[0] += queda
            caso.terminar(minutos_personas, minutos_bus)
            j.extra = dict(tiempo_respuesta_min=respuesta)

        env.process(simular())
        env.run()
        return j

    return tuple(modelo(propuesta, impacto) for propuesta, impacto in enumerate(impactos))


REPLICAS = {"venta": 10, "despacho": 50, "interprovincial": 50, "contingencias": 50}
MODELOS = {"venta": ejecutar_venta, "despacho": ejecutar_despacho,
           "interprovincial": ejecutar_interprovincial, "contingencias": ejecutar_contingencias}


def promediar_filas(replicas, campos, faltantes_cero=()):
    por_id = {}
    for dia in replicas:
        for id_, fila in dia.items():
            por_id.setdefault(id_, []).append(fila)
    resultado = []
    for filas in por_id.values():
        fila = filas[0].copy()
        for campo in campos:
            divisor = len(replicas) if campo in faltantes_cero else len(filas)
            fila[campo] = sum(f[campo] for f in filas) / divisor
        resultado.append(fila)
    return resultado


def ejecutar(e, factor, resumir, impactos):
    p, par = e["parametros"], e["par"]
    modelo = MODELOS[par]
    datos = ([], [])
    trazas = []
    dias_anio = 1 if par == "contingencias" else 365
    for i in range(e["replicas"]):
        args = (impactos,) if impactos else ()
        jornadas = modelo(e, p, factor, e["semilla"] + i, i == 0, *args)
        for lista, jornada in zip(datos, jornadas):
            lista.append(jornada.resumen(dias_anio))
            if i == 0:
                trazas.append(jornada.traza())

    lados = []
    for lado, dias in enumerate(datos):
        kpis, tareas, recursos = zip(*dias)
        medias, intervalos = resumir(kpis)
        ciclo = medias["tiempo_ciclo_min"]["media"]
        medias["pct_valor"] = 100 * medias["tiempo_valor_min"] / ciclo if ciclo else 0
        por_tarea = promediar_filas(tareas, ("casos_dia", "espera_media_min", "duracion_media_min", "cola_max"),
                                   ("casos_dia", "cola_max"))
        orden_tareas = {k: i for i, k in enumerate(TAREAS.get(PARES[par][lado], {}))}
        por_tarea.sort(key=lambda t: orden_tareas[t["nodo"]])
        recursos = promediar_filas(recursos, ("cantidad", "utilizacion", "utilizacion_pico", "cola_max", "espera_media_min"),
                                   ("cantidad", "utilizacion", "utilizacion_pico", "cola_max"))
        intervalo = dict(tiempo_ciclo_min=intervalos["tiempo_ciclo_min"]["media"], costo_caso_bs=intervalos["costo_caso_bs"]["total"])
        impacto = impactos[lado].copy() if impactos else None
        lados.append(dict(kpis=medias, kpis_ic95=intervalo, por_tarea=por_tarea, recursos=recursos,
                          traza=trazas[lado], impacto_operacion=impacto))

    hoy, propuesta = (lado["kpis"] for lado in lados)

    def cambio(a, b):
        return (b - a) / a * 100 if a else 0.

    ahorro = hoy["costo_dia_bs"] - propuesta["costo_dia_bs"]
    ahorro_anio = hoy["costo_anio_bs"] - propuesta["costo_anio_bs"]
    tiempo = cambio(hoy["tiempo_ciclo_min"]["media"], propuesta["tiempo_ciclo_min"]["media"])
    if ahorro > 0:
        resumen = f"La propuesta ahorra Bs {abs(ahorro):.0f} " + ("por contingencia." if impactos else "por día.")
    elif ahorro < 0:
        resumen = f"La propuesta cuesta Bs {abs(ahorro):.0f} más " + ("por contingencia." if impactos else "por día.")
    else:
        resumen = "El costo estimado se mantiene."
    mejora = dict(tiempo_ciclo_pct=tiempo, espera_pct=cambio(hoy["tiempo_espera_min"], propuesta["tiempo_espera_min"]),
                  costo_caso_pct=cambio(hoy["costo_caso_bs"]["total"], propuesta["costo_caso_bs"]["total"]),
                  ahorro_bs_dia=ahorro, ahorro_bs_anio=ahorro_anio,
                  pct_valor_pp=propuesta["pct_valor"] - hoy["pct_valor"], resumen=resumen)
    nm_hoy, nm_propuesta, *_, nota = PARES[par]
    supuestos = [*SUPUESTOS[par], "vot", "pr_costo_hora_personal"]
    supuestos.extend(param for id_ in (nm_hoy, nm_propuesta) for _, _, param in TAREAS.get(id_, {}).values() if param)
    return dict(as_is=lados[0], to_be=lados[1], mejora=mejora, supuestos_usados=list(dict.fromkeys(supuestos)), nota=nota)
