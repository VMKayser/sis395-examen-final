"""Figuras de los modelos nuevos (estrés, interprovincial, demanda, Pareto, multicriterio, presupuesto).

Paleta categórica en orden fijo (azul, naranja, aqua, amarillo, magenta, verde, violeta, rojo);
la línea base (situación actual) va en gris. Un solo eje por gráfico.
Uso: python graficos2.py   → ../figuras/*.png
"""
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = sys.path[0]
FIG = f"{AQUI}/../figuras"
R = lambda f: json.load(open(f"{AQUI}/../resultados/{f}"))
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GRIS, TXT, TXT2 = "#9a9a9a", "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
                     "axes.titleweight": "bold", "axes.titlesize": 11, "axes.titlelocation": "left",
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.8})


def guardar(fig, nombre):
    fig.savefig(f"{FIG}/{nombre}", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("figura:", nombre)


# ------------------------------------------------------------------ 1. estrés (dot plot, escala log)
E = R("estres.json")["escenarios"]
COL = {"AS-IS": GRIS, "A1": CAT[1], "Propuesta (complejo": CAT[0], "Propuesta +": CAT[2],
       "AS-IS (sin plan": GRIS, "Propuesta (plan": CAT[0], "A1 sin sistema": GRIS, "Propuesta sin sistema": CAT[0]}


def color(cfg):
    for k in sorted(COL, key=len, reverse=True):
        if cfg.startswith(k):
            return COL[k]
    return TXT


fig, ax = plt.subplots(figsize=(9.6, 5.4))
filas = []
y = 0
marcas = {GRIS: "o", CAT[1]: "s", CAT[0]: "D", CAT[2]: "^"}
for e in E[::-1]:
    for cfg, v in e["configuraciones"].items():
        x = max(v["bus_min_en_calle"], 0.5)
        ax.scatter(x, y, s=70, color=color(cfg), marker=marcas[color(cfg)], edgecolor="white", lw=1.2, zorder=3)
        if cfg.startswith(("AS-IS", "A1 sin")) or "Propuesta" in cfg and "+" not in cfg:
            ax.annotate(f"{v['bus_min_en_calle']:,.0f}".replace(",", "."), (x, y), xytext=(0, 7), textcoords="offset points",
                        ha="center", fontsize=7.5, color=TXT2)
    filas.append(e["escenario"])
    ax.axhline(y, color="#eeeeee", lw=0.8, zorder=1)
    y += 1
ax.set_xscale("log")
ax.set_xlim(0.35, 6000)
ax.set_yticks(range(len(filas)), [f.replace(", retorno", ",\nretorno").replace(" de la ruta", "\nde la ruta").replace(" no disponible", "\nno disponible") for f in filas], fontsize=8.5)
ax.set_xlabel("Bus-minutos de espera fuera de andén por día (escala logarítmica)")
ax.set_title("Espera de buses fuera de andén bajo seis escenarios")
from matplotlib.lines import Line2D
h = [Line2D([], [], marker="o", ls="", color=GRIS, ms=8, label="Situación actual / sin despacho"),
     Line2D([], [], marker="s", ls="", color=CAT[1], ms=8, label="A1: despacho con 12 andenes"),
     Line2D([], [], marker="D", ls="", color=CAT[0], ms=8, label="Propuesta: complejo noreste + despacho"),
     Line2D([], [], marker="^", ls="", color=CAT[2], ms=8, label="Propuesta + reserva Caza y Pesca")]
ax.legend(handles=h, fontsize=8, loc="upper center", bbox_to_anchor=(0.45, -0.13), ncol=2, frameon=False)
ax.grid(axis="x")
guardar(fig, "estres.png")

# ------------------------------------------------------------------ 2. interprovincial: frontera
I = R("interprovincial.json")["total"]
fig, ax = plt.subplots(figsize=(8.6, 4.6))
pts = list(I.items())
rol = [(k, v) for k, v in pts if k.startswith("Rol")]
ax.plot([v["salidas_dia"] for _, v in rol], [v["espera_media_min"] for _, v in rol], color=CAT[0], lw=2, zorder=2)
for k, v in pts:
    c = GRIS if k == "AS-IS" else (CAT[1] if k.startswith("Solo") else CAT[0])
    ax.scatter(v["salidas_dia"], v["espera_media_min"], s=80, color=c, edgecolor="white", lw=1.5, zorder=3)
    nom = "Hoy" if k == "AS-IS" else ("Solo publicar\nlos horarios" if k.startswith("Solo") else k.split("meta ")[1] + " de ocupación")
    txt = f"{nom}\n{v['salidas_dia']:.0f} salidas · Bs {v['costo_dia_Bs']/1000:.0f} mil/día"
    off = (10, 4) if k == "AS-IS" else ((-12, -8) if k.startswith("Solo") else (8, 6))
    ha = "right" if k.startswith("Solo") else "left"
    ax.annotate(txt, (v["salidas_dia"], v["espera_media_min"]), xytext=off, textcoords="offset points", fontsize=7.5,
                ha=ha, color=TXT)
ax.set_xlabel("Salidas interprovinciales por día (todas las rutas)")
ax.set_ylabel("Espera media del pasajero en la terminal (min)")
ax.set_xlim(16, 56); ax.set_ylim(18, 45)
ax.grid(True)
ax.set_title("Rol compartido: menos salidas, igual o menos espera (simulación didáctica)")
guardar(fig, "interprovincial.png")

# ------------------------------------------------------------------ 3. demanda
Dm = R("demanda.json")
nac = {2014: 12_829_742, 2015: 12_948_955, 2016: 14_658_452, 2017: 13_838_760, 2018: 12_503_507, 2019: 11_547_452,
       2020: 5_016_953, 2021: 6_573_148}
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1, 1.25]})
a = ax[0]
xs = list(nac)
a.bar(xs, [nac[x] / 1e6 for x in xs], color=[CAT[0] if x < 2020 else "#b6d5f8" for x in xs], width=0.66)
for x in xs:
    a.text(x, nac[x] / 1e6 + 0.2, f"{nac[x]/1e6:.1f}".replace(".", ","), ha="center", fontsize=7.5, color=TXT2)
