"""Mini lenguaje para dibujar diagramas en SVG con coordenadas explícitas.

    d = Diagrama(1400, 900)
    d.caja("a", 100, 100, 200, 70, "Texto\\nen dos líneas", "actor")
    d.flecha("a", "b", "etiqueta")
    html = d.html()   # página con <div id="lienzo"> para capturar con Chromium
"""
import html as H
import math

CSS = """
@font-face { font-family: F; src: local('Fira Sans'); }
body { margin: 0; background: #fff; }
#lienzo { display: inline-block; background: #fff; padding: 14px; }
svg { font-family: 'Fira Sans', 'DejaVu Sans', sans-serif; }
.t { fill: #1d2433; font-size: 15px; }
.tb { font-weight: 600; }
.chico { font-size: 12.5px; fill: #4a5161; }
.etq { font-size: 12px; fill: #3b4252; }
.titulo { font-size: 19px; font-weight: 700; fill: #12305f; }
.sub { font-size: 13px; fill: #5a6170; }
"""

ESTILOS = {
    # clase: (relleno, borde, ancho de borde, clase de texto, guiones)
    "n": ("#ffffff", "#5a6170", 1.4, "t", None),
    "actor": ("#eef3fb", "#1f4fa3", 1.6, "t", None),
    "sistema": ("#f6f8fc", "#12305f", 2.4, "t tb", None),
    "terminal": ("#ffffff", "#1f4fa3", 1.8, "t tb", None),
    "obra": ("#fff6f0", "#b3261e", 1.8, "t tb", "6 4"),
    "informal": ("#fafafa", "#8a8f99", 1.4, "t", "4 3"),
    "problema": ("#b3261e", "#7d1a15", 2, "t tb blanco", None),
    "efecto": ("#fdeceb", "#b3261e", 1.5, "t", None),
    "causa": ("#fff4dc", "#b07800", 1.5, "t", None),
    "raiz": ("#f3e8d0", "#7a5600", 1.5, "t", None),
    "tobe": ("#e9f6ee", "#1d7a46", 1.8, "t", None),
    "tobe2": ("#1d7a46", "#145a33", 2, "t tb blanco", None),
    "azul": ("#1f4fa3", "#12305f", 2, "t tb blanco", None),
    "gris": ("#f1f2f4", "#9aa0aa", 1.2, "t", None),
    "nota": ("#fffbe6", "#d1b24a", 1.2, "t chico", None),
    "zona": ("#f7f9fc", "#c9d3e3", 1.2, "t", "5 4"),
    "zonaverde": ("#f3faf5", "#b9dcc6", 1.2, "t", "5 4"),
    "zonaroja": ("#fdf5f4", "#ebc3c0", 1.2, "t", "5 4"),
    "var": ("#ffffff", "#ffffff", 0, "t", None),
}


