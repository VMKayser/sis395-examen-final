"""Demanda actual y futura, y ¿en qué año se llena el complejo noreste? (disparador de Caza y Pesca)

1) Calibración con un dato oficial: la ATT registró 513.500 pasajeros en la Terminal de Sucre en
   2021 (Estadística Sectorial de Transportes 2021, tabla 1.2, preliminar; el título dice "a
   noviembre" y la nota "a septiembre"). Se compara con lo que supone el modelo de eficiencia.
2) Serie nacional de pasajeros en terminales (misma fuente, tabla 1.1) para la tendencia.
3) Escenarios de crecimiento 2026-2046 y factor de saturación: cuántas veces la demanda de hoy
   aguanta cada configuración de andenes, con la regla de turnos del despacho coordinado.

Uso: python demanda.py   → ../resultados/demanda.json
"""
import json, math, sys
import numpy as np
import simular_andenes as sa

AQUI = sys.path[0]

ATT_NACIONAL = {2014: 12_829_742, 2015: 12_948_955, 2016: 14_658_452, 2017: 13_838_760,
                2018: 12_503_507, 2019: 11_547_452, 2020: 5_016_953, 2021: 6_573_148}
ATT_SUCRE_2021 = 513_500
POB = {"Sucre 2012": 261_201, "Sucre 2024": 296_746}       # INE: Censo 2012 y Censo 2024 (final, 2025)

# ------------------------------------------------------------------ 1. calibración
modelo_dia = 53 * 40 * 0.60                                   # salidas listadas x asientos x ocupación base
att_dia = (ATT_SUCRE_2021 / 334, ATT_SUCRE_2021 / 273)        # a noviembre / a septiembre
cal = {"modelo_pax_salen_dia": round(modelo_dia), "att_2021_pax_dia_rango": [round(x) for x in att_dia],
       "factor_implicito": [round(x / modelo_dia, 2) for x in att_dia],
       "nota": "2021 todavía tuvo restricciones por la pandemia: a nivel nacional se registró un 43 % menos que en 2019."}

# ------------------------------------------------------------------ 2. tendencias
def tasa(a, b, n):
    return (b / a) ** (1 / n) - 1

tend = {"nacional_2014_2019": round(100 * tasa(ATT_NACIONAL[2014], ATT_NACIONAL[2019], 5), 2),
        "nacional_2016_2019": round(100 * tasa(ATT_NACIONAL[2016], ATT_NACIONAL[2019], 3), 2),
        "poblacion_sucre_2012_2024": round(100 * tasa(POB["Sucre 2012"], POB["Sucre 2024"], 12), 2)}
ESC = {"Bajo (tendencia ATT 2014-2019)": tend["nacional_2014_2019"] / 100,
       "Base (crece como la población)": tend["poblacion_sucre_2012_2024"] / 100,
       "Alto (recuperación + turismo)": 0.03}

# ------------------------------------------------------------------ 3. saturación
BASE = sa.SAL


def escalar(f, rng):
    out = []
    for t, g in BASE:
        n = int(f) + (1 if rng.random() < f - int(f) else 0)
        out += [(t, g)] * n
    return out


def faltantes(sal, terminales, max_corr=30, perm=25):
    """Salidas que el despacho no logra ubicar dentro de ±max_corr min (quedarían en la calle)."""
    total = 0
    for grupos, andenes in terminales:
        horas = sorted(t for t, g in sal if g in grupos)
        ocup = np.zeros(24 * 60 + 120, int)
        for t in horas:
            ok = False
            for c in sorted(range(-max_corr, max_corr + 1, 5), key=lambda c: (abs(c), c)):
                a, b = t + c - perm, t + c
                if a >= 0 and ocup[a:b].max() < andenes:
                    ocup[a:b] += 1; ok = True; break
            total += 0 if ok else 1
    return total


DEP = sa.ANDENES_DEP
CONFIGS = {
    f"A1: departamental sola con despacho ({DEP} andenes)": [({"ID-Sur", "ID-La Paz", "ID-Norte"}, DEP)],
    f"Propuesta: complejo noreste con despacho ({DEP} + 8)": [(sa.GRUPOS_DEP_PROPUESTA, DEP), (sa.GRUPOS_INT_PROPUESTA, 8)],
    f"Propuesta + Caza y Pesca activa ({DEP} + 8 + 12)": "reparto",
}


def faltan_cfg(nombre, sal):
    cfg = CONFIGS[nombre]
    if cfg == "reparto":
        # con Caza y Pesca activa: la mitad del corredor sur sale de Caza y Pesca (12 andenes);
        # la departamental queda con la otra mitad y La Paz; la interprovincial, con el norte
        sur = sorted(t for t, g in sal if g == "ID-Sur")
        dep = [(t, "A") for i, t in enumerate(sur) if i % 2 == 0] + [(t, "A") for t, g in sal if g == "ID-La Paz"]
        nue = [(t, "B") for i, t in enumerate(sur) if i % 2 == 1]
        nor = [(t, "C") for t, g in sal if g == "ID-Norte"]
        return faltantes(dep + nue + nor, [({"A"}, DEP), ({"B"}, 12), ({"C"}, 8)])
    return faltantes(sal, cfg)


def factor_saturacion(nombre, reps=60, tol=1.0):
    """Menor factor de demanda en el que, en promedio, al menos `tol` salida queda sin turno."""
    rng = np.random.default_rng(3)
    for f in np.arange(1.0, 4.01, 0.05):
        m = np.mean([faltan_cfg(nombre, escalar(f, rng)) for _ in range(reps)])
        if m >= tol:
            return round(float(f), 2)
    return None


def anio(f, g, desde=2026):
    if f is None:
        return None
    if g <= 0:
        return "nunca (la demanda baja)"
    return desde + math.ceil(math.log(f) / math.log(1 + g))


if __name__ == "__main__":
    sat = {k: factor_saturacion(k) for k in CONFIGS}
    TEMP = {"día normal": 1.0, "temporada alta (x2 en la noche)": 2.0}
    tabla = {}
    for k, f in sat.items():
        tabla[k] = {}
        for tn, mult in TEMP.items():
            # en temporada la demanda de la noche ya se duplica: el margen se divide por 2
            fe = None if f is None else f / mult
            tabla[k][tn] = {"margen": None if fe is None else round(fe, 2),
                            **{e: (("ya saturado" if fe is not None and fe < 1 else anio(fe, g))) for e, g in ESC.items()}}
    proy = {e: {a: round(100 * (1 + g) ** (a - 2026)) for a in range(2026, 2047, 5)} for e, g in ESC.items()}
    out = {"calibracion": cal, "tendencias_pct_anual": tend, "escenarios_crecimiento": {k: round(100 * v, 2) for k, v in ESC.items()},
           "indice_demanda_2026_100": proy, "factor_saturacion": sat, "anio_saturacion": tabla}
    json.dump(out, open(f"{AQUI}/../resultados/demanda.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
