"""Modelo de máxima eficiencia: ¿qué servicio conviene operar desde qué terminal?

Decisiones (todas se enumeran: búsqueda exhaustiva = óptimo global garantizado)
  x[g] ∈ {DEP, INT, NUE (, D3)}  terminal de cada grupo de servicio g (7 grupos)
  despacho ∈ {0,1}               sistema de despacho coordinado (turnos de andén + información integrada)
  vía_sur ∈ {0,1}                vía directa de la terminal nueva a la RN5 sur (solo si NUE se usa)

Función objetivo: costo social generalizado diario (Bs/día) =
    acceso de pasajeros (tiempo valorado + pasaje)          -> usuarios
  + recorrido urbano de buses hasta la salida de carretera  -> operadores
  + externalidad urbana por bus-km (congestión, emisiones)   -> ciudad
  + transbordos entre terminales                            -> usuarios
  + costos fijos: OPEX de cada terminal abierta, CAPEX pendiente anualizado
    (el costo hundido de Bs 174 M NO cuenta: ya se gastó, decida lo que se decida)
  + sistema de despacho (si se activa)
  + penalización por exceso de demanda de andenes en hora punta (buses esperando en la calle)

Incertidumbre: Monte Carlo con distribuciones triangulares (bajo, base, alto) en cada supuesto.
Uso: python optimizar.py  (lee distancias.json y ../datos/salidas_interdepartamentales.csv)
"""
import csv, json, itertools, sys
import numpy as np
from simular_andenes import ANDENES_DEP, FUENTE_ANDENES_DEP

AQUI = sys.path[0]
DIST = json.load(open(f"{AQUI}/distancias.json"))
TERM = ["DEP", "INT", "NUE", "D3"]
GRUPOS = ["ID-Sur", "ID-La Paz", "ID-Norte", "IP-Este", "IP-Sur", "IP-Norte", "IP-Noroeste"]
ES_ID = np.array([1, 1, 1, 0, 0, 0, 0], bool)

