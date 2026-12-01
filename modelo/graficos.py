"""Figuras del modelo de eficiencia para el documento (PNG en ../figuras)."""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = sys.path[0]
opt = json.load(open(f"{AQUI}/../resultados/optimizacion.json"))["tres_terminales"]
sim = json.load(open(f"{AQUI}/../resultados/simulacion_andenes.json"))
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# 1. Costo diario por escenario, apilado por componente
esc = dict(opt["escenarios"])
esc = {"Óptimo: complejo noreste integrado": opt["top"][0], **esc}
orden = ["A0 Situación actual", "A1 Continuidad optimizada (A0 + despacho coordinado)", "Óptimo: complejo noreste integrado",
         "B1 Diseño original: interdepartamental a la nueva", "B2 Propuesta Brigada: interprovincial a la nueva",
         "C1 Red por corredores (sur y este a la nueva)", "C2 Red por corredores + vía directa al sur"]
comp = [("acceso", "Acceso de pasajeros", "#2453a6"), ("operacion", "Recorrido urbano de buses", "#6b7c93"),
        ("externalidad", "Externalidad urbana", "#a9b4c2"), ("transbordos", "Transbordos", "#e0b04a"),
        ("fijos", "Costos fijos y CAPEX pendiente", "#c8371e"), ("sistema", "Sistema de despacho", "#2f8f5b"),
        ("andenes", "Capacidad de embarque faltante", "#111111")]
fig, ax = plt.subplots(figsize=(9, 5.4))
for i, k in enumerate(orden[::-1]):
    x = 0
    for c, lab, col in comp:
        v = esc[k][c] / 1000
        ax.barh(i, v, left=x, color=col, label=lab if i == 0 else None, height=0.62)
        x += v
    ax.text(x + 1, i, f"{esc[k]['total']/1000:.0f} mil", va="center", fontsize=9)
ax.set_yticks(range(len(orden)), [k.split(" (")[0].replace(": interdepartamental", ":\ninterdepartamental").replace(": interprovincial", ":\ninterprovincial") for k in orden[::-1]], fontsize=8.5)
ax.set_xlabel("Costo social generalizado (miles de Bs por día, parámetros base)")
ax.set_title("La terminal nueva no mejora la eficiencia con los datos actuales", loc="left", fontsize=11, fontweight="bold")
ax.legend(fontsize=7.5, ncol=4, loc="upper center", bbox_to_anchor=(0.38, -0.13), frameon=False)
fig.tight_layout(); fig.savefig(f"{AQUI}/../figuras/costos_escenarios.png", dpi=180)

# 2. Ocupación de andenes en la tarde
c = sim["curva_ocupacion"]
h = [(c["minuto_inicio"] + i) / 60 for i in range(len(c["as_is"]))]
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.fill_between(h, c["as_is"], step="post", color="#c8371e", alpha=.25, label="Situación actual (bus llega 40 min antes)")
ax.step(h, c["as_is"], where="post", color="#c8371e", lw=1.2)
ax.step(h, c["con_despacho"], where="post", color="#2453a6", lw=2, label="Con despacho coordinado (llamado a andén 25 min antes)")
oficiales, espera = sim["andenes_oficiales_dep"], sim["puestos_espera_dep"]
ax.axhline(oficiales, color="#111", ls="--", lw=1)
ax.text(14.05, oficiales - 0.85, f"{oficiales} andenes oficiales", fontsize=8.5)
ax.fill_between(h, oficiales, [min(oficiales + espera, v) for v in c["as_is"]],
                where=[v > oficiales for v in c["as_is"]], step="post", color="#d8a03d", alpha=.8,
                label=f"Espera en la fila frontal ({espera} puestos)")
ax.fill_between(h, oficiales + espera, c["as_is"], where=[v > oficiales + espera for v in c["as_is"]],
                step="post", color="#c8371e", alpha=.7, label="Demanda que desborda la fila")
ax.set_xlim(14, 23); ax.set_xticks(range(14, 24), [f"{x}:00" for x in range(14, 24)])
ax.set_ylabel("Buses que requieren espacio a la vez")
ax.set_title(f"En la punta se estiman {max(c['as_is'])} buses para {oficiales} andenes oficiales", loc="left", fontsize=11, fontweight="bold")
ax.legend(fontsize=8, frameon=False, loc="upper left", ncol=2)
ax.set_ylim(0, 20)
ax.set_yticks([0, 4, 8, 12, 16, 20])
fig.tight_layout(); fig.savefig(f"{AQUI}/../figuras/ocupacion_andenes.png", dpi=180)

# 3. Incertidumbre Monte Carlo
mc = opt["montecarlo"]["escenarios"]
ks = orden[:2] + orden[3:]
fig, ax = plt.subplots(figsize=(9, 3.4))
for i, k in enumerate(ks[::-1]):
    v = mc[k]
    ax.plot([v["p10"] / 1000, v["p90"] / 1000], [i, i], color="#6b7c93", lw=3, solid_capstyle="round")
    ax.plot(v["medio"] / 1000, i, "o", color="#c8371e" if "nueva" in k or "C" == k[0] else "#2453a6", ms=8)
ax.set_yticks(range(len(ks)), [k.split(" (")[0].split(":")[0] for k in ks[::-1]])
ax.set_xlabel(f"Costo diario (miles de Bs): media y rango P10–P90 en {opt['montecarlo']['corridas']} corridas")
pct_nueva = str(opt["montecarlo"]["pct_optimo_usa_nueva"]).replace(".", ",")
ax.set_title(f"Caza y Pesca aparece en el {pct_nueva} % de los óptimos",
             loc="left", fontsize=11, fontweight="bold")
fig.tight_layout(); fig.savefig(f"{AQUI}/../figuras/montecarlo.png", dpi=180)
print("ok")
