"""Costo social diario de la sección 6.4.1 y presupuesto de inversión."""

import numpy as np

from .datos import CAPACIDADES, GRUPOS, REPARTO_IP, leer_json, salidas_id

TERMINALES_COSTO = tuple(CAPACIDADES)
T = {terminal: i for i, terminal in enumerate(TERMINALES_COSTO)}
DIST = leer_json("modelo/distancias.json")
W = np.asarray(DIST["zonas_peso_m"], dtype=float)
W /= W.sum()
ACCESO = np.array([DIST["pax_km"][t] for t in TERMINALES_COSTO])
ACCESO_MEDIO = ACCESO @ W
ENTRE = np.array([[DIST["t2t_km"][a][b] for b in TERMINALES_COSTO] for a in TERMINALES_COSTO])
KM = np.array([[DIST["bus_km_eq"][t][s] for s in ("S", "NO", "N", "SE")] for t in TERMINALES_COSTO])
RECTA_SUR = DIST["recta_km"]["NUE"]["S"]
HORAS = [np.array(sorted(t for t, g, *_ in salidas_id() if g == grupo)) for grupo in GRUPOS[:3]]
CANTIDADES_ID = np.array([len(t) for t in HORAS])
PARES_HORAS = []
for mascara in range(8):
    horas = np.sort(np.concatenate([h for i, h in enumerate(HORAS) if mascara & (1 << i)] or [np.array([])]))
    # Para una permanencia p, coinciden las salidas dentro de [hora, hora + p).
    PARES_HORAS.append(np.array([min(horas[n:] - horas[:len(horas) - n]) for n in range(len(horas))]))

COMPONENTES = ("acceso_pasajeros", "recorrido_buses", "externalidad_urbana", "transbordos",
               "terminales_fijo", "sistema_despacho", "falta_andenes")


def escalar_demanda(p, factor):
    return p | {"factor_salidas_id": p["factor_salidas_id"] * factor, "salidas_ip": p["salidas_ip"] * factor}


def vector(asignacion):
    return [T[asignacion[g]] for g in GRUPOS]


def anualizar(tasa, anios):
    return tasa / -np.expm1(-anios * np.log1p(tasa))


def evaluar(p, asignaciones, despacho, via, cantidades_id=CANTIDADES_ID, reparto_ip=REPARTO_IP, *, saldo_andenes=None):
    """Evalúa cada política en paralelo para una o varias muestras de parámetros."""
    muestras = max(np.size(x) for x in p.values())
    p = {k: np.broadcast_to(np.atleast_1d(v), (muestras,)) for k, v in p.items()}
    a = np.asarray(asignaciones)
    d = np.asarray(despacho, dtype=bool)
    v = np.asarray(via, dtype=bool)
    s = np.concatenate((p["factor_salidas_id"][:, None] * cantidades_id,
                        p["salidas_ip"][:, None] * reparto_ip), axis=1)
    plazas = p["asientos"][:, None] * np.stack([p["ocup_id"]] * 3 + [p["ocup_ip"]] * 4, axis=1)
    pax = 2 * s * plazas
    acceso_t = p["vot"][:, None] * (p["espera_acceso"][:, None] / 60 +
                                   (p["desvio_micro"] / p["v_micro"])[:, None] * ACCESO_MEDIO) + p["pasaje_micro"][:, None]
    acceso = (pax[:, None, :] * acceso_t[:, a]).sum(axis=2)
    distancia = np.broadcast_to(KM[a, [0, 0, 2, 3, 0, 2, 1]], (len(pax), *a.shape))
    cruza_via = v[:, None] & (a == T["NUE"])
    km_sur = np.where(cruza_via, np.minimum(distancia, (RECTA_SUR * p["factor_via"])[:, None, None]), distancia)
    km = km_sur.copy()
    km[:, :, (2, 3, 5, 6)] = distancia[:, :, (2, 3, 5, 6)]
    km[:, :, 1] = km_sur[:, :, 1] * (1 - p["s_ravelo"][:, None]) + KM[a[:, 1], 1] * p["s_ravelo"][:, None]
    buskm = (2 * s[:, None, :] * km).sum(axis=2)
    operacion = buskm * (p["diesel"] * p["consumo_bus"] * p["otros_bus"])[:, None]
    externalidad = buskm * p["externalidad"][:, None]

    pen = np.where(d, p["penal_transb_sis"][:, None], p["penal_transb"][:, None])
    base_acceso = p["vot"][:, None] * pen / 60 + p["pasaje_micro"][:, None]
    por_km = p["vot"] * p["desvio_micro"] / p["v_micro"]
    transbordo = np.zeros_like(acceso)
    repartos_id = s[:, :3] / s[:, :3].sum(axis=1, keepdims=True)
    for i in range(7):
        pasajeros = pax[:, i] * p["transb_ip_id" if i >= 3 else "transb_id_id"]
        for j in range(3):
            dist = ENTRE[a[:, i], a[:, j]]
            if np.any(dist):
                transbordo += ((pasajeros * repartos_id[:, j])[:, None] *
                               (base_acceso + por_km[:, None] * dist) * (dist > 0))

    abierto = np.stack([(a == t).any(axis=1) for t in range(4)], axis=1)
    k20 = anualizar(p["tasa"], 20) / 365
    k5 = anualizar(p["tasa"], 5) / 365
    fijo = (p["opex_dep"][:, None] * abierto[:, 0] + p["opex_int"][:, None] * abierto[:, 1]).astype(float)
    fijo += np.where(abierto[:, 2], ((p["capex_accesos"] + p["capex_equip"]) * k20 + p["opex_nue"])[:, None],
                     p["ocio_nue"][:, None])
    fijo += (p["capex_via_sur"] * k20)[:, None] * v
    fijo += (p["capex_d3"] * k20 + p["opex_d3"])[:, None] * abierto[:, 3]
    sistema = (p["capex_sistema"] * k5 + p["opex_sistema"])[:, None] * d

    picos = np.stack([np.searchsorted(h, p["perm_id"]) for h in PARES_HORAS], axis=1)
    exceso = np.zeros_like(acceso)
    # Los factores por grupo afectan la demanda analítica de eventos sin alterar las horas del CSV.
    factor_id = (cantidades_id.sum() / CANTIDADES_ID.sum()) * p["factor_salidas_id"]
    demanda_ip = s[:, 3:] * (p["pico_ip"] * p["perm_ip"] * p["solape"] / 60)[:, None]
    for terminal, capacidad in enumerate(CAPACIDADES.values()):
        mascara = ((a[:, :3] == terminal) * (1, 2, 4)).sum(axis=1)
        requeridos = picos[:, mascara] * factor_id[:, None] + demanda_ip @ (a[:, 3:] == terminal).T
        requeridos = requeridos * np.where(d, p["red_despacho"][:, None], 1)
        saldo = requeridos - p[capacidad][:, None]
        if saldo_andenes is not None:
            saldo_andenes.append(saldo)
        exceso += np.maximum(0, saldo)
    comp = (acceso, operacion, externalidad, transbordo, fijo, sistema, exceso * p["penal_anden"][:, None])
    return sum(comp), comp, exceso


