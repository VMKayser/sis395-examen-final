"""Distancias en la red de calles de Sucre (OpenStreetMap) para el modelo de eficiencia.

Calcula:
  - distancia de pasajero (km por calle) desde cada zona de 400 m de la mancha urbana consolidada
    (zonas con 2 km o más de calle local) a cada terminal; peso de la zona = metros de calle local
    (indicador aproximado de población: no hay población por distrito publicada del Censo 2024);
  - distancia de bus (km equivalentes) desde cada terminal a cada salida de carretera,
    penalizando calles residenciales (x1,8) y sin clasificar (x1,3), que no son aptas para buses;
  - distancia de pasajero entre terminales (para transbordos).

Uso: python redes.py ../datos/osm_calles.json distancias.json
Limitación: grafo no dirigido (no respeta sentido de vías).
"""
import json, math, heapq, sys, collections

src, out = sys.argv[1], sys.argv[2]
LAT0, LON0 = -19.045, -65.26
KX = math.cos(math.radians(LAT0)) * 111320
KY = 110574


def xy(lat, lon):
    return ((lon - LON0) * KX, (LAT0 - lat) * KY)


TERMINALES = {  # coordenadas OSM; D3 = propuesta hipotética junto al ex aeropuerto (rotonda Aeropuerto)
    "DEP": (-19.03967, -65.24679),
    "INT": (-19.0368, -65.24299),
    "NUE": (-19.07849, -65.25709),
    "D3": (-19.0145, -65.2910),
}
SALIDAS = {  # punto de cada carretera en el borde de la mancha urbana (metros locales, de mapa_datos.json)
    "N": (4572, -4694),    # RN5 norte -> Puente Sacramento -> Puente Arce -> Aiquile
    "S": (-967, 5588),     # RN5 sur -> Yotala -> Puente Méndez -> Potosí
    "SE": (4370, 5042),    # F6 doble vía -> Yamparáez -> Tarabuco -> Zudáñez
    "NO": (-6449, -5190),  # RN6 -> Ravelo -> Ocurí -> Llallagua -> Oruro
}
PESO_BUS = {"residential": 1.8, "living_street": 1.8, "unclassified": 1.3}

d = json.load(open(src))
Gp = collections.defaultdict(list)   # pasajeros: (vecino, metros)
Gb = collections.defaultdict(list)   # buses: (vecino, metros equivalentes, metros reales)
coord = {}
segs = []
for e in d["elements"]:
    t = e.get("tags", {})
    if e["type"] != "way" or "highway" not in t or "geometry" not in e:
        continue
    g = e["geometry"]
    ns = [(round(p["lat"], 7), round(p["lon"], 7)) for p in g]
    for n, p in zip(ns, g):
        coord[n] = xy(p["lat"], p["lon"])
    f = PESO_BUS.get(t["highway"], 1.0)
    for a, b in zip(ns, ns[1:]):
        L = math.dist(coord[a], coord[b])
        Gp[a].append((b, L)); Gp[b].append((a, L))
        Gb[a].append((b, L * f, L)); Gb[b].append((a, L * f, L))
        if t["highway"] in ("residential", "living_street", "unclassified"):
            m = ((coord[a][0] + coord[b][0]) / 2, (coord[a][1] + coord[b][1]) / 2)
            segs.append((m, L))

# índice espacial simple para el nodo más cercano
CEL = 250
idx = collections.defaultdict(list)
for n, (x, y) in coord.items():
    idx[(int(x // CEL), int(y // CEL))].append(n)


def cercano(p):
    cx, cy = int(p[0] // CEL), int(p[1] // CEL)
    for r in range(1, 30):
        cand = [n for i in range(cx - r, cx + r + 1) for j in range(cy - r, cy + r + 1) for n in idx.get((i, j), [])]
        if cand:
            return min(cand, key=lambda n: math.dist(coord[n], p))
    raise ValueError(p)


def dijkstra(G, s, bus=False):
    D = {s: (0.0, 0.0)}
    h = [(0.0, 0.0, s)]
    while h:
        dw, dr, u = heapq.heappop(h)
        if dw > D[u][0]:
            continue
        for e in G[u]:
            v, w = e[0], e[1]
            r = e[2] if bus else e[1]
            if dw + w < D.get(v, (1e18,))[0]:
                D[v] = (dw + w, dr + r)
                heapq.heappush(h, (dw + w, dr + r, v))
    return D

# zonas de 400 m ponderadas por metros de calle local
Z = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for (x, y), L in segs:
    k = (int(x // 400), int(y // 400))
    Z[k][0] += L; Z[k][1] += x * L; Z[k][2] += y * L
zonas = [(w, (sx / w, sy / w)) for w, sx, sy in Z.values() if w >= 2000]
zn = [cercano(c) for _, c in zonas]

tn = {k: cercano(xy(*v)) for k, v in TERMINALES.items()}
sn = {k: cercano(v) for k, v in SALIDAS.items()}
res = {"terminales": {k: [round(c) for c in xy(*v)] for k, v in TERMINALES.items()},
       "salidas": SALIDAS, "zonas_peso_m": [round(w) for w, _ in zonas],
       "zonas_xy": [[round(c[0]), round(c[1])] for _, c in zonas],
       "pax_km": {}, "bus_km_eq": {}, "bus_km_real": {}, "t2t_km": {},
       "recta_km": {k: {s: round(math.dist(xy(*v), p) / 1000, 3) for s, p in SALIDAS.items()} for k, v in TERMINALES.items()}}
for k, n in tn.items():
    Dp = dijkstra(Gp, n)
    res["pax_km"][k] = [round(Dp.get(z, (99e3,))[0] / 1000, 3) for z in zn]
    res["t2t_km"][k] = {k2: round(Dp[n2][0] / 1000, 3) for k2, n2 in tn.items()}
    Db = dijkstra(Gb, n, bus=True)
    res["bus_km_eq"][k] = {s: round(Db[m][0] / 1000, 3) for s, m in sn.items()}
    res["bus_km_real"][k] = {s: round(Db[m][1] / 1000, 3) for s, m in sn.items()}
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)

W = sum(res["zonas_peso_m"])
print(f"zonas: {len(zonas)}  calle local total: {W/1000:.0f} km")
for k in TERMINALES:
    m = sum(w * d for w, d in zip(res["zonas_peso_m"], res["pax_km"][k])) / W
    print(f"{k}: acceso medio pasajero {m:.2f} km | bus a salidas (km eq / reales):",
          {s: (res['bus_km_eq'][k][s], res['bus_km_real'][k][s]) for s in SALIDAS})
print("entre terminales (km):", res["t2t_km"])
