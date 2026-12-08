"""Accesibilidad por zona ponderada por la demanda y la longitud de calles locales."""

import numpy as np

from .costo import ACCESO, CANTIDADES_ID, W, vector
from .datos import CONFIGURACIONES, GRUPOS, REPARTO_IP


def percentil(z, q):
    orden = np.argsort(z)
    return float(z[orden[np.searchsorted(np.cumsum(W[orden]), q)]])


def medir(p, asignacion, cantidades_id=CANTIDADES_ID):
    pax = np.r_[cantidades_id * p["factor_salidas_id"] * p["ocup_id"],
                p["salidas_ip"] * np.asarray(REPARTO_IP) * p["ocup_ip"]]
    pesos = pax / pax.sum()
    zona = pesos @ ACCESO[vector(asignacion)]
    base = pesos @ ACCESO[vector(dict(zip(GRUPOS, CONFIGURACIONES["A0"][2])))]
    delta = zona - base
    indicadores = {
        "acceso_medio_km": float(W @ zona),
        "acceso_p95_km": percentil(zona, 0.95),
        "acceso_p80_km": percentil(zona, 0.8),
        "pct_pierde_mas_1km": float(100 * W[delta > 1].sum()),
        "pct_gana_mas_1km": float(100 * W[delta < -1].sum()),
        "pct_pierde": float(100 * W[delta > 0].sum()),
        "pct_a_menos_de_3km": float(100 * W[zona < 3].sum()),
        "cambio_medio_km": float(W @ delta),
    }
    return indicadores, dict(acceso_km_por_zona=zona.tolist(), delta_km_por_zona=delta.tolist())


def traslado_interdepartamental():
    """Comparación del mapa de la figura territorial entre DEP y NUE."""
    dep, inter, nueva, _ = ACCESO
    return {"pct_pierde": float(100 * W[nueva > dep].sum()), "dep_km": float(W @ dep),
            "nue_km": float(W @ nueva), "pct_mas_cerca": float(100 * W[nueva < np.minimum(dep, inter)].sum())}
