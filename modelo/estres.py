"""Escenarios de estrés (sección 3.3 del caso): ¿qué pasa con los andenes cuando el sistema se exige?

Usa el mismo modelo de eventos discretos de simular_andenes.py (SimPy) con las 53 salidas
interdepartamentales reales listadas en línea, y las multiplica o mueve según el escenario.

Escenarios (datos de prensa en la columna "fuente" del resultado):
  E1 Día normal.
  E2 Temporada alta (vacaciones de invierno y fin de año): las salidas de la noche se duplican.
     Correo del Sur (15-07-2018): "En un día normal salen entre 30 y 40 buses" y en vacaciones
     "entre 80 y 90". Las empresas habilitan "una segunda unidad" a la misma hora (05-11-2018).
  E3 Pico extremo (retorno de Todos Santos): unos 100 buses entre las 18:30 y las 21:00
     (Correo del Sur, 05-11-2018). Se modela con 2,5 veces las salidas de la noche.
  E4 Día siguiente a un bloqueo de la ruta sur: ID-Sur se duplica y el resto sube 30 %.
  E5 La terminal departamental no está disponible (toma, incendio, obra, protesta).
  E6 Falla del sistema de despacho (solo afecta a las configuraciones que lo usan).

Configuraciones:
  AS-IS     12 andenes de la departamental para todo el interdepartamental, sin despacho.
  A1        Igual, con despacho coordinado.
  PROPUESTA Complejo noreste: departamental (12 andenes, ID-Sur e ID-La Paz) + interprovincial (8 andenes,
            ID-Norte), con despacho. Plan de contingencia: en E2, E3 y E4 las
            unidades adicionales del corredor sur salen de Caza y Pesca (12 andenes, supuesto);
            en E5, ID-Sur sale de Caza y Pesca e ID-La Paz pasa a la interprovincial.

Uso: python estres.py   → ../resultados/estres.json
"""
import json, sys
import numpy as np
import simular_andenes as sa

AQUI = sys.path[0]
REPS = 300
NOCHE = 16 * 60  # salidas desde las 16:00 se consideran "de la noche"
TODOS = {"ID-Sur", "ID-La Paz", "ID-Norte"}
OTROS = {"ID-La Paz", "ID-Norte"}

# acceso adicional del pasajero que sale de Caza y Pesca en vez del complejo noreste (modelo de eficiencia)
DIST = json.load(open(f"{AQUI}/distancias.json"))
W = np.array(DIST["zonas_peso_m"], float)
ACC = {t: float(np.dot(W, DIST["pax_km"][t]) / W.sum()) for t in ("DEP", "INT", "NUE")}
MIN_EXTRA = 1.2 * (ACC["NUE"] - ACC["DEP"]) / 14 * 60  # desvío del micro x km / velocidad
PAX_BUS = 40 * 0.6


def multiplicar(salidas, k, solo=lambda t, g: True, rng=None):
    """Cada salida que cumple `solo` se repite k veces (parte fraccionaria al azar).
    Devuelve lista de (hora, grupo, es_adicional)."""
    out = []
    for t, g in salidas:
        out.append((t, g, False))
        if solo(t, g):
            extra = k - 1
            n = int(extra) + (1 if rng.random() < extra - int(extra) else 0)
            out += [(t, g, True)] * n
    return out


def una_corrida(salidas, terminales, despacho, rng):
    """terminales: lista de (conjunto de (hora, grupo, adicional) que van ahí, andenes)."""
    calle = atraso = fila = fuera = 0.0; cola = tarde = n = 0
    for sal, andenes, puestos in terminales:
        horas = [t for t, _, _ in sal]
        if not horas:
            continue
        if despacho:
            horas, corr = sa.turnos(horas, andenes)
        r = sa.simular(horas, andenes, sa.PERM_SIS if despacho else sa.PERM, rng, puestos)
        fila += r["bus_min_fila_frontal"]; fuera += r["bus_min_fuera_fila"]
        calle += sum(r["calle"]); atraso += sum(r["atraso"]); cola = max(cola, r["cola_max"])
        tarde += sum(a > 5 for a in r["atraso"]); n += len(r["atraso"])
    return calle, cola, tarde, atraso / max(n, 1), n, fila, fuera


def escenario(nombre, generar, configs):
    rng = np.random.default_rng(23)
    out = {"escenario": nombre, "configuraciones": {}}
    for cfg, (reparto, despacho) in configs.items():
        filas = []
        movidos = []
        for _ in range(REPS):
            sal = generar(rng)
            terms, mov = reparto(sal)
            filas.append(una_corrida(sal, terms, despacho, rng))
            movidos.append(mov)
        a = np.array(filas)
        mov = float(np.mean(movidos))
        out["configuraciones"][cfg] = {
            "salidas": round(float(a[:, 4].mean()), 1),
            "bus_min_fila_frontal_dep": round(float(a[:, 5].mean()), 1),
            "bus_min_fuera_fila_frontal": round(float(a[:, 6].mean()), 1),
            "bus_min_en_calle": round(float(a[:, 0].mean()), 1),
            "cola_max_calle": round(float(a[:, 1].mean()), 1),
            "cola_max_p95": int(np.percentile(a[:, 1], 95)),
            "salidas_atrasadas_5min": round(float(a[:, 2].mean()), 1),
            "atraso_medio_min": round(float(a[:, 3].mean()), 2),
            "salidas_desde_caza_y_pesca": round(mov, 1),
            "pax_min_extra_acceso": round(mov * PAX_BUS * MIN_EXTRA),
        }
    return out


