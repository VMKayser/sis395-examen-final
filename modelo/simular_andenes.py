"""Simulación de eventos discretos (SimPy) de los andenes en la punta nocturna.

Escenarios (salidas interdepartamentales reales listadas en línea, 53/día):
  AS-IS   12 andenes oficiales en la terminal departamental; cada bus llega a su andén ~40 min antes de salir
          y, si no hay andén libre, espera al frente (tres puestos en fila) o fuera de esa fila.
  DESP    Mismo complejo + despacho coordinado: un algoritmo asigna turnos de andén (corre la hora
          de salida lo mínimo posible, máximo ±30 min) y el bus llega llamado por el sistema.
  COMPLEJO  Departamental (12 andenes: ID-Sur e ID-La Paz) + interprovincial (8 andenes: ID-Norte)
          con despacho coordinado: el óptimo del modelo de eficiencia.

Mide la espera total fuera de andén, el uso de la fila frontal y el desborde.
El embarque excepcional al frente se documenta en el AS-IS y queda fuera de la simulación por falta de frecuencia observada.
Uso: python simular_andenes.py
"""
import csv, json
from pathlib import Path
import numpy as np
import simpy

AQUI = Path(__file__).resolve().parent
filas = list(csv.DictReader(open(f"{AQUI}/../datos/salidas_interdepartamentales.csv", encoding="utf-8")))
SAL = [(int(f["hora"][:2]) * 60 + int(f["hora"][3:]), f["grupo"]) for f in filas]
PERM = (25, 40, 60)       # minutos en andén antes de salir (triangular), sin sistema
PERM_SIS = (20, 25, 35)   # con llamado a andén por el sistema
EMB_MIN = (12, 18, 25)    # embarque mínimo si el bus llega tarde al andén
REPS = 500
ANDENES_DEP = 12
PUESTOS_ESPERA_DEP = 3
GRUPOS_DEP_PROPUESTA = {"ID-Sur", "ID-La Paz"}
GRUPOS_INT_PROPUESTA = {"ID-Norte"}
FUENTE_ANDENES_DEP = "Dato de operación aportado para el caso: 12 andenes oficiales"


def turnos(salidas, andenes, perm=25, paso=5, max_corr=30):
    """Asignación voraz de turnos: cada salida (en orden) toma el corrimiento de menor |valor|
    que no supera la capacidad de andenes en ningún minuto de su permanencia."""
    ocup = np.zeros(24 * 60 + 120, int)
    nuevas, corr = [], []
    for t in sorted(salidas):
        opciones = sorted(range(-max_corr, max_corr + 1, paso), key=lambda c: (abs(c), c))
        for c in opciones:
            a, b = t + c - perm, t + c
            if a >= 0 and ocup[a:b].max() < andenes:
                ocup[a:b] += 1; nuevas.append(t + c); corr.append(c); break
        else:  # sin hueco en ±30 min: se queda en su hora y espera
            nuevas.append(t); corr.append(0)
    return nuevas, corr


def simular(salidas, andenes, perm_tri, rng, puestos_espera=0):
    env = simpy.Environment()
    anden = simpy.Resource(env, capacity=andenes)
    reg = {"calle": [], "atraso": [], "cola_max": 0, "bus_min_fila_frontal": 0.0,
           "bus_min_fuera_fila": 0.0, "cola_max_fuera_fila": 0}
    tiempo_cola = 0.0
    cola_anterior = 0

    def medir_cola():
        nonlocal tiempo_cola, cola_anterior
        intervalo = env.now - tiempo_cola
        reg["bus_min_fila_frontal"] += intervalo * min(cola_anterior, puestos_espera)
        reg["bus_min_fuera_fila"] += intervalo * max(0, cola_anterior - puestos_espera)
        cola_anterior = len(anden.queue)
        tiempo_cola = env.now
        reg["cola_max"] = max(reg["cola_max"], cola_anterior)
        reg["cola_max_fuera_fila"] = max(reg["cola_max_fuera_fila"], cola_anterior - puestos_espera)

    def bus(t_sal):
        llegada = t_sal - rng.triangular(*perm_tri)
        yield env.timeout(max(0, llegada - env.now))
        t0 = env.now
        with anden.request() as rq:
            medir_cola()
            yield rq
            medir_cola()
            reg["calle"].append(env.now - t0)
            sale = max(t_sal, env.now + rng.triangular(*EMB_MIN))
            yield env.timeout(sale - env.now)
            reg["atraso"].append(sale - t_sal)

    for t in sorted(salidas):
        env.process(bus(t))
    env.run()
    return reg


