"""Contrato público, operación con bloqueo y verificación de la defensa."""

import io
import json
import unittest
from types import SimpleNamespace

import numpy as np

from simulador.motor import api
from simulador.motor.datos import CONFIGURACIONES, TERMINALES, base_parametros, leer_json
from simulador.motor.interprovincial import planificar
from simulador.servidor import WEB, Solicitud


class ConexionEnMemoria:
    def __init__(self, peticion):
        self.entrada = io.BytesIO(peticion)
        self.salida = io.BytesIO()

    def makefile(self, modo, *args):
        return self.entrada

    def sendall(self, bytes_):
        self.salida.write(bytes_)


class SolicitudDePrueba(Solicitud):
    def log_message(self, formato, *args):
        pass


def http(metodo, ruta, cuerpo=None):
    bytes_ = json.dumps(cuerpo).encode() if cuerpo is not None else b""
    request = f"{metodo} {ruta} HTTP/1.0\r\nHost: 127.0.0.1\r\nContent-Length: {len(bytes_)}\r\n\r\n".encode()
    conexion = ConexionEnMemoria(request + bytes_)
    SolicitudDePrueba(conexion, ("127.0.0.1", 0), SimpleNamespace(), directory=str(WEB))
    cabeceras, contenido = conexion.salida.getvalue().split(b"\r\n\r\n", 1)
    codigo = int(cabeceras.split()[1])
    return codigo, cabeceras, json.loads(contenido) if contenido else None