# ------------------------------------------------------------------ repartos
def departamental(sal):
    return sal, sa.ANDENES_DEP, sa.PUESTOS_ESPERA_DEP


def asis(sal):
    return [departamental(sal)], 0


def propuesta(sal, contingencia_sur=False, dep_cerrada=False):
    if dep_cerrada:
        sur = [s for s in sal if s[1] == "ID-Sur"]
        otros = [s for s in sal if s[1] in OTROS]
        return [(sur, 12, 0), (otros, 8, 0)], len(sur)
    sur_base = [s for s in sal if s[1] in sa.GRUPOS_DEP_PROPUESTA and not (contingencia_sur and s[2] and s[1] == "ID-Sur")]
    sur_extra = [s for s in sal if s[1] == "ID-Sur" and contingencia_sur and s[2]]
    otros = [s for s in sal if s[1] in sa.GRUPOS_INT_PROPUESTA]
    terms = [departamental(sur_base), (otros, 8, 0)]
    if sur_extra:
        terms.append((sur_extra, 12, 0))
    return terms, len(sur_extra)


def asis_dep_cerrada(sal):
    # sin plan: todo se improvisa en la interprovincial (8 andenes, supuesto) y en la calle
    return [(sal, 8, 0)], 0


BASE = sa.SAL
normal = lambda rng: [(t, g, False) for t, g in BASE]
temporada = lambda k: (lambda rng: multiplicar(BASE, k, lambda t, g: t >= NOCHE, rng))
def _post(rng):
    sur = multiplicar([x for x in BASE if x[1] == "ID-Sur"], 2.0, lambda t, g: True, rng)
    otros = multiplicar([x for x in BASE if x[1] in OTROS], 1.3, lambda t, g: True, rng)
    return sur + otros


post_bloqueo = _post


if __name__ == "__main__":
    C = {
        "AS-IS": (asis, False),
        f"A1 (despacho, {sa.ANDENES_DEP} andenes)": (asis, True),
        "Propuesta (complejo noreste + despacho)": (lambda s: propuesta(s), True),
        "Propuesta + reserva Caza y Pesca": (lambda s: propuesta(s, contingencia_sur=True), True),
    }
    res = [
        escenario("E1 Día normal", normal, {k: C[k] for k in list(C)[:3]}),
        escenario("E2 Temporada alta (noche x2)", temporada(2.0), C),
        escenario("E3 Pico extremo, retorno de Todos Santos (noche x2,5)", temporada(2.5), C),
        escenario("E4 Día siguiente a un bloqueo de la ruta sur", post_bloqueo, C),
        escenario("E5 Terminal departamental no disponible", normal, {
            "AS-IS (sin plan: todo a la interprovincial)": (asis_dep_cerrada, False),
            "Propuesta (plan: ID-Sur a Caza y Pesca)": (lambda s: propuesta(s, dep_cerrada=True), True)}),
        escenario("E6 Falla del sistema de despacho", normal, {
            "A1 sin sistema (= AS-IS)": (asis, False),
            f"Propuesta sin sistema ({sa.ANDENES_DEP + 8} andenes, rol en papel)": (lambda s: propuesta(s), False)}),
    ]
    meta = {"reps": REPS, "min_extra_acceso_caza_y_pesca": round(MIN_EXTRA, 1),
            "fuentes": {"normal_2018": "Correo del Sur 15-07-2018: 30 a 40 buses/día; vacaciones 80 a 90",
                        "pico_2018": "Correo del Sur 05-11-2018: ~100 buses entre 18:30 y 21:00; 'segunda unidad'",
                        "andenes_nue": "supuesto: 12 (sin dato oficial)", "andenes_int": "supuesto: 8"}}
    json.dump({"meta": meta, "escenarios": res}, open(f"{AQUI}/../resultados/estres.json", "w"),
              ensure_ascii=False, indent=1)
    for e in res:
        print("\n==", e["escenario"])
        for k, v in e["configuraciones"].items():
            print(f"  {k:52s} sal={v['salidas']:5.1f} calle={v['bus_min_en_calle']:7.1f} bus-min  cola={v['cola_max_calle']:4.1f} "
                  f"(p95 {v['cola_max_p95']})  tarde={v['salidas_atrasadas_5min']:4.1f}  atraso={v['atraso_medio_min']:5.2f}  CyP={v['salidas_desde_caza_y_pesca']}")