a.set_ylabel("Millones de pasajeros")
a.set_title("a) Pasajeros en terminales de Bolivia (ATT)")
a.text(2020.5, 9.2, "2020-2021:\npandemia\n(2021 a nov.)", ha="center", fontsize=7.5, color=TXT2)
a.set_xticks(xs, [str(x) for x in xs], fontsize=8)
b = ax[1]
anios = np.arange(2026, 2047)
cols = {"Bajo": CAT[1], "Base": CAT[0], "Alto": CAT[2]}
for k, g in Dm["escenarios_crecimiento"].items():
    nom = k.split(" ")[0]
    yv = 100 * (1 + g / 100) ** (anios - 2026)
    b.plot(anios, yv, color=cols[nom], lw=2)
    b.text(2046.4, yv[-1], f"{nom} ({g:+.1f} %/año)".replace(".", ","), va="center", fontsize=8, color=TXT)
etiquetas = ("Departamental", "Complejo noreste", "Con Caza y Pesca")
for etiqueta, (cfg, factor) in zip(etiquetas, Dm["factor_saturacion"].items()):
    if factor is None:
        continue
    nivel = 100 * factor / 2  # aproximación para temporada alta
    b.axhline(nivel, color=TXT2, lw=1, ls="--")
    b.text(2026.2, nivel + 2.5, f"{etiqueta} en temporada: {nivel:.0f}", fontsize=7.5, color=TXT2)
b.set_xlim(2026, 2046); b.set_ylim(55, 200)
b.set_xticks(range(2026, 2047, 4))
b.set_ylabel("Índice de demanda (2026 = 100)")
b.set_title("b) Demanda futura y umbrales de saturación")
b.grid(axis="y")
fig.tight_layout()
guardar(fig, "demanda.png")

# ------------------------------------------------------------------ 4. Pareto
fig, ax = plt.subplots(1, 2, figsize=(11, 4.3))
rec = [("Viaje", 26), ("Boletos", 24), ("Atención al usuario", 23), ("Encomienda", 17), ("Equipaje", 7),
       ("Condiciones\ndel vehículo", 2), ("Servicio de\nterminal", 0), ("Carga", 0)]