# ---------------------------------------------------------------- parámetros
# nombre: (base, bajo, alto, unidad, estado, fuente)
P = {
 "factor_salidas_id": (1.0, 1.0, 1.6, "x", "supuesto", "Las 53 salidas listadas en línea son cota inferior (no todas las empresas venden en línea)"),
 "asientos": (40, 36, 46, "asientos/bus", "estimado", "Buses cama/semicama 36-44; normales hasta 51 (Correo del Sur 2023)"),
 "ocup_id": (0.60, 0.40, 0.85, "fracción", "supuesto", "Sin dato publicado; demanda baja en 2026 (Correo del Sur 21-06-2026)"),
 "salidas_ip": (48, 30, 80, "salidas/día", "supuesto", "24 operadores en la terminal interprovincial (Correo del Sur 2019) x ~2 salidas"),
 "ocup_ip": (0.30, 0.20, 0.50, "fracción", "estimado", "'Apenas el 30 % de la oferta' (Correo del Sur 25-08-2023)"),
 "s_ravelo": (0.5, 0.0, 1.0, "fracción", "supuesto", "La Paz: vía Potosí (12 h) o vía Ravelo (10 h) según Tickets Bolivia"),
 "vot": (18.75, 9.4, 28.1, "Bs/h", "verificado", "Salario mínimo Bs 3.300/mes (DS 5516, 2026) / 176 h"),
 "pasaje_micro": (4.0, 4.0, 4.5, "Bs", "verificado", "Tarifa municipal adulto Bs 4; sindicatos cobran Bs 4,50 (Correo del Sur oct-2026)"),
 "v_micro": (14, 10, 18, "km/h", "supuesto", "Velocidad comercial de micro en Sucre"),
 "espera_acceso": (10, 6, 15, "min", "supuesto", "Caminata + espera del micro"),
 "desvio_micro": (1.2, 1.1, 1.4, "x", "supuesto", "Las líneas de micro no siguen la ruta más corta"),
 "diesel": (17.95, 17.95, 19.5, "Bs/L", "verificado", "DS 5716 (18-09-2026); puede ajustarse con el mercado"),
 "consumo_bus": (0.40, 0.30, 0.50, "L/km", "supuesto", "Bus interdepartamental en tráfico urbano"),
 "otros_bus": (1.5, 1.3, 1.8, "x combustible", "supuesto", "Mantenimiento, llantas y tiempo de chofer sobre el costo de combustible"),
 "externalidad": (6.0, 2.0, 15.0, "Bs/bus-km", "supuesto", "Congestión, emisiones y desgaste vial urbano por bus-km"),
 "transb_ip_id": (0.10, 0.03, 0.20, "fracción", "supuesto", "Pasajeros interprovinciales que siguen viaje interdepartamental"),
 "transb_id_id": (0.03, 0.01, 0.06, "fracción", "supuesto", "Pasajeros interdepartamentales que cambian de bus en Sucre"),
 "penal_transb": (20, 10, 30, "min", "supuesto", "Molestia de cambiar de terminal con equipaje (sin sistema integrado)"),
 "penal_transb_sis": (10, 5, 15, "min", "supuesto", "Idem con información y conexión integradas"),
 "capex_accesos": (44e6, 30e6, 56e6, "Bs", "estimado", "Accesos internos Bs 33-56 M (Alcaldía 2023-2026; diputada Calderón: Bs 44 M)"),
 "capex_equip": (3.8e6, 3.5e6, 4.5e6, "Bs", "verificado", "Módulo de equipamiento sin licitar (Gobernación, abr-2026)"),
 "capex_via_sur": (100e6, 80e6, 140e6, "Bs", "estimado", "Avenida La Calancha ~Bs 100 M (diputada); vía hacia Potosí Bs 140 M (alcaldesa)"),
 "factor_via": (1.3, 1.2, 1.5, "x recta", "supuesto", "Recorrido por la vía directa = recta x factor"),
 "tasa": (0.06, 0.04, 0.10, "anual", "supuesto", "Tasa social de descuento"),
 "opex_nue": (6000, 3000, 12000, "Bs/día", "supuesto", "~1,3 % anual de Bs 174 M (mantenimiento, servicios, personal)"),
 "ocio_nue": (1500, 500, 3000, "Bs/día", "supuesto", "Vigilancia y deterioro si la obra queda sin uso"),
 "opex_dep": (3000, 1500, 6000, "Bs/día", "supuesto", "Operación de la terminal actual"),
 "opex_int": (1000, 500, 2000, "Bs/día", "supuesto", "Operación de la terminal interprovincial"),
 "capex_d3": (50e6, 50e6, 120e6, "Bs", "estimado", "Propuesta Zambrana Bs 50 M, sin estudio (Correo del Sur 15-04-2026)"),
 "opex_d3": (4000, 2500, 8000, "Bs/día", "supuesto", "Terminal nueva mediana"),
 "andenes_dep": (ANDENES_DEP, ANDENES_DEP, ANDENES_DEP, "andenes", "reportado", FUENTE_ANDENES_DEP),
 "andenes_int": (8, 5, 12, "andenes", "supuesto", "Lote de 0,33 ha (OSM)"),
 "andenes_nue": (12, 10, 20, "andenes", "supuesto", "Sin dato oficial; un estudio universitario plantea 12"),
 "andenes_d3": (12, 10, 16, "andenes", "supuesto", "Igual a la nueva"),
 "perm_id": (40, 25, 60, "min", "supuesto", "Bus en andén antes de salir (embarque y equipaje)"),
 "perm_ip": (60, 30, 90, "min", "supuesto", "Bus interprovincial espera llenar"),
 "pico_ip": (0.15, 0.10, 0.25, "fracción", "supuesto", "Salidas interprovinciales en la hora punta"),
 "solape": (0.5, 0.2, 1.0, "fracción", "supuesto", "Coincidencia de la punta interprovincial con la nocturna"),
 "red_despacho": (0.75, 0.60, 0.90, "x", "supuesto", "Turnos de andén aplanan la punta (validado con simular_andenes.py)"),
 "capex_sistema": (1.2e6, 0.6e6, 2.5e6, "Bs", "supuesto", "Software de despacho + pantallas + integración (5 años)"),
 "opex_sistema": (400, 200, 800, "Bs/día", "supuesto", "Operación y soporte del sistema"),
 "penal_anden": (3000, 1000, 8000, "Bs/día por andén faltante", "supuesto", "Costo equivalente de la falta de capacidad de embarque en hora punta"),
}
REPARTO_IP = np.array([0.55, 0.20, 0.15, 0.10])  # Este, Sur, Norte, Noroeste (supuesto, por destinos listados)

