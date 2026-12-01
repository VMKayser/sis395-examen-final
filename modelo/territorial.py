"""Análisis territorial: ¿quién gana y quién pierde con cada configuración? (sección 3.2 del caso)

Usa las 233 zonas de 400 m de la mancha urbana (redes.py) con su peso en metros de calle local,
que es un indicador aproximado de población (no hay población por distrito del Censo 2024).
La distancia es por calle (OSM), de la zona a la terminal donde sale el servicio que usa.

Uso: python territorial.py   → ../resultados/territorial.json y ../figuras/mapa_ganadores.png
"""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.patches import Rectangle

AQUI = sys.path[0]
D = json.load(open(f"{AQUI}/distancias.json"))
M = json.load(open(f"{AQUI}/../mapa_datos.json"))
W = np.array(D["zonas_peso_m"], float); W /= W.sum()
XY = np.array(D["zonas_xy"], float)
K = {t: np.array(D["pax_km"][t]) for t in ("DEP", "INT", "NUE", "D3")}

# pasajeros por grupo (modelo de eficiencia, parámetros base): 2 x salidas x 40 x ocupación
SAL = {"ID-Sur": 33, "ID-La Paz": 7, "ID-Norte": 13}
PAX = {g: 2 * s * 40 * 0.6 for g, s in SAL.items()}
for g, r in zip(["IP-Este", "IP-Sur", "IP-Norte", "IP-Noroeste"], [0.55, 0.20, 0.15, 0.10]):
    PAX[g] = 2 * 48 * r * 40 * 0.3
G = list(PAX)

ESC = {
    "A0 Situación actual": ["DEP"] * 3 + ["INT"] * 4,
    "Propuesta (complejo noreste integrado)": ["DEP", "DEP", "INT", "DEP", "DEP", "INT", "DEP"],
    "B1 Interdepartamental a Caza y Pesca": ["NUE"] * 3 + ["INT"] * 4,
    "B2 Interprovincial a Caza y Pesca": ["DEP"] * 3 + ["NUE"] * 4,
    "C1 Corredores sur y este a Caza y Pesca": ["NUE", "NUE", "DEP", "NUE", "NUE", "INT", "INT"],
    "Variante D-3 (terminal nueva junto al ex aeropuerto)": ["D3"] * 3 + ["INT"] * 4,
}


def acceso_zona(asig):
    """km medio de acceso de cada zona, ponderado por los pasajeros de cada grupo."""
    tot = sum(PAX.values())
    return sum(PAX[g] / tot * K[t] for g, t in zip(G, asig))


def pct_pond(x, q):
    o = np.argsort(x); c = np.cumsum(W[o])
    return float(x[o][np.searchsorted(c, q)])


if __name__ == "__main__":
    base = acceso_zona(ESC["A0 Situación actual"])
    res = {}
    for k, a in ESC.items():
        z = acceso_zona(a)
        dlt = z - base
        res[k] = {"acceso_medio_km": round(float(W @ z), 2), "p80_km": round(pct_pond(z, 0.8), 2),
                  "p95_km": round(pct_pond(z, 0.95), 2),
                  "pct_a_menos_de_3km": round(100 * float(W[z < 3].sum()), 1),
                  "pct_gana_mas_de_1km": round(100 * float(W[dlt < -1].sum()), 1),
                  "pct_pierde_mas_de_1km": round(100 * float(W[dlt > 1].sum()), 1),
                  "cambio_medio_km": round(float(W @ dlt), 2)}
    # zonas más cerca de Caza y Pesca que del complejo noreste
    cerca_nue = K["NUE"] < np.minimum(K["DEP"], K["INT"])
    res["_zonas_mas_cerca_de_caza_y_pesca_pct"] = round(100 * float(W[cerca_nue].sum()), 1)
    json.dump(res, open(f"{AQUI}/../resultados/territorial.json", "w"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print(k, v)

    # ----------------------------------------------------------- figura
    fig, ax = plt.subplots(1, 2, figsize=(13, 6.6), dpi=160)
    L = M["layers"]

    def fondo(a):
        for capa, col, lw in (("que", "#b9d3e6", 0.5), ("rio", "#9cc1dd", 0.9), ("loc", "#e3e1dc", 0.25),
                              ("sec", "#bdb9b0", 0.6), ("ter", "#bdb9b0", 0.6), ("pri", "#8f8a80", 0.9), ("tru", "#5f5a52", 1.3)):
            for ln in L[capa]:
                a.plot(ln[0::2], ln[1::2], color=col, lw=lw, zorder=1, solid_capstyle="round")

    def terminales(a):
        P = M["pts"]
        for k, nom, c in (("departamental", "Departamental", "#1f3a93"), ("interprovincial", "Interprovincial", "#1f3a93"),
                          ("nueva", "Caza y Pesca", "#b3261e")):
            x, y = P[k]
            a.scatter([x], [y], s=110, marker="s", color=c, edgecolor="white", lw=1.5, zorder=5)
            a.annotate(nom, (x, y), xytext=(9, -4 if k != "interprovincial" else 8), textcoords="offset points",
                       fontsize=9, weight="bold", color=c, zorder=6,
                       bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
        x, y = P["plaza"]
        a.scatter([x], [y], s=40, marker="*", color="#333", zorder=5)
        a.annotate("Plaza 25 de Mayo", (x, y), xytext=(-8, 8), textcoords="offset points", fontsize=8, ha="right", zorder=6)

    def zonas(a, val, cmap, norm):
        for (x, y), v, w in zip(XY, val, D["zonas_peso_m"]):
            lado = 400 * min(1.0, 0.55 + w / 9000)
            a.add_patch(Rectangle((x - lado / 2, y - lado / 2), lado, lado, color=cmap(norm(v)), alpha=0.85, lw=0, zorder=3))

    for a in ax:
        fondo(a)
        a.set_xlim(-6400, 6300); a.set_ylim(6300, -5600); a.set_aspect("equal"); a.axis("off")

    cm1 = plt.get_cmap("Blues")
    n1 = plt.Normalize(1, 12)
    zonas(ax[0], K["DEP"], cm1, n1)
    terminales(ax[0])
    ax[0].set_title("a) Distancia por calle a la terminal departamental\n(km desde cada zona de 400 m)", fontsize=11, loc="left")
    sm = plt.cm.ScalarMappable(cmap=cm1, norm=n1)
    fig.colorbar(sm, ax=ax[0], fraction=0.035, pad=0.01).set_label("km por calle")

    dlt = K["NUE"] - K["DEP"]
    cm2 = plt.get_cmap("RdBu_r")
    n2 = TwoSlopeNorm(vcenter=0, vmin=-6, vmax=8)
    zonas(ax[1], dlt, cm2, n2)
    terminales(ax[1])
    pg = round(100 * float(W[dlt < 0].sum()))
    ax[1].set_title(f"b) Si el interdepartamental se va a Caza y Pesca:\n{pg} % de la mancha urbana gana (azul) y {100 - pg} % pierde (rojo)",
                    fontsize=11, loc="left")
    sm2 = plt.cm.ScalarMappable(cmap=cm2, norm=n2)
    fig.colorbar(sm2, ax=ax[1], fraction=0.035, pad=0.01).set_label("km más (+) o menos (−) que hoy")
    for a in ax:
        a.text(-6100, 6300, "1 km", fontsize=8); a.plot([-6100, -5100], [6050, 6050], color="#333", lw=2)
    fig.tight_layout()
    fig.savefig(f"{AQUI}/../figuras/mapa_ganadores.png")
    print("figura: figuras/mapa_ganadores.png")
