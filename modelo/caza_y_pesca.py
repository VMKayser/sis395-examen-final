"""¿Y si Caza y Pesca fuera mucho más grande? Prueba de capacidad de la terminal nueva.

No hay cifra oficial de andenes de la terminal de Caza y Pesca (diseño final de la Gobernación no publicado;
prensa 2017-2026: lote de 7 ha, cinco módulos, Bs 150 M, sin accesos externos ni servicios básicos).
El modelo base supone 12 andenes. Aquí se le dan 12, 20, 30, 40, 60 y andenes ilimitados, y se mide:
  1) con los parámetros base, si alguna configuración que la usa pasa a ser la mejor;
  2) qué separa al diseño original (B1, todo el interdepartamental a la nueva) de la continuidad optimizada (A1);
  3) en Monte Carlo (1.000 corridas por tamaño), en qué % de los casos el óptimo usa la nueva;
  4) con cuánta demanda (salidas x1 ... x3) el tamaño de Caza y Pesca empieza a pagar: el disparador.
Uso: python caza_y_pesca.py   ->  resultados/caza_y_pesca.json
"""
import json
import numpy as np
import optimizar as O

TAM = [12, 20, 30, 40, 60, 999]
CRECE = [1.0, 1.5, 2.0, 2.5, 3.0]
A1 = "A1 Continuidad optimizada (A0 + despacho coordinado)"
B1 = "B1 Diseño original: interdepartamental a la nueva"
C1 = "C1 Red por corredores (sur y este a la nueva)"


def base(**cambios):
    q = {k: v[0] for k, v in O.P.items()}
    q.update(cambios)
    return q


def corte(q, asig, desp, via, esc):
    tot, comp, exc = O.evaluar(q, O.REPARTO_IP, asig, desp, via)
    b = int(np.argmin(tot))
    orden = np.argsort(tot)
    d = {"mejor": O.nombre(asig[b], desp[b], via[b]), "mejor_usa_nueva": bool((asig[b] == 2).any()),
         "mejor_bs_dia": round(float(tot[b]))}
    for k in (A1, B1, C1):
        i = esc[k]
        d[k[:2]] = {"bs_dia": round(float(tot[i])), "puesto": int(np.where(orden == i)[0][0]) + 1,
                    "andenes_faltantes": round(float(exc[i]), 1), **{c: round(float(v[i])) for c, v in comp.items()}}
    return d


def main():
    asig, desp, via = O.configuraciones(False)
    esc = {k: O.escenario(asig, desp, via, *v) for k, v in O.ESCENARIOS.items()}
    out = {"fuentes": "Correo del Sur 11-01-2017, 02-07-2023, 14-04-2026; ANV 08-07-2025; Wikipedia (terminal actual: 10 carriles, 20 buses)",
           "tamanos": {}, "montecarlo": {}, "crecimiento": {}}
    for n in TAM:
        out["tamanos"][str(n)] = corte(base(andenes_nue=n), asig, desp, via, esc)
    rng = np.random.default_rng(11)
    for n in (12, 40, 999):
        usa = 0
        for _ in range(1000):
            q = {k: (rng.uniform(v[1], v[2]) if k == "s_ravelo" else rng.triangular(v[1], v[0], v[2]) if v[1] < v[2] else v[0])
                 for k, v in O.P.items()}
            q["andenes_nue"] = n
            t, _, _ = O.evaluar(q, rng.dirichlet(O.REPARTO_IP * 20), asig, desp, via)
            usa += int((asig[int(np.argmin(t))] == 2).any())
        out["montecarlo"][str(n)] = round(usa / 10, 1)
    for f in CRECE:
        out["crecimiento"][str(f)] = {str(n): corte(base(andenes_nue=n, factor_salidas_id=f), asig, desp, via, esc)
                                      for n in (12, 40)}
    json.dump(out, open(f"{O.AQUI}/../resultados/caza_y_pesca.json", "w"), ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    r = main()
    for n, d in r["tamanos"].items():
        print(f"andenes {n:>3}: mejor usa nueva={d['mejor_usa_nueva']}  A1 {d['A1']['bs_dia']:,}  B1 {d['B1']['bs_dia']:,} (puesto {d['B1']['puesto']}, faltan {d['B1']['andenes_faltantes']})  C1 {d['C1']['bs_dia']:,}")
    b, a = r["tamanos"]["999"]["B1"], r["tamanos"]["999"]["A1"]
    print("B1-A1 con andenes ilimitados por componente:", {k: b[k] - a[k] for k in ("acceso", "operacion", "externalidad", "transbordos", "fijos", "sistema", "andenes")})
    print("Monte Carlo % óptimo usa nueva:", r["montecarlo"])
    for f, d in r["crecimiento"].items():
        print(f"demanda x{f}: " + " | ".join(f"{n} and.: usa nueva={x['mejor_usa_nueva']} A1 {x['A1']['bs_dia']:,} (faltan {x['A1']['andenes_faltantes']}) B1 {x['B1']['bs_dia']:,}" for n, x in d.items()))


def disparador(n=40, lo=1.0, hi=3.0):
    """Menor crecimiento de las salidas interdepartamentales con el que el óptimo pasa a usar Caza y Pesca."""
    asig, desp, via = O.configuraciones(False)
    for _ in range(12):
        m = (lo + hi) / 2
        t, _, _ = O.evaluar(base(andenes_nue=n, factor_salidas_id=m), O.REPARTO_IP, asig, desp, via)
        lo, hi = (m, hi) if not (asig[int(np.argmin(t))] == 2).any() else (lo, m)
    return round(hi, 2)


if __name__ == "__main__":
    r["disparador"] = {str(n): disparador(n) for n in (20, 40, 999)}
    json.dump(r, open(f"{O.AQUI}/../resultados/caza_y_pesca.json", "w"), ensure_ascii=False, indent=1)
    print("Disparador (x salidas ID) por tamaño:", r["disparador"])
