"""Evaluación multicriterio de las alternativas (Anexo B del caso) con AHP y análisis de sensibilidad.

Pesos: AHP (Saaty) con la matriz de comparaciones del equipo; se informa la razón de consistencia.
Puntajes de 1 a 10: siete de los ocho criterios salen de los modelos (no de opiniones):
  Accesibilidad        costo de acceso de los pasajeros (modelo de eficiencia)
  Eficiencia operativa bus-minutos en la calle en un día normal (SimPy) y costo de operación urbana
  Impacto urbano       externalidad urbana (bus-km) y cola máxima de buses en la calle
  Equidad territorial  % de la mancha urbana que queda más de 1 km más lejos y distancia p95
  Viabilidad económica VAN a 10 años de CAPEX + OPEX (capex_opex.py)
  Viabilidad institucional  RÚBRICA del equipo (única calificación cualitativa), justificada
  Resiliencia          bus-minutos en la calle en el pico de Todos Santos y con la terminal principal caída
  Sostenibilidad       CO2 de buses en la ciudad (recorrido + ralentí en la calle)

Uso: python multicriterio.py   → ../resultados/multicriterio.json
"""
import json, sys
import numpy as np
import estres as es

AQUI = sys.path[0]
R = lambda f: json.load(open(f"{AQUI}/../resultados/{f}"))
OPT, TER, CAP = R("optimizacion.json")["tres_terminales"], R("territorial.json"), R("capex_opex.json")

ALTS = ["A Continuidad optimizada", "B1 Interdepartamental a Caza y Pesca", "B2 Interprovincial a Caza y Pesca",
        "C1 Red por corredores", "C2 Red por corredores + vía directa", "D Propuesta: una terminal en tres edificios"]
CORTO = ["A", "B1", "B2", "C1", "C2", "D"]
OPT_KEY = {"A": "A1 Continuidad optimizada (A0 + despacho coordinado)", "B1": "B1 Diseño original: interdepartamental a la nueva",
           "B2": "B2 Propuesta Brigada: interprovincial a la nueva", "C1": "C1 Red por corredores (sur y este a la nueva)",
           "C2": "C2 Red por corredores + vía directa al sur"}
TER_KEY = {"A": "A0 Situación actual", "B1": "B1 Interdepartamental a Caza y Pesca", "B2": "B2 Interprovincial a Caza y Pesca",
           "C1": "C1 Corredores sur y este a Caza y Pesca", "C2": "C1 Corredores sur y este a Caza y Pesca",
           "D": "Propuesta (complejo noreste integrado)"}

CRIT = ["Accesibilidad", "Eficiencia operativa", "Impacto urbano", "Equidad territorial",
        "Viabilidad económica", "Viabilidad institucional", "Resiliencia", "Sostenibilidad"]
# Comparaciones por pares (fila más importante que columna: 1 igual, 3 moderada, 5 fuerte; fracciones = al revés)
SUP = {(0, 1): 2, (0, 2): 3, (0, 3): 1, (0, 4): 2, (0, 5): 2, (0, 6): 3, (0, 7): 4,
       (1, 2): 2, (1, 3): 1 / 2, (1, 4): 1, (1, 5): 1, (1, 6): 2, (1, 7): 3,
       (2, 3): 1 / 3, (2, 4): 1 / 2, (2, 5): 1 / 2, (2, 6): 1, (2, 7): 2,
       (3, 4): 2, (3, 5): 2, (3, 6): 3, (3, 7): 4,
       (4, 5): 1, (4, 6): 2, (4, 7): 3,
       (5, 6): 2, (5, 7): 3,
       (6, 7): 2}
