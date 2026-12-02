"""Las diez rutas, no una: qué pasa con cada salida de Sucre cuando llega a su destino.

Datos
  datos/salidas_interdepartamentales.csv  53 salidas (destino y hora; sin empresa), 12Go y Tickets Bolivia.
  datos/horarios_ticketsbolivia.csv       47 filas con empresa, hora de salida y de llegada publicadas
                                          (Tickets Bolivia, leído el 02-12-2026). Yacuiba no tiene página.
Qué calcula
  1. Ficha de cada destino: salidas, empresas, duración, hora de llegada y peso en la punta de Sucre.
  2. Las horas repetidas del CSV, contrastadas con la empresa.
  3. La punta de Sucre se fija en el destino: hora de salida frente a duración del viaje.
  4. Un caso por mecanismo (el corredor donde cada mecanismo es más fuerte), no un corredor elegido a dedo.
  5. El despacho coordinado del documento visto desde el destino. La regla de turnos (simular_andenes.turnos)
     prueba corrimientos 0, -5, +5, -10, ... : ante un empate ADELANTA la salida, y adelantar una salida
     nocturna adelanta la llegada a la madrugada. Se compara con una regla que conoce la llegada:
     no deja que el corrimiento lleve un bus a destino antes de una hora mínima y, en el empate,
     mueve la salida hacia la ventana de llegada (atrasa si llega de madrugada, adelanta si llega tarde).
Uso: python red_destinos.py   →  resultados/red_destinos.json
"""
import csv, json, statistics as st
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import simular_andenes as sa

AQUI = Path(__file__).resolve().parent
CSV = list(csv.DictReader(open(AQUI.parent / "datos/salidas_interdepartamentales.csv", encoding="utf-8")))
TB = list(csv.DictReader(open(AQUI.parent / "datos/horarios_ticketsbolivia.csv", encoding="utf-8")))
REPS = 300
NOCHE = 16 * 60
AMANECER = 5 * 60          # umbral para contar "llega antes de las 05:00" (supuesto de lectura, se varía abajo)
MINIMOS = [None, 4 * 60, 4 * 60 + 30, 5 * 60, 5 * 60 + 30]   # hora mínima de llegada que respeta la regla nueva


def mins(h):
    return int(h[:2]) * 60 + int(h[3:])


def hhmm(m):
    m = int(round(m)) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def dur(sal, lle):
    d = mins(lle) - mins(sal)
    return d + 1440 if d <= 0 else d


# ------------------------------------------------------------------ 1. llegada de cada salida del CSV
DUR = {d: st.median([dur(r["salida"], r["llegada"]) for r in TB if r["destino"] == d]) for d in {r["destino"] for r in TB}}
por_hora = defaultdict(list)
for r in TB:
    por_hora[(r["destino"], r["salida"])].append(r)

SAL = []   # una fila por salida del CSV, con su llegada: la publicada por la empresa si la hora coincide
usadas = Counter()
for f in CSV:
    clave = (f["destino"], f["hora"])
    pub = por_hora.get(clave, [])
    i = usadas[clave]; usadas[clave] += 1
    if i < len(pub):
        d, fuente = dur(pub[i]["salida"], pub[i]["llegada"]), "publicada"
    elif f["destino"] in DUR:
        d, fuente = DUR[f["destino"]], "duración mediana de la ruta"
    else:
        d, fuente = None, "sin dato"
    SAL.append({"destino": f["destino"], "grupo": f["grupo"], "t": mins(f["hora"]), "dur": d, "fuente_llegada": fuente})


def llegada(s, corr=0):
    return None if s["dur"] is None else s["t"] + corr + s["dur"]


def hora_llegada(s, corr=0):
    x = llegada(s, corr)
    return None if x is None else x % 1440


