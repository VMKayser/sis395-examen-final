"""Mapa estático del sistema (Parte I): terminales, paradas informales, salidas de carretera y recorridos.
Datos: © colaboradores de OpenStreetMap (ODbL), procesados en mapa_scripts/procesar.py.
Uso: python mapa_sistema.py → ../figuras/mapa_sistema.png"""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = sys.path[0]
M = json.load(open(f"{AQUI}/../mapa_datos.json"))
L, P = M["layers"], M["pts"]
fig, ax = plt.subplots(figsize=(10, 10.5), dpi=170)
for capa, col, lw in (("que", "#c6dcec", 0.5), ("rio", "#9cc1dd", 1.0), ("loc", "#e6e4df", 0.3), ("ter", "#c2beb5", 0.6),
                      ("sec", "#b3aea4", 0.8), ("pri", "#8f8a80", 1.1), ("tru", "#4a4640", 1.7)):
    for ln in L[capa]:
        ax.plot(ln[0::2], ln[1::2], color=col, lw=lw, solid_capstyle="round", zorder=1)
cam = M["caminos"]
for k, col, lab in (("plaza-nueva", "#b3261e", "Plaza → Caza y Pesca: 4,6 km por calle"),
                    ("plaza-departamental", "#1f4fa3", "Plaza → departamental: 1,8 km")):
    if k in cam:
        c = cam[k]; ax.plot(c[0::2], c[1::2], color=col, lw=2.6, alpha=.85, zorder=3, label=lab)
for k in cam:
    if k.startswith("departamental-nueva") or k == "departamental-nueva":
        c = cam[k]; ax.plot(c[0::2], c[1::2], color="#b07800", lw=2.6, ls="--", zorder=3, label="Departamental → Caza y Pesca: 6,2 km")
def punto(k, nom, c, m="s", s=150, dx=10, dy=0, ha="left"):
    x, y = P[k]
    ax.scatter([x], [y], s=s, marker=m, color=c, edgecolor="white", lw=1.6, zorder=6)
    ax.annotate(nom, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=9.5, weight="bold", color=c, ha=ha, va="center",
                zorder=7, bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=.85))
punto("departamental", "Terminal departamental (1976)", "#1f4fa3", dx=12, dy=-10)
punto("interprovincial", "Terminal interprovincial (2019)", "#1f4fa3", dx=12, dy=8)
punto("nueva", "Terminal Caza y Pesca (en obra)", "#b3261e", dx=12)
punto("tarabuco_parada", "Parada a Tarabuco", "#5a6170", m="o", s=70, dx=10)
punto("potolo1", "Trufis a Potolo", "#5a6170", m="o", s=70, dx=-10, ha="right")
punto("potolo2", "", "#5a6170", m="o", s=70)
punto("plaza", "Plaza 25 de Mayo", "#111", m="*", s=160, dx=-10, ha="right")
for k, nom in (("churuquella", "cerro Churuquella"), ("lajastambo", "Lajastambo (crece)"), ("azari", "Azari (crece)"),
               ("aeropuerto_jza", "ex aeropuerto (propuesta D-3)")):
    x, y = P[k]; ax.text(x, y, nom, fontsize=8.5, style="italic", color="#444", ha="center", zorder=5)
NOM = {"RN5: Sucre-Puente Mendez": "RN5 sur → Potosí, Tarija, Oruro", "Doble Vía Sucre-Yamparáez": "Doble vía → Yamparáez, Tarabuco",
       "RN6: Sucre-Oruro": "RN6 → Ravelo, Oruro, La Paz", "RN5: Sucre-Puente Sacramento": "RN5 norte → Aiquile, Cochabamba, Santa Cruz",
       "RN6: Sucre-Tarabuco": None, "RN6: Sucre-Ravelo": None}
for k, (x, y) in M["salidas"].items():
    if NOM.get(k):
        ax.scatter([x], [y], s=90, marker="^", color="#0f8a7a", zorder=6)
        ax.annotate(NOM[k], (x, y), xytext=(0, -16 if y > 0 else 12), textcoords="offset points", fontsize=8.5, ha="center",
                    color="#0f8a7a", weight="bold", zorder=7, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=.85))
ax.set_xlim(-7200, 6200); ax.set_ylim(6600, -6200); ax.set_aspect("equal"); ax.axis("off")
ax.plot([-7000, -6000], [6350, 6350], color="#333", lw=2.5); ax.text(-7000, 6250, "1 km", fontsize=8.5)
ax.legend(loc="upper right", fontsize=8.5, frameon=True, framealpha=.92)
fig.tight_layout(); fig.savefig(f"{AQUI}/../figuras/mapa_sistema.png", bbox_inches="tight")
print("figura: mapa_sistema.png")