INSTITUCIONAL = {  # rúbrica: actores que deben ponerse de acuerdo, cambios legales, conflictos abiertos
    "A": (8, "Solo pide un convenio de datos y despacho; nadie se muda."),
    "B1": (3, "Choca con el conflicto Gobernación-Alcaldía por los accesos, el reclamo del terreno y la resistencia de las empresas a mudarse."),
    "B2": (3, "La Federación de Choferes es dueña del terreno de la interprovincial y tendría que dejarlo; mismos conflictos de los accesos."),
    "C1": (2, "Suma los conflictos de B1 y B2 y parte a las empresas por corredor."),
    "C2": (1, "Además necesita Bs 100 M para la vía, sin financiador identificado."),
    "D": (6, "Pide un convenio intergubernativo y andenes compartidos con la Federación; la Gobernación debe aceptar un rol de reserva para su obra."),
}


def ahp(sup, n):
    A = np.ones((n, n))
    for (i, j), v in sup.items():
        A[i, j], A[j, i] = v, 1 / v
    val, vec = np.linalg.eig(A)
    k = int(np.argmax(val.real))
    w = np.abs(vec[:, k].real); w /= w.sum()
    lam = float(val[k].real)
    ci = (lam - n) / (n - 1)
    cr = ci / 1.41  # índice aleatorio de Saaty para n = 8
    return A, w, lam, ci, cr


# ------------------------------------------------------------- simulación por alternativa
TODOS, OTROS = es.TODOS, es.OTROS


def reparto(alt, sal, caso):
    sur = [s for s in sal if s[1] == "ID-Sur"]
    lp = [s for s in sal if s[1] == "ID-La Paz"]
    no = [s for s in sal if s[1] == "ID-Norte"]
    if alt == "A":
        return [(sal, 8, 0)] if caso == "caida" else [es.departamental(sal)]
    if alt == "B1":
        return [(sal, 8, 0)] if caso == "caida" else [(sal, 12, 0)]
    if alt == "B2":
        return [(sal, 12, 0)] if caso == "caida" else [es.departamental(sal)]
    if alt in ("C1", "C2"):
        return [es.departamental(sal)] if caso == "caida" else [(sur + lp, 12, 0), es.departamental(no)]
    if alt == "D":
        return es.propuesta(sal, contingencia_sur=caso == "pico", dep_cerrada=caso == "caida")[0]


def simular_alt(alt, reps=150):
    out = {}
    for caso, gen in (("normal", es.normal), ("pico", es.temporada(2.5)), ("caida", es.normal)):
        rng = np.random.default_rng(31)
        f = [es.una_corrida(s, reparto(alt, s, caso), True, rng) for s in (gen(rng) for _ in range(reps))]
        a = np.array(f)
        out[caso] = {"bus_min_calle": round(float(a[:, 0].mean()), 1), "cola_max": round(float(a[:, 1].mean()), 1)}
    return out


def puntaje(x, menor_mejor=True):
    x = np.asarray(x, float)
    lo, hi = x.min(), x.max()
    if hi - lo < 1e-9:
        return np.full_like(x, 10.0)
    s = (hi - x) / (hi - lo) if menor_mejor else (x - lo) / (hi - lo)
    return 1 + 9 * s