# ---------------------------------------------------------------- horarios reales
filas = list(csv.DictReader(open(f"{AQUI}/../datos/salidas_interdepartamentales.csv", encoding="utf-8")))
HORAS = {g: np.array([int(f["hora"][:2]) * 60 + int(f["hora"][3:]) for f in filas if f["grupo"] == g]) for g in GRUPOS[:3]}
SALIDAS_ID = np.array([len(HORAS[g]) for g in GRUPOS[:3]], float)


def pico_andenes(mask, perm):
    """Máximo de buses ID simultáneos en andén con los horarios reales (grupos en la máscara)."""
    t = np.concatenate([HORAS[g] for i, g in enumerate(GRUPOS[:3]) if mask >> i & 1] or [np.array([])])
    if t.size == 0:
        return 0.0
    ini = t - perm
    return float(max(((ini <= x) & (x < t)).sum() for x in ini))


def crf(r, n):
    return r * (1 + r) ** n / ((1 + r) ** n - 1)

# ---------------------------------------------------------------- configuraciones
def configuraciones(con_d3):
    nt = 4 if con_d3 else 3
    A = np.array(list(itertools.product(range(nt), repeat=7)), np.int8)
    filas = []
    for desp in (0, 1):
        for via in (0, 1):
            usa_nue = (A == 2).any(1)
            keep = A[usa_nue] if via else A
            filas.append((keep, desp, via))
    asig = np.concatenate([f[0] for f in filas])
    desp = np.concatenate([np.full(len(f[0]), f[1], np.int8) for f in filas])
    via = np.concatenate([np.full(len(f[0]), f[2], np.int8) for f in filas])
    return asig, desp, via


def evaluar(p, rep_ip, asig, desp, via):
    """Costo diario (Bs) de cada configuración y sus componentes."""
    n = len(asig)
    sal = np.concatenate([SALIDAS_ID * p["factor_salidas_id"], p["salidas_ip"] * rep_ip])
    ocup = np.where(ES_ID, p["ocup_id"], p["ocup_ip"])
    pax = 2 * sal * p["asientos"] * ocup                       # pasajeros/día (salen + llegan)
    w = np.array(DIST["zonas_peso_m"], float)
    acc_km = np.array([np.dot(w, DIST["pax_km"][t]) / w.sum() for t in TERM])
    c_acc = p["vot"] * (p["espera_acceso"] + p["desvio_micro"] * acc_km / p["v_micro"] * 60) / 60 + p["pasaje_micro"]
    # km de bus terminal -> salida (2 matrices: sin / con vía directa al sur)
    sal_de = [{"S": 1}, {"S": 1 - p["s_ravelo"], "NO": p["s_ravelo"]}, {"N": 1},
              {"SE": 1}, {"S": 1}, {"N": 1}, {"NO": 1}]
    km = np.zeros((2, 7, 4))
    for v in (0, 1):
        for gi, mix in enumerate(sal_de):
            for ti, t in enumerate(TERM):
                k = 0
                for e, s in mix.items():
                    d = DIST["bus_km_eq"][t][e]
                    if v and t == "NUE" and e == "S":
                        d = min(d, DIST["recta_km"]["NUE"]["S"] * p["factor_via"])
                    k += s * d
                km[v, gi, ti] = k
    c_bus_km = p["diesel"] * p["consumo_bus"] * p["otros_bus"]
    G = np.arange(7)
    acceso = (pax[None, :] * c_acc[asig]).sum(1)
    kmsel = km[via[:, None], G[None, :], asig]
    buskm = (2 * sal[None, :] * kmsel).sum(1)
    operacion = buskm * c_bus_km
    externalidad = buskm * p["externalidad"]
    # transbordos
    t2t = np.array([[DIST["t2t_km"][a][b] for b in TERM] for a in TERM])
    pen = np.where(desp, p["penal_transb_sis"], p["penal_transb"])
    transb = np.zeros(n)
    sid = sal[:3] / sal[:3].sum()
    for i in range(7):
        for j in range(3):
            if i == j:
                continue
            flujo = pax[i] * (p["transb_ip_id"] if i >= 3 else p["transb_id_id"]) * sid[j]
            dkm = t2t[asig[:, i], asig[:, j]]
            c = p["vot"] * (pen + p["desvio_micro"] * dkm / p["v_micro"] * 60) / 60 + p["pasaje_micro"]
            transb += np.where(dkm > 0, flujo * c, 0)
    # costos fijos
    abierto = np.stack([(asig == t).any(1) for t in range(4)], 1)
    k20, k5 = crf(p["tasa"], 20), crf(p["tasa"], 5)
    fijo = (abierto[:, 0] * p["opex_dep"] + abierto[:, 1] * p["opex_int"]).astype(float)
    fijo += np.where(abierto[:, 2], (p["capex_accesos"] + p["capex_equip"]) * k20 / 365 + p["opex_nue"], p["ocio_nue"])
    fijo += via * p["capex_via_sur"] * k20 / 365
    fijo += abierto[:, 3] * (p["capex_d3"] * k20 / 365 + p["opex_d3"])
    sistema = desp * (p["capex_sistema"] * k5 / 365 + p["opex_sistema"])
    # capacidad de andenes en hora punta
    picos = {m: pico_andenes(m, p["perm_id"]) for m in range(8)}
    cap = np.array([p["andenes_dep"], p["andenes_int"], p["andenes_nue"], p["andenes_d3"]])
    exceso = np.zeros(n)
    for t in range(4):
        m = ((asig[:, :3] == t) * np.array([1, 2, 4])).sum(1)
        req_id = np.vectorize(picos.get)(m) * p["factor_salidas_id"]
        req_ip = ((asig[:, 3:] == t) * (sal[3:] * p["pico_ip"] * p["perm_ip"] / 60)).sum(1)
        req = (req_id + p["solape"] * req_ip) * np.where(desp, p["red_despacho"], 1.0)
        exceso += np.maximum(0, req - cap[t])
    andenes = exceso * p["penal_anden"]
    comp = dict(acceso=acceso, operacion=operacion, externalidad=externalidad, transbordos=transb,
                fijos=fijo, sistema=sistema, andenes=andenes)
    total = sum(comp.values())
    return total, comp, exceso


