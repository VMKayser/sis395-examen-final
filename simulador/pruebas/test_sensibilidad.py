"""Costo comparado, sensibilidad y contrato HTTP en memoria."""

import unittest
from statistics import median
from time import perf_counter

from simulador.motor import api
from simulador.motor.datos import CONFIGURACIONES, EVENTOS, PARAMETROS_PROCESOS, parametros
from simulador.pruebas.test_contrato import http


class ComparacionYSensibilidad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sensibilidad = api.sensibilidad({"puntos": 81})
        cls.fichas = {f["id"]: f for f in cls.sensibilidad["parametros"]}

    def test_comparar_costos_del_documento(self):
        resultado = api.comparar({})
        costos = {k: v["costo_social_bs_dia"] for k, v in resultado["por_config"].items()}
        self.assertEqual(costos, dict(A0=111852, A1=99922, D=96607, B1=128198, B2=120751, C1=124260, C2=139634))
        self.assertEqual(resultado["orden"], ["D", "A1", "A0", "B2", "C1", "B1", "C2"])
        self.assertEqual((resultado["ganadora"], resultado["segunda"], resultado["margen_bs_dia"]), ("D", "A1", 3315))
        self.assertTrue(resultado["propuesta_gana"])
        self.assertEqual(resultado["propuesta"], next(c["id"] for c in api.catalogo()["configuraciones"] if c["es_propuesta"]))
        self.assertEqual(resultado["margen_propuesta_bs_dia"], 3315)
        self.assertEqual(self.sensibilidad["base"], dict(ganadora="D", margen_propuesta_bs_dia=3315, costos=costos))

    def test_comparar_coincide_con_simular(self):
        for evento in EVENTOS:
            entrada = dict(evento=evento, anio=2037, crecimiento="alto",
                           parametros=dict(vot=12.321, andenes_dep=8, salidas_ip=61, perm_ip=97))
            costos = api.comparar(entrada)["por_config"]
            for c in CONFIGURACIONES:
                with self.subTest(evento=evento, configuracion=c):
                    kpis = api.simular(entrada | dict(configuracion=c, replicas=1))["kpis"]
                    self.assertEqual(costos[c], {k: kpis[k] for k in costos[c]})

    def test_comparar_subconjunto_y_desempate(self):
        for orden in (["A0", "A1"], ["A1", "A0"]):
            resultado = api.comparar(dict(evento="E6", configuraciones=orden))
            self.assertEqual(resultado["orden"], orden)
            self.assertEqual(resultado["ganadora"], orden[0])
            self.assertEqual(resultado["margen_bs_dia"], 0)
            self.assertEqual(list(resultado["por_config"]), orden)
            margen = resultado["margen_propuesta_bs_dia"]
            self.assertTrue(resultado["propuesta_gana"])
            self.assertEqual(margen, api.comparar({"evento": "E6"})["margen_propuesta_bs_dia"])
        unica = api.comparar({"configuraciones": ["D"]})
        self.assertEqual(unica["ganadora"], "D")
        for k in ("segunda", "margen_bs_dia", "margen_propuesta_bs_dia"):
            self.assertIsNone(unica[k])

    def test_http_y_validacion_400(self):
        for ruta, campo in (("comparar", "ganadora"), ("sensibilidad", "orden_por_impacto")):
            estado, cabeceras, respuesta = http("POST", f"/api/{ruta}", {})
            self.assertEqual(estado, 200)
            self.assertIn(b"Content-Type: application/json; charset=utf-8", cabeceras)
            self.assertIn(campo, respuesta)
            for entrada in (dict(parametros=[]), dict(parametros={"inexistente": 1}), dict(parametros={"vot": 200}),
                            dict(parametros={"asientos": 23.5}), dict(parametros={"andenes_int": 2}),
                            dict(parametros={"ocup_id": 1.1}), dict(evento="E0"), dict(anio=2027.5),
                            dict(anio=2101), dict(crecimiento="rápido")):
                with self.subTest(ruta=ruta, entrada=entrada):
                    codigo, _, error = http("POST", f"/api/{ruta}", entrada)
                    esperado = http("POST", "/api/simular", entrada | {"configuracion": "D"})
                    self.assertEqual((codigo, error), (400, esperado[2]))
        for configuraciones in ([], "D", ["D", "D"], ["D3"]):
            self.assertEqual(http("POST", "/api/comparar", {"configuraciones": configuraciones})[0], 400)
        for puntos in (0, 2.5, True):
            self.assertEqual(http("POST", "/api/sensibilidad", {"puntos": puntos})[0], 400)

    def test_curvas_rango_y_efecto_margen(self):
        self.assertEqual(self.fichas.keys(), parametros().keys())
        self.assertEqual(self.fichas["andenes_int"]["min"], 3)
        self.assertEqual(self.fichas["ocup_id"]["max"], 1)
        self.assertEqual(self.fichas["vot"]["min"], 4.7)
        for k, ficha in self.fichas.items():
            with self.subTest(parametro=k):
                curva = ficha["curva"]
                if curva is None:
                    self.assertIn(ficha["afecta"], ("procesos",) if k in PARAMETROS_PROCESOS else ("operacion", None))
                    self.assertEqual(ficha["quiebres"], [])
                    self.assertEqual(ficha["efecto_margen_bs_dia"], dict(bajo=0, alto=0))
                else:
                    self.assertEqual({len(v) for v in curva.values()}, {81})
                    valores = curva["valores"]
                    self.assertEqual((valores[0], valores[-1]), (ficha["min"], ficha["max"]))
                    if k in api.ENTEROS:
                        self.assertTrue(all(type(v) is int for v in valores))
                for nivel in ("bajo", "alto"):
                    comparacion = api.comparar({"parametros": {k: ficha[nivel]}})
                    self.assertEqual(ficha[f"ganadora_{nivel}"], comparacion["ganadora"])
                    self.assertEqual(ficha[f"costo_{nivel}"],
                                     {c: v["costo_social_bs_dia"] for c, v in comparacion["por_config"].items()})
                    self.assertEqual(ficha["efecto_margen_bs_dia"][nivel], comparacion["margen_propuesta_bs_dia"] - 3315)

    def test_afecta_segun_costo_y_operacion(self):
        self.assertEqual(self.fichas["espera_acceso"]["afecta"], "costo")
        self.assertEqual(self.fichas["espera_acceso"]["efecto_margen_bs_dia"], dict(bajo=0, alto=0))
        self.assertEqual(self.fichas["perm_ip"]["afecta"], "ambos")
        self.assertEqual(self.fichas["retencion_max_bloqueo"]["afecta"], "operacion")
        self.assertEqual(self.fichas["espera_max_llenado"]["afecta"], "operacion")
        self.assertIsNone(self.fichas["financiamiento_via_sur"]["afecta"])
        falla = api.sensibilidad({"evento": "E6", "puntos": 2})
        fichas = {f["id"]: f for f in falla["parametros"]}
        self.assertEqual(self.fichas["red_despacho"]["afecta"], "costo")
        self.assertIsNone(fichas["red_despacho"]["afecta"])

    def test_quiebres_coinciden_con_comparar(self):
        casos = [({}, self.sensibilidad), ({"evento": "E4", "puntos": 2}, None),
                 ({"parametros": {"perm_ip": 90}, "puntos": 2}, None)]
        for entrada, resultado in casos:
            resultado = resultado or api.sensibilidad(entrada)
            cantidades = {f["id"]: len(f["quiebres"]) for f in resultado["parametros"]}
            self.assertGreater(sum(cantidades.values()), 0)
            if entrada.get("evento") == "E4":
                self.assertEqual(cantidades["salidas_ip"], 2)
            if entrada.get("parametros"):
                self.assertEqual(cantidades["perm_id"], 2)
                self.assertGreater(cantidades["andenes_dep"], 0)
            for ficha in resultado["parametros"]:
                k = ficha["id"]
                self.assertEqual(ficha["cambia_en_rango"], any(ficha["bajo"] <= q["valor"] <= ficha["alto"]
                                                              for q in ficha["quiebres"]))
                for quiebre in ficha["quiebres"]:
                    with self.subTest(entrada=entrada, parametro=k, quiebre=quiebre):
                        valor = quiebre["valor"]
                        if k in api.ENTEROS:
                            self.assertIs(type(valor), int)
                            a, b = valor - 1, valor
                        else:
                            paso = (ficha["max"] - ficha["min"]) / 1000
                            a, b = max(ficha["min"], valor - paso), min(ficha["max"], valor + paso)
                        opciones = entrada.get("parametros", {})
                        antes, despues = (api.comparar(entrada | {"parametros": opciones | {k: v}})["ganadora"]
                                          for v in (a, b))
                        self.assertNotEqual(antes, despues)
                        self.assertEqual((antes, despues), (quiebre["antes"], quiebre["despues"]))

    def test_orden_por_impacto(self):
        orden = self.sensibilidad["orden_por_impacto"]
        self.assertCountEqual(orden, self.fichas.keys())
        self.assertEqual(orden[0], "solape")
        impactos = [max(map(abs, self.fichas[k]["efecto_margen_bs_dia"].values())) for k in orden]
        self.assertEqual(impactos, sorted(impactos, reverse=True))
        es_operacion = [self.fichas[k]["afecta"] in {"operacion", "procesos"} for k in orden]
        self.assertEqual(es_operacion, sorted(es_operacion))

    def test_quiebres_cercanos_en_el_umbral_de_andenes(self):
        entrada = dict(evento="E4", parametros={"vot": 24.7911}, puntos=2)
        resultado = api.sensibilidad(entrada)
        ficha = next(f for f in resultado["parametros"] if f["id"] == "salidas_ip")
        primero, segundo = ficha["quiebres"]
        self.assertLess(segundo["valor"] - primero["valor"], 0.03)
        self.assertEqual(ficha["curva"]["ganadora"], ["D", "D"])
        for quiebre in (primero, segundo):
            antes, despues = (api.comparar({"evento": "E4", "parametros": {"vot": 24.7911, "salidas_ip": valor}})["ganadora"]
                              for valor in (quiebre["valor"] - 0.004, quiebre["valor"] + 0.004))
            self.assertNotEqual(antes, despues)
            self.assertEqual((antes, despues), (quiebre["antes"], quiebre["despues"]))

    def test_tiempo(self):
        duraciones = []
        for _ in range(5):
            inicio = perf_counter()
            api.comparar({})
            duraciones.append(perf_counter() - inicio)
        self.assertLess(median(duraciones), 0.05)
        inicio = perf_counter()
        sensibilidad = api.sensibilidad({"puntos": 81})
        self.assertLess(perf_counter() - inicio, 1.5)
        self.assertEqual(len(sensibilidad["parametros"]), 57 + len(PARAMETROS_PROCESOS))