class Contrato(unittest.TestCase):
    def comprobar(self, datos, requeridos):
        self.assertIsInstance(datos, dict)
        for k, tipo in requeridos.items():
            with self.subTest(campo=k):
                self.assertIn(k, datos)
                self.assertIsInstance(datos[k], tipo)
        json.dumps(datos, allow_nan=False)

    def test_salud(self):
        self.comprobar(api.salud(), dict(ok=bool, version=str, simpy=str))
        self.assertTrue(api.salud()["ok"])

    def test_mapa(self):
        r = api.mapa()
        self.comprobar(r, dict(bbox=list, capas=dict, atribucion=str))
        self.assertEqual(r["capas"], leer_json("mapa_datos.json")["layers"])
        self.assertEqual(len(r["bbox"]), 4)
        self.assertTrue(all(len(linea) % 2 == 0 for capa in r["capas"].values() for linea in capa))
        r["bbox"].clear()
        self.assertEqual(len(api.mapa()["bbox"]), 4)

    def test_catalogo(self):
        c = api.catalogo()
        self.comprobar(c, dict(terminales=list, salidas_viales=list, puntos=list, grupos=list,
                               configuraciones=list, eventos=list, politicas_interprovincial=list,
                               parametros=list, zonas=list, geometria=dict, categorias_parametros=list))
        self.assertEqual({x["id"] for x in c["configuraciones"]}, set(CONFIGURACIONES))
        self.assertEqual({x["id"] for x in c["terminales"]}, set(TERMINALES))
        fichas = {v["id"]: v for v in c["parametros"]}
        for k, valores in leer_json("trabajo_final/gemelo/datos.json")["P"].items():
            self.assertEqual([fichas[k][campo] for campo in ("base", "bajo", "alto", "unidad", "estado", "fuente")], valores)
        for ficha in fichas.values():
            self.comprobar(ficha, dict(id=str, nombre=str, unidad=str, paso=(int, float), estado=str,
                                       fuente=str, categoria=str, explicacion=str))
            self.assertTrue(ficha["explicacion"].endswith("."))
        g = c["geometria"]
        self.assertEqual(len(g["rutas_bus"]), 13)
        self.assertEqual(len(g["rutas_terminales"]), 3)
        for t in c["terminales"]:
            self.assertEqual(g["accesos_anden"][t["id"]][-1], t["xy"])
            for s in c["salidas_viales"]:
                ruta = g["rutas_bus"][f"{t['id']}>{s['id']}"]
                self.assertEqual((ruta[0], ruta[-1]), (t["xy"], s["xy"]))
                self.assertGreater(len(ruta), 2)

    def test_simular(self):
        r = api.simular(dict(configuracion="D", replicas=4))
        self.comprobar(r, dict(entrada=dict, kpis=dict, kpis_ic95=dict, referencia=dict, traza=dict,
                               territorial=dict, avisos=list, tiempo_calculo_ms=int))
        numero = (int, float)
        kpis = dict(costo_social_bs_dia=numero, desglose_costo=dict, bus_min_en_calle=numero, bus_min_fila_frontal=numero,
                    bus_min_fuera_fila_frontal=numero, cola_max_calle=numero, salidas_atrasadas_5min=numero,
                    atraso_medio_min=numero, pico_buses_anden=dict, hora_pico=numero, andenes=dict, acceso_medio_km=numero,
                    acceso_p95_km=numero, pct_pierde_mas_1km=numero, pct_gana_mas_1km=numero, capex_pendiente_bs=numero,
                    bus_km_urbanos_dia=numero, co2_kg_dia=numero, pasajeros_dia=numero, salidas_dia=numero,
                    bloqueo=dict, interprovincial=dict)
        self.comprobar(r["kpis"], kpis)
        self.comprobar(r["referencia"], dict(configuracion=str, kpis=dict))
        self.comprobar(r["referencia"]["kpis"], kpis)
        self.comprobar(r["kpis"]["bloqueo"], dict(buses_retenidos=numero, bus_min_retenidos_en_anden=numero,
                                                  pasajeros_varados_max=numero, salidas_reprogramadas=numero,
                                                  salidas_a_reserva=numero))
        self.comprobar(r["kpis"]["interprovincial"], dict(politica=str, salidas=numero, ocupacion_pct=numero,
                                                          espera_media_min=numero, espera_p95_min=numero,
                                                          costo_por_pasajero_bs=numero))
        self.comprobar(r["traza"], dict(inicio=int, fin=int, semilla=int, vehiculos=list, serie=dict, eventos=list))
        self.assertEqual(r["traza"]["inicio"], 300)
        self.assertGreaterEqual(r["traza"]["fin"], 1440)
        self.assertEqual(r["kpis"]["costo_social_bs_dia"], 96607)
        self.assertEqual(r["referencia"]["kpis"]["costo_social_bs_dia"], 111852)
        self.assertEqual(r["referencia"]["kpis"]["pico_buses_anden"]["DEP"], 17)
        self.assertEqual(r["referencia"]["kpis"]["hora_pico"], 1160)
        t = r["traza"]
        self.assertEqual(sum(v["tipo"] == "interdepartamental" for v in t["vehiculos"]), 53)
        self.assertEqual(sum(v["tipo"] == "interprovincial" for v in t["vehiculos"]), 48)
        self.assertTrue(any(v["empresa"] == "Trans Emperador" for v in t["vehiculos"]))
        for v in t["vehiculos"]:
            self.comprobar(v, dict(id=str, tipo=str, grupo=str, destino=str, empresa=str, terminal=str, salida_vial=str,
                                   hora_programada=numero, hora_asignada=numero, llega_terminal=numero,
                                   inicio_anden=numero, anden=int, sale_anden=numero, cruza_salida_vial=numero,
                                   espera_calle_min=numero, en_fila_frontal=bool, pasajeros=int, capacidad=int, estado=str))
            self.assertLessEqual(v["llega_terminal"], v["inicio_anden"])
            self.assertLessEqual(v["inicio_anden"], v["sale_anden"])
            self.assertLessEqual(v["sale_anden"], v["cruza_salida_vial"])
        s = t["serie"]
        self.comprobar(s, dict(t=list, paso=int, en_anden=dict, en_calle=dict, pasajeros_en_terminal=dict))
        for k in ("en_anden", "en_calle", "pasajeros_en_terminal"):
            self.assertEqual(set(s[k]), set(TERMINALES))
            for valores in s[k].values():
                self.assertEqual(len(valores), len(s["t"]))
                self.assertGreaterEqual(min(valores), 0)
        for t, valores in s["en_anden"].items():
            self.assertLessEqual(max(valores), r["entrada"]["andenes"][t])
        self.assertEqual(len(r["territorial"]["delta_km_por_zona"]), len(api.catalogo()["zonas"]))
        self.assertEqual(r["traza"], api.simular(dict(configuracion="D", replicas=1))["traza"])

    def test_montecarlo(self):
        r = api.montecarlo(dict(n=1000, semilla=7, configuraciones=["A0", "D"]))
        self.comprobar(r, dict(n=int, por_config=dict, pct_mejor=dict, nota=str))
        self.assertAlmostEqual(sum(r["pct_mejor"].values()), 100)
        for estad in r["por_config"].values():
            self.comprobar(estad, dict(media=float, p5=float, p50=float, p95=float, histograma=dict))
            h = estad["histograma"]
            self.assertEqual(len(h["bordes"]), len(h["conteos"]) + 1)
            self.assertEqual(sum(h["conteos"]), r["n"])
        fijos = {x["id"]: x["base"] for x in api.catalogo()["parametros"]}
        c = api.montecarlo(dict(n=1, parametros_fijos=fijos, configuraciones=["D"]))
        self.assertEqual(c["pct_mejor"]["D"], 100)
        self.assertEqual(c["por_config"]["D"]["p5"], c["por_config"]["D"]["p95"])

    def test_transicion(self):
        r = api.transicion(dict(crecimiento="alto", desde=2036, hasta=2040))
        self.comprobar(r, dict(anios=list, factor_demanda=list, escenarios_crecimiento=dict, fases=list,
                               disparadores=list, por_anio=list))
        self.assertEqual([f["id"] for f in r["fases"]], [f"F{i}" for i in range(5)])
        for f in r["fases"]:
            self.comprobar(f, dict(id=str, nombre=str, plazo=str, desde_mes=(int, type(None)),
                                   hasta_mes=(int, type(None)), configuracion=str, que_se_hace=str, responsable=str,
                                   costo_bs=int, criterio_avance=str, criterio_reversion=str))
        for d in r["disparadores"]:
            self.comprobar(d, dict(id=str, nombre=str, condicion=str, umbral=(int, float), anio_estimado=dict))
        self.assertEqual(r["disparadores"][0]["anio_estimado"], dict(bajo=None, base=2055, alto=2037))
        self.assertNotIn("T1", r["por_anio"][1]["disparador_cumplido"])
        self.assertIn("T1", r["por_anio"][2]["disparador_cumplido"])
        for a in r["por_anio"]:
            self.comprobar(a, dict(anio=int, factor=float, pico_temporada_vs_andenes=(int, float),
                                   bus_min_en_calle_temporada=dict, disparador_cumplido=list))
        con_obra = api.transicion(dict(hasta=2026, evaluacion_sur_favorable=True,
                                      parametros={"financiamiento_via_sur": 100_000_000}))
        self.assertEqual(con_obra["por_anio"][0]["disparador_cumplido"], ["T2", "T3"])

    def test_verificar_completo(self):
        r = api.verificar({})
        self.comprobar(r, dict(total=int, ok=int, duracion_ms=int, checks=list))
        self.assertEqual(r["total"], len(r["checks"]))
        self.assertEqual(len({c["id"] for c in r["checks"]}), r["total"])
        fallos = [c for c in r["checks"] if not c["ok"]]
        self.assertEqual(fallos, [])
        self.assertEqual(r["total"], r["ok"])
        for c in r["checks"]:
            self.comprobar(c, dict(id=str, grupo=str, nombre=str, fuente=str, tolerancia=(int, float),
                                   unidad=str, ok=bool, nota=str))
            self.assertIn("esperado", c)
            self.assertIn("obtenido", c)
        self.assertEqual(sum(c["id"].startswith("viaje_") for c in r["checks"]), 486)
        rapido = api.verificar({"rapido": "1"})
        self.assertEqual(rapido["total"], rapido["ok"])
        self.assertLess(rapido["total"], r["total"])

    def test_http(self):
        casos = (("GET", "salud", None, "ok"), ("GET", "mapa", None, "capas"),
                 ("GET", "catalogo", None, "parametros"), ("POST", "simular", {"configuracion": "A0", "replicas": 1}, "traza"),
                 ("POST", "montecarlo", {"n": 10}, "por_config"), ("POST", "transicion", {"hasta": 2026}, "fases"),
                 ("GET", "verificar?rapido=1", None, "checks"))
        for metodo, ruta, cuerpo, campo in casos:
            with self.subTest(ruta=ruta):
                estado, cabeceras, respuesta = http(metodo, f"/api/{ruta}", cuerpo)
                self.assertEqual(estado, 200)
                self.assertIn(b"Content-Type: application/json; charset=utf-8", cabeceras)
                self.assertIn(b"Access-Control-Allow-Origin: *", cabeceras)
                self.assertIn(campo, respuesta)
        self.assertEqual(http("OPTIONS", "/api/simular")[0], 204)
        codigo, _, r = http("POST", "/api/simular", {"configuracion": "D", "parametros": {"vot": 200}})
        self.assertEqual(codigo, 400)
        self.assertIn("Valor del tiempo del pasajero", r["error"])
        for entrada in ({"configuracion": "B3"}, {"configuracion": "D", "andenes": {"INT": 2.5}},
                        {"configuracion": "D", "bloqueos": [{"salida_vial": "??", "inicio": 1120, "duracion": 120}]}):
            self.assertEqual(http("POST", "/api/simular", entrada)[0], 400)


