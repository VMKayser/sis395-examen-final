"""Prototipo de feed GTFS (General Transit Feed Specification) con las salidas interdepartamentales de Sucre.

GTFS es el formato abierto que leen Google Maps y otras aplicaciones de transporte. Con este
archivo, las salidas de Sucre podrían aparecer en esas aplicaciones. Es un PROTOTIPO:
  - las 53 salidas son las listadas en línea el 29-11-2026 (12Go y Tickets Bolivia);
  - las coordenadas de destino son las del centro de cada ciudad (aproximadas);
  - las duraciones de viaje son estimadas (marcadas en el campo de comentarios del README).
El prototipo tiene origen y destino por viaje. En el TO-BE, el operador confirma las paradas
intermedias por salida, con su secuencia, horas y permisos de embarque y desembarque,
y la plataforma genera el feed desde el registro maestro.

Uso: python generar_gtfs.py  → gtfs_sucre_prototipo.zip (y valida su estructura)
"""
import csv, io, sys, zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SAL = AQUI.parent.parent / "datos" / "salidas_interdepartamentales.csv"

DEST = {  # destino: (lat, lon aproximados del centro, duración estimada en minutos)
    "Potosí": (-19.5836, -65.7531, 180), "Uyuni": (-20.4597, -66.8250, 450), "Tupiza": (-21.4428, -65.7194, 480),
    "Villazón": (-22.0866, -65.5942, 600), "Tarija": (-21.5355, -64.7296, 660), "Yacuiba": (-22.0153, -63.6775, 840),
    "Oruro": (-17.9833, -67.1250, 540), "La Paz": (-16.4955, -68.1336, 720), "Santa Cruz": (-17.7833, -63.1821, 780),
    "Cochabamba": (-17.3895, -66.1568, 600),
}


def hhmmss(m):
    return f"{m // 60:02d}:{m % 60:02d}:00"   # GTFS admite horas > 24 para viajes que pasan la medianoche


def main():
    filas = list(csv.DictReader(open(SAL, encoding="utf-8")))
    archivos = {
        "agency.txt": [["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang"],
                       ["SUCRE", "Operadores de la Terminal de Buses de Sucre (prototipo consolidado)", "https://example.org/terminales-sucre",
                        "America/La_Paz", "es"]],
        "stops.txt": [["stop_id", "stop_name", "stop_lat", "stop_lon", "stop_desc"],
                      ["SRE_DEP", "Sucre, Terminal de Buses (Av. Ostria Gutiérrez)", "-19.03967", "-65.24679", "Complejo noreste"]]
                     + [[f"DST_{i}", f"{d} (centro de la ciudad)", f"{v[0]}", f"{v[1]}", "coordenada aproximada"] for i, (d, v) in enumerate(DEST.items())],
        "routes.txt": [["route_id", "agency_id", "route_short_name", "route_long_name", "route_type"]]
                      + [[f"R{i}", "SUCRE", d[:12], f"Sucre - {d}", "3"] for i, d in enumerate(DEST)],
        "calendar.txt": [["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "start_date", "end_date"],
                         ["DIARIO", "1", "1", "1", "1", "1", "1", "1", "20261201", "20271130"]],
        "trips.txt": [["route_id", "service_id", "trip_id", "trip_headsign"]],
        "stop_times.txt": [["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"]],
    }
    idx = {d: i for i, d in enumerate(DEST)}
    for k, f in enumerate(filas):
        d = f["destino"]; i = idx[d]
        h, m = map(int, f["hora"].split(":")); t0 = h * 60 + m
        trip = f"T{k:03d}"
        archivos["trips.txt"].append([f"R{i}", "DIARIO", trip, d])
        archivos["stop_times.txt"].append([trip, hhmmss(t0), hhmmss(t0), "SRE_DEP", "1"])
        t1 = t0 + DEST[d][2]
        archivos["stop_times.txt"].append([trip, hhmmss(t1), hhmmss(t1), f"DST_{i}", "2"])
    salida = AQUI / "gtfs_sucre_prototipo.zip"
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, filas_ in archivos.items():
            b = io.StringIO()
            csv.writer(b, lineterminator="\n").writerows(filas_)
            z.writestr(nombre, b.getvalue())
    # validación mínima de estructura (referencias cruzadas y campos obligatorios)
    leer = lambda n: list(csv.DictReader(io.StringIO(zipfile.ZipFile(salida).read(n).decode())))
    stops = {r["stop_id"] for r in leer("stops.txt")}; rutas = {r["route_id"] for r in leer("routes.txt")}
    viajes = leer("trips.txt"); st = leer("stop_times.txt")
    assert all(v["route_id"] in rutas for v in viajes), "trip con ruta inexistente"
    assert all(s["stop_id"] in stops for s in st), "stop_time con parada inexistente"
    assert {v["trip_id"] for v in viajes} == {s["trip_id"] for s in st}, "viajes sin horarios"
    print(f"{salida.name}: {len(viajes)} viajes, {len(rutas)} rutas, {len(stops)} paradas — estructura válida")


if __name__ == "__main__":
    main()