# ------------------------------------------------------------------ peso en la punta de Sucre
def ocupacion_por_destino(perm=40, andenes=sa.ANDENES_DEP):
    """Bus-minutos de exceso sobre los andenes (12), repartidos entre los buses presentes en cada minuto."""
    exceso = Counter(); en_pico = Counter()
    minutos = range(14 * 60, 23 * 60)
    occ = {x: [s for s in SAL if s["t"] - perm <= x < s["t"]] for x in minutos}
    pico = max(len(v) for v in occ.values())
    x_pico = min(x for x, v in occ.items() if len(v) == pico)
    for s in occ[x_pico]:
        en_pico[s["destino"]] += 1
    for x, v in occ.items():
        if len(v) > andenes:
            for s in v:
                exceso[s["destino"]] += (len(v) - andenes) / len(v)
    return pico, x_pico, en_pico, exceso


PICO, X_PICO, EN_PICO, EXCESO = ocupacion_por_destino()


def ficha():
    out = []
    for d in sorted({s["destino"] for s in SAL}, key=lambda d: -sum(1 for s in SAL if s["destino"] == d)):
        ss = [s for s in SAL if s["destino"] == d]
        tb = [r for r in TB if r["destino"] == d]
        lls = sorted(hora_llegada(s) for s in ss if s["dur"] is not None)
        noct = [x for x in lls if x < 12 * 60]
        out.append({
            "destino": d, "grupo": ss[0]["grupo"], "salidas": len(ss),
            "salidas_de_dia": sum(1 for s in ss if s["t"] < NOCHE),
            "empresas": sorted({r["operador"] for r in tb}),
            "duracion_h": None if d not in DUR else round(DUR[d] / 60, 1),
            "primera_salida": hhmm(min(s["t"] for s in ss)), "ultima_salida": hhmm(max(s["t"] for s in ss)),
            # rutas de día (Potosí): rango de todas las llegadas; nocturnas: solo las de madrugada y mañana
            "llegada_min": hhmm(min(lls if any(s["t"] < NOCHE for s in ss) else noct)) if noct else None,
            "llegada_max": hhmm(max(lls if any(s["t"] < NOCHE for s in ss) else noct)) if noct else None,
            "llegadas_antes_05": sum(1 for x in noct if x < AMANECER),
            "max_llegadas_en_30min": max((sum(1 for y in lls if 0 <= y - x < 30) for x in lls), default=0),
            "buses_en_el_pico_de_sucre": EN_PICO.get(d, 0),
            "bus_min_de_exceso_atribuidos": round(EXCESO.get(d, 0), 1),
        })
    return out


# ------------------------------------------------------------------ 2. horas repetidas frente a la empresa
def repetidas():
    cnt = Counter((f["destino"], f["hora"]) for f in CSV)
    filas = []
    for (d, h), n in cnt.items():
        if n < 2:
            continue
        pub = por_hora.get((d, h), [])
        emp = sorted({r["operador"] for r in pub})
        filas_pub = len(pub)
        if not pub:
            veredicto = "sin dato: la hora solo figura en 12Go"
        elif len(emp) >= n:
            veredicto = "empresas distintas"
        elif len(emp) == 1 and filas_pub >= 2:
            veredicto = "posible duplicado: la misma empresa publicada dos veces"
        else:
            veredicto = f"en parte: {len(emp)} de {n} con empresa conocida"
        filas.append({"destino": d, "hora": h, "filas_csv": n, "empresas_publicadas": emp, "veredicto": veredicto})
    filas.sort(key=lambda r: (r["destino"], r["hora"]))
    # lectura con empresa (la misma de sensibilidad_csv.py): una salida por empresa distinta publicada
    # a esa hora; las horas que solo publica 12Go cuentan como una.
    publicadas = {(r["destino"], r["salida"]) for r in TB}
    n4 = len({(r["destino"], r["salida"], r["operador"]) for r in TB}) + sum(1 for k in cnt if k not in publicadas)
    conf = sum(r["filas_csv"] for r in filas if r["veredicto"] == "empresas distintas")
    return {"horas_repetidas": len(filas), "filas_en_horas_repetidas": sum(r["filas_csv"] for r in filas),
            "filas_confirmadas_empresas_distintas": conf, "salidas_lectura_con_empresa": n4, "detalle": filas}


