"""Arma el documento final (PDF) a partir de los .md de partes/, con el formato de la USFX.

Convenciones del Markdown (además de CommonMark + tablas):
  ![#id Título. Fuente: ... Herramienta: ...](ruta)       figura numerada; `#id|h` = página horizontal
  Tabla: #id Título de la tabla                          línea justo antes de una tabla → «Tabla N. Título»
  @fig:id  @tab:id                                       referencias cruzadas → «figura N», «tabla N»
  \\salto                                                 salto de página
El índice general, el de figuras y el de tablas se paginan en dos pasadas (la primera imprime «000»).
Uso: python generar_documento.py   → Examen_final_SIS395_ValenciaMedinaFreddyDaniel.pdf
"""
import html, re, subprocess, sys
from pathlib import Path

from markdown_it import MarkdownIt

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "herramientas"))
from navegador import Navegador

RAIZ = AQUI.parent.parent                     # examen_final/: lo sirve el HTTP local
SALIDA = AQUI / "Examen_final_SIS395_ValenciaMedinaFreddyDaniel.pdf"
TITULO = "Reingeniería del sistema de transporte terrestre de Sucre"
SUBTITULO = "Una terminal en tres edificios: de tres instalaciones sueltas a un sistema coordinado"
INTEGRANTES = ["Choque Barrientos Juan Manuel", "Gutiérrez Montiel Daniel", "Valencia Medina Freddy Daniel"]
DOCENTE = "[Docente de la materia]"
FECHA = "Sucre, diciembre de 2026"

CARATULA = f"""
<section class="caratula">
  <p class="universidad">UNIVERSIDAD MAYOR REAL Y PONTIFICIA DE SAN FRANCISCO XAVIER DE CHUQUISACA</p>
  <p class="negrita">FACULTAD DE CIENCIAS Y TECNOLOGÍA</p>
  <p class="logo"><img src="img/logo_caratula.png" alt=""></p>
  <p class="negrita">EXAMEN FINAL · CASO DE ESTUDIO</p>
  <p class="titulo">{TITULO.upper()}</p>
  <p class="subtitulo">{SUBTITULO}</p>
  <table class="datos">
    <tr><td>INTEGRANTES:</td><td>{"<br>".join(INTEGRANTES)}</td></tr>
    <tr><td>CARRERA:</td><td>Ingeniería de Sistemas</td></tr>
    <tr><td>MATERIA:</td><td>SIS-395 Reingeniería de Sistemas</td></tr>
    <tr><td>DOCENTE:</td><td>{DOCENTE}</td></tr>
  </table>
  <p class="fecha">{FECHA}</p>
</section>
"""