opt = R("optimizacion.json")["tres_terminales"]["escenarios"]["A0 Situación actual"]
cos = [("Acceso de\npasajeros", opt["acceso"]), ("Capacidad de\nembarque faltante", opt["andenes"]),
       ("Recorrido urbano\nde buses", opt["operacion"]), ("Externalidad\nurbana", opt["externalidad"]),
       ("Costos fijos", opt["fijos"]), ("Transbordos", opt["transbordos"])]
cos.sort(key=lambda item: item[1], reverse=True)
for a, datos, tit, xl in ((ax[0], rec, "a) Reclamos al transporte terrestre por tipo (ATT, 2021)", "% de los reclamos"),
                          (ax[1], [(n, 100 * v / sum(x for _, x in cos)) for n, v in cos],
                           "b) Costo social de hoy por componente (modelo)", "% del costo social diario")):
    n = [d[0] for d in datos]; v = np.array([d[1] for d in datos], float)
    acum = np.cumsum(v) / v.sum() * 100
    x = np.arange(len(n))
    a.bar(x, v, color=[CAT[0] if c <= 80.5 or i == 0 else "#b6d5f8" for i, c in enumerate(np.r_[0, acum[:-1]])], width=0.66)
    a.plot(x, acum, color=CAT[1], marker="o", ms=5, lw=1.8)
    a.axhline(80, color=TXT2, lw=0.8, ls="--")
    a.text(len(n) - 0.6, 82, "80 %", fontsize=7.5, color=TXT2, ha="right")
    for i, (vi, ci) in enumerate(zip(v, acum)):
        if vi >= 10:
            a.text(i, vi / 2, f"{vi:.0f} %", ha="center", va="center", fontsize=8, color="white", weight="bold")
        else:
            a.text(i, vi + 1.5, f"{vi:.0f} %", ha="center", fontsize=7.5, color=TXT2)
    a.set_xticks(x, [t.replace("\n", " ") for t in n], fontsize=7.5, rotation=35, ha="right")
    a.set_ylim(0, 105); a.set_ylabel(xl)
    a.set_title(tit, fontsize=10)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=CAT[0], label="Causas vitales (hasta el 80 % acumulado)"),
                    Patch(color="#b6d5f8", label="Resto"), Line2D([], [], color=CAT[1], marker="o", label="% acumulado")],
           loc="lower center", ncol=3, fontsize=8, frameon=False, bbox_to_anchor=(0.5, -0.04))
fig.tight_layout(rect=(0, 0.05, 1, 1))
guardar(fig, "pareto.png")

# ------------------------------------------------------------------ 5. multicriterio
M = R("multicriterio.json")
crit, w = M["criterios"], np.array(M["pesos"])
alts = ["D", "A", "B2", "C1", "C2", "B1"]
nombres = {"A": "A Continuidad optimizada", "B1": "B1 Interdep. a Caza y Pesca", "B2": "B2 Interprov. a Caza y Pesca",
           "C1": "C1 Red por corredores", "C2": "C2 Corredores + vía directa", "D": "D Propuesta: una terminal\nen tres edificios"}
fig, ax = plt.subplots(figsize=(9.6, 4.6))
for i, a in enumerate(alts[::-1]):
    x = 0
    for j, c in enumerate(crit):
        v = w[j] * M["puntajes"][c][a]
        ax.barh(i, v, left=x, color=CAT[j], height=0.62, edgecolor="white", lw=1.5, label=c if i == 0 else None)
        x += v
    ax.text(x + 0.08, i, f"{M['total'][a]:.2f}".replace(".", ","), va="center", fontsize=9, color=TXT, weight="bold" if a == "D" else None)
ax.set_yticks(range(len(alts)), [nombres[a] for a in alts[::-1]], fontsize=8.5)
ax.set_xlim(0, 10); ax.set_xlabel("Puntaje ponderado (0 a 10)")
ax.set_title(f"Matriz multicriterio con pesos AHP (RC = {M['RC']:.3f})".replace(".", ","))
ax.legend(fontsize=7.5, ncol=4, loc="upper center", bbox_to_anchor=(0.42, -0.14), frameon=False)
guardar(fig, "multicriterio.png")