if __name__ == "__main__":
    A, w, lam, ci, cr = ahp(SUP, len(CRIT))
    sim = {a: simular_alt(a) for a in CORTO}
    top = OPT["top"][0]
    opt = {k: OPT["escenarios"][v] for k, v in OPT_KEY.items()}
    opt["D"] = top
    L_POR_BS = 1 / (17.95 * 0.4 * 1.5) * 0.4     # litros de diésel por Bs de operación urbana
    met = {}
    for a in CORTO:
        o, t, s = opt[a], TER[TER_KEY[a]], sim[a]
        litros = o["operacion"] * L_POR_BS + s["normal"]["bus_min_calle"] / 60 * 2.0   # ralentí ~2 L/h
        met[a] = {"acceso_Bs_dia": o["acceso"], "operacion_Bs_dia": o["operacion"], "externalidad_Bs_dia": o["externalidad"],
                  "calle_normal": s["normal"]["bus_min_calle"], "cola_normal": s["normal"]["cola_max"],
                  "pierde_1km_pct": t["pct_pierde_mas_de_1km"], "p95_km": t["p95_km"],
                  "van10": CAP["alternativas"][ALTS[CORTO.index(a)]]["van_10_anios"],
                  "institucional": INSTITUCIONAL[a][0],
                  "calle_pico": s["pico"]["bus_min_calle"], "calle_caida": s["caida"]["bus_min_calle"],
                  "co2_kg_dia": round(litros * 2.68)}
    col = lambda k: [met[a][k] for a in CORTO]
    S = np.vstack([
        puntaje(col("acceso_Bs_dia")),
        (puntaje(col("calle_normal")) + puntaje(col("operacion_Bs_dia"))) / 2,
        (puntaje(col("externalidad_Bs_dia")) + puntaje(col("cola_normal"))) / 2,
        (puntaje(col("pierde_1km_pct")) + puntaje(col("p95_km"))) / 2,
        puntaje(col("van10")),
        np.array(col("institucional"), float),
        (puntaje(col("calle_pico")) + puntaje(col("calle_caida"))) / 2,
        puntaje(col("co2_kg_dia")),
    ])  # criterios x alternativas
    total = w @ S
    orden = np.argsort(-total)
    # sensibilidad 1: pesos al azar alrededor de los del equipo (Dirichlet) y totalmente al azar
    rng = np.random.default_rng(9)
    def frec(W):
        g = np.argmax(W @ S, axis=1)
        return {CORTO[i]: round(100 * float((g == i).mean()), 1) for i in range(len(CORTO))}
    sens = {"pesos_cercanos_al_equipo": frec(rng.dirichlet(w * 40, 20000)),
            "pesos_totalmente_al_azar": frec(rng.dirichlet(np.ones(len(CRIT)), 20000))}
    # sensibilidad 2: barrido de cada peso de 0 a 0,8 (los demás se reescalan): ¿cuándo cambia la ganadora?
    barrido = {}
    for c in range(len(CRIT)):
        cambios = []
        prev = None
        for p in np.linspace(0, 0.8, 81):
            ww = w * (1 - p) / (1 - w[c]); ww[c] = p
            g = CORTO[int(np.argmax(ww @ S))]
            if g != prev:
                cambios.append([round(float(p), 2), g]); prev = g
        barrido[CRIT[c]] = cambios
    # sensibilidad 3: la rúbrica institucional ±2 puntos para cada alternativa
    peor = []
    for a in range(len(CORTO)):
        for d in (-2, 2):
            S2 = S.copy(); S2[5, a] = np.clip(S2[5, a] + d, 1, 10)
            peor.append(CORTO[int(np.argmax(w @ S2))])
    out = {"criterios": CRIT, "pesos": [round(float(x), 3) for x in w], "lambda_max": round(lam, 3),
           "IC": round(ci, 4), "RC": round(cr, 4), "matriz": [[round(float(v), 3) for v in fila] for fila in A],
           "alternativas": dict(zip(CORTO, ALTS)), "metricas": met, "simulacion": sim,
           "institucional_justificacion": {k: v[1] for k, v in INSTITUCIONAL.items()},
           "puntajes": {CRIT[i]: {CORTO[j]: round(float(S[i, j]), 2) for j in range(len(CORTO))} for i in range(len(CRIT))},
           "total": {CORTO[j]: round(float(total[j]), 2) for j in range(len(CORTO))},
           "ranking": [CORTO[i] for i in orden], "sensibilidad": sens, "barrido_pesos": barrido,
           "rubrica_mas_menos_2_ganadoras": sorted(set(peor))}
    json.dump(out, open(f"{AQUI}/../resultados/multicriterio.json", "w"), ensure_ascii=False, indent=1)
    print("Pesos:", dict(zip(CRIT, out["pesos"])), "RC =", out["RC"])
    print("Total:", out["total"]); print("Ranking:", out["ranking"])
    print("Sensibilidad:", sens); print("Rúbrica ±2 → ganadoras:", out["rubrica_mas_menos_2_ganadoras"])
    for k, v in barrido.items():
        print(" ", k, v)
    for a in CORTO:
        print(a, met[a])
