"""Arma el gemelo digital: index.html (autónomo, funciona sin internet) y la versión para publicar."""
import json
from pathlib import Path
AQUI = Path(__file__).resolve().parent
plantilla = (AQUI / "plantilla.html").read_text(encoding="utf-8")
resultados = AQUI.parent.parent / "resultados"
fuente = AQUI / "datos.json"
datos = json.loads(fuente.read_text(encoding="utf-8"))
opt = json.loads((resultados / "optimizacion.json").read_text(encoding="utf-8"))
campos = ("base", "bajo", "alto", "unidad", "estado", "fuente")
datos["P"] = {k: [p[campo] for campo in campos] for k, p in opt["parametros"].items()}
datos["puestos_espera_dep"] = json.loads((resultados / "simulacion_andenes.json").read_text())["puestos_espera_dep"]
datos["estres"] = json.loads((resultados / "estres.json").read_text())["escenarios"]
datos["territorial"] = json.loads((resultados / "territorial.json").read_text())
datos["ref"] = {k: v["total"] for k, v in opt["tres_terminales"]["escenarios"].items()}
datos["ref"]["opt"] = opt["tres_terminales"]["top"][0]["total"]
fuente.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
datos = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
modelo = (AQUI / "modelo.js").read_text(encoding="utf-8")
cuerpo = plantilla.replace("__DATOS__", datos).replace("__MODELO__", modelo)
(AQUI / "publicar.html").write_text(cuerpo, encoding="utf-8")
completo = ('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            + cuerpo.replace("<style>", "<style>[hidden]{display:none!important}", 1).replace("</style>", "</style></head><body>", 1) + "</body></html>")
(AQUI / "index.html").write_text(completo, encoding="utf-8")
print("index.html", len(completo) // 1024, "KB")