# ------------------------------------------------------------------ 3. la punta se fija en el destino
def punta_importada():
    noct = [r for r in TB if mins(r["llegada"]) < mins(r["salida"])]   # servicios que cruzan la medianoche
    x = np.array([dur(r["salida"], r["llegada"]) / 60 for r in noct])
    y = np.array([mins(r["salida"]) / 60 for r in noct])
    b, a = np.polyfit(x, y, 1)
    r2 = 1 - ((y - (a + b * x)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    lls = [mins(r["llegada"]) for r in noct]
    return {"servicios_nocturnos": len(noct), "pendiente_h_por_h": round(float(b), 2), "ordenada_h": round(float(a), 2),
            "r2": round(float(r2), 2), "salida_media": hhmm(float(y.mean()) * 60),
            "desv_salida_min": round(float(y.std()) * 60), "desv_llegada_min": round(float(np.std(lls))),
            "llegan_entre_04_y_07": sum(1 for t in lls if 4 * 60 <= t <= 7 * 60),
            "puntos": [{"destino": r["destino"], "empresa": r["operador"], "salida": r["salida"], "llegada": r["llegada"],
                        "duracion_h": round(dur(r["salida"], r["llegada"]) / 60, 2)} for r in noct]}


# ------------------------------------------------------------------ 5. despacho visto desde el destino
def turnos_destino(sal, andenes, minimo, perm=25, paso=5, max_corr=30):
    """Como simular_andenes.turnos, pero conoce la llegada de cada bus.
    minimo=None reproduce la regla del documento (empate: adelantar)."""
    ocup = np.zeros(24 * 60 + 120, int)
    corr = [0] * len(sal)
    for k in sorted(range(len(sal)), key=lambda k: sal[k]["t"]):
        s = sal[k]
        cand = range(-max_corr, max_corr + 1, paso)
        if minimo is None:
            opciones = sorted(cand, key=lambda c: (abs(c), c))
        else:
            ll = hora_llegada(s)
            if ll is not None and ll < 12 * 60:   # llega de madrugada o de mañana
                # no llevarlo antes de la hora mínima (si ya llega antes, solo puede atrasarse)
                piso = 0 if ll < minimo else minimo - ll
                cand = [c for c in cand if c >= piso]
                pref = 1 if ll < 6 * 60 else -1   # hacia la ventana: atrasa si llega muy temprano, adelanta si tarde
            else:
                pref = 1 if s["t"] >= NOCHE else -1
            opciones = sorted(cand, key=lambda c: (abs(c), -pref * c))
        for c in opciones:
            a, b = s["t"] + c - perm, s["t"] + c
            if a >= 0 and ocup[a:b].max() < andenes:
                ocup[a:b] += 1; corr[k] = c; break
        else:
            corr[k] = 0
    return corr


def multiplicar(k, rng):
    out = []
    for s in SAL:
        out.append(dict(s))
        if s["t"] >= NOCHE:
            extra = k - 1
            n = int(extra) + (1 if rng.random() < extra - int(extra) else 0)
            out += [dict(s) for _ in range(n)]
    return out


def evaluar(k, minimo, propuesta):
    rng = np.random.default_rng(23)
    agg = defaultdict(float); por_dest = defaultdict(lambda: [0, 0, 0.0])
    for _ in range(REPS):
        sal = multiplicar(k, rng) if k > 1 else [dict(s) for s in SAL]
        if propuesta:   # complejo noreste: ID-Sur e ID-La Paz en la departamental, ID-Norte en la interprovincial
            terms = [([s for s in sal if s["grupo"] in sa.GRUPOS_DEP_PROPUESTA], sa.ANDENES_DEP, sa.PUESTOS_ESPERA_DEP),
                     ([s for s in sal if s["grupo"] in sa.GRUPOS_INT_PROPUESTA], 8, 0)]
        else:
            terms = [(sal, sa.ANDENES_DEP, sa.PUESTOS_ESPERA_DEP)]
        for grupo, andenes, puestos in terms:
            corr = turnos_destino(grupo, andenes, minimo)
            r = sa.simular([s["t"] + c for s, c in zip(grupo, corr)], andenes, sa.PERM_SIS, rng, puestos)
            agg["calle"] += sum(r["calle"]) / REPS
            for s, c in zip(grupo, corr):
                agg["salidas"] += 1 / REPS
                if c:
                    agg["corridas"] += 1 / REPS; agg["corr_abs"] += abs(c) / REPS
                    agg["adelantadas" if c < 0 else "atrasadas"] += 1 / REPS
                ll0, ll1 = hora_llegada(s), hora_llegada(s, c)
                if ll1 is None or ll1 >= 12 * 60:
                    continue
                agg["antes_05_hoy"] += (ll0 < AMANECER) / REPS
                agg["antes_05"] += (ll1 < AMANECER) / REPS
                if c < 0 and ll1 < AMANECER:
                    agg["empujadas_antes_05"] += 1 / REPS
                if c:
                    pd = por_dest[s["destino"]]
                    pd[0] += (c < 0) / REPS; pd[1] += (c > 0) / REPS; pd[2] += c / REPS
    sal = agg["salidas"]
    return {"bus_min_en_calle": round(agg["calle"], 1), "salidas": round(sal, 1),
            "salidas_corridas": round(agg["corridas"], 1), "adelantadas": round(agg["adelantadas"], 1),
            "atrasadas": round(agg["atrasadas"], 1),
            "corrimiento_medio_abs_min": round(agg["corr_abs"] / max(agg["corridas"], 1e-9), 1),
            "llegadas_antes_05_sin_corrimiento": round(agg["antes_05_hoy"], 1),
            "llegadas_antes_05": round(agg["antes_05"], 1),
            "adelantadas_que_llegan_antes_05": round(agg["empujadas_antes_05"], 1),
            "por_destino": {d: {"adelantadas": round(v[0], 1), "atrasadas": round(v[1], 1), "corrimiento_neto_min": round(v[2], 0)}
                            for d, v in sorted(por_dest.items())}}


ESCENARIOS = [("E1 Día normal", 1.0), ("E2 Temporada alta (noche x2)", 2.0), ("E3 Retorno de Todos Santos (noche x2,5)", 2.5)]


if __name__ == "__main__":
    out = {"fuentes": {"salidas": "datos/salidas_interdepartamentales.csv",
                       "horarios": "datos/horarios_ticketsbolivia.csv (Tickets Bolivia, 02-12-2026)"},
           "duracion_mediana_h": {d: round(v / 60, 2) for d, v in sorted(DUR.items())},
           "pico_sucre": {"buses": PICO, "minuto": hhmm(X_PICO)},
           "ficha": ficha(), "repetidas": repetidas(), "punta_importada": punta_importada(),
           "despacho": []}
    for nombre, k in ESCENARIOS:
        for prop in (False, True):
            for m in MINIMOS:
                r = evaluar(k, m, prop)
                r.update({"escenario": nombre, "configuracion": "Propuesta (complejo noreste)" if prop else "A1 (12 andenes)",
                          "regla": "documento (empate: adelantar)" if m is None else f"llegada no antes de {hhmm(m)}",
                          "minimo": None if m is None else hhmm(m)})
                out["despacho"].append(r)
                print(f"{nombre[:3]} {'PROP' if prop else 'A1  '} {r['regla']:32s} calle={r['bus_min_en_calle']:7.1f} "
                      f"corridas={r['salidas_corridas']:5.1f} (adel {r['adelantadas']:5.1f} / atr {r['atrasadas']:5.1f}) "
                      f"antes05={r['llegadas_antes_05']:5.1f} (sin corr {r['llegadas_antes_05_sin_corrimiento']:5.1f}) "
                      f"empujadas={r['adelantadas_que_llegan_antes_05']:4.1f}")
    (AQUI.parent / "resultados/red_destinos.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: out[k] for k in ("duracion_mediana_h", "pico_sucre")}, ensure_ascii=False))
    for f in out["ficha"]:
        print(f)
    print(json.dumps({k: v for k, v in out["repetidas"].items() if k != "detalle"}, ensure_ascii=False))
    for r in out["repetidas"]["detalle"]:
        print(r)
    print({k: v for k, v in out["punta_importada"].items() if k != "puntos"})
