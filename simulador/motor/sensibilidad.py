"""Comparación analítica y barrido de un supuesto a la vez."""

from collections import defaultdict

import numpy as np

from . import costo, operacion
from .datos import CONFIGURACIONES, GRUPOS, PARAMETROS_PROCESOS, PROPUESTA, base_parametros, parametros
from .transicion import factor as factor_demanda


def evaluador(entrada, configuraciones):
    datos = [CONFIGURACIONES[c] for c in configuraciones]
    asignaciones = [costo.vector(dict(zip(GRUPOS, a))) for _, _, a, _, _ in datos]
    evento = entrada["evento"]
    despacho = [operacion.despacho_efectivo(d, evento) for _, _, _, d, _ in datos]
    via = [v for _, _, _, _, v in datos]
    cantidades = operacion.cantidades_evento(evento)
    factor = factor_demanda(entrada["anio"], entrada["crecimiento"])

    def evaluar(p, *, saldo_andenes=None):
        return costo.evaluar(costo.escalar_demanda(p, factor), asignaciones, despacho, via, cantidades,
                             saldo_andenes=saldo_andenes)

    return evaluar


def comparar(entrada, configuraciones):
    evaluadas = configuraciones if PROPUESTA in configuraciones else [*configuraciones, PROPUESTA]
    evaluar = evaluador(entrada, evaluadas)
    totales, componentes, faltantes = evaluar(base_parametros() | entrada["parametros"])
    costos = [round(float(total)) for total in totales[0]]
    indices = sorted(range(len(evaluadas)), key=totales[0].__getitem__)
    primera, *resto = [i for i in indices if i < len(configuraciones)]
    segunda = resto[0] if resto else None
    propuesta = evaluadas.index(PROPUESTA)
    alternativa = next((i for i in indices if i != propuesta), None)
    por_config = {
        c: dict(costo_social_bs_dia=costos[i], andenes_faltantes=float(faltantes[0, i]),
                desglose_costo={k: float(v[0, i]) for k, v in zip(costo.COMPONENTES, componentes)})
        for i, c in enumerate(configuraciones)
    }
    return dict(entrada=entrada, por_config=por_config, orden=[evaluadas[i] for i in (primera, *resto)],
                ganadora=evaluadas[primera],
                segunda=evaluadas[segunda] if segunda is not None else None,
                margen_bs_dia=costos[segunda] - costos[primera] if segunda is not None else None,
                propuesta=PROPUESTA, propuesta_gana=indices[0] == propuesta,
                margen_propuesta_bs_dia=costos[alternativa] - costos[propuesta] if alternativa is not None else None)


def costos_por_valor(evaluar, p, series, *, saldo_andenes=None):
    """Coloca cada barrido en un bloque de filas con los demás valores fijos."""
    indices = np.cumsum([0, *(len(valores) for valores in series.values())])
    muestras = p.copy()
    for (id_, valores), inicio, fin in zip(series.items(), indices, indices[1:]):
        columna = np.full(indices[-1], p[id_], dtype=float)
        columna[inicio:fin] = valores
        muestras[id_] = columna
    totales, _, _ = evaluar(muestras, saldo_andenes=saldo_andenes)
    return dict(zip(series, np.split(totales, indices[1:-1])))


def umbrales_andenes(evaluar, p, limites, enteros):
    # Excepto perm_id, al variar un supuesto el saldo de andenes es afín o constante.
    extremos = {k: r for k, r in limites.items() if k not in enteros and k != "perm_id"}
    por_terminal = []
    costos_por_valor(evaluar, p, extremos, saldo_andenes=por_terminal)
    saldos = np.asarray(por_terminal)
    umbrales = {}
    for i, (id_, (minimo, maximo)) in enumerate(extremos.items()):
        bajo, alto = saldos[:, 2 * i:2 * i + 2, :].transpose(1, 0, 2)
        cruza = (bajo < 0) != (alto < 0)
        fraccion = -bajo[cruza] / (alto[cruza] - bajo[cruza])
        umbrales[id_] = minimo + fraccion * (maximo - minimo)
    return umbrales


def malla(id_, ficha, minimo, maximo, entero, puntos, umbrales):
    curva = np.linspace(minimo, maximo, puntos)
    if entero:
        curva = np.rint(curva).astype(int)
        exploracion = np.arange(minimo, maximo + 1)
    else:
        exploracion = np.r_[np.linspace(minimo, maximo, 129), umbrales.get(id_, [])]
        if id_ == "perm_id":
            # El pico de andenes salta inmediatamente después de estas duraciones.
            saltos = np.unique(np.concatenate(costo.PARES_HORAS))
            saltos = saltos[(saltos >= minimo) & (saltos < maximo)].astype(float)
            exploracion = np.r_[exploracion, saltos, np.nextafter(saltos, np.inf)]
        if id_ == "factor_via":
            tope = costo.KM[costo.T["NUE"], 0] / costo.RECTA_SUR
            if minimo < tope < maximo:
                exploracion = np.r_[exploracion, tope]
    valores = np.unique(np.r_[exploracion, curva, ficha["bajo"], ficha["alto"]])
    return valores, curva


