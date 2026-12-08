"""Tiempos, costos, ocupación de recursos y traza de las jornadas BPMN."""

from collections import defaultdict
from functools import cache
from zlib import crc32

import numpy as np
import simpy

from .datos import parametros

CLASES = {"valor": "Agrega valor al pasajero o al viaje", "control": "Registro o control",
          "espera": "Espera o búsqueda (no agrega valor)"}
INDICE = {k: i for i, k in enumerate(CLASES)}


class Sorteos:
    """Cada familia de sorteos tiene su propia secuencia, independiente del camino recorrido."""

    def __init__(self, semilla, cantidad, p):
        self.semilla, self.cantidad, self.p = semilla, cantidad, p

    def generador(self, clave):
        return np.random.default_rng([self.semilla, crc32(clave.encode())])

    def probabilidad(self, clave):
        return self.generador(clave).random(self.cantidad).tolist()

    def limites(self, parametro):
        ficha = parametros()[parametro]
        modo = self.p[parametro]
        bajo = modo * ficha["bajo"] / ficha["base"]
        alto = modo * ficha["alto"] / ficha["base"]
        return bajo, modo, alto

    def duracion(self, parametro, clave=None):
        bajo, modo, alto = self.limites(parametro)
        if bajo == alto:
            return [modo] * self.cantidad
        # Comparte el cuantil incluso cuando las dos tareas tienen formas distintas.
        u = self.generador(clave or parametro).random(self.cantidad)
        return np.where(u < (modo - bajo) / (alto - bajo),
                        bajo + np.sqrt(u * (alto - bajo) * (modo - bajo)),
                        alto - np.sqrt((1 - u) * (alto - bajo) * (alto - modo))).tolist()


