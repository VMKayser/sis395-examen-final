"""Regla de despacho interprovincial: horario por operador (AS-IS) frente a rol compartido (TO-BE).

Diagnóstico de partida (dato estimado): en 2023 la demanda llenaba "apenas el 30 %" de los
asientos ofrecidos en la terminal interprovincial (Correo del Sur, 25-08-2023).

SIMULACIÓN DIDÁCTICA: no hay horarios ni conteos interprovinciales publicados. Los destinos se
agrupan en tres tipos (corto, medio, largo) con supuestos declarados. Sirve para mostrar el
mecanismo y el orden de magnitud; el trabajo de campo debe calibrarla.

AS-IS  Cada operador pone sus horarios; la oferta total del destino da 30 % de ocupación.
       Solo una parte de los pasajeros conoce los horarios (boca a boca, páginas de Facebook);
       el resto llega a la terminal cuando quiere viajar y sube al próximo bus con lugar.
TO-BE  Rol compartido por destino: los operadores arman UN horario consolidado con los datos de
       demanda (salidas en los cuantiles de la demanda horaria), con la ocupación meta que se
       elija, y se turnan para cubrirlo. El horario se publica (pantallas, web, WhatsApp, GTFS),
       así que más pasajeros llegan informados: de 5 a 20 min antes de la salida más cercana a la
       hora que querían. Si un bus va lleno, el pasajero toma el siguiente.

Mide: salidas, ocupación, espera del pasajero (media y p95), costo de operación por pasajero.
Uso: python interprovincial.py   → ../resultados/interprovincial.json
"""
import json, sys
import numpy as np

AQUI = sys.path[0]
ASIENTOS = 40
OCUP_ASIS = 0.30
C_KM = 17.95 * 0.30 * 1.5          # Bs/km en carretera: diésel DS 5716 x 0,30 L/km (supuesto) x 1,5 otros costos
TIPOS = {  # demanda de salida (pax/día) y distancia de ida (km): supuestos
    "corto (hasta 80 km)": {"pax": 288, "km": 65, "operadores": 6},
    "medio (80 a 200 km)": {"pax": 202, "km": 140, "operadores": 5},
    "largo (más de 200 km)": {"pax": 86, "km": 300, "operadores": 3},
}
INI, FIN = 5 * 60, 19 * 60
DIAS = 400
OCUP_GRID = [0.40, 0.50, 0.60, 0.70]


def perfil():
    """Intensidad relativa de llegadas por minuto: base + puntas 6-9 y 13-16 (supuesto)."""
    m = np.arange(INI, FIN)
    w = 1.0 + 1.5 * np.exp(-((m - 7.5 * 60) / 60) ** 2) + 1.0 * np.exp(-((m - 14.5 * 60) / 70) ** 2)
    return m, w / w.sum()


MIN, PESO = perfil()


def llegadas(rng, pax):
    n = rng.poisson(pax)
    return np.sort(rng.choice(MIN, size=n, p=PESO) + rng.random(n))


INFORMADOS_ASIS = 0.30   # supuesto
INFORMADOS_TOBE = 0.70   # supuesto: con horario único publicado


def horario(pax, ocup):
    """Salidas que dan la ocupación meta, ubicadas en los cuantiles de la demanda horaria."""
    s = max(1, round(pax / (ASIENTOS * ocup)))
    acum = np.cumsum(PESO)
    return np.array([MIN[min(len(MIN) - 1, np.searchsorted(acum, (i + 0.5) / s))] for i in range(s)], float)


def simular(rng, pax, ocup, informados):
    sal = horario(pax, ocup)
    carga = np.zeros(len(sal), int)
    esperas = []
    for t in llegadas(rng, pax):
        if rng.random() < informados:           # elige la salida más cercana y llega 5-20 min antes
            j = int(np.argmin(np.abs(sal - t)))
            llega = sal[j] - rng.uniform(5, 20)
        else:                                    # llega cuando quiere y espera la próxima
            j = int(np.searchsorted(sal, t)); llega = t
        while j < len(sal) and carga[j] >= ASIENTOS:
            j += 1
        if j == len(sal):                        # se quedó sin bus: primer bus del día siguiente
            esperas.append(FIN - llega + 600); continue
        carga[j] += 1; esperas.append(max(0.0, sal[j] - llega))
    return len(sal), carga.sum(), np.array(esperas)


def resumen(fn, pax, km):
    rng = np.random.default_rng(5)
    S, L, E = [], [], []
    for _ in range(DIAS):
        s, l, e = fn(rng, pax)
        S.append(s); L.append(l); E.append(e)
    E = np.concatenate(E)
    s, l = np.mean(S), np.mean(L)
    return {"salidas_dia": round(float(s), 1), "ocupacion_pct": round(100 * l / (s * ASIENTOS), 1),
            "espera_media_min": round(float(E.mean()), 1), "espera_p95_min": round(float(np.percentile(E, 95)), 1),
            "costo_por_pasajero_Bs": round(float(s * 2 * km * C_KM / l), 1), "costo_dia_Bs": round(float(s * 2 * km * C_KM))}


if __name__ == "__main__":
    out = {"supuestos": {"asientos": ASIENTOS, "ocupacion_asis": OCUP_ASIS, "informados_asis": INFORMADOS_ASIS, "informados_tobe": INFORMADOS_TOBE, "costo_km_Bs": round(C_KM, 2),
                         "tipos": TIPOS, "dias_simulados": DIAS}, "tipos": {}, "total": {}}
    for nombre, d in TIPOS.items():
        r = {"AS-IS": resumen(lambda rng, p: simular(rng, p, OCUP_ASIS, INFORMADOS_ASIS), d["pax"], d["km"]),
             "Solo información (horarios de hoy publicados)": resumen(lambda rng, p: simular(rng, p, OCUP_ASIS, INFORMADOS_TOBE), d["pax"], d["km"])}
        for oc in OCUP_GRID:
            r[f"Rol compartido, ocupación meta {round(oc*100)} %"] = resumen(
                lambda rng, p, oc=oc: simular(rng, p, oc, INFORMADOS_TOBE), d["pax"], d["km"])
        out["tipos"][nombre] = r
    for pol in out["tipos"][next(iter(TIPOS))]:
        filas = [out["tipos"][t][pol] for t in TIPOS]
        pax = [TIPOS[t]["pax"] for t in TIPOS]
        sal = sum(f["salidas_dia"] for f in filas)
        out["total"][pol] = {
            "salidas_dia": round(sal, 1),
            "ocupacion_pct": round(100 * sum(pax) / (sal * ASIENTOS), 1),
            "espera_media_min": round(sum(f["espera_media_min"] * p for f, p in zip(filas, pax)) / sum(pax), 1),
            "costo_dia_Bs": sum(f["costo_dia_Bs"] for f in filas)}
    a = out["total"]["AS-IS"]
    for pol, v in out["total"].items():
        v["ahorro_dia_Bs"] = a["costo_dia_Bs"] - v["costo_dia_Bs"]
        print(f"{pol:48s} salidas={v['salidas_dia']:5.1f} ocup={v['ocupacion_pct']:5.1f}% espera={v['espera_media_min']:5.1f} min "
              f"costo={v['costo_dia_Bs']:8,} Bs/día ahorro={v['ahorro_dia_Bs']:8,}")
    json.dump(out, open(f"{AQUI}/../resultados/interprovincial.json", "w"), ensure_ascii=False, indent=1)
