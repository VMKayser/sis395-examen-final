"""Chromium headless manejado por CDP: capturas PNG de un elemento y PDF de una página.

Usa el Chromium de Playwright (~/.cache/ms-playwright/chromium_headless_shell-*), que ve el home
y no depende de Flatpak. Las páginas se sirven por HTTP local desde `raiz`.

    with Navegador(raiz) as nav:
        nav.captura("diagramas/contexto.html", "figuras/contexto.png", selector="#lienzo")
        nav.pdf("documento/documento.html", "documento/Examen_final.pdf")
"""
import asyncio, base64, functools, glob, http.server, json, os, subprocess, sys, threading, time, urllib.request
from pathlib import Path

import websockets

CHROME = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))[-1]


class _Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class Navegador:
    PUERTO = 9351

    def __init__(self, raiz):
        self.raiz = Path(raiz).resolve()

    def __enter__(self):
        servir = functools.partial(_Silencioso, directory=str(self.raiz))
        self.web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), servir)
        threading.Thread(target=self.web.serve_forever, daemon=True).start()
        self.perfil = Path("/tmp/claude-1000/sis395_navegador")
        self.proc = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={self.perfil}", "--no-first-run",
                                      "--hide-scrollbars", f"--remote-debugging-port={self.PUERTO}", "about:blank"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(150):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{self.PUERTO}/json/version", timeout=1); break
            except OSError:
                time.sleep(0.2)
        else:
            sys.exit("Chromium no abrió el puerto de depuración")
        return self

    def __exit__(self, *_):
        self.web.shutdown()
        self.proc.terminate()
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()

    # ------------------------------------------------------------------ CDP
    async def _sesion(self, ruta, trabajo, ancho=1400, alto=900, escala=2):
        pestanas = json.load(urllib.request.urlopen(f"http://127.0.0.1:{self.PUERTO}/json"))
        destino = next(p for p in pestanas if p["type"] == "page")["webSocketDebuggerUrl"]
        async with websockets.connect(destino, max_size=1024 * 2**20) as ws:
            n = 0

            async def cmd(metodo, **params):
                nonlocal n
                n += 1
                await ws.send(json.dumps({"id": n, "method": metodo, "params": params}))
                while True:
                    r = json.loads(await ws.recv())
                    if r.get("id") == n:
                        if "error" in r:
                            raise RuntimeError(f"{metodo}: {r['error']}")
                        return r["result"]

            await cmd("Emulation.setDeviceMetricsOverride", width=ancho, height=alto, deviceScaleFactor=escala, mobile=False)
            url = f"http://127.0.0.1:{self.web.server_port}/{Path(ruta).resolve().relative_to(self.raiz)}"
            await cmd("Page.navigate", url=url)
            for _ in range(300):
                e = await cmd("Runtime.evaluate", returnByValue=True, expression="location.href + '|' + document.readyState")
                if e["result"]["value"] == url + "|complete":
                    break
                await asyncio.sleep(0.1)
            await cmd("Runtime.evaluate", awaitPromise=True, expression=(
                "new Promise(listo => document.fonts.ready.then(() => Promise.all([...document.images].map(i =>"
                " i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; })))).then(() =>"
                " (window.__listo || Promise.resolve()).catch(e => console.error(e)).finally(listo)))"))
            await asyncio.sleep(0.15)
            return await trabajo(cmd)

    def captura(self, ruta, salida, selector="#lienzo", ancho=1400, escala=2):
        async def trabajo(cmd):
            r = await cmd("Runtime.evaluate", returnByValue=True, expression=(
                f"(() => {{ const b = document.querySelector('{selector}').getBoundingClientRect();"
                " return [b.x, b.y, b.width, b.height]; })()"))
            x, y, w, h = r["result"]["value"]
            await cmd("Emulation.setDeviceMetricsOverride", width=max(ancho, int(x + w + 2)), height=int(y + h + 2),
                      deviceScaleFactor=escala, mobile=False)
            img = await cmd("Page.captureScreenshot", format="png", captureBeyondViewport=True,
                            clip={"x": x, "y": y, "width": w, "height": h, "scale": 1})
            Path(salida).write_bytes(base64.b64decode(img["data"]))
        asyncio.run(self._sesion(ruta, trabajo, ancho=ancho, escala=escala))

    def pdf(self, ruta, salida):
        async def trabajo(cmd):
            r = await cmd("Page.printToPDF", preferCSSPageSize=True, printBackground=True, displayHeaderFooter=False,
                          generateDocumentOutline=True, generateTaggedPDF=True)
            Path(salida).write_bytes(base64.b64decode(r["data"]))
        asyncio.run(self._sesion(ruta, trabajo))

    def evaluar(self, ruta, expresion):
        async def trabajo(cmd):
            r = await cmd("Runtime.evaluate", returnByValue=True, awaitPromise=True, expression=expresion)
            return r["result"].get("value")
        return asyncio.run(self._sesion(ruta, trabajo))