CSS = """
@page { size: letter; margin: 2.2cm 2cm 2cm 2.5cm;
  @top-right { content: "SIS-395 · Reingeniería del transporte terrestre de Sucre"; font: 8.5pt 'Liberation Sans', Arial, sans-serif; color: #6b7280; }
  @bottom-right { content: counter(page); font: 9.5pt 'Liberation Sans', Arial, sans-serif; } }
@page :first { @top-right { content: none; } @bottom-right { content: none; } }
html { font-family: 'Liberation Sans', Arial, sans-serif; font-size: 11pt; line-height: 1.42; color: #111; }
body { margin: 0; }
p, li { text-align: justify; hyphens: auto; orphans: 3; widows: 3; }
h1 { font-size: 17pt; color: #12305f; break-before: page; margin: 0 0 .6em; line-height: 1.25; }
h2 { font-size: 13.5pt; color: #12305f; margin: 1.3em 0 .45em; break-after: avoid; line-height: 1.3; }
h3 { font-size: 11.5pt; color: #1f4fa3; margin: 1.05em 0 .35em; break-after: avoid; }
h4 { font-size: 11pt; margin: .9em 0 .3em; break-after: avoid; }
a { color: inherit; text-decoration: none; }
strong { color: #000; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; }
pre { background: #f4f5f7; border: 1px solid #dde1e7; padding: 7px 10px; line-height: 1.3; white-space: pre-wrap; font-size: 9pt; break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: .3em 0 1.1em; font-size: 9pt; line-height: 1.28; }
th, td { border: 1px solid #b8bfca; padding: 3px 5px; vertical-align: top; text-align: left; }
th { background: #12305f; color: #fff; font-weight: bold; }
tr { break-inside: avoid; }
table.corta { break-inside: avoid; }
tbody tr:nth-child(even) td { background: #f6f8fb; }
.tcap { font-size: 9.5pt; font-weight: bold; color: #12305f; margin: .9em 0 .2em; break-after: avoid; text-align: left; }
blockquote { margin: .8em 0; padding: .35em .9em; border-left: 4px solid #1f4fa3; background: #eef3fb; break-inside: avoid; }
blockquote p { margin: .3em 0; }
figure { margin: .7em 0 1em; text-align: center; break-inside: avoid; }
figure img { max-width: 100%; max-height: 19.5cm; }
figcaption { font-size: 9pt; line-height: 1.3; margin-top: .35em; text-align: left; color: #333; }
figcaption b { color: #12305f; }
section.hz { break-before: page; break-after: page; position: relative; height: 23.4cm; width: 17cm; overflow: hidden; }
section.hz figure { position: absolute; top: 0; left: 0; width: 23.4cm; height: 16.9cm; margin: 0;
  transform-origin: top left; transform: translateY(23.4cm) rotate(-90deg);
  display: flex; flex-direction: column; justify-content: center; align-items: center; }
section.hz figure img { max-width: 23.4cm; max-height: 15.2cm; object-fit: contain; }
section.hz figcaption { width: 23.4cm; }
hr { display: none; }
.caratula { text-align: center; break-after: page; hyphens: manual; }
h1, h2, h3, h4, .caratula p, figcaption, th { hyphens: manual; }
.caratula p { text-align: center; margin: 0; }
.caratula .universidad { font-size: 16pt; font-weight: bold; margin-top: .2cm; }
.caratula .negrita { font-weight: bold; font-size: 12pt; margin-top: .3cm; }
.caratula .logo img { width: 5.2cm; margin: .9cm 0 .7cm; }
.caratula .titulo { font-size: 18pt; font-weight: bold; color: #12305f; margin: .5cm 1cm .3cm; line-height: 1.25; }
.caratula .subtitulo { font-size: 12.5pt; font-style: italic; margin: 0 1.5cm 1.4cm; color: #333; }
.caratula .datos { width: auto; margin: 0 auto; font-size: 11.5pt; border: none; }
.caratula .datos td { border: none; padding: 2px 8px; background: none !important; text-align: left; }
.caratula .datos td:first-child { font-weight: bold; }
.caratula .fecha { margin-top: 1.6cm; font-weight: bold; font-size: 12pt; }
.indice { break-after: page; }
.indice h1 { break-before: auto; }
.indice ol { list-style: none; padding: 0; margin: 0; }
.indice li { display: flex; text-align: left; line-height: 1.45; font-size: 10pt; }
.indice li .t { flex: 0 1 auto; }
.indice li.n1 { font-weight: bold; margin-top: .45em; font-size: 10.5pt; }
.indice li.n3 { padding-left: 1.3em; font-size: 9.5pt; color: #333; }
.indice li.f { font-size: 9.5pt; }
.indice .relleno { flex: 1 1 auto; border-bottom: 1px dotted #888; margin: 0 .4em .32em; }
.salto { break-after: page; }
"""


def slug(t):
    t = re.sub(r"[^\w\- ]", "", t.strip().lower())
    return t.replace(" ", "-")


def preparar(md):
    """Numera figuras y tablas en orden y resuelve @fig:/@tab:."""
    figs, tabs = {}, {}
    for m in re.finditer(r"!\[#([\w-]+)(\|h)?\s|^Tabla:\s+#([\w-]+)", md, re.M):
        if m.group(1):
            figs[m.group(1)] = len(figs) + 1
        else:
            tabs[m.group(3)] = len(tabs) + 1
    def ref(m):
        tipo, id = m.group(1), m.group(2)
        d = figs if tipo == "fig" else tabs
        if id not in d:
            raise KeyError(f"referencia sin destino: @{tipo}:{id}")
        return f"{'figura' if tipo == 'fig' else 'tabla'} {d[id]}"
    md = re.sub(r"@(fig|tab):([\w-]+)", ref, md)
    lista_t = []
    def tcap(m):
        n = tabs[m.group(1)]
        lista_t.append((n, m.group(2).strip()))
        return f"TABLACAP{n}|{m.group(2).strip()}"
    md = re.sub(r"^Tabla:\s+#([\w-]+)\s+(.+)$", tcap, md, flags=re.M)
    return md, figs, lista_t


