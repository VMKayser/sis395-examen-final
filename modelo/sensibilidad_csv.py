"""¿Cuánto dependen los resultados de cómo se leen las salidas repetidas del CSV?

El CSV no tiene un campo de operador. 35 de sus 53 filas comparten destino y hora con otra fila.
Pueden ser empresas distintas que salen a la misma hora (lo habitual en una terminal boliviana)
o el mismo servicio publicado en dos plataformas. Sin el operador no se puede saber, así que se
prueban tres lecturas y se corre todo con cada una:
  1. Cada fila es un servicio distinto (la lectura del documento).
  2. Se fusionan las repetidas cuya fuente son las dos plataformas a la vez.
  3. Se fusiona todo lo que comparte destino y hora (cota mínima).
  4. Con empresa (02-12-2026): cada empresa distinta que Tickets Bolivia publica a esa hora es una
     salida (datos/horarios_ticketsbolivia.csv); las horas que solo publica 12Go cuentan como una.
Para cada lectura: pico de buses en andén, espera simulada fuera de andén (AS-IS, SimPy) y el
óptimo del modelo de máxima eficiencia.
Uso: python sensibilidad_csv.py   →  resultados/sensibilidad_csv.json
"""
import csv, json, sys
from collections import Counter
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import optimizar as o            # noqa: E402  (lee el CSV completo al importarse; luego se reemplaza)
import simular_andenes as sa     # noqa: E402

FILAS = list(csv.DictReader(open(AQUI.parent / "datos/salidas_interdepartamentales.csv", encoding="utf-8")))
TB = list(csv.DictReader(open(AQUI.parent / "datos/horarios_ticketsbolivia.csv", encoding="utf-8")))


def mins(h):
    return int(h[:2]) * 60 + int(h[3:])


def fusionar(filas, solo_dos_plataformas):
    vistos, out = set(), []
    for f in filas:
        clave = (f["destino"], f["hora"])
        if clave in vistos and (not solo_dos_plataformas or "Tickets Bolivia" in f["fuente"]):
            continue
        vistos.add(clave)
        out.append(f)
    return out


def con_empresa(filas, tb):
    base = {f["destino"]: f for f in filas}
    out, vistos = [], set()
    for r in tb:
        clave = (r["destino"], r["salida"], r["operador"])
        if clave in vistos:
            continue
        vistos.add(clave)
        out.append({**base[r["destino"]], "hora": r["salida"], "fuente": "Tickets Bolivia (02-12-2026), " + r["operador"]})
    publicadas = {(r["destino"], r["salida"]) for r in tb}
    solo_12go = set()
    for f in filas:
        clave = (f["destino"], f["hora"])
        if clave not in publicadas and clave not in solo_12go:
            solo_12go.add(clave)
            out.append(f)
    return out


def pico(filas, perm=40):
    t = [mins(f["hora"]) for f in filas]
    return max(sum(1 for a in t if a - perm <= x < a) for x in (s - perm for s in t))


def espera_asis(filas, reps=300):
    rng = np.random.default_rng(11)
    sal = [mins(f["hora"]) for f in filas]
    v = [sum(sa.simular(sal, sa.ANDENES_DEP, sa.PERM, rng, sa.PUESTOS_ESPERA_DEP)["calle"]) for _ in range(reps)]
    return round(float(np.mean(v)), 1)


def optimo(filas, nmc=600):
    o.HORAS = {g: np.array([mins(f["hora"]) for f in filas if f["grupo"] == g]) for g in o.GRUPOS[:3]}
    o.SALIDAS_ID = np.array([len(o.HORAS[g]) for g in o.GRUPOS[:3]], float)
    r = o.correr(False, nmc=nmc)
    e = r["escenarios"]
    hoy, b1 = e["A0 Situación actual"]["total"], e["B1 Diseño original: interdepartamental a la nueva"]["total"]
    return {"mejor": r["top"][0]["config"], "mejor_bs_dia": r["top"][0]["total"], "hoy_bs_dia": hoy, "b1_bs_dia": b1,
            "ahorro_vs_hoy_bs_anio": round((hoy - r["top"][0]["total"]) * 365),
            "montecarlo_usa_caza_y_pesca_pct": r["montecarlo"]["pct_optimo_usa_nueva"]}


if __name__ == "__main__":
    par = Counter((f["destino"], f["hora"]) for f in FILAS)
    lecturas = [("Cada fila es un servicio distinto (documento)", FILAS),
                ("Se fusionan las repetidas listadas en las dos plataformas", fusionar(FILAS, True)),
                ("Se fusiona todo lo que comparte destino y hora", fusionar(FILAS, False)),
                ("Con empresa: una salida por empresa publicada; las horas solo de 12Go, una", con_empresa(FILAS, TB))]
    out = {"filas": len(FILAS), "filas_que_comparten_destino_y_hora": sum(v for v in par.values() if v > 1),
           "repetidas": [{"destino": d, "hora": h, "filas": n} for (d, h), n in par.items() if n > 1], "lecturas": []}
    for nombre, filas in lecturas:
        fila = {"lectura": nombre, "salidas": len(filas), "pico_40min": pico(filas),
                "bus_min_fuera_de_anden_asis": espera_asis(filas), **optimo(filas)}
        out["lecturas"].append(fila)
        print(json.dumps(fila, ensure_ascii=False))
    (AQUI.parent / "resultados/sensibilidad_csv.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
