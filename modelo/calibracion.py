"""¿Cambia el óptimo si la demanda se calibra con el dato de la ATT (2021)?

La ATT registró 513.500 pasajeros en la Terminal de Sucre en 2021: entre 1.537 y 1.881 por día,
que es 1,21 a 1,48 veces lo que supone el modelo base (1.272). Se corre la búsqueda exhaustiva
con esos factores y con el doble (para un año normal, antes de la pandemia).
Uso: python calibracion.py   → ../resultados/calibracion.json
"""
import json, sys
import numpy as np
sys.argv = ["x"]
import optimizar as o

asig, desp, via = o.configuraciones(False)
base = {k: v[0] for k, v in o.P.items()}
esc = {k: o.escenario(asig, desp, via, *v) for k, v in o.ESCENARIOS.items()}
out = {}
for f in (1.0, 1.21, 1.48, 2.0, 2.5):
    q = dict(base); q["factor_salidas_id"] = f
    t, comp, exc = o.evaluar(q, o.REPARTO_IP, asig, desp, via)
    i = int(np.argmin(t))
    out[str(f)] = {"optimo": o.nombre(asig[i], desp[i], via[i]), "costo_optimo": round(float(t[i])),
                   "usa_caza_y_pesca": bool((asig[i] == 2).any()),
                   "escenarios": {k: round(float(t[j])) for k, j in esc.items()}}
    print(f, out[str(f)]["usa_caza_y_pesca"], out[str(f)]["costo_optimo"], out[str(f)]["optimo"])
json.dump(out, open(f"{o.AQUI}/../resultados/calibracion.json", "w"), ensure_ascii=False, indent=1)