def a_html(md):
    mdi = MarkdownIt("commonmark", {"html": False, "typographer": False}).enable("table")
    tokens = mdi.parse(md)
    titulos = []
    for k, t in enumerate(tokens):
        if t.type == "heading_open" and t.tag in ("h1", "h2", "h3"):
            texto = "".join(c.content for c in tokens[k + 1].children if c.type in ("text", "code_inline"))
            a = slug(texto)
            t.attrSet("id", a)
            titulos.append((t.tag, texto, a))
    out = mdi.renderer.render(tokens, mdi.options, {})
    lista_f = []

    def fig(m):
        src, alt = m.group(1), html.unescape(m.group(2))
        mm = re.match(r"#([\w-]+)(\|h)?\s+(.*)", alt, re.S)
        horizontal = bool(mm.group(2))
        texto = mm.group(3)
        n = len(lista_f) + 1
        titulo = re.split(r"\s+Fuente:", texto)[0]
        lista_f.append((n, titulo))
        partes = re.split(r"(\s+Fuente:|\s+Herramienta:)", texto)
        cap = html.escape(partes[0])
        for i in range(1, len(partes), 2):
            cap += f"<br><i>{html.escape(partes[i].strip())}</i>{html.escape(partes[i + 1])}"
        f = f'<figure><img src="{src}" alt=""><figcaption><b>Figura {n}.</b> {cap}</figcaption></figure>'
        return f'<section class="hz">{f}</section>' if horizontal else f
    out = re.sub(r'<p><img src="([^"]+)" alt="([^"]*)"\s*/?></p>', fig, out)
    out = re.sub(r"<p>TABLACAP(\d+)\|(.+?)</p>", lambda m: f'<p class="tcap">Tabla {m.group(1)}. {m.group(2)}</p>', out)
    out = out.replace("<p>\\salto</p>", '<div class="salto"></div>')
    out = re.sub(r"<table>(.*?)</table>", lambda m: ('<table class="corta">' if m.group(1).count("<tr>") <= 12 else "<table>") + m.group(1) + "</table>", out, flags=re.S)
    return out, titulos, lista_f


def indices(titulos, pags, figs, pf, tabs, pt):
    fila = lambda cls, t, a, p: (f'<li class="{cls}"><a class="t" href="#{a}">{html.escape(t)}</a>'
                                 f'<span class="relleno"></span><span>{p}</span></li>')
    s = '<section class="indice"><h1>Índice</h1><ol>'
    s += "".join(fila(f"n{n[1]}", t, a, p) for (n, t, a), p in zip(titulos, pags)) + "</ol></section>"
    s += '<section class="indice"><h1>Índice de figuras</h1><ol>'
    s += "".join(fila("f", f"Figura {n}. {t}", "", p) for (n, t), p in zip(figs, pf)) + "</ol>"
    s += '<h1 style="margin-top:1.2em">Índice de tablas</h1><ol>'
    s += "".join(fila("f", f"Tabla {n}. {t}", "", p) for (n, t), p in zip(tabs, pt)) + "</ol></section>"
    return s


def plano(t):
    return re.sub(r"\s+", " ", t).strip().lower()


def buscar(hojas, desde, textos):
    res, actual = [], desde
    for t in textos:
        b = plano(t)[:48]
        p = next((i for i in range(actual, len(hojas)) if b in hojas[i]), None)
        if p is None:
            p = next((i for i in range(desde, len(hojas)) if b in hojas[i]), None)
        res.append("" if p is None else str(p + 1))
        if p is not None:
            actual = p
    return res


def main():
    md = "\n\n".join(p.read_text(encoding="utf-8") for p in sorted((AQUI / "partes").glob("*.md")))
    md, _, tabs = preparar(md)
    cuerpo, titulos, figs = a_html(md)

    def pagina(pags, pf, pt):
        return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{TITULO}</title><style>{CSS}</style></head>'
                f"<body>{CARATULA}{indices(titulos, pags, figs, pf, tabs, pt)}<main>{cuerpo}</main></body></html>")

    temporal = AQUI / "_documento.html"
    with Navegador(RAIZ) as nav:
        temporal.write_text(pagina(["000"] * len(titulos), ["000"] * len(figs), ["000"] * len(tabs)), encoding="utf-8")
        nav.pdf(temporal, SALIDA)
        hojas = subprocess.run(["pdftotext", "-layout", str(SALIDA), "-"], capture_output=True, text=True).stdout.split("\f")
        desde = next(i for i in range(2, len(hojas)) if len(re.findall(r"000\s*$", hojas[i], re.M)) < 2)
        hp = [plano(h) for h in hojas]
        pags = buscar(hp, desde, [t for _, t, _ in titulos])
        pf = buscar(hp, desde, [f"figura {n}." for n, _ in figs])
        pt = buscar(hp, desde, [f"tabla {n}." for n, _ in tabs])
        temporal.write_text(pagina(pags, pf, pt), encoding="utf-8")
        nav.pdf(temporal, SALIDA)
    n = subprocess.run(["pdfinfo", str(SALIDA)], capture_output=True, text=True).stdout
    print(SALIDA.name, re.search(r"Pages:\s+(\d+)", n).group(1), "páginas;", len(figs), "figuras;", len(tabs), "tablas")
    faltan = [t for (_, t, _), p in zip(titulos, pags) if not p]
    if faltan:
        print("Títulos sin página:", faltan[:8])


if __name__ == "__main__":
    main()
