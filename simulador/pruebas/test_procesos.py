"""Diagramas, traza, comparabilidad y contrato de la simulación BPMN."""

import unittest
from time import perf_counter
from xml.etree import ElementTree as ET

import numpy as np

from simulador.motor import api, bpmn_lector, interprovincial
from simulador.motor.datos import PARAMETROS_PROCESOS, RAIZ, base_parametros, leer_json
from simulador.motor.procesos import BLOQUEO_SUR, CONTINGENCIAS, PARES, plan_del_dia
from simulador.motor.procesos_metricas import Sorteos
from simulador.pruebas.test_contrato import http


class Procesos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pares = {p["id"]: p for p in api.procesos()["pares"]}
        cls.resultados = {}
        for par in PARES:
            pedido = dict(par=par, evento="E1", semilla=11)
            if par == "contingencias":
                pedido["contingencia"] = "bloqueo"
            cls.resultados[par] = api.simular_procesos(pedido)

    def test_geometria_completa(self):
        ids = set()
        ns = bpmn_lector.NS
        descartados = {"laneSet", "sequenceFlow", "textAnnotation", "association"}
        for par in self.pares.values():
            for lado in ("as_is", "to_be"):
                ficha = par[lado]
                id_, di = ficha["id"], ficha["diagrama"]
                if di is None:
                    self.assertIsNone(id_)
                    continue
                ids.add(id_)
                ruta, = (RAIZ / "trabajo_final/procesos").glob(f"{id_[1:]}_*.bpmn")
                raiz = ET.parse(ruta).getroot()
                nodos = {n.attrib["id"] for p in raiz.findall("b:process", ns) for n in p
                         if n.tag.split("}")[-1] not in descartados}
                self.assertEqual({n["id"] for n in di["nodos"]}, nodos)
                self.assertEqual({p["id"] for p in di["pools"]},
                                 {p.attrib["id"] for p in raiz.findall(".//b:participant", ns)})
                self.assertEqual({c["id"] for p in di["pools"] for c in p["carriles"]},
                                 {c.attrib["id"] for c in raiz.findall(".//b:lane", ns)})
                self.assertEqual({n["id"]: n["texto"] for n in di["notas"]},
                                 {n.attrib["id"]: n.findtext("b:text", namespaces=ns)
                                  for n in raiz.findall(".//b:textAnnotation", ns)})
                formas = {s.attrib["bpmnElement"]: s.find("dc:Bounds", ns)
                          for s in raiz.findall(".//bd:BPMNShape", ns)}
                aristas = {arista.attrib["bpmnElement"]: arista.findall("di:waypoint", ns)
                           for arista in raiz.findall(".//bd:BPMNEdge", ns)}
                for n in di["nodos"]:
                    a = formas[n["id"]].attrib
                    self.assertEqual([n[k] for k in ("x", "y", "w", "h")],
                                     [float(a[k]) for k in ("x", "y", "width", "height")])
                    if n["tipo"] in {"tarea", "usuario", "servicio", "envio", "recepcion", "tiempo"}:
                        self.assertIn(n["clase"], ("valor", "control", "espera"))
                for campo, tipo in (("flujos", "sequenceFlow"), ("mensajes", "messageFlow")):
                    flujos = {f.attrib["id"]: (f.attrib["sourceRef"], f.attrib["targetRef"])
                              for f in raiz.findall(f".//b:{tipo}", ns)}
                    self.assertEqual({f["id"]: (f["de"], f["a"]) for f in di[campo]}, flujos)
                    for f in di[campo]:
                        self.assertEqual(f["puntos"], [[float(p.attrib[k]) for k in ("x", "y")]
                                                       for p in aristas[f["id"]]])
        self.assertEqual(ids, {"P10", "P11", "P12", "P20", "P21", "P22", "P23"})

    def test_traza_consistente(self):
        for par, r in self.resultados.items():
            for lado in ("as_is", "to_be"):
                with self.subTest(par=par, lado=lado):
                    diagrama = self.pares[par][lado]["diagrama"]
                    traza = r[lado]["traza"]
                    self.assertLessEqual(len(traza["casos"]), 600)
                    if diagrama is None:
                        self.assertEqual(traza["casos"], [])
                        continue
                    nodos = {n["id"]: n for n in diagrama["nodos"]}
                    flujos = {f["id"]: (f["de"], f["a"]) for f in diagrama["flujos"]}
                    mensajes = {m["id"] for m in diagrama["mensajes"]}
                    self.assertTrue(traza["casos"])
                    for caso in traza["casos"]:
                        anterior = None
                        for paso in caso["pasos"]:
                            n = nodos[paso["nodo"]]
                            self.assertEqual(n["pool"], caso["pool"])
                            self.assertLessEqual(traza["inicio"], paso["llega"])
                            self.assertLessEqual(paso["llega"], paso["inicia"])
                            self.assertLessEqual(paso["inicia"], paso["termina"])
                            self.assertLessEqual(paso["termina"], traza["fin"])
                            if n["tipo"] in {"xor", "tiempo"} or n["tipo"].startswith(("inicio", "fin")):
                                self.assertEqual(paso["llega"], paso["termina"])
                            if anterior is not None:
                                self.assertLessEqual(anterior["termina"], paso["llega"])
                                self.assertEqual(flujos[anterior["flujo"]], (anterior["nodo"], paso["nodo"]))
                            anterior = paso
                        self.assertIsNone(anterior["flujo"])
                    self.assertTrue(all(m["flujo"] in mensajes for m in traza["mensajes"]))

    def test_clases_costos_y_casos_comunes(self):
        for par, r in self.resultados.items():
            self.assertEqual(r["as_is"]["kpis"]["casos_dia"], r["to_be"]["kpis"]["casos_dia"])
            for lado in ("as_is", "to_be"):
                kpi = r[lado]["kpis"]
                ciclo = kpi["tiempo_ciclo_min"]["media"]
                self.assertAlmostEqual(ciclo, sum(kpi[f"tiempo_{k}_min"] for k in ("valor", "control", "espera")))
                self.assertAlmostEqual(100 * kpi["tiempo_valor_min"] / ciclo, kpi["pct_valor"])
                costos = kpi["costo_caso_bs"]
                self.assertAlmostEqual(costos["total"], sum(costos[k] for k in ("personal", "tiempo_personas", "vehiculo")))
            if par in ("venta", "despacho"):
                tipo = "pasajero" if par == "venta" else "bus"
                casos = [{c["id"]: c for c in r[l]["traza"]["casos"] if c["tipo"] == tipo} for l in ("as_is", "to_be")]
                self.assertEqual(casos[0].keys(), casos[1].keys())
                for id_ in casos[0]:
                    self.assertEqual(casos[0][id_]["etiqueta"], casos[1][id_]["etiqueta"])
                    if par == "venta":
                        ventas = ([p for p in casos[0][id_]["pasos"] if p["nodo"] == "t4"][0],
                                  [p for c in r["to_be"]["traza"]["casos"] if c["id"] == f"empresa{id_[1:]}"
                                   for p in c["pasos"] if p["nodo"] == "t5"][0])
                        self.assertAlmostEqual(*(v["termina"] - v["inicia"] for v in ventas))

        p = base_parametros()
        for s in (11, 12):
            planes = [interprovincial.planificar(p, pol, 1, np.random.default_rng(s), identificar=True)
                      for pol in ("horario_operador", "rol_compartido")]
            for viajes, pendientes in planes:
                indices = sorted(int(i) for pax in [*(v[-1] for v in viajes), *(pax for _, pax in pendientes)] for i in pax[:, 0])
                self.assertEqual(indices, list(range(len(indices))))
            self.assertEqual(sum(len(pax) for *_, pax in planes[0][0]) + sum(len(pax) for _, pax in planes[0][1]),
                             sum(len(pax) for *_, pax in planes[1][0]) + sum(len(pax) for _, pax in planes[1][1]))
        a = Sorteos(11, 100, p).duracion("pr_t_venta")
        b = Sorteos(11, 100, p | {"pr_t_venta": 2 * p["pr_t_venta"]}).duracion("pr_t_venta")
        np.testing.assert_allclose(np.asarray(a) * 2, b)

    def test_venta_informacion_antes_de_llegar(self):
        r = self.resultados["venta"]
        entrada = r["entrada"]
        p = entrada["parametros"]
        semilla = entrada["semilla"]
        servicios = plan_del_dia(entrada, 1, semilla)
        rng = np.random.default_rng([semilla, 31])
        moda = p["llegada_pax_id"]
        llegadas_sin_margen = [s.hora - float(a) for s in servicios
                               for a in rng.triangular(moda * 0.2, moda, moda * 1.8,
                                                       rng.binomial(p["asientos"], p["ocup_id"]))]
        azar = Sorteos(semilla, len(llegadas_sin_margen), p)
        anticipadas = azar.probabilidad("compra anticipada")
        for lado, info, margen in (("as_is", "pr_t_info_hoy", "pr_margen_compra_hoy"),
                                   ("to_be", "pr_t_info_sistema", "pr_margen_compra_prop")):
            duraciones = azar.duracion(info, "información")
            nodos = self.pares["venta"][lado]["diagrama"]["nodos"]
            con_recurso = {n["id"] for n in nodos if n["recurso"] is not None}
            trazados = {c["id"]: c for c in r[lado]["traza"]["casos"]}
            pasajeros = [c for c in trazados.values() if c["tipo"] == "pasajero"]
            self.assertTrue(pasajeros)
            for caso in pasajeros:
                i = int(caso["id"][1:])
                llega = llegadas_sin_margen[i] - (0 if anticipadas[i] < p["pr_compra_anticipada"] else p[margen])
                inicio, consulta, siguiente = caso["pasos"][:3]
                with self.subTest(lado=lado, caso=caso["id"]):
                    self.assertEqual((inicio["nodo"], consulta["nodo"], siguiente["nodo"]), ("s", "t1", "t2"))
                    self.assertEqual(inicio["llega"], llega - duraciones[i])
                    self.assertEqual(consulta["inicia"], inicio["llega"])
                    self.assertEqual(consulta["termina"], llega)
                    self.assertEqual(siguiente["llega"], llega)
                    pasos = caso["pasos"]
                    if lado == "to_be":
                        pasos = pasos + trazados[f"empresa{i}"]["pasos"]
                    for paso in pasos:
                        if paso["nodo"] in con_recurso:
                            self.assertGreaterEqual(paso["llega"], consulta["termina"])

    @unittest.expectedFailure
    def test_venta_hoy_menos_del_diez_por_ciento_de_embarques_tardios(self):
        # La ventana de embarque sigue siendo de 18 min y la ventanilla conserva la planilla en papel.
        kpis = self.resultados["venta"]["as_is"]["kpis"]
        self.assertLess(kpis["extra"]["embarques_despues_de_hora"], 0.10 * kpis["casos_dia"])

    def test_venta_hoy_espera_en_sala(self):
        tareas = self.resultados["venta"]["as_is"]["por_tarea"]
        espera = next(t for t in tareas if t["nodo"] == "t7")
        self.assertGreater(espera["duracion_media_min"], 0)

    def test_despacho_cerca_de_la_operacion_del_dia(self):
        normal = api.simular(dict(configuracion="A1", evento="E1", semilla=11, replicas=200))
        r = self.resultados["despacho"]
        for lado, esperado, tolerancia in (("as_is", normal["referencia"]["kpis"]["bus_min_en_calle"], 15),
                                           ("to_be", normal["kpis"]["bus_min_en_calle"], 1)):
            extra = r[lado]["kpis"]["extra"]
            self.assertAlmostEqual(extra["bus_min_fuera_de_anden"], esperado, delta=tolerancia)
            self.assertIn("salidas_atrasadas", extra)
            self.assertGreaterEqual(extra["atraso_medio_min"], 0)

    def test_interprovincial_cifras_del_documento(self):
        r = self.resultados["interprovincial"]
        for lado, oferta, espera, ocupacion in (("as_is", 48, 35, .30), ("to_be", 28, 31, .50)):
            extra = r[lado]["kpis"]["extra"]
            self.assertEqual(extra["salidas_dia"], oferta)
            self.assertEqual(round(extra["espera_pasajero_min"]), espera)
            self.assertAlmostEqual(extra["ocupacion_media"], ocupacion, delta=.02)

    def test_impactos_y_ramas_de_contingencias(self):
        ramas = {}
        anterior = self.resultados["contingencias"]
        operativa = api.simular(dict(configuracion="D", evento="E1", bloqueos=BLOQUEO_SUR, semilla=11))
        for lado, k in (("as_is", operativa["referencia"]["kpis"]), ("to_be", operativa["kpis"])):
            impacto = anterior[lado]["impacto_operacion"]
            self.assertEqual(impacto["bus_min_en_calle"], k["bus_min_en_calle"])
            for id_ in ("pasajeros_varados_max", "salidas_canceladas", "buses_retenidos"):
                self.assertEqual(impacto[id_], k["bloqueo"][id_])
        for contingencia, (evento, _, rama, _, _) in CONTINGENCIAS.items():
            r = anterior if contingencia == "bloqueo" else api.simular_procesos(dict(par="contingencias", contingencia=contingencia))
            ramas[contingencia] = r["tiempo_calculo_ms"]
            self.assertEqual(r["entrada"]["evento"], evento)
            pasos = {p["nodo"] for c in r["to_be"]["traza"]["casos"] for p in c["pasos"]}
            self.assertEqual(pasos & {"t2", "t3", "t4"}, {rama})
        self.assertTrue(all(ms < 3000 for ms in ramas.values()), ramas)

    def test_validacion_http(self):
        codigo, _, procesos = http("GET", "/api/procesos")
        self.assertEqual((codigo, procesos), (200, api.procesos()))
        valido = dict(par="despacho", replicas=1)
        self.assertEqual(http("POST", "/api/procesos/simular", valido)[0], 200)
        entradas = ({}, {"par": "P12"}, {"par": "contingencias"}, {"par": "contingencias", "contingencia": "cierre"},
                    {"par": "contingencias", "contingencia": "complejo", "evento": "E2"},
                    {"contingencia": "bloqueo"}, {"replicas": 0}, {"semilla": True},
                    {"parametros": {"pr_puestos_tasa": 1.5}}, {"parametros": {"pr_p_excepcional": 1.1}},
                    {"parametros": {"pr_t_tasa": 0.01}}, {"evento": "E0"}, {"crecimiento": "rápido"})
        for indice, entrada in enumerate(entradas):
            with self.subTest(entrada=entrada):
                codigo, _, error = http("POST", "/api/procesos/simular", entrada if indice < 5 else valido | entrada)
                self.assertEqual(codigo, 400)
                self.assertIsInstance(error["error"], str)

    def test_sensibilidad_e_instantanea(self):
        s = api.sensibilidad({})
        orden = s["orden_por_impacto"]
        self.assertEqual(set(orden[-len(PARAMETROS_PROCESOS):]), PARAMETROS_PROCESOS)
        for f in s["parametros"]:
            if f["id"] in PARAMETROS_PROCESOS:
                self.assertEqual((f["afecta"], f["curva"], f["efecto_margen_bs_dia"]), ("procesos", None, dict(bajo=0, alto=0)))
        catalogo = {f["id"]: f for f in api.catalogo()["parametros"]}
        for id_, base, bajo, alto in (("pr_margen_compra_hoy", 20, 10, 40), ("pr_margen_compra_prop", 5, 3, 15)):
            ficha = catalogo[id_]
            self.assertEqual((ficha["base"], ficha["bajo"], ficha["alto"], ficha["unidad"], ficha["estado"]),
                             (base, bajo, alto, "min", "supuesto"))
            self.assertEqual(ficha["categoria"], self.pares["venta"]["categoria_parametros"])
            self.assertIn(id_, self.resultados["venta"]["supuestos_usados"])
        nombre = "simulador/web/datos/instantanea.json"
        datos = leer_json(nombre)
        self.assertLess((RAIZ / nombre).stat().st_size, 15_000_000)
        self.assertEqual(datos["procesos"], api.procesos())
        self.assertEqual(set(datos["procesos_simulados"]),
                         {"venta|E1", "despacho|E1", "interprovincial|E1", "contingencias|E1|bloqueo",
                          "contingencias|E5|complejo", "contingencias|E2|temporada"})
        for clave, respuesta in datos["procesos_simulados"].items():
            self.assertEqual(respuesta["entrada"]["semilla"], 11)
            self.assertEqual(respuesta["entrada"]["parametros"], base_parametros())
            if clave.count("|") == 1 or clave.endswith("bloqueo"):
                referencia = self.resultados[clave.split("|")[0]]
                self.assertEqual(respuesta["as_is"]["kpis"], referencia["as_is"]["kpis"])
                self.assertEqual(respuesta["to_be"]["traza"], referencia["to_be"]["traza"])

    def test_tiempo_de_respuesta(self):
        http("GET", "/api/procesos")
        inicio = perf_counter()
        for _ in range(5):
            http("GET", "/api/procesos")
        self.assertLess((perf_counter() - inicio) / 5, 0.2)
        for par, r in self.resultados.items():
            self.assertLess(r["tiempo_calculo_ms"], 3000, par)
