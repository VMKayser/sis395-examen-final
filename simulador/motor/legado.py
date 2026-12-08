"""Acceso de solo lectura a los modelos originales de la defensa."""

import importlib
import sys
from functools import cache
from threading import Lock

from .datos import RAIZ

_CARGA = Lock()


@cache
def modelos():
    nombres = ("simular_andenes", "estres", "optimizar", "demanda", "interprovincial",
               "capex_opex", "multicriterio", "viaje_completo", "sensibilidad_csv", "caza_y_pesca")
    with _CARGA:
        ruta = sys.path[:]
        bytecode = sys.dont_write_bytecode
        # Algunos scripts resuelven sus insumos con sys.path[0] en el momento de la carga.
        sys.path.insert(0, str(RAIZ / "modelo"))
        sys.dont_write_bytecode = True
        try:
            return {nombre: importlib.import_module(nombre) for nombre in nombres}
        finally:
            sys.path[:] = ruta
            sys.dont_write_bytecode = bytecode