def nombre(a, d, v):
    s = " · ".join(f"{g}→{TERM[t]}" for g, t in zip(GRUPOS, a))
    return s + (" · despacho coordinado" if d else "") + (" · vía directa al sur" if v else "")


def escenario(asig, desp, via, objetivo, d, v):
    o = np.array([TERM.index(t) for t in objetivo], np.int8)
    return int(np.where((asig == o).all(1) & (desp == d) & (via == v))[0][0])


ESCENARIOS = {
 "A0 Situación actual": (["DEP"] * 3 + ["INT"] * 4, 0, 0),
 "A1 Continuidad optimizada (A0 + despacho coordinado)": (["DEP"] * 3 + ["INT"] * 4, 1, 0),
 "B1 Diseño original: interdepartamental a la nueva": (["NUE"] * 3 + ["INT"] * 4, 1, 0),
 "B2 Propuesta Brigada: interprovincial a la nueva": (["DEP"] * 3 + ["NUE"] * 4, 1, 0),
 "C1 Red por corredores (sur y este a la nueva)": (["NUE", "NUE", "DEP", "NUE", "NUE", "INT", "INT"], 1, 0),
 "C2 Red por corredores + vía directa al sur": (["NUE", "NUE", "DEP", "NUE", "NUE", "INT", "INT"], 1, 1),
}


