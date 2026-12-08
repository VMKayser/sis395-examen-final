"""Genera la copia del simulador que la interfaz usa sin conexión al servidor."""

import argparse
import json
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from zoneinfo import ZoneInfo

from . import api
from .datos import CONFIGURACIONES, EVENTOS, RAIZ
from .procesos import BLOQUEO_SUR, CONTINGENCIAS

DESTINO = RAIZ / "simulador/web/datos/instantanea.json"
LIMITE = 15_000_000
CON_PRECISION = frozenset({"entrada", "catalogo", "verificacion", "factor_demanda", "factor",
                           "escenarios_crecimiento", "pico_temporada_vs_andenes", "umbral",
                           "comparar", "sensibilidad", "procesos", "procesos_simulados"})


def redondear(valor):
    if isinstance(valor, float):
        return round(valor, 1)
    if isinstance(valor, dict):
        return {k: v if k in CON_PRECISION else redondear(v) for k, v in valor.items()}
    if isinstance(valor, list):
        return [redondear(v) for v in valor]
    return valor


def exportar(replicas=200):
    simulaciones = {}
    for config in CONFIGURACIONES:
        for evento in EVENTOS:
            clave = f"{config}|{evento}"
            simulaciones[clave] = api.simular(dict(configuracion=config, evento=evento, semilla=11, replicas=replicas))
    for config in ("A0", "D"):
        simulaciones[f"{config}|E1|bloqueo_S"] = api.simular(
            dict(configuracion=config, evento="E1", semilla=11, replicas=replicas,
                 bloqueos=BLOQUEO_SUR))
    procesos_simulados = {f"{par}|E1": api.simular_procesos(dict(par=par, evento="E1", semilla=11))
                          for par in ("venta", "despacho", "interprovincial")}
    for contingencia, (evento, *_) in CONTINGENCIAS.items():
        clave_operativa = "D|E1|bloqueo_S" if contingencia == "bloqueo" else f"D|{evento}"
        procesos_simulados[f"contingencias|{evento}|{contingencia}"] = api.simular_procesos(
            dict(par="contingencias", evento=evento, contingencia=contingencia, semilla=11),
            simulacion_operativa=simulaciones[clave_operativa] if replicas == 200 else None)
    instantanea = dict(generado=datetime.now(ZoneInfo("America/La_Paz")).isoformat(timespec="seconds"),
                       mapa=api.mapa(), catalogo=api.catalogo(), simulaciones=simulaciones,
                       montecarlo=api.montecarlo({}),
                       transicion={g: api.transicion({"crecimiento": g}) for g in ("base", "bajo", "alto")},
                       verificacion=api.verificar(),
                       comparar={e: api.comparar({"evento": e}) for e in EVENTOS},
                       sensibilidad={"E1": api.sensibilidad({"evento": "E1"})},
                       procesos=api.procesos(), procesos_simulados=procesos_simulados)
    bytes_json = json.dumps(redondear(instantanea), ensure_ascii=False, allow_nan=False,
                            separators=(",", ":")).encode("utf-8")
    if len(bytes_json) >= LIMITE:
        raise ValueError(f"La instantánea ocupa {len(bytes_json):,} bytes y debe quedar por debajo de {LIMITE:,}.")
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    temporal = None
    try:
        with NamedTemporaryFile(mode="wb", prefix=".instantanea-", dir=Path(__file__).parent, delete=False) as archivo:
            temporal = Path(archivo.name)
            archivo.write(bytes_json)
        temporal.chmod(0o644)
        temporal.replace(DESTINO)
    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)
    return len(bytes_json)


if __name__ == "__main__":
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--replicas", type=int, default=200)
    args = argumentos.parse_args()
    tamano = exportar(args.replicas)
    print(f"{DESTINO.relative_to(RAIZ)} · {tamano:,} bytes · {len(CONFIGURACIONES) * len(EVENTOS) + 2} simulaciones")
