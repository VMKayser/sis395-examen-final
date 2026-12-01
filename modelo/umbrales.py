"""Disparadores: ¿desde qué valor de cada supuesto el óptimo empieza a usar la terminal nueva?"""
"""Cada barrido termina en el valor MÁS favorable a la terminal nueva; si nunca entra, se informa
cuántos Bs/día le faltan en ese extremo."""
import json, sys
import numpy as np
sys.argv = ["x"]
import optimizar as o

asig, desp, via = o.configuraciones(False)
base = {k: v[0] for k, v in o.P.items()}
usa = (asig == 2).any(1)
out = {}
for k, valores in {"factor_salidas_id": np.arange(1.0, 4.01, 0.1), "externalidad": np.arange(0, 61, 2),
                   "andenes_int": np.arange(2, 13, 1), "opex_nue": np.arange(12000, -1, -1000),
                   "capex_accesos": np.arange(56e6, -1, -4e6), "vot": np.arange(28, 0.9, -1.0)}.items():
    fila = None
    for x in valores:
        q = dict(base); q[k] = float(x)
        t, _, _ = o.evaluar(q, o.REPARTO_IP, asig, desp, via)
        i = int(np.argmin(t)); gap = float(t[~usa].min() - t[usa].min())
        if usa[i]:
            fila = {"desde": round(float(x), 2), "config": o.nombre(asig[i], desp[i], via[i])}
            break
    out[k] = fila or {"desde": None, "brecha_al_maximo_Bs_dia": round(-gap)}
    print(k, out[k])
json.dump(out, open(f"{o.AQUI}/../resultados/umbrales.json", "w"), ensure_ascii=False, indent=1)