def correr(con_d3, nmc=3000, semilla=7):
    asig, desp, via = configuraciones(con_d3)
    base = {k: v[0] for k, v in P.items()}
    tot, comp, exc = evaluar(base, REPARTO_IP, asig, desp, via)
    orden = np.argsort(tot)
    esc = {k: escenario(asig, desp, via, *v) for k, v in ESCENARIOS.items()}
    out = {"n_config": int(len(asig)), "top": [], "escenarios": {}}
    for i in orden[:8]:
        out["top"].append({"config": nombre(asig[i], desp[i], via[i]), "total": round(float(tot[i])),
                           **{k: round(float(c[i])) for k, c in comp.items()}, "andenes_faltantes": round(float(exc[i]), 1)})
    for k, i in esc.items():
        out["escenarios"][k] = {"total": round(float(tot[i])), **{c: round(float(v[i])) for c, v in comp.items()},
                                "andenes_faltantes": round(float(exc[i]), 1), "puesto": int(np.where(orden == i)[0][0]) + 1}
    # Monte Carlo
    rng = np.random.default_rng(semilla)
    gana = {}
    esc_tot = {k: [] for k in esc}
    usa_nue = 0
    mejor_tot = []
    for _ in range(nmc):
        q = {k: (rng.uniform(v[1], v[2]) if k == "s_ravelo" else rng.triangular(v[1], v[0], v[2]) if v[1] < v[2] else v[0]) for k, v in P.items()}
        rep = rng.dirichlet(REPARTO_IP * 20)
        t, _, _ = evaluar(q, rep, asig, desp, via)
        b = int(np.argmin(t))
        gana[b] = gana.get(b, 0) + 1
        usa_nue += int((asig[b] == 2).any())
        mejor_tot.append(t[b])
        for k, i in esc.items():
            esc_tot[k].append(t[i])
    mejor_tot = np.array(mejor_tot)
    out["montecarlo"] = {
        "corridas": nmc,
        "ganadoras": [{"config": nombre(asig[i], desp[i], via[i]), "veces": c, "pct": round(100 * c / nmc, 1)}
                      for i, c in sorted(gana.items(), key=lambda x: -x[1])[:8]],
        "pct_optimo_usa_nueva": round(100 * usa_nue / nmc, 1),
        "escenarios": {k: {"medio": round(float(np.mean(v))), "p10": round(float(np.percentile(v, 10))),
                           "p90": round(float(np.percentile(v, 90))),
                           "arrepentimiento_medio": round(float(np.mean(np.array(v) - mejor_tot))),
                           "pct_mejor_que_A1": round(100 * float(np.mean(np.array(v) < np.array(esc_tot[list(esc)[1]]))), 1)}
                       for k, v in esc_tot.items()},
    }
    # tornado: diferencia C1 - A1 y B1 - A1 al mover cada parámetro a su extremo
    torn = {}
    for comp_k in ("B1 Diseño original: interdepartamental a la nueva", "C2 Red por corredores + vía directa al sur", "B2 Propuesta Brigada: interprovincial a la nueva"):
        filas_t = []
        for k, v in P.items():
            if v[1] == v[2]:
                continue
            r = []
            for x in (v[1], v[2]):
                q = dict(base); q[k] = x
                t, _, _ = evaluar(q, REPARTO_IP, asig, desp, via)
                r.append(float(t[esc[comp_k]] - t[esc[list(esc)[1]]]))
            filas_t.append((k, round(r[0]), round(r[1])))
        filas_t.sort(key=lambda f: -abs(f[2] - f[1]))
        torn[comp_k] = filas_t[:8]
    out["tornado_vs_A1"] = torn
    return out


if __name__ == "__main__":
    res = {"parametros": {k: dict(zip(["base", "bajo", "alto", "unidad", "estado", "fuente"], v)) for k, v in P.items()},
           "salidas_id_listadas": dict(zip(GRUPOS[:3], SALIDAS_ID.astype(int).tolist())),
           "tres_terminales": correr(False), "con_D3": correr(True, nmc=1500)}
    json.dump(res, open(f"{AQUI}/../resultados/optimizacion.json", "w"), ensure_ascii=False, indent=1)
    for var in ("tres_terminales", "con_D3"):
        r = res[var]
        print(f"\n=== {var}: {r['n_config']} configuraciones ===")
        print("Mejor (parámetros base):", r["top"][0]["config"], "→", r["top"][0]["total"], "Bs/día")
        for k, v in r["escenarios"].items():
            print(f"  {k}: {v['total']:,} Bs/día (puesto {v['puesto']}, faltan {v['andenes_faltantes']} andenes)")
        print("Monte Carlo: el óptimo usa la nueva en", r["montecarlo"]["pct_optimo_usa_nueva"], "%")
        for g in r["montecarlo"]["ganadoras"][:4]:
            print(f"  {g['pct']}%  {g['config']}")
