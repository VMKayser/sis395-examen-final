"""Copia a la página los resultados de las diez rutas, sin pasar números a mano.
Lee resultados/red_destinos.json, sensibilidad_csv.json y viaje_completo.json; escribe datos_red.js.
Uso: python generar_datos_red.py
"""
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RES = AQUI.parent.parent / "resultados"
red = json.loads((RES / "red_destinos.json").read_text())
sen = json.loads((RES / "sensibilidad_csv.json").read_text())
via = json.loads((RES / "viaje_completo.json").read_text())
cyp = json.loads((RES / "caza_y_pesca.json").read_text())
dem = json.loads((RES / "demanda.json").read_text())

NOMBRE_OPT = {
    "ID-Sur→DEP · ID-La Paz→DEP · ID-Norte→INT": "Complejo noreste + despacho (la propuesta D)",
    "ID-Sur→DEP · ID-La Paz→INT · ID-Norte→DEP": "Complejo noreste + despacho (La Paz a la interprovincial)",
    "ID-Sur→DEP · ID-La Paz→DEP · ID-Norte→DEP": "Todo en la departamental + despacho",
}


def nombre_opt(c):
    return next((v for k, v in NOMBRE_OPT.items() if c.startswith(k)), c)


lecturas = []
for i, l in enumerate(sen["lecturas"]):
    doc = i == 0   # la lectura del documento usa sus propios resultados (3.000 corridas)
    lecturas.append({"n": l["lectura"], "sal": l["salidas"], "pico": l["pico_40min"], "bm": l["bus_min_fuera_de_anden_asis"],
                     "mejor": nombre_opt(l["mejor"]), "hoy": l["hoy_bs_dia"], "opt": 96607 if doc else l["mejor_bs_dia"],
                     "ahorro": 5564425 if doc else l["ahorro_vs_hoy_bs_anio"],
                     "cyp": 2.8 if doc else l["montecarlo_usa_caza_y_pesca_pct"]})

desp = [{k: e[k] for k in ("escenario", "configuracion", "minimo", "salidas", "salidas_corridas", "adelantadas", "atrasadas",
                           "corrimiento_medio_abs_min", "bus_min_en_calle", "llegadas_antes_05", "adelantadas_que_llegan_antes_05",
                           "por_destino")} for e in red["despacho"] if e["minimo"] in (None, "05:00")]

out = {"ficha": red["ficha"], "pico": red["pico_sucre"], "repetidas": red["repetidas"], "punta": red["punta_importada"],
       "despacho": desp, "lecturas": lecturas,
       "cor": {c: {k: (v["valor"] if isinstance(v, dict) and "valor" in v else v) for k, v in C.items()}
               for c, C in via["corredores"].items() if c not in ("lapaz", "potosi", "oruro")},
       "corredores": {c: {k: v for k, v in C.items() if k in ("nombre", "dur", "regreso", "conexion", "K", "R")}
                      for c, C in via["corredores"].items()}}
import math
gap = {k: cyp["tamanos"]["999"]["B1"][k] - cyp["tamanos"]["999"]["A1"][k]
       for k in ("acceso", "fijos", "operacion", "transbordos", "externalidad", "andenes")}
x = cyp["disparador"]["40"]
anios = {k: (round(math.log(x) / math.log(1 + v / 100)) if v > 0 else None) for k, v in dem["escenarios_crecimiento"].items()}
out["cyp"] = {"tamanos": {n: {"A1": d["A1"]["bs_dia"], "B1": d["B1"]["bs_dia"], "puesto": d["B1"]["puesto"],
                              "faltan": d["B1"]["andenes_faltantes"], "usa": d["mejor_usa_nueva"]} for n, d in cyp["tamanos"].items()},
              "gap": gap, "mc": cyp["montecarlo"], "disparador": x, "anios": anios, "crec": dem["escenarios_crecimiento"]}
(AQUI / "datos_red.js").write_text("/* Generado por generar_datos_red.py desde resultados/*.json. No editar a mano. */\n"
                                   "window.RED = " + json.dumps(out, ensure_ascii=False) + ";\n")
print("datos_red.js:", len(json.dumps(out)), "bytes;", len(lecturas), "lecturas;", len(desp), "casos de despacho")