def un_costo(p, asignacion, despacho, via, cantidades_id=CANTIDADES_ID):
    total, componentes, exceso = evaluar(p, [vector(asignacion)], [despacho], [via], cantidades_id)
    return float(total[0, 0]), {k: float(x[0, 0]) for k, x in zip(COMPONENTES, componentes)}, float(exceso[0, 0])


def presupuesto(configuracion, p, asignacion=None, despacho=None, via=None):
    """Partidas de §8.3, con los montos editables que comparten ambas evaluaciones."""
    from .datos import CONFIGURACIONES
    _, _, original, desp_original, via_original = CONFIGURACIONES[configuracion]
    if asignacion is None:
        asignacion = dict(zip(GRUPOS, original))
    if despacho is None:
        despacho = desp_original
    if via is None:
        via = via_original
    datos = leer_json("resultados/capex_opex.json")
    alternativas = {k.split()[0]: v for k, v in datos["alternativas"].items()}
    ids = set(alternativas["A" if configuracion == "A1" else configuracion]["partidas"])
    con_nueva = "NUE" in asignacion.values()
    if con_nueva:
        ids.update({"accesos", "equip_cyp", "traslado", "op_cyp"})
        ids.difference_update({"reserva_cyp", "op_reserva", "ocio_cyp"})
    elif configuracion != "D":
        ids.difference_update({"accesos", "equip_cyp", "op_cyp", "traslado"})
        ids.add("ocio_cyp")
    ids.discard("via_sur")
    if via:
        ids.add("via_sur")
    if despacho:
        ids.update({"estudios", "software", "equipos", "integracion", "capacitacion", "orden_dep", "op_plataforma"})
        if configuracion not in {"A0", "A1", "D"}:
            ids.discard("orden_dep")
    else:
        ids.difference_update({"software", "equipos", "integracion", "capacitacion", "op_plataforma"})
    mapa_p = {"accesos": "capex_accesos", "equip_cyp": "capex_equip", "via_sur": "capex_via_sur"}
    mapa_opex = {"op_dep": "opex_dep", "op_int": "opex_int", "op_cyp": "opex_nue", "ocio_cyp": "ocio_nue",
                 "op_plataforma": "opex_sistema"}
    ids.difference_update({"op_dep", "op_int"})
    ids.update(op for t, op in (("DEP", "op_dep"), ("INT", "op_int")) if t in asignacion.values())
    capex = sum(p[mapa_p[i]] if i in mapa_p else datos["partidas"][i]["capex"] for i in ids)
    opex = sum(p[mapa_opex[i]] * 365 if i in mapa_opex else datos["partidas"][i]["opex_anual"] for i in ids)
    capex *= 1 + datos["supuestos"]["contingencia_capex"]
    return round(capex), round(opex), round(capex + sum(opex / (1 + p["tasa"]) ** t for t in range(1, 11)))


def km_real(terminal, salida, via, factor_via):
    normal = DIST["bus_km_real"][terminal][salida]
    if via and terminal == "NUE" and salida == "S":
        directo = RECTA_SUR * factor_via
        if directo < DIST["bus_km_eq"][terminal][salida]:
            return directo, "NUE>S_via"
    return normal, f"{terminal}>{salida}"