class Operacion(unittest.TestCase):
    def test_bloqueo_sur_y_propagacion(self):
        entrada = dict(replicas=15, bloqueos=[dict(salida_vial="S", inicio=1140, duracion=180)])
        hoy = api.simular(entrada | dict(configuracion="A0"))
        propuesta = api.simular(entrada | dict(configuracion="D"))
        a, d = (r["kpis"]["bloqueo"] for r in (hoy, propuesta))
        self.assertGreater(a["buses_retenidos"], 0)
        self.assertGreater(a["bus_min_retenidos_en_anden"], 1000)
        self.assertGreater(a["bus_min_calle_otros_corredores"], 0)
        self.assertGreater(a["salidas_canceladas"], 0)
        self.assertEqual(d["buses_retenidos"], 0)
        self.assertGreater(d["salidas_a_reserva"], 0)
        self.assertLess(d["pasajeros_varados_max"], a["pasajeros_varados_max"])
        self.assertEqual(hoy["kpis"], propuesta["referencia"]["kpis"])
        for r in (hoy, propuesta):
            tipos = {e["tipo"] for e in r["traza"]["eventos"]}
            self.assertTrue({"bloqueo_inicio", "bloqueo_fin", "salida_reprogramada"} <= tipos)
            for v in r["traza"]["vehiculos"]:
                cruza = v["cruza_salida_vial"]
                if v["salida_vial"] == "S" and cruza is not None:
                    self.assertFalse(1140 <= cruza < 1320)
                if v["estado"] == "a_reserva":
                    self.assertEqual((v["terminal"], v["grupo"], v["salida_vial"]), ("NUE", "ID-Sur", "S"))
                    self.assertGreaterEqual(v["inicio_anden"], 1320)
                if v["estado"] == "cancelado":
                    self.assertIsNone(cruza)
        self.assertTrue(any(v["salida_vial"] != "S" and v["espera_calle_min"] > 1 for v in hoy["traza"]["vehiculos"]))

    def test_salida_no_utilizada(self):
        base = dict(configuracion="A0", replicas=3, parametros={"s_ravelo": 0})
        afectado = api.simular(base | dict(bloqueos=[dict(salida_vial="NO", inicio=1140, duracion=180)]))
        normal = api.simular(base)
        for v, original in zip(afectado["traza"]["vehiculos"], normal["traza"]["vehiculos"]):
            if v["tipo"] == "interdepartamental":
                self.assertEqual(v, original)

    def test_politicas_y_capacidad(self):
        base = dict(configuracion="A0", replicas=7)
        rol = api.simular(base | dict(politica_interprovincial="rol_compartido"))
        self.assertEqual(rol["kpis"]["interprovincial"]["salidas"], 28)
        lleno = api.simular(base | dict(politica_interprovincial="por_llenado"))
        self.assertTrue(any("didáctica por llenado" in a for a in lleno["avisos"]))
        p = base_parametros()
        salidas, pendientes = planificar(p, "por_llenado", 1, np.random.default_rng(11))
        self.assertEqual(pendientes, [])
        for t, _, _, _, llegadas in salidas:
            if len(llegadas) == p["asientos"]:
                self.assertEqual(t, llegadas[-1])
            else:
                self.assertAlmostEqual(t, llegadas[0] + p["espera_max_llenado"])
        cerrado = api.simular(base | dict(evento="E5"))
        self.assertEqual(cerrado["kpis"]["andenes_disponibles"]["DEP"], 0)
        self.assertTrue(all(v["terminal"] != "DEP" for v in cerrado["traza"]["vehiculos"]))
        falla = api.simular(dict(configuracion="A1", evento="E6", replicas=1))
        self.assertFalse(falla["entrada"]["despacho"])


if __name__ == "__main__":
    unittest.main()