def correr(nombre, grupos_por_terminal, despacho):
    rng = np.random.default_rng(11)
    res = []
    corr_total = []
    for _ in range(REPS):
        calle = atraso = fila = fuera = 0.0; cola = cola_fuera = tarde = n = 0
        for grupos, andenes, puestos in grupos_por_terminal:
            sal = [t for t, g in SAL if g in grupos]
            if despacho:
                sal, corr = turnos(sal, andenes)
                corr_total.extend(corr)
            r = simular(sal, andenes, PERM_SIS if despacho else PERM, rng, puestos)
            fila += r["bus_min_fila_frontal"]; fuera += r["bus_min_fuera_fila"]
            cola_fuera = max(cola_fuera, r["cola_max_fuera_fila"])
            calle += sum(r["calle"]); atraso += sum(r["atraso"]); cola = max(cola, r["cola_max"])
            tarde += sum(a > 5 for a in r["atraso"]); n += len(r["atraso"])
        res.append((calle, cola, tarde, atraso / n, fila, fuera, cola_fuera))
    a = np.array(res)
    out = {"escenario": nombre, "bus_min_en_calle": round(float(a[:, 0].mean()), 1),
           "cola_max_calle": round(float(a[:, 1].mean()), 1), "cola_max_p95": int(np.percentile(a[:, 1], 95)),
           "salidas_atrasadas_5min": round(float(a[:, 2].mean()), 1), "atraso_medio_min": round(float(a[:, 3].mean()), 2)}
    out.update({"bus_min_fila_frontal": round(float(a[:, 4].mean()), 1),
                "bus_min_fuera_fila_frontal": round(float(a[:, 5].mean()), 1),
                "cola_max_fuera_fila_frontal": round(float(a[:, 6].mean()), 1)})
    if despacho:
        c = np.array(corr_total)
        out.update({"corrimiento_medio_abs_min": round(float(np.abs(c).mean()), 1),
                    "salidas_corridas_pct": round(float((c != 0).mean() * 100), 1),
                    "corrimiento_max_min": int(np.abs(c).max())})
    return out


def ocupacion(salidas, perm):
    m = np.arange(14 * 60, 23 * 60)
    return [int(sum(1 for t in salidas if t - perm <= x < t)) for x in m]


if __name__ == "__main__":
    todos = {"ID-Sur", "ID-La Paz", "ID-Norte"}
    esc = [
        correr(f"AS-IS: {ANDENES_DEP} andenes, sin despacho", [(todos, ANDENES_DEP, PUESTOS_ESPERA_DEP)], False),
        correr(f"Despacho coordinado, {ANDENES_DEP} andenes", [(todos, ANDENES_DEP, PUESTOS_ESPERA_DEP)], True),
        correr(f"Complejo noreste: {ANDENES_DEP} + 8 andenes, con despacho",
               [(GRUPOS_DEP_PROPUESTA, ANDENES_DEP, PUESTOS_ESPERA_DEP), (GRUPOS_INT_PROPUESTA, 8, 0)], True),
    ]
    sal_all = [t for t, _ in SAL]
    ret, _ = turnos(sal_all, ANDENES_DEP)
    curva = {"minuto_inicio": 14 * 60, "as_is": ocupacion(sal_all, 40), "con_despacho": ocupacion(ret, 25)}
    json.dump({"andenes_oficiales_dep": ANDENES_DEP, "puestos_espera_dep": PUESTOS_ESPERA_DEP,
               "escenarios": esc, "curva_ocupacion": curva}, open(f"{AQUI}/../resultados/simulacion_andenes.json", "w"),
              ensure_ascii=False, indent=1)
    print("Pico de buses en andén (as-is, 40 min):", max(curva["as_is"]), "| con despacho:", max(curva["con_despacho"]))
    for e in esc:
        print(e)