# ------------------------------------------------------------------ 6. presupuesto
C = R("capex_opex.json")["alternativas"]
orden = ["A0 Situación actual", "A Continuidad optimizada", "D Propuesta: una terminal en tres edificios",
         "B1 Interdepartamental a Caza y Pesca", "B2 Interprovincial a Caza y Pesca", "C1 Red por corredores",
         "C2 Red por corredores + vía directa"]
fig, ax = plt.subplots(figsize=(9.6, 4.2))
yy = np.arange(len(orden))[::-1]
for y, k in zip(yy, orden):
    v = C[k]
    ax.barh(y + 0.18, v["capex"] / 1e6, height=0.34, color=CAT[0], label="Inversión (CAPEX)" if k == orden[0] else None)
    ax.barh(y - 0.18, v["van_10_anios"] / 1e6, height=0.34, color=CAT[1], label="CAPEX + OPEX de 10 años (VAN 6 %)" if k == orden[0] else None)
    ax.text(max(v["capex"] / 1e6, 0.1) * 1.08, y + 0.18, (f"{v['capex']/1e6:.1f} M".replace(".", ",") if v["capex"] else "sin inversión"), va="center", fontsize=7.5, color=TXT2)
    ax.text(v["van_10_anios"] / 1e6 * 1.08, y - 0.18, f"{v['van_10_anios']/1e6:.1f} M".replace(".", ","), va="center", fontsize=7.5, color=TXT2)
ax.set_xscale("log"); ax.set_xlim(0.1, 600)
ax.set_yticks(yy, [k.replace(": una terminal", ":\nuna terminal") for k in orden], fontsize=8.5)
ax.set_xlabel("Millones de Bs de 2026 (escala logarítmica; sin los Bs 174 M ya gastados)")
ax.set_title("La propuesta invierte 13 veces menos que trasladar el interdepartamental")
ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.4, -0.16), ncol=2, frameon=False)
ax.grid(axis="x")
guardar(fig, "presupuesto.png")

# ------------------------------------------------------------------ 7. cronograma (Gantt)
tareas = [  # (fase, tarea, inicio_mes, fin_mes, color)
    ("F0", "Firmar el convenio y crear la Mesa", 0, 2, CAT[6]), ("F0", "Trabajo de campo: conteos y encuesta", 0, 3, CAT[6]),
    ("F1", "Desarrollar la plataforma (registro, turnos, información)", 2, 6, CAT[0]),
    ("F1", "Piloto de despacho en la departamental", 6, 9, CAT[0]), ("F1", "Ordenar la Av. Ostria Gutiérrez", 4, 8, CAT[0]),
    ("F2", "Conexión peatonal y andenes compartidos", 9, 15, CAT[2]), ("F2", "Adaptadores de 3 operadores + RutaStar", 9, 13, CAT[2]),
    ("F2", "Rol interprovincial compartido (piloto por destino)", 12, 18, CAT[2]),
    ("F3", "Caza y Pesca en reserva activa", 12, 24, CAT[3]), ("F3", "Datos abiertos (GTFS) y planilla digital ATT", 15, 24, CAT[3]),
]
hitos = [(3, "Convenio firmado"), (9, "Piloto aceptado"), (18, "Complejo integrado"), (24, "Reserva lista")]
fig, ax = plt.subplots(figsize=(10, 4.6))
for i, (f, t, a, b, c) in enumerate(tareas[::-1]):
    ax.barh(i, b - a, left=a, color=c, height=0.6)
    ax.text(-0.3, i, f"{f}  {t}", ha="right", va="center", fontsize=8.5, color=TXT)
for m, t in hitos:
    ax.axvline(m, color=TXT2, lw=0.8, ls="--")
    ax.text(m, len(tareas) - 0.2, f"◆ {t}", ha="center", fontsize=8, color=TXT)
ax.set_yticks([]); ax.set_xlim(0, 24.5); ax.set_ylim(-0.7, len(tareas) + 0.4)
ax.set_xticks(range(0, 25, 3)); ax.set_xlabel("Meses desde el inicio")
ax.set_title("Cronograma de las fases F0 a F3 (F4 solo se activa por disparadores)")
ax.spines["left"].set_visible(False)
ax.grid(axis="x")
guardar(fig, "cronograma.png")