class Recurso:
    def __init__(self, env, id_, nombre, capacidades, costo):
        self.env, self.id, self.nombre, self.costo = env, id_, nombre, costo
        self.unidades = {k: simpy.Resource(env, c) for k, c in capacidades.items()}
        self.cantidad = sum(capacidades.values())
        self.minutos = self.espera = self.usos = self.cola = 0
        self.horas = defaultdict(float)

    def usar(self, llega, inicio, fin, cola=0):
        self.usos += 1
        self.cola = max(self.cola, cola)
        self.espera += inicio - llega
        self.minutos += fin - inicio
        while inicio < fin:
            hora = int(inicio // 60)
            corte = min(fin, (hora + 1) * 60)
            self.horas[hora] += corte - inicio
            inicio = corte

    def resumen(self, inicio, fin):
        return dict(id=self.id, nombre=self.nombre, cantidad=self.cantidad,
                    utilizacion=self.minutos / max(1, self.cantidad * (fin - inicio)),
                    utilizacion_pico=max(self.horas.values(), default=0) / max(1, 60 * self.cantidad),
                    cola_max=self.cola, espera_media_min=self.espera / max(1, self.usos), costo_hora_bs=self.costo)


@cache
def indices(id_diagrama):
    # Importación local porque el catálogo asocia las tareas de la geometría con sus supuestos.
    from .procesos import diagrama
    d = diagrama(id_diagrama)
    if d is None:
        return {}, {}, {}
    nodos = {n["id"]: n for n in d["nodos"]}
    arcos = {(f["de"], f["a"]): f["id"] for f in d["flujos"]}
    mensajes = {(f["de"], f["a"]): f["id"] for f in d["mensajes"]}
    return nodos, arcos, mensajes


class Jornada:
    def __init__(self, id_diagrama, p, inicio=300):
        self.env = simpy.Environment(initial_time=inicio)
        self.nodos, self.arcos, self.arcos_mensaje = indices(id_diagrama)
        self.p = p
        self.inicio = inicio
        self.tareas, self.recursos = {}, {}
        self.automaticas = defaultdict(int)
        self.casos, self.mensajes, self.resultados = [], [], []
        self.extra = {}

    def recurso(self, id_, nombre, unidades=None, *, cantidad=1, personal=True):
        capacidades = unidades if unidades is not None else {None: cantidad}
        recurso = Recurso(self.env, id_, nombre, capacidades, self.p["pr_costo_hora_personal"] if personal else 0)
        self.recursos[id_] = recurso
        return recurso

    def mensaje(self, de, a, trazar, t=None):
        if trazar:
            self.mensajes.append(dict(flujo=self.arcos_mensaje[de, a], t=self.env.now if t is None else t))

    def resumen(self, dias_anio):
        datos = np.asarray(self.resultados, dtype=float).reshape(-1, 7)
        n = len(datos)
        ciclo = datos[:, :3].sum(axis=1)
        valor, control, espera, cola, personal, personas, vehiculo = datos.sum(axis=0) / max(1, n)
        total = float(personal + personas + vehiculo)
        p50, p90 = np.percentile(ciclo, [50, 90]).tolist() if n else (0, 0)
        media = float(valor + control + espera)
        kpis = dict(casos_dia=n, tiempo_ciclo_min=dict(media=media, p50=p50, p90=p90),
                    tiempo_valor_min=float(valor), tiempo_control_min=float(control), tiempo_espera_min=float(espera),
                    pct_valor=100 * float(valor) / media if media else 0, espera_en_cola_min=float(cola),
                    costo_caso_bs=dict(total=total, personal=float(personal), tiempo_personas=float(personas), vehiculo=float(vehiculo)),
                    costo_dia_bs=total * n, costo_anio_bs=total * n * dias_anio, extra=self.extra)
        tareas = {}
        for id_, nodo in self.nodos.items():
            if nodo["clase"] is None:
                continue
            visitas, espera_t, duracion, maximo = self.tareas.get(id_, (self.automaticas[id_], 0, 0, 0))
            tareas[id_] = dict(nodo=id_, nombre=nodo["nombre"], clase=nodo["clase"], recurso=nodo["recurso"],
                               casos_dia=visitas, espera_media_min=espera_t / max(1, visitas),
                               duracion_media_min=duracion / max(1, visitas), cola_max=maximo)
        recursos = {id_: r.resumen(self.inicio, max(1440, self.env.now)) for id_, r in self.recursos.items()}
        return kpis, tareas, recursos

    def traza(self):
        tiempos = [t for c in self.casos for p in c["pasos"] for t in (p["llega"], p["termina"])]
        return dict(inicio=min(tiempos, default=self.inicio), fin=max(tiempos, default=self.env.now),
                    casos=sorted(self.casos, key=lambda c: (c["pasos"][0]["llega"], c["id"])),
                    mensajes=sorted(self.mensajes, key=lambda m: m["t"]))


class Caso:
    __slots__ = ("j", "env", "pasos", "anterior", "tiempos", "cola", "personal")

    def __init__(self, jornada, id_, tipo, etiqueta, pool=None):
        self.j, self.env = jornada, jornada.env
        self.pasos = [] if pool is not None else None
        if self.pasos is not None:
            jornada.casos.append(dict(id=id_, tipo=tipo, etiqueta=etiqueta, pool=pool, pasos=self.pasos))
        self.anterior = None
        self.tiempos = [0., 0., 0.]
        self.cola = self.personal = 0.

    def registro(self, nodo, llega, inicia, termina, cola=0, personal=False, pausa=0, *,
                 contar=True, evento=False, cola_interna=0, minutos_personal=None):
        if contar:
            ficha = self.j.nodos.get(nodo)
            clase = ficha.get("clase") if ficha else None
            espera = inicia - llega
            duracion = termina - inicia
            if clase:
                datos = self.j.tareas.get(nodo)
                if datos is None:
                    self.j.tareas[nodo] = datos = [0, 0., 0., 0]
                datos[0] += 1
                datos[1] += espera + cola_interna
                datos[2] += duracion - cola_interna
                datos[3] = max(datos[3], cola)
                self.tiempos[INDICE[clase]] += duracion - pausa
            self.tiempos[2] += espera + pausa
            self.cola += espera + cola_interna
            if personal:
                self.personal += duracion - pausa if minutos_personal is None else minutos_personal
        if self.pasos is not None:
            if self.anterior is not None:
                self.pasos[-1]["flujo"] = self.j.arcos[self.anterior, nodo]
            if evento:
                llega = inicia = termina
            self.pasos.append(dict(nodo=nodo, llega=llega, inicia=inicia, termina=termina, flujo=None))
            self.anterior = nodo

    def instante(self, *nodos):
        for nodo in nodos:
            if self.pasos is not None:
                ahora = self.env.now
                self.registro(nodo, ahora, ahora, ahora, contar=False)

    def tarea(self, nodo, duracion, recurso=None, unidad=None):
        env = self.env
        llega = env.now
        cola = 0
        personal = False
        if recurso is None:
            inicia = llega
            if duracion:
                yield env.timeout(duracion)
        else:
            local = recurso.unidades[unidad]
            with local.request() as turno:
                cola = len(local.queue)
                if not turno.triggered:
                    yield turno
                inicia = env.now
                if duracion:
                    yield env.timeout(duracion)
                recurso.usar(llega, inicia, env.now, cola)
            personal = recurso.costo > 0
        self.registro(nodo, llega, inicia, env.now, cola, personal)

    def espera(self, hasta):
        demora = max(0, hasta - self.env.now)
        if demora:
            yield self.env.timeout(demora)
            self.tiempos[2] += demora

    def terminar(self, minutos_personas, minutos_bus=0):
        p = self.j.p
        self.j.resultados.append((*self.tiempos, self.cola, self.personal * p["pr_costo_hora_personal"] / 60,
                                  minutos_personas * p["vot"] / 60,
                                  minutos_bus * p["consumo_ralenti"] * p["diesel"] / 60))