class Diagrama:
    def __init__(self, ancho, alto, titulo=None, subtitulo=None):
        self.w, self.h = ancho, alto
        self.el = []
        self.cajas = {}
        self.top = 0
        if titulo:
            self.el.append(f'<text x="0" y="24" class="titulo">{H.escape(titulo)}</text>')
            self.top = 34
        if subtitulo:
            self.el.append(f'<text x="0" y="{self.top + 16}" class="sub">{H.escape(subtitulo)}</text>')
            self.top += 26

    # ------------------------------------------------------------ formas
    def caja(self, id, x, y, w, h, texto, clase="n", r=8, tam=None, alinear="middle", negrita_primera=False):
        y += self.top
        f, b, bw, ct, dash = ESTILOS[clase]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        if clase != "var":
            self.el.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{b}" stroke-width="{bw}"{d}/>')
        self.cajas[id] = (x, y, w, h, "rect")
        self._texto(x, y, w, h, texto, ct, tam, alinear, negrita_primera)
        return id

    def elipse(self, id, cx, cy, rx, ry, texto, clase="n", tam=None):
        cy += self.top
        f, b, bw, ct, dash = ESTILOS[clase]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{b}" stroke-width="{bw}"{d}/>')
        self.cajas[id] = (cx - rx, cy - ry, 2 * rx, 2 * ry, "ellipse")
        self._texto(cx - rx, cy - ry, 2 * rx, 2 * ry, texto, ct, tam, "middle", False)
        return id

    def _texto(self, x, y, w, h, texto, ct, tam, alinear, negrita_primera):
        lineas = texto.split("\n") if texto else []
        tam = tam or (15 if "chico" not in ct else 12.5)
        lh = tam * 1.22
        y0 = y + h / 2 - (len(lineas) - 1) * lh / 2 + tam * 0.35
        blanco = ' style="fill:#ffffff"' if "blanco" in ct else ""
        cls = ct.replace("blanco", "").strip()
        tx = x + w / 2 if alinear == "middle" else x + 10
        for i, l in enumerate(lineas):
            extra = ' font-weight="600"' if negrita_primera and i == 0 else ""
            self.el.append(f'<text x="{tx}" y="{y0 + i * lh:.1f}" text-anchor="{alinear if alinear == "middle" else "start"}" '
                           f'class="{cls}" font-size="{tam}"{blanco}{extra}>{H.escape(l)}</text>')

    def texto(self, x, y, s, clase="etq", anchor="start", tam=None, color=None, negrita=False, rot=None):
        y += self.top
        extra = (f' font-size="{tam}"' if tam else "") + (f' style="fill:{color}"' if color else "") + (' font-weight="600"' if negrita else "")
        if rot:
            extra += f' transform="rotate({rot} {x} {y})"'
        for i, l in enumerate(s.split("\n")):
            self.el.append(f'<text x="{x}" y="{y + i * (tam or 12) * 1.25:.1f}" text-anchor="{anchor}" class="{clase}"{extra}>{H.escape(l)}</text>')

    def linea(self, pts, color="#5a6170", ancho=1.6, dash=None, flecha=True, top=True):
        off = self.top if top else 0
        p = " ".join(f"{x},{y + off}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#m{color[1:]})"' if flecha else ""
        self._marcador(color)
        self.el.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{ancho}"{d}{m}/>')

    def curva(self, p0, c, p1, color="#5a6170", ancho=1.6, dash=None, signo=None, sx=0, sy=0):
        """Curva cuadrática de p0 a p1 con control c; `signo` (+ o −) cerca de la punta."""
        o = self.top
        self._marcador(color)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<path d="M{p0[0]},{p0[1] + o} Q{c[0]},{c[1] + o} {p1[0]},{p1[1] + o}" fill="none" stroke="{color}" '
                       f'stroke-width="{ancho}"{d} marker-end="url(#m{color[1:]})"/>')
        if signo:
            # punto al 85 % de la curva
            t = 0.82
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t ** 2 * p1[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t ** 2 * p1[1]
            col = "#1d7a46" if signo == "+" else "#b3261e"
            self.el.append(f'<text x="{x + sx}" y="{y + o + sy + 6}" text-anchor="middle" font-size="20" font-weight="700" fill="{col}">{signo}</text>')

    def _marcador(self, color):
        mid = f"m{color[1:]}"
        if not any(mid in e for e in self.el if e.startswith("<marker")):
            self.el.insert(0, f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                              f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>')

    # ------------------------------------------------------------ conexiones
    def borde(self, id, hacia):
        x, y, w, h, forma = self.cajas[id]
        cx, cy = x + w / 2, y + h / 2
        dx, dy = hacia[0] - cx, hacia[1] - cy
        if dx == 0 and dy == 0:
            return cx, cy
        if forma == "ellipse":
            a, b = w / 2, h / 2
            t = 1 / math.sqrt((dx / a) ** 2 + (dy / b) ** 2)
            return cx + dx * t, cy + dy * t
        t = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
        return cx + dx * t, cy + dy * t

    def centro(self, id):
        x, y, w, h, _ = self.cajas[id]
        return x + w / 2, y + h / 2

    def lado(self, id, s, f=0.5):
        x, y, w, h, _ = self.cajas[id]
        return {"n": (x + w * f, y), "s": (x + w * f, y + h), "o": (x, y + h * f), "e": (x + w, y + h * f)}[s]

    def flecha(self, a, b, etiqueta=None, color="#5a6170", dash=None, ancho=1.6, desde=None, hasta=None, via=None,
               pos=0.5, dx=0, dy=-6, doble=False, tam=12, anchor="middle"):
        pa = self.lado(a, *desde) if desde else None
        pb = self.lado(b, *hasta) if hasta else None
        if via:
            pa = pa or self.borde(a, (via[0][0], via[0][1] + self.top))
            pb = pb or self.borde(b, (via[-1][0], via[-1][1] + self.top))
            pts = [pa] + [(x, y + self.top) for x, y in via] + [pb]
        else:
            pa = pa or self.borde(a, pb or self.centro(b))
            pb = pb or self.borde(b, pa)
            pts = [pa, pb]
        self._marcador(color)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        ini = f' marker-start="url(#m{color[1:]})"' if doble else ""
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.el.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{ancho}"{d}{ini} marker-end="url(#m{color[1:]})"/>')
        if etiqueta:
            # etiqueta en el tramo más largo
            seg = max(range(len(pts) - 1), key=lambda i: math.dist(pts[i], pts[i + 1]))
            (x0, y0), (x1, y1) = pts[seg], pts[seg + 1]
            x, y = x0 + (x1 - x0) * pos + dx, y0 + (y1 - y0) * pos + dy
            for i, l in enumerate(etiqueta.split("\n")):
                self.el.append(f'<text x="{x:.1f}" y="{y + i * tam * 1.2:.1f}" text-anchor="{anchor}" class="etq" font-size="{tam}" '
                               f'paint-order="stroke" stroke="#ffffff" stroke-width="4" stroke-linejoin="round">{H.escape(l)}</text>')

    def bruto(self, s):
        self.el.append(s)

    # ------------------------------------------------------------ salida
    def svg(self):
        defs = [e for e in self.el if e.startswith("<marker")]
        resto = [e for e in self.el if not e.startswith("<marker")]
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h + self.top}" '
                f'viewBox="0 0 {self.w} {self.h + self.top}"><defs>{"".join(defs)}</defs>{"".join(resto)}</svg>')

    def html(self, css_extra=""):
        return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}{css_extra}</style></head>'
                f'<body><div id="lienzo">{self.svg()}</div></body></html>')
