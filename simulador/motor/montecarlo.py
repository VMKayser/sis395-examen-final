"""Incertidumbre de costo entre las configuraciones solicitadas."""

import numpy as np

from .costo import evaluar, vector
from .datos import CONFIGURACIONES, GRUPOS, PARAMETROS_PROCESOS, REPARTO_IP, base_parametros, parametros


def ejecutar(configuraciones, n, semilla, fijos):
    rng = np.random.default_rng(semilla)
    p = base_parametros()
    columnas = [vector(dict(zip(GRUPOS, CONFIGURACIONES[c][2]))) for c in configuraciones]
    for id_, ficha in parametros().items():
        if id_ in PARAMETROS_PROCESOS:
            continue
        if id_ in fijos:
            p[id_] = fijos[id_]
        elif ficha["bajo"] != ficha["alto"]:
            p[id_] = rng.triangular(ficha["bajo"], ficha["base"], ficha["alto"], size=n)
    reparto = rng.dirichlet(np.asarray(REPARTO_IP) * 20, size=n)
    totales, _, _ = evaluar(p, columnas, [CONFIGURACIONES[c][3] for c in configuraciones],
                            [CONFIGURACIONES[c][4] for c in configuraciones], reparto_ip=reparto)
    ganadoras = np.argmin(totales, axis=1)
    por_config, pct = {}, {}
    for j, c in enumerate(configuraciones):
        muestra = totales[:, j]
        p5, p50, p95 = np.percentile(muestra, [5, 50, 95])
        conteos, bordes = np.histogram(muestra, bins=20)
        por_config[c] = dict(media=float(muestra.mean()), p5=float(p5), p50=float(p50), p95=float(p95),
                             histograma=dict(bordes=bordes.tolist(), conteos=conteos.tolist()))
        pct[c] = 100 * int(np.count_nonzero(ganadoras == j)) / n
    return dict(n=n, por_config=por_config, pct_mejor=pct, estado="estimado",
                nota="Los parámetros del modelo de costo se sortean con una distribución triangular (bajo, base, alto) y se comparten entre todas las configuraciones. El reparto interprovincial también varía. Los empates favorecen la primera alternativa solicitada.")
