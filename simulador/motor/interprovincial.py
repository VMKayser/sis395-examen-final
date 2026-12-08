"""Oferta interprovincial didáctica y llegadas de pasajeros por tipo de recorrido."""

from functools import lru_cache

import numpy as np

from .datos import GRUPOS, REPARTO_IP

TIPOS = ((288, 65), (202, 140), (86, 300))
MINUTOS = np.arange(300, 1140)
PERFIL = 1 + 1.5 * np.exp(-((MINUTOS - 450) / 60) ** 2) + np.exp(-((MINUTOS - 870) / 70) ** 2)
PESOS = PERFIL / PERFIL.sum()
ACUMULADO = np.cumsum(PESOS)


@lru_cache(maxsize=512)
def horario(cantidad):
    """Cuantiles de la demanda horaria, como en el estudio."""
    return MINUTOS[np.searchsorted(ACUMULADO, (np.arange(cantidad) + 0.5) / cantidad)]


def programar(rng, llegadas, horas, informados, capacidad, identificar=False):
    azar = rng.random((2, len(llegadas)))
    conoce = azar[0] < informados
    j = np.searchsorted(horas, llegadas)
    derecha = np.minimum(j, len(horas) - 1)
    izquierda = np.maximum(j - 1, 0)
    cercana = np.where(np.abs(horas[derecha] - llegadas) < np.abs(horas[izquierda] - llegadas), derecha, izquierda)
    j = np.where(conoce, cercana, j)
    llegadas = np.maximum(300, np.where(conoce, horas[cercana] - (5 + 15 * azar[1]), llegadas))

    orden = np.argsort(j, kind="stable")
    if identificar:
        llegadas = np.column_stack((np.arange(len(llegadas)), llegadas))
    limites = np.searchsorted(j[orden], np.arange(len(horas) + 1))
    grupos = []
    pasado = 0
    for i, t in enumerate(horas):
        fin = min(limites[i + 1], pasado + capacidad)
        grupos.append((int(t), llegadas[orden[pasado:fin]]))
        pasado = fin
    return grupos, llegadas[orden[pasado:]]


def por_llenado(llegadas, capacidad, espera_max):
    grupos = []
    i = 0
    while i < len(llegadas):
        tope = llegadas[i] + espera_max
        fin = min(i + capacidad, np.searchsorted(llegadas, tope, side="right"))
        hora = llegadas[fin - 1] if fin - i == capacidad else tope
        grupos.append((float(hora), llegadas[i:fin]))
        i = fin
    return grupos


def planificar(p, politica, factor, rng, *, identificar=False):
    """Devuelve salidas, pasajeros asignados y los que esperan el servicio siguiente."""
    capacidad = round(p["asientos"])
    escala_oferta = p["salidas_ip"] / 48 * factor
    viajes, pendientes = [], []
    # La distancia es una clase de servicio. El corredor se reparte con las proporciones del estudio.
    saldo = np.zeros(4)
    reparto = np.asarray(REPARTO_IP)
    desplazamiento = 0
    for tipo, (referencia, km) in enumerate(TIPOS):
        demanda = referencia * escala_oferta * capacidad / 40 * p["ocup_ip"] / 0.3
        n = rng.poisson(demanda)
        llegadas = np.sort(rng.choice(MINUTOS, size=n, p=PESOS) + rng.random(n))
        if politica == "por_llenado":
            grupos = por_llenado(llegadas, capacidad, p["espera_max_llenado"])
            sin_bus = np.empty(0)
        else:
            rol = politica == "rol_compartido"
            actual = max(1, round(referencia * escala_oferta / 12))
            cantidad = max(1, round(demanda / (capacidad * p["ocup_meta_ip"]))) if rol else actual
            informados = p["informados_ip_rol" if rol else "informados_ip_hoy"]
            grupos, sin_bus = programar(rng, llegadas, horario(cantidad), informados, capacidad, identificar)
        if identificar and politica == "por_llenado":
            idx = 0
            for i, (t, pax) in enumerate(grupos):
                grupos[i] = (t, np.column_stack((np.arange(idx, idx + len(pax)), pax)))
                idx += len(pax)
        grupo_final = GRUPOS[3]
        for t, pax in grupos:
            saldo += reparto
            i = int(saldo.argmax())
            saldo[i] -= 1
            grupo_final = GRUPOS[i + 3]
            if identificar:
                pax[:, 0] += desplazamiento
            viajes.append((t, grupo_final, tipo, km, pax))
        if sin_bus.size:
            if identificar:
                sin_bus[:, 0] += desplazamiento
            pendientes.append((grupo_final, sin_bus))
        desplazamiento += n
    return viajes, pendientes
