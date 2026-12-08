"""Servidor local del simulador de Sucre."""

import json
import sys
from functools import lru_cache, partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from simulador.motor import api

WEB = Path(__file__).resolve().parent / "web"
MAX_CUERPO = 128 * 1024
LECTURAS = {"/api/salud": api.salud, "/api/mapa": api.mapa, "/api/catalogo": api.catalogo,
            "/api/verificar": api.verificar, "/api/procesos": api.procesos}
CALCULOS = {"/api/simular": api.simular, "/api/montecarlo": api.montecarlo, "/api/transicion": api.transicion,
            "/api/comparar": api.comparar, "/api/sensibilidad": api.sensibilidad,
            "/api/procesos/simular": api.simular_procesos}
RECURSOS_FIJOS = {"/api/mapa", "/api/catalogo", "/api/procesos"}


def codificar(datos):
    return json.dumps(datos, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")


@lru_cache(maxsize=len(RECURSOS_FIJOS))
def recurso_fijo(ruta):
    return codificar(LECTURAS[ruta]())


class Solicitud(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def responder(self, cuerpo, estado=200, enviar=True):
        self.send_response(estado)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if enviar:
            self.wfile.write(cuerpo)

    def error_entrada(self, mensaje):
        self.responder(codificar({"error": mensaje}), 400, self.command != "HEAD")

    def lectura(self, enviar):
        url = urlsplit(self.path)
        funcion = LECTURAS.get(url.path)
        if funcion is None:
            self.error_entrada("No existe esta lectura de la API.")
            return
        if url.path in RECURSOS_FIJOS:
            cuerpo = recurso_fijo(url.path)
        else:
            opciones = {k: v[-1] for k, v in parse_qs(url.query).items()}
            cuerpo = codificar(funcion(opciones))
        self.responder(cuerpo, enviar=enviar)

    def do_GET(self):
        if urlsplit(self.path).path.startswith("/api/"):
            self.lectura(enviar=True)
        else:
            super().do_GET()

    def do_HEAD(self):
        if urlsplit(self.path).path.startswith("/api/"):
            self.lectura(enviar=False)
        else:
            super().do_HEAD()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        ruta = urlsplit(self.path).path
        if ruta not in CALCULOS:
            self.error_entrada("No existe este cálculo de la API.")
            return
        try:
            longitud = int(self.headers.get("Content-Length", "0"))
            if not 0 < longitud <= MAX_CUERPO:
                raise api.EntradaInvalida("El cuerpo JSON debe tener entre 1 y 131072 bytes.")
            try:
                entrada = json.loads(self.rfile.read(longitud).decode("utf-8"))
            except (ValueError, UnicodeError, RecursionError):
                raise api.EntradaInvalida("El cuerpo debe ser un objeto JSON válido en UTF-8.") from None
            resultado = CALCULOS[ruta](entrada)
        except api.EntradaInvalida as error:
            self.error_entrada(str(error))
            return
        self.responder(codificar(resultado))


def crear_servidor(puerto=8765):
    return ThreadingHTTPServer(("127.0.0.1", puerto), partial(Solicitud, directory=str(WEB)))


if __name__ == "__main__":
    with crear_servidor() as servidor:
        print("Simulador de Sucre en http://127.0.0.1:8765", flush=True)
        servidor.serve_forever()
