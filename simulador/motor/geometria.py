"""Trayectos por la red OSM usada en el estudio."""

import hashlib
import heapq
import json
import math
import tempfile
from collections import defaultdict
from functools import cache
from pathlib import Path

from .datos import RAIZ, TERMINALES, leer_json

PESOS = {"residential": 1.8, "living_street": 1.8, "unclassified": 1.3}
LAT0, LON0 = -19.045, -65.26
KX = math.cos(math.radians(LAT0)) * 111320
KY = 110574
ARCHIVO = RAIZ / "simulador/motor/cache_geometria.json"
GRAFO = RAIZ / "datos/osm_calles.json"


def red():
    calles = defaultdict(list)
    coordenadas = {}
    for elemento in leer_json("datos/osm_calles.json")["elements"]:
        tags = elemento.get("tags", {})
        if elemento["type"] != "way" or "highway" not in tags or "geometry" not in elemento:
            continue
        nodos = []
        for punto in elemento["geometry"]:
            lat, lon = punto["lat"], punto["lon"]
            nodo = (round(lat, 7), round(lon, 7))
            coordenadas[nodo] = ((lon - LON0) * KX, (LAT0 - lat) * KY)
            nodos.append(nodo)
        for a, b in zip(nodos, nodos[1:]):
            peso = math.dist(coordenadas[a], coordenadas[b]) * PESOS.get(tags["highway"], 1)
            calles[a].append((b, peso))
            calles[b].append((a, peso))
    return calles, coordenadas


def dijkstra(calles, origen, destinos):
    pendientes = set(destinos)
    distancias = {origen: 0.0}
    anterior = {}
    abiertos = [(0.0, origen)]
    while abiertos and pendientes:
        distancia, actual = heapq.heappop(abiertos)
        if distancia > distancias[actual]:
            continue
        pendientes.discard(actual)
        for vecino, peso in calles[actual]:
            nueva = distancia + peso
            if nueva < distancias.get(vecino, math.inf):
                distancias[vecino] = nueva
                anterior[vecino] = actual
                heapq.heappush(abiertos, (nueva, vecino))
    if pendientes:
        raise ValueError("Hay terminales o salidas sin conexión en la red de calles.")
    return anterior


def distancia_segmento(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    cuadrado = dx * dx + dy * dy
    if cuadrado == 0:
        return math.dist(p, a)
    f = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / cuadrado))
    return math.dist(p, (a[0] + f * dx, a[1] + f * dy))


def simplificar(ruta, tolerancia=14):
    """Douglas-Peucker con margen para redondear las coordenadas a metros."""
    if len(ruta) < 3:
        return ruta
    i = max(range(1, len(ruta) - 1), key=lambda j: distancia_segmento(ruta[j], ruta[0], ruta[-1]))
    if distancia_segmento(ruta[i], ruta[0], ruta[-1]) <= tolerancia:
        return [ruta[0], ruta[-1]]
    return simplificar(ruta[:i + 1], tolerancia)[:-1] + simplificar(ruta[i:], tolerancia)


def extremos(ruta, metros=400):
    puntos = [ruta[0]]
    for a, b in zip(ruta, ruta[1:]):
        d = math.dist(a, b)
        if d >= metros and d:
            puntos.append(tuple(x + metros / d * (y - x) for x, y in zip(a, b)))
            break
        puntos.append(b)
        metros -= d
    return puntos[::-1]


def coordenadas_enteras(ruta):
    resultado = []
    for x, y in ruta:
        punto = [round(x), round(y)]
        if not resultado or resultado[-1] != punto:
            resultado.append(punto)
    return resultado


def calcular():
    calles, xy = red()
    distancias = leer_json("modelo/distancias.json")
    puntos = {t: distancias["terminales"][t] for t in TERMINALES} | distancias["salidas"]
    nodos = {k: min(calles, key=lambda n: math.dist(xy[n], p)) for k, p in puntos.items()}
    buses, terminales, accesos = {}, {}, {}
    for i, terminal in enumerate(TERMINALES):
        destinos = list(distancias["salidas"]) + list(TERMINALES[i + 1:])
        origen = nodos[terminal]
        anterior = dijkstra(calles, origen, (nodos[d] for d in destinos))
        for destino in destinos:
            nodo = nodos[destino]
            regreso = [xy[nodo]]
            while nodo != origen:
                nodo = anterior[nodo]
                regreso.append(xy[nodo])
            ruta = [puntos[terminal], *regreso[::-1], puntos[destino]]
            clave = f"{terminal}>{destino}"
            rutas = terminales if destino in TERMINALES else buses
            rutas[clave] = coordenadas_enteras(simplificar(ruta))
            if destino == {"DEP": "S", "INT": "N", "NUE": "S"}[terminal]:
                # La animación recorre el acceso desde la calle hacia el edificio.
                accesos[terminal] = coordenadas_enteras(simplificar(extremos(ruta)))
    buses["NUE>S_via"] = [puntos["NUE"], puntos["S"]]
    return dict(rutas_bus=buses, rutas_terminales=terminales, accesos_anden=accesos)


@cache
def geometria():
    firma = hashlib.sha256(b"rutas-sucre-v1" + GRAFO.read_bytes() +
                           (RAIZ / "modelo/distancias.json").read_bytes()).hexdigest()
    try:
        guardado = json.loads(ARCHIVO.read_text(encoding="utf-8"))
        if guardado.get("firma") == firma:
            return guardado["geometria"]
    except (OSError, ValueError, KeyError):
        pass
    resultado = calcular()
    temporal = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ARCHIVO.parent,
                                         prefix=".geometria-", delete=False) as archivo:
            temporal = Path(archivo.name)
            json.dump(dict(firma=firma, geometria=resultado), archivo, ensure_ascii=False, separators=(",", ":"))
        temporal.chmod(0o644)
        temporal.replace(ARCHIVO)
    except OSError:
        if temporal is not None:
            temporal.unlink(missing_ok=True)
    return resultado