def refinar_quiebres(evaluar, p, pendientes, limites, enteros):
    configs = tuple(CONFIGURACIONES)
    hallados = defaultdict(list)
    while pendientes:
        por_refinar = defaultdict(list)
        for id_, intervalos in pendientes.items():
            minimo, maximo = limites[id_]
            entero = id_ in enteros
            tolerancia = 1 if entero else (maximo - minimo) * 0.00001
            for a, b, antes, despues in intervalos:
                medio = (a + b) / 2
                if b - a <= tolerancia or medio == a or medio == b:
                    valor = int(b) if entero else float(medio)
                    hallados[id_].append(dict(valor=valor, antes=antes, despues=despues))
                else:
                    por_refinar[id_].append((a, medio, b, antes, despues))
        pendientes = defaultdict(list)
        if not por_refinar:
            break
        costos = costos_por_valor(evaluar, p, {id_: [x[1] for x in intervalos]
                                                for id_, intervalos in por_refinar.items()})
        for id_, intervalos in por_refinar.items():
            ganadoras = costos[id_].argmin(axis=1)
            for (a, medio, b, antes, despues), ganadora in zip(intervalos, ganadoras):
                actual = configs[ganadora]
                if antes != actual:
                    pendientes[id_].append((a, medio, antes, actual))
                if actual != despues:
                    pendientes[id_].append((medio, b, actual, despues))
    return {id_: sorted(saltos, key=lambda q: q["valor"]) for id_, saltos in hallados.items()}


def barrer(entrada, limites, enteros, puntos):
    configs = tuple(CONFIGURACIONES)
    propuesta = configs.index(PROPUESTA)
    alternativas = [i for i, c in enumerate(configs) if c != PROPUESTA]
    evaluar = evaluador(entrada, configs)
    p = base_parametros() | entrada["parametros"]
    fichas = parametros()
    operativos = operacion.parametros_usados()

    def margenes(costos):
        return costos[:, alternativas].min(axis=1) - costos[:, propuesta]

    totales, _, _ = evaluar(p)
    costos_actuales = np.rint(totales).astype(int)
    margen_actual = int(margenes(costos_actuales)[0])
    base = dict(ganadora=configs[totales[0].argmin()], margen_propuesta_bs_dia=margen_actual,
                costos=dict(zip(configs, costos_actuales[0].tolist())))
    umbrales = umbrales_andenes(evaluar, p, {k: v for k, v in limites.items() if k not in PARAMETROS_PROCESOS}, enteros)
    mallas = {k: malla(k, ficha, *limites[k], k in enteros, puntos, umbrales)
              for k, ficha in fichas.items() if k not in PARAMETROS_PROCESOS}
    costos = costos_por_valor(evaluar, p, {k: valores for k, (valores, _) in mallas.items()})
    pendientes = {}
    resultados = []
    for id_, ficha in fichas.items():
        fila = {k: ficha[k] for k in ("id", "nombre", "unidad", "estado", "categoria", "bajo", "base", "alto")}
        minimo, maximo = limites[id_]
        if id_ in PARAMETROS_PROCESOS:
            fila.update(afecta="procesos", actual=p[id_], min=minimo, max=maximo,
                        costo_bajo=base["costos"].copy(), costo_alto=base["costos"].copy(),
                        ganadora_bajo=base["ganadora"], ganadora_alto=base["ganadora"],
                        efecto_margen_bs_dia=dict(bajo=0, alto=0), curva=None, quiebres=[], cambia_en_rango=False)
            resultados.append(fila)
            continue
        valores, curva = mallas[id_]
        totales = costos[id_]
        cambia_costo = bool(np.any(np.ptp(totales, axis=0) > 1e-7))
        operativo = id_ in operativos
        afecta = ("ambos" if operativo else "costo") if cambia_costo else ("operacion" if operativo else None)
        costos_bs = np.rint(totales).astype(int)
        ganadoras = np.asarray(configs)[totales.argmin(axis=1)]
        margen = margenes(costos_bs)
        bajo, alto = np.searchsorted(valores, [ficha["bajo"], ficha["alto"]])
        fila.update(afecta=afecta, actual=p[id_], min=minimo, max=maximo,
                    costo_bajo=dict(zip(configs, costos_bs[bajo].tolist())),
                    costo_alto=dict(zip(configs, costos_bs[alto].tolist())),
                    ganadora_bajo=str(ganadoras[bajo]), ganadora_alto=str(ganadoras[alto]),
                    efecto_margen_bs_dia=dict(bajo=int(margen[bajo]) - margen_actual, alto=int(margen[alto]) - margen_actual),
                    curva=None, quiebres=[], cambia_en_rango=False)
        if cambia_costo:
            puntos_curva = np.searchsorted(valores, curva)
            fila["curva"] = dict(valores=curva.tolist(), margen_propuesta_bs_dia=margen[puntos_curva].tolist(),
                                 ganadora=ganadoras[puntos_curva].tolist())
            cambios = np.flatnonzero(ganadoras[:-1] != ganadoras[1:])
            if cambios.size:
                pendientes[id_] = [(valores[i], valores[i + 1], str(ganadoras[i]), str(ganadoras[i + 1]))
                                   for i in cambios]
        resultados.append(fila)

    quiebres = refinar_quiebres(evaluar, p, pendientes, limites, enteros)
    for fila in resultados:
        fila["quiebres"] = quiebres.get(fila["id"], [])
        fila["cambia_en_rango"] = any(fila["bajo"] <= q["valor"] <= fila["alto"] for q in fila["quiebres"])

    orden = sorted(resultados, key=lambda f: (f["afecta"] == "procesos", f["afecta"] == "operacion",
                                               -max(map(abs, f["efecto_margen_bs_dia"].values()))))
    return dict(base=base, parametros=resultados, orden_por_impacto=[f["id"] for f in orden],
                nota="Un supuesto a la vez; los demás quedan en los valores actuales.")
