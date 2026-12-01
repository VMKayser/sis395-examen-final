"""Diagramas del documento (SVG → PNG con Chromium). Uso: python hacer_diagramas.py [nombre ...]"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent / "herramientas"))
from svg import Diagrama
from navegador import Navegador

FIG = AQUI.parent.parent / "figuras"
AZ, RO, VE, GR, AM = "#1f4fa3", "#b3261e", "#1d7a46", "#5a6170", "#b07800"
DIAG = {}


def diagrama(f):
    DIAG[f.__name__] = f
    return f


def h(d, x0, x1, y, etq=None, color=GR, dy=-7, dash=None, tam=12, ancho=1.6):
    d.linea([(x0, y), (x1, y)], color=color, dash=dash, ancho=ancho)
    if etq:
        d.texto((x0 + x1) / 2, y + dy, etq, anchor="middle", tam=tam)


def v(d, x, y0, y1, etq=None, color=GR, dx=8, dash=None, tam=12, anchor="start", ancho=1.6):
    d.linea([(x, y0), (x, y1)], color=color, dash=dash, ancho=ancho)
    if etq:
        d.texto(x + dx, (y0 + y1) / 2, etq, anchor=anchor, tam=tam)


# =====================================================================================
@diagrama
def contexto():
    d = Diagrama(1440, 830)
    d.caja("sis", 440, 190, 560, 460, "", "sistema", r=18)
    d.texto(720, 222, "SISTEMA DE TRANSPORTE TERRESTRE DE PASAJEROS DE SUCRE", anchor="middle", clase="t tb", tam=15, color="#12305f")
    d.texto(720, 242, "interdepartamental + interprovincial (límite del sistema)", anchor="middle", clase="chico", tam=12.5)
    d.caja("dep", 465, 262, 245, 88, "Terminal departamental\nAv. Ostria Gutiérrez\n12 andenes · 3 puestos de espera", "terminal", tam=13.5)
    d.caja("int", 730, 262, 245, 88, "Terminal interprovincial\nC. Inca Garcilaso (2019)\nterreno de la Federación", "terminal", tam=13.5)
    d.caja("nue", 465, 366, 245, 88, "Terminal Caza y Pesca\n(Gobernación, 96-97 %)\nsin accesos; a 6,2 km", "obra", tam=13.5)
    d.caja("inf", 730, 366, 245, 88, "Paradas informales\nTarabuco, Potolo,\ncarretera a Cochabamba", "informal", tam=13.5)
    d.caja("pro", 465, 470, 510, 158, "Procesos: planificar salidas · vender pasajes ·\ndespachar buses · embarcar · recibir llegadas ·\nencomiendas · informar · controlar · contingencias\n\nDatos: horarios, rutas, tarifas, andenes,\nplanillas de pasajeros, incidencias", "gris", tam=13)
    d.linea([(711, 306), (729, 306)], color=AZ, ancho=2.2, flecha=False)
    d.texto(720, 362, "600 m", anchor="middle", tam=11, color=AZ)
    # izquierda
    d.caja("opi", 20, 200, 230, 82, "Operadores\ninterdepartamentales\n(empresas)", "actor", tam=14)
    d.caja("pax", 20, 379, 230, 82, "Pasajeros\n(urbanos, de provincia,\nde paso)", "actor", tam=14)
    d.caja("opp", 20, 558, 230, 82, "Operadores interprov.\n(sindicatos, Federación\nde Choferes)", "actor", tam=14)
    for y0, a, b in ((200, "salidas, buses, ventas", "andenes, tasas, información"),
                     (379, "viaje deseado, pasaje, tasa", "información, viaje, encomienda"),
                     (558, "salidas, buses, ventas", "andenes, información")):
        h(d, 250, 440, y0 + 28, a, dy=-7)
        h(d, 440, 250, y0 + 56, b, dy=18)
    # arriba
    d.caja("att", 600, 30, 240, 76, "ATT\nregula el interdepartamental\ny las terminales", "actor", tam=14)
    v(d, 690, 106, 190, "planillas de pasajeros,\nhojas de ruta, reclamos", dx=-8, anchor="end")
    v(d, 750, 190, 106, "rutas autorizadas,\ntarifas tope, fiscalización", dx=8)
    # derecha
    d.caja("gob", 1190, 195, 230, 82, "Gobernación\nregula el interprovincial;\nconstruyó Caza y Pesca", "actor", tam=14)
    d.caja("gam", 1190, 322, 230, 82, "Alcaldía (GAMS)\nvías, accesos, tránsito,\ntransporte urbano", "actor", tam=14)
    d.caja("pol", 1190, 449, 230, 82, "Policía, Tránsito y\nDefensoría de la Niñez", "actor", tam=14)
    d.caja("red", 1190, 568, 230, 82, "Red vial y destinos\n(ABC, otras terminales,\nprovincias)", "actor", tam=14)
    h(d, 1190, 1000, 236, "tarifas interprov., obra", dy=-7)
    h(d, 1000, 1190, 340, "congestión en Ostria Gutiérrez", color=RO, dash="5 4", dy=-7)
    h(d, 1190, 1000, 380, "accesos, vialidad", dy=18)
    h(d, 1190, 1000, 490, "controles, permisos de menores", dy=-7)
    h(d, 1000, 1190, 590, "buses que salen y llegan", dy=-7)
    h(d, 1190, 1000, 625, "bloqueos, cierres", color=RO, dash="5 4", dy=18)
    # abajo
    d.caja("urb", 440, 730, 180, 76, "Transporte urbano\n(26 líneas de micro)", "actor", tam=13.5)
    d.caja("vec", 630, 730, 180, 76, "Vecinos y comercio\ndel entorno", "actor", tam=13.5)
    d.caja("prv", 820, 730, 180, 76, "Proveedores: diésel,\nagua, energía", "actor", tam=13.5)
    v(d, 470, 730, 650, "acceso (micro Bs 4)", dx=8)
    v(d, 660, 650, 730, "ruido, congestión", dx=8)
    v(d, 850, 730, 650, "diésel Bs 17,95/L", dx=8)
    return d


# =====================================================================================
@diagrama
def arbol_problemas():
    d = Diagrama(1440, 790)
    d.texto(10, 22, "EFECTOS", clase="t tb", tam=14, color=RO)
    efectos = [
        ("Cola frontal en la punta:\n17 buses piden 12 andenes;\n3 puestos absorben espera", 0),
        ("Oferta interprovincial\nociosa: 30 % de ocupación;\ncosto por pasajero alto", 1),
        ("Pasajero desinformado:\n73 % de los reclamos son por\nviaje, boletos y atención", 2),
        ("Bs 174 M inmovilizados en\nuna obra sin función ni\naccesos (vigilancia, deterioro)", 3),
        ("Respuesta improvisada\nante bloqueos, temporada\nalta y cierres", 4),
    ]
    W, G, X0 = 262, 18, 10
    for t, i in efectos:
        d.caja(f"e{i}", X0 + i * (W + G), 40, W, 92, t, "efecto", tam=13.5)
    d.caja("ef", 260, 176, 920, 58, "Costo social de Bs 111.852 por día (Bs 40,8 M al año) y pérdida de confianza en el transporte terrestre", "efecto", tam=15)
    for i in range(5):
        x = X0 + i * (W + G) + W / 2
        d.linea([(x, 132), (x if 260 < x < 1180 else (270 if x < 260 else 1170), 176)], color=RO)
    d.caja("pc", 160, 286, 1120, 78, "PROBLEMA CENTRAL\nSucre no tiene un sistema de transporte terrestre: tiene tres instalaciones que no se coordinan", "problema", tam=17)
    d.linea([(720, 286), (720, 234)], color=RO, ancho=2.4)
    d.texto(10, 404, "CAUSAS", clase="t tb", tam=14, color=AM)
    causas = [
        ("Gobernanza fragmentada:\nATT, Gobernación, Alcaldía\ny administración privada;\nnadie responde por el sistema", 0),
        ("Andenes por empresa y a\nhora fija; el bus llega\n40 min antes; no hay\ndespacho coordinado", 1),
        ("Cada operador programa\ny vende por su cuenta;\nno hay datos compartidos\nde salidas ni ocupación", 2),
        ("Se decide por obras, no\npor sistema: terminal lejos\ndel 86 % de la ciudad y\naccesos sin financiar", 3),
        ("Demanda estancada:\npoblación +1,1 %/año;\npasajeros −2,1 %/año\n(2014-2019); diésel x3", 4),
    ]
    for t, i in causas:
        d.caja(f"c{i}", X0 + i * (W + G), 420, W, 108, t, "causa", tam=13.5)
        x = X0 + i * (W + G) + W / 2
        d.linea([(x, 420), (x if 160 < x < 1280 else (175 if x < 160 else 1265), 364)], color=AM)
    d.texto(10, 572, "CAUSAS RAÍZ", clase="t tb", tam=14, color="#7a5600")
    raices = [
        ("Competencias divididas\n(Ley 165) y convenio\nGobernación-Alcaldía\nincumplido", 0),
        ("El andén se ve como\npropiedad de la empresa,\nno como recurso común\npor franja horaria", 1),
        ("Sistemas aislados: talonarios,\nplanillas en papel, ventas\nen plataformas privadas;\nsin datos maestros", 2),
        ("Planificación sin modelo\nde demanda ni de acceso;\nsesgo del costo hundido\n(\"ya se gastó, hay que usarla\")", 3),
        ("Shock de 2026: fin del\nsubsidio al diésel, bloqueos;\ntarifas +80 a 250 %", 4),
    ]
    for t, i in raices:
        d.caja(f"r{i}", X0 + i * (W + G), 588, W, 108, t, "raiz", tam=13.5)
        x = X0 + i * (W + G) + W / 2
        d.linea([(x, 588), (x, 528)], color="#7a5600")
    d.caja("n", 10, 724, 1400, 52, "Lectura: las causas 1 a 4 son de coordinación, información y decisión; solo la 4 toca infraestructura, y su raíz es de método. "
                                   "Por eso la solución no puede ser solo una obra ni solo un software.", "nota", tam=13)
    return d


# =====================================================================================
@diagrama
def mapa_actores():
    d = Diagrama(1380, 860)
    X0, Y0, W, H = 90, 30, 1240, 720
    d.bruto(f'<rect x="{X0}" y="{Y0 + d.top}" width="{W}" height="{H}" fill="#fbfcfe" stroke="#c9d3e3"/>')
    d.linea([(X0 + W / 2, Y0), (X0 + W / 2, Y0 + H)], color="#c9d3e3", flecha=False)
    d.linea([(X0, Y0 + H / 2), (X0 + W, Y0 + H / 2)], color="#c9d3e3", flecha=False)
    for x, y, t in ((X0 + 14, Y0 + 24, "MANTENER SATISFECHOS"), (X0 + W / 2 + 14, Y0 + 24, "GESTIONAR DE CERCA (deciden y les importa)"),
                    (X0 + 14, Y0 + H / 2 + 24, "MONITOREAR"), (X0 + W / 2 + 14, Y0 + H / 2 + 24, "MANTENER INFORMADOS Y HACERLOS PARTICIPAR")):
        d.texto(x, y, t, clase="t tb", tam=12.5, color="#7a8396")
    d.linea([(X0, Y0 + H + 30), (X0 + W, Y0 + H + 30)], color=GR)
    d.texto(X0 + W / 2, Y0 + H + 52, "INTERÉS en el sistema de terminales →", anchor="middle", clase="t tb", tam=13)
    d.linea([(X0 - 30, Y0 + H), (X0 - 30, Y0)], color=GR)
    d.texto(X0 - 44, Y0 + H / 2, "PODER sobre la decisión →", anchor="middle", clase="t tb", tam=13, rot=-90)
    A = {  # id: (x, y, texto, clase)
        "gob": (760, 70, "Gobernación\n(obra Caza y Pesca,\ntarifas interprov.)", "azul"),
        "gam": (1040, 70, "Alcaldía (GAMS)\n(accesos, vías,\nmicros)", "azul"),
        "att": (760, 200, "ATT\n(regulador\ninterdepartamental)", "azul"),
        "fed": (1040, 200, "Federación de Choferes\n(dueña del terreno\ninterprovincial)", "azul"),
        "emp": (900, 300, "Empresas\ninterdepartamentales", "azul"),
        "adm": (1110, 300, "Administración\nde la terminal", "actor"),
        "cen": (150, 70, "Gobierno central\n(precio del diésel)", "actor"),
        "bri": (400, 70, "Brigada Parlamentaria\n(propuesta D-3)", "actor"),
        "con": (150, 200, "Concejo Municipal\n(aprueba créditos\ny accesos)", "actor"),
        "abc": (400, 200, "ABC\n(carreteras, bloqueos)", "gris"),
        "pax": (760, 430, "Pasajeros", "tobe"),
        "cho": (1010, 430, "Choferes y\nayudantes", "tobe"),
        "com": (760, 560, "Comerciantes\nde las terminales", "tobe"),
        "vec": (1010, 560, "Vecinos de La Madona\ny de Caza y Pesca", "tobe"),
        "cod": (1110, 660, "Codeinca (pide\nauditorías) y\ncontrol social", "tobe"),
        "par": (480, 450, "Propietario que reclama\nterreno (ex Fundo\nLa Florida)", "gris"),
        "prv": (150, 560, "Proveedores\n(Elapas, energía)", "gris"),
        "usf": (420, 600, "Universidad\n(USFX)", "gris"),
    }
    for k, (x, y, t, c) in A.items():
        d.caja(k, x, y, 200, 74, t, c, tam=13)
    d.flecha("gob", "gam", "conflicto por los\naccesos y el convenio", color=RO, dash="6 4", doble=True, dy=56)
    d.flecha("gob", "fed", None, color=GR, dash="2 3")
    d.flecha("att", "emp", None, color=GR, dash="2 3")
    d.flecha("par", "gob", "reclamo\nde terreno", color=RO, dash="6 4", desde=("e", 0.5), hasta=("o", 0.5), via=[(700, 487), (700, 107)], dx=8, dy=0, anchor="start", pos=0.45)
    d.flecha("con", "gam", None, color=GR, dash="2 3", via=[(250, 180), (1140, 180)])
    d.flecha("emp", "pax", None, color=AZ)
    # leyenda
    d.caja("l1", 90, 812, 18, 14, "", "azul", r=3); d.texto(116, 824, "decide (alto poder, alto interés)", tam=12)
    d.caja("l2", 360, 812, 18, 14, "", "actor", r=3); d.texto(386, 824, "influye", tam=12)
    d.caja("l3", 470, 812, 18, 14, "", "tobe", r=3); d.texto(496, 824, "afectado directo", tam=12)
    d.linea([(640, 818), (690, 818)], color=RO, dash="6 4"); d.texto(698, 824, "conflicto documentado en prensa", tam=12)
    d.linea([(930, 818), (980, 818)], color=GR, dash="2 3"); d.texto(988, 824, "regulación", tam=12)
    return d


# =====================================================================================
def _enlace(d, a, b, curv=0.25, signo="+", color="#5a6170", retardo=False, sx=0, sy=0):
    (xa, ya), (xb, yb) = d.centro(a), d.centro(b)
    mx, my = (xa + xb) / 2, (ya + yb) / 2
    nx, ny = -(yb - ya), (xb - xa)
    c = (mx + nx * curv, my + ny * curv)
    p0 = d.borde(a, c); p1 = d.borde(b, c)
    o = d.top
    d.curva((p0[0], p0[1] - o), (c[0], c[1] - o), (p1[0], p1[1] - o), color=color, signo=signo, sx=sx, sy=sy)
    if retardo:
        t = 0.5
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t ** 2 * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t ** 2 * p1[1]
        d.bruto(f'<text x="{x}" y="{y + 7}" text-anchor="middle" font-size="22" font-weight="700" style="fill:#1d2433">‖</text>')


def _var(d, id, x, y, t, w=170, h=52, clase="var", tam=14.5):
    d.caja(id, x - w / 2, y - h / 2, w, h, t, clase, tam=tam)


def _bucle(d, x, y, nombre, tipo, desc):
    col = "#1d7a46" if tipo == "B" else "#b3261e"
    d.bruto(f'<circle cx="{x}" cy="{y + d.top}" r="26" fill="#fff" stroke="{col}" stroke-width="2"/>'
            f'<path d="M{x + 18},{y + d.top - 19} a26,26 0 1,1 -8,-7" fill="none" stroke="{col}" stroke-width="0"/>')
    d.texto(x, y + 7, nombre, anchor="middle", clase="t tb", tam=19, color=col)
    d.texto(x, y + 48, desc, anchor="middle", clase="chico", tam=12.5)


@diagrama
def diagrama_causal():
    d = Diagrama(1440, 760)
    # R1 círculo vicioso de la tarifa
    _var(d, "pax", 470, 380, "Pasajeros por día")
    _var(d, "ocu", 270, 215, "Ocupación\nde los buses")
    _var(d, "cos", 85, 380, "Costo por\npasajero", w=140)
    _var(d, "tar", 270, 545, "Tarifa")
    _var(d, "die", 90, 640, "Precio del diésel\n(DS 5716: x3)", w=170, clase="nota", tam=12.5)
    _var(d, "rol", 85, 90, "Rol compartido\nde salidas", w=150, clase="tobe", tam=13)
    _enlace(d, "pax", "ocu", 0.25, "+"); _enlace(d, "ocu", "cos", 0.25, "−")
    _enlace(d, "cos", "tar", 0.25, "+"); _enlace(d, "tar", "pax", 0.25, "−")
    _enlace(d, "die", "cos", -0.1, "+"); _enlace(d, "rol", "ocu", 0.15, "+", color="#1d7a46")
    _bucle(d, 270, 372, "R1", "R", "Círculo vicioso\nde la tarifa")
    # B1 la calle absorbe la punta
    _var(d, "sal", 700, 215, "Salidas en la\npunta nocturna")
    _var(d, "cal", 930, 380, "Buses esperando\nen la calle")
    _var(d, "con", 700, 545, "Congestión en la\nAv. Ostria Gutiérrez")
    _enlace(d, "pax", "sal", -0.25, "+"); _enlace(d, "sal", "cal", -0.25, "+")
    _enlace(d, "cal", "con", -0.25, "+"); _enlace(d, "con", "pax", -0.25, "−")
    _bucle(d, 700, 372, "B1", "B", "La calle absorbe\nla punta")
    # B2 despacho
    _var(d, "des", 1110, 215, "Despacho coordinado\n(turnos de andén)", w=190, clase="tobe", tam=13)
    _enlace(d, "cal", "des", -0.3, "+"); _enlace(d, "des", "cal", -0.3, "−", color="#1d7a46")
    _bucle(d, 1022, 300, "B2", "B", "")
    d.texto(1200, 300, "El despacho\ncorrige la cola", clase="chico", tam=12.5)
    # R2 largo plazo
    _var(d, "uso", 1050, 545, "Uso de una\nterminal")
    _var(d, "cer", 1310, 470, "Comercio y\nservicios cerca", w=160)
    _var(d, "den", 1310, 660, "Densidad de\npoblación cerca", w=160)
    _var(d, "dis", 1060, 700, "Distancia de la terminal\nal centro de población", w=200, clase="nota", tam=12.5)
    _enlace(d, "uso", "cer", -0.25, "+"); _enlace(d, "cer", "den", -0.3, "+", retardo=True)
    _enlace(d, "den", "uso", -0.25, "+"); _enlace(d, "dis", "uso", 0.1, "−")
    _bucle(d, 1215, 565, "R2", "R", "")
    d.texto(1215, 610, "Lo construido atrae,\npero en décadas (‖)", anchor="middle", clase="chico", tam=12)
    d.caja("ley", 20, 706, 900, 40, "+ mismo sentido   ·   − sentido contrario   ·   ‖ retardo largo   ·   R refuerzo   ·   B balance   ·   verde: palancas de la propuesta",
           "gris", tam=13)
    return d


@diagrama
def dsm_subsistemas():
    d = Diagrama(1180, 720)
    S = ["Gestión institucional", "Operación (programación y despacho)", "Infraestructura (terminales y andenes)",
         "Movilidad y accesos", "Atención al pasajero (venta, embarque)", "Información", "Control y fiscalización",
         "Seguridad", "Mantenimiento y servicios"]
    # (fila necesita de columna): 2 fuerte, 1 débil; True = hoy sin canal formal
    M = {(0, 5): (2, True), (0, 6): (1, False), (0, 2): (1, False),
         (1, 2): (2, True), (1, 5): (2, True), (1, 0): (2, False), (1, 3): (1, True),
         (2, 0): (2, True), (2, 8): (2, False), (2, 3): (2, True),
         (3, 0): (2, False), (3, 1): (1, True),
         (4, 5): (2, True), (4, 1): (2, False), (4, 2): (1, False),
         (5, 1): (2, True), (5, 4): (2, True), (5, 6): (1, True),
         (6, 5): (2, False), (6, 1): (1, False), (6, 0): (1, False),
         (7, 2): (1, False), (7, 3): (1, False), (7, 5): (1, True),
         (8, 0): (2, False), (8, 2): (2, False)}
    X0, Y0, C = 330, 70, 64
    for i, n in enumerate(S):
        d.texto(X0 - 12, Y0 + i * C + C / 2 + 5, f"{i + 1}. {n}", anchor="end", clase="t", tam=13.5)
        x = X0 + i * C + C / 2
        d.texto(x, Y0 - 12, f"{i + 1}", anchor="middle", clase="t tb", tam=14)
    d.texto(X0 + 9 * C / 2, Y0 - 40, "… necesita información, decisiones o recursos de (columna)", anchor="middle", clase="t tb", tam=13.5)
    d.texto(X0 - 12, Y0 - 40, "El subsistema de la fila …", anchor="end", clase="t tb", tam=13.5)
    huecos = 0
    for i in range(9):
        for j in range(9):
            x, y = X0 + j * C, Y0 + i * C
            fill = "#e8eaee" if i == j else "#ffffff"
            if (i, j) in M and M[(i, j)][1]:
                fill = "#fbe3e1"; huecos += 1
            d.bruto(f'<rect x="{x}" y="{y + d.top}" width="{C}" height="{C}" fill="{fill}" stroke="#c9ced8"/>')
            if (i, j) in M:
                fuerza, hueco = M[(i, j)]
                col = "#b3261e" if hueco else "#1f4fa3"
                r = 13 if fuerza == 2 else 9
                f = col if fuerza == 2 else "#ffffff"
                d.bruto(f'<circle cx="{x + C / 2}" cy="{y + C / 2 + d.top}" r="{r}" fill="{f}" stroke="{col}" stroke-width="2.5"/>')
    d.texto(X0, Y0 + 9 * C + 34, f"● dependencia fuerte   ○ débil   celda roja: hoy no tiene un canal formal ({huecos} de {len(M)})",
            clase="t", tam=13.5)
    d.texto(X0, Y0 + 9 * C + 56, "Lectura: los huecos se concentran en las filas y columnas 2 (operación) y 6 (información): el sistema no tiene un lugar donde se crucen los datos.",
            clase="chico", tam=12.5)
    return d


class Pagina:
    def __init__(self, cuerpo, w, css=""):
        self.cuerpo, self.w, self.css = cuerpo, w, css

    def html(self):
        from svg import CSS
        return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}{self.css}</style></head>'
                f'<body><div id="lienzo">{self.cuerpo}</div></body></html>')


@diagrama
def recorrido_pasajero():
    E = ["1. Decidir y averiguar el horario", "2. Llegar a la terminal", "3. Comprar el pasaje", "4. Esperar",
         "5. Embarcar y salir", "6. Llegar, transbordar o recoger encomienda"]
    F = [
        ("Hoy hace", "hoy", [
            "Pregunta a conocidos, revisa la página de cada empresa o va a la terminal a averiguar.",
            "Micro (Bs 4), 5,4 km en promedio. Desde provincia llega a la interprovincial y camina 600 m con equipaje.",
            "Recorre ventanillas; voceadores. En temporada, pasajes agotados al mediodía y a precio tope.",
            "No sabe el andén ni la hora real; el bus llega 40 min antes o espera en la calle.",
            "Lista de pasajeros en papel (ATT). En la punta, buses en fila sobre la Ostria Gutiérrez.",
            "Llegadas de madrugada sin información; encomiendas sin rastreo en cada oficina."]),
        ("Le duele", "dolor", [
            "No hay un horario único: en línea figuran solo 53 salidas de algunas empresas.",
            "Transbordo a pie, sin señalización; en punta se estiman 17 buses para 12 andenes.",
            "24 % de los reclamos a la ATT son por boletos; comparar precios cuesta tiempo.",
            "Espera media de 35 min en el interprovincial (simulación); andén incierto.",
            "Salidas atrasadas en temporada: hasta 67 de 122 con más de 5 min (simulación E3).",
            "17 % de los reclamos son por encomiendas."]),
        ("Con la propuesta", "tobe", [
            "Horario único en pantallas, web, WhatsApp y Google Maps (archivo GTFS).",
            "Complejo noreste: conexión peatonal segura y señalética; sin buses en la calle.",
            "Cada empresa vende con su sistema, pero su oferta y tarifa se ven en un solo lugar.",
            "Pantalla y mensaje con andén y hora; llamado a andén 25 min antes.",
            "Turno de andén asignado; planilla de pasajeros digital.",
            "Información de llegadas; rastreo de encomiendas (como ya hace RutaStar)."]),
        ("Cómo se mide", "ind", [
            "% de salidas publicadas en el horario único", "Tiempo de transbordo; bus-minutos en la calle",
            "Reclamos por boletos por cada 10.000 pasajeros", "Espera media; exactitud del andén anunciado",
            "% de salidas a ±5 min de su hora", "% de encomiendas con rastreo"]),
    ]
    asis = [-1, -2, -2, -2, -1, -1]
    tobe = [1, 0, 1, 1, 1, 1]
    W, X0, CW = 1500, 164, 222.5
    pts = lambda vals, y0: " ".join(f"{X0 + i * CW + CW / 2},{y0 - v * 28}" for i, v in enumerate(vals))
    curva = (f'<svg width="{W}" height="176" style="display:block">'
             f'<line x1="{X0}" y1="85" x2="{X0 + 6 * CW}" y2="85" stroke="#c9ced8" stroke-dasharray="4 4"/>'
             f'<text x="{X0 - 12}" y="35" text-anchor="end" class="chico">satisfecho</text>'
             f'<text x="{X0 - 12}" y="89" text-anchor="end" class="chico">neutral</text>'
             f'<text x="{X0 - 12}" y="145" text-anchor="end" class="chico">molesto</text>'
             f'<polyline points="{pts(asis, 85)}" fill="none" stroke="#b3261e" stroke-width="3"/>'
             f'<polyline points="{pts(tobe, 85)}" fill="none" stroke="#1d7a46" stroke-width="3"/>'
             + "".join(f'<circle cx="{X0 + i * CW + CW / 2}" cy="{85 - v * 28}" r="7" fill="#b3261e" stroke="#fff" stroke-width="2"/>' for i, v in enumerate(asis))
             + "".join(f'<circle cx="{X0 + i * CW + CW / 2}" cy="{85 - v * 28}" r="7" fill="#1d7a46" stroke="#fff" stroke-width="2"/>' for i, v in enumerate(tobe))
             + f'<line x1="{X0}" y1="162" x2="{X0 + 30}" y2="162" stroke="#b3261e" stroke-width="3"/><text x="{X0 + 38}" y="167" class="t" style="fill:#b3261e;font-weight:600">hoy</text>'
             f'<line x1="{X0 + 90}" y1="162" x2="{X0 + 120}" y2="162" stroke="#1d7a46" stroke-width="3"/><text x="{X0 + 128}" y="167" class="t" style="fill:#1d7a46;font-weight:600">con la propuesta</text></svg>')
    filas = "".join(f'<tr class="{c}"><th>{n}</th>' + "".join(f"<td>{t}</td>" for t in ts) + "</tr>" for n, c, ts in F)
    cab = "<tr><th></th>" + "".join(f"<th class='et'>{e}</th>" for e in E) + "</tr>"
    css = """
    table { border-collapse: separate; border-spacing: 6px; font-family: 'Fira Sans', sans-serif; width: 1500px; table-layout: fixed; }
    th, td { font-size: 14px; line-height: 1.3; padding: 9px 10px; vertical-align: top; text-align: left; border-radius: 8px; color: #1d2433; }
    col.c0 { width: 152px; }
    th { font-weight: 600; }
    th.et { background: #12305f; color: #fff; font-size: 14.5px; }
    tr.hoy td { background: #f1f2f4; } tr.dolor td { background: #fdeceb; } tr.tobe td { background: #e9f6ee; }
    tr.ind td { background: #eef3fb; font-size: 13px; color: #12305f; }
    tr th:first-child { background: none; text-align: right; color: #4a5161; }
    .nota { font-family: 'Fira Sans', sans-serif; font-size: 12.5px; color: #5a6170; margin: 4px 0 0 164px; }
    """
    cuerpo = (f'<table><colgroup><col class="c0">' + "<col>" * 6 + f'</colgroup>{cab}{filas}</table>{curva}'
              '<p class="nota">Curva de experiencia: valoración cualitativa del equipo a partir de los reclamos de la ATT, la prensa y los modelos; validar con una encuesta a pasajeros.</p>')
    return Pagina(cuerpo, W + 40, css)


@diagrama
def modelo_operativo():
    d = Diagrama(1440, 900)
    d.caja("mesa", 380, 0, 680, 56, "Mesa de Coordinación del Sistema de Terminales · Gobernación + Alcaldía + ATT + operadores", "azul", tam=15)
    d.caja("pla", 60, 86, 1320, 150, "", "sistema", r=16)
    d.texto(720, 116, "PLATAFORMA DE COORDINACIÓN: el cerebro común de las tres instalaciones", anchor="middle", clase="t tb", tam=17, color="#12305f")
    mods = ["Registro maestro\noperadores, rutas, buses,\nandenes, tarifas", "Despacho por franjas\nturnos de andén y\nllamado al bus",
            "Información única\npantallas, web, WhatsApp,\nGoogle Maps (GTFS)", "Rol interprovincial\nhorario consolidado\npor destino",
            "Indicadores y\ndisparadores\npúblicos cada mes"]
    for i, m in enumerate(mods):
        d.caja(f"m{i}", 85 + i * 258, 132, 238, 88, m, "n", tam=13.5, negrita_primera=True)
    d.linea([(720, 56), (720, 86)], color=AZ, ancho=2)
    # edificios
    d.caja("cx", 60, 300, 640, 330, "", "zona", r=16)
    d.texto(80, 330, "1 · COMPLEJO NORESTE: el hub de pasajeros", clase="t tb", tam=16, color="#12305f")
    d.caja("dep", 90, 350, 270, 92, "Terminal departamental\n12 andenes · 3 puestos de espera", "terminal", tam=14.5)
    d.caja("int", 400, 350, 270, 92, "Terminal interprovincial\n8 andenes", "terminal", tam=14.5)
    d.linea([(360, 396), (400, 396)], color=AZ, ancho=3, flecha=False)
    d.texto(380, 462, "conexión peatonal segura (600 m)", anchor="middle", clase="chico", tam=12.5, color=AZ)
    d.caja("reloj", 90, 478, 580, 136, "Andenes compartidos por franja (no por empresa)\n06:00-16:00  interprovincial + Potosí en los 20 andenes\n16:00-23:00  interdepartamental: Sur y La Paz en la departamental;\n                   norte en la interprovincial\nTodas las salidas regulares salen de aquí", "n", tam=13.5, negrita_primera=True)
    d.caja("cyp", 740, 300, 400, 330, "", "zonaroja", r=16)
    d.texto(760, 330, "2 · CAZA Y PESCA: reserva activa", clase="t tb", tam=16, color=RO)
    d.caja("cyp1", 765, 350, 350, 262,
           "a) Contingencia: si el complejo cae,\n\u00a0\u00a0\u00a0\u00a0el corredor sur sale de aquí\nb) Temporada alta: unidades extra\n\u00a0\u00a0\u00a0\u00a0del corredor sur\nc) Piloto logístico (encomiendas),\n\u00a0\u00a0\u00a0\u00a0solo si los datos lo justifican\nd) Pasajeros regulares: solo cuando\n\u00a0\u00a0\u00a0\u00a0se cumplan los disparadores",
           "n", tam=14.5, alinear="start")
    d.caja("inf", 1180, 300, 200, 330, "", "zona", r=16)
    d.texto(1280, 330, "3 · PARADAS", anchor="middle", clase="t tb", tam=16, color="#12305f")
    d.caja("inf1", 1195, 350, 170, 262, "Paradas informales\n(Tarabuco, Potolo,\ncarretera a\nCochabamba)\n→ puntos de\nembarque\nregistrados en el\nhorario único", "n", tam=13.5)
    for x in (380, 940, 1280):
        d.linea([(x, 236), (x, 300)], color=AZ, ancho=2)
        d.linea([(x + 22, 300), (x + 22, 236)], color=GR, ancho=1.4, dash="4 3")
    d.texto(392, 272, "turnos, información", clase="chico", tam=12)
    d.texto(410, 292, "salidas reales, ocupación", clase="chico", tam=12)
    # disparadores y usuarios
    d.caja("dis", 60, 660, 640, 120, "Disparadores para activar Caza y Pesca (se revisan cada temporada)\nT1  la demanda de temporada supera 135 % de la de 2026 dos años seguidos → corredor sur en temporada\nT2  se repiten salidas sin turno con reserva activa o el acceso del sur justifica el cambio\nT3  hay financiamiento para la vía directa al sur (Bs 100-140 M) → corredor sur completo", "nota", tam=13, alinear="start", negrita_primera=True)
    for i, (t, c) in enumerate([("Pasajeros\nun horario,\nun llamado,\nun lugar", "tobe"), ("Operadores\nconservan su\nsistema; se\nconectan por API", "tobe"),
                                ("Ciudad\nmenos espera\nfuera de andén\ny menor costo", "tobe"), ("Reguladores\ndatos en línea\npara decidir", "tobe")]):
        d.caja(f"u{i}", 740 + i * 162, 660, 152, 120, t, c, tam=13, negrita_primera=True)
    d.texto(720, 816, "Un solo sistema de terminales que funciona en tres lugares: el edificio deja de ser el sistema y pasa a ser un recurso del sistema.", anchor="middle", clase="t tb", tam=15, color="#12305f")
    return d


def _fase(d, id, f):
    x, y, w, h, _ = d.cajas[id]
    col = {"F1": "#1f4fa3", "F2": "#1d7a46", "F3": "#b07800"}[f]
    d.bruto(f'<rect x="{x + w - 40}" y="{y - 11}" width="36" height="22" rx="11" fill="{col}"/>'
            f'<text x="{x + w - 22}" y="{y + 5}" text-anchor="middle" font-size="12.5" font-weight="700" style="fill:#fff">{f}</text>')


@diagrama
def arquitectura():
    d = Diagrama(1440, 860)
    d.caja("b", 240, 0, 820, 700, "", "sistema", r=18)
    d.texto(260, 28, "PLATAFORMA DE COORDINACIÓN DE TERMINALES DE SUCRE (software libre, servidor local + respaldo en la nube)", clase="t tb", tam=14.5, color="#12305f")
    per = [("pax", 60, "Pasajero"), ("dsp", 190, "Despachador\nde andén"), ("ope", 320, "Empresa\noperadora"), ("reg", 450, "Regulador\nATT · Gobernación\n· Alcaldía")]
    for k, y, t in per:
        d.caja(k, 20, y, 180, 84, t, "actor", tam=14, r=40)
    C1, C2, C3, W = 270, 535, 800, 235
    fr = [("web", 60, "Sitio público y\npantallas de salidas", "F1"), ("con", 190, "Consola de despacho\n(tabletas en el andén)", "F1"),
          ("por", 320, "Portal de operadores\n(salidas, buses, tarifas)", "F2"), ("tab", 450, "Tablero de indicadores\ny disparadores", "F3")]
    for k, y, t, f in fr:
        d.caja(k, C1, y, W, 84, t, "n", tam=13.5); _fase(d, k, f)
    sv = [("inf", 60, "Servicio de información\n(horario único, andén, llegadas)", "F1"), ("mot", 190, "Motor de turnos de andén\n(corrimiento mínimo, ±30 min)", "F1"),
          ("api", 320, "API de integración\nREST + webhooks", "F2"), ("gtf", 450, "Publicador de datos\nabiertos (GTFS)", "F3")]
    for k, y, t, f in sv:
        d.caja(k, C2, y, W, 84, t, "n", tam=13.5); _fase(d, k, f)
    d.caja("msg", C3, 60, W, 84, "Mensajería: llamado\na andén y avisos", "n", tam=13.5); _fase(d, "msg", "F1")
    d.caja("db", C3, 190, W, 344, "Base de datos maestra\n(PostgreSQL)\n\noperadores\nrutas y destinos\nhorarios\nbuses y choferes\nandenes y turnos\ntarifas\nincidencias\nbitácora de cambios", "n", tam=13.5, negrita_primera=True)
    _fase(d, "db", "F1")
    for k, y, _ in per:
        pass
    for a, b in (("pax", "web"), ("dsp", "con"), ("ope", "por"), ("reg", "tab")):
        d.flecha(a, b)
    for a, b in (("web", "inf"), ("con", "mot"), ("por", "api"), ("tab", "gtf")):
        d.flecha(a, b, doble=True)
    d.flecha("mot", "inf", "turnos", desde=("n", 0.5), hasta=("s", 0.5), dx=26, dy=4)
    d.flecha("inf", "msg")
    for a, f in (("mot", 42 / 344), ("api", 172 / 344), ("gtf", 302 / 344)):
        d.flecha(a, "db", None, doble=True, desde=("e", 0.5), hasta=("o", f))
    # capa anticorrupción
    d.caja("acl", 270, 560, 765, 124, "", "zonaverde", r=12)
    d.texto(285, 584, "CAPA ANTICORRUPCIÓN: un adaptador por sistema traduce su modelo al modelo común; nada se reemplaza de golpe", clase="t tb", tam=12.5, color="#1d7a46")
    ad = [("a1", 285, "Adaptador\nRutaStar", "F2"), ("a2", 470, "Adaptador ventas\nen línea", "F2"), ("a3", 655, "App ligera de registro\n(quien usa talonario)", "F1"), ("a4", 850, "Adaptador ATT\n(planillas)", "F3")]
    for k, x, t, f in ad:
        d.caja(k, x, 600, 170 if k != "a3" else 180, 70, t, "tobe", tam=13); _fase(d, k, f)
    d.flecha("api", "acl", None, desde=("s", 0.05), hasta=("n", (520 - 270) / 765), via=[(547, 425), (520, 425)])
    ex = [("e1", 285, "RutaStar (encomiendas,\nBianco: ya opera)"), ("e2", 470, "Tickets Bolivia, 12Go\ny ventas propias"),
          ("e3", 655, "Talonarios y planillas\nen papel"), ("e4", 850, "ATT: planillas y\nreclamos (SITRANS)")]
    for k, x, t in ex:
        d.caja(k, x, 760, 180, 74, t, "gris", tam=13)
    for i in range(4):
        d.flecha(f"a{i + 1}", f"e{i + 1}", doble=True)
    d.caja("wa", 1100, 60, 300, 84, "WhatsApp Business / SMS", "gris", tam=14)
    d.caja("cho", 1100, 190, 300, 84, "Choferes\n(reciben el llamado a andén)", "actor", tam=14, r=40)
    d.caja("gm", 1100, 450, 300, 84, "Google Maps y otras apps\n(leen el GTFS)", "gris", tam=14)
    d.flecha("msg", "wa"); d.flecha("wa", "cho")
    d.flecha("gtf", "gm", None, desde=("s", 0.5), hasta=("o", 0.5), via=[(652, 548), (1075, 548), (1075, 492)])
    d.texto(1100, 600, "Fases del Strangler Fig\n(se estrangula el modo viejo\npor partes, sin apagarlo):", clase="t tb", tam=13.5)
    for i, (f, t) in enumerate((("F1", "piloto en la departamental"), ("F2", "complejo integrado + 3 operadores"), ("F3", "todos + datos abiertos + ATT"))):
        col = {"F1": "#1f4fa3", "F2": "#1d7a46", "F3": "#b07800"}[f]
        y = 672 + i * 30 + d.top
        d.bruto(f'<rect x="1100" y="{y}" width="36" height="22" rx="11" fill="{col}"/><text x="1118" y="{y + 16}" text-anchor="middle" font-size="12.5" font-weight="700" style="fill:#fff">{f}</text>')
        d.texto(1146, 688 + i * 30, t, clase="t", tam=13.5)
    return d


@diagrama
def gobernanza():
    d = Diagrama(1440, 660)
    d.caja("conv", 300, 0, 700, 56, "Convenio intergubernativo (Ley 492 de Acuerdos y Convenios Intergubernativos)", "nota", tam=14.5)
    d.caja("dir", 20, 86, 1080, 176, "", "sistema", r=16)
    d.texto(40, 114, "DIRECTORIO DE LA MESA DE COORDINACIÓN DEL SISTEMA DE TERMINALES (se reúne cada mes; actas públicas)", clase="t tb", tam=14.5, color="#12305f")
    mi = [("Gobernación", "preside (rota cada año);\ndueña de Caza y Pesca;\nregula el interprovincial"),
          ("Alcaldía (GAMS)", "vías, accesos, tránsito\ny transporte urbano"),
          ("ATT", "regulador del\ninterdepartamental;\nvoz, sin voto"),
          ("Federación de\nChoferes", "operadores\ninterprovinciales;\nterreno de la terminal"),
          ("Empresas inter-\ndepartamentales", "un delegado\npor asociación"),
          ("Administración\nde terminales", "operación diaria\nde los edificios"),
          ("Control social", "usuarios y vecinos;\nvoz, sin voto")]
    for i, (a, b) in enumerate(mi):
        x = 38 + i * 151
        d.caja(f"d{i}", x, 132, 141, 52, a, "azul", tam=12.5)
        d.texto(x + 70, 206, b, anchor="middle", clase="chico", tam=12)
    d.linea([(560, 56), (560, 86)], color=AZ, ancho=2)
    d.caja("ut", 260, 320, 600, 150, "", "zona", r=14)
    d.texto(280, 346, "UNIDAD TÉCNICA DE COORDINACIÓN (3 a 4 personas)", clase="t tb", tam=14.5, color="#12305f")
    for i, t in enumerate(["Despacho y\noperaciones", "Datos e\ninformación", "Indicadores y\ndisparadores"]):
        d.caja(f"u{i}", 280 + i * 192, 370, 176, 80, t, "n", tam=13.5)
    d.linea([(560, 262), (560, 320)], color=AZ, ancho=2)
    for i, (t, sub) in enumerate([("Comité de operaciones\ny contingencias", "turnos, temporada alta,\nbloqueos, cierres"),
                                  ("Comité de infraestructura\ny accesos", "obras, Caza y Pesca,\nvialidad"),
                                  ("Comité de usuarios\ny reclamos", "atención, información,\naccesibilidad")]):
        x = 40 + i * 360
        d.caja(f"c{i}", x, 520, 320, 70, t, "tobe", tam=14)
        d.texto(x + 160, 614, sub, anchor="middle", clase="chico", tam=12.5)
        d.linea([(560, 470), (560, 495), (x + 160, 495), (x + 160, 520)], color=GR)
    d.caja("reg", 1130, 0, 290, 650, "", "nota", r=14)
    d.texto(1148, 30, "REGLAS DEL JUEGO", clase="t tb", tam=14.5)
    reglas = ["1. Nadie pierde su ruta ni su\n   sistema de venta: se conecta.",
              "2. Los datos maestros (salidas,\n   buses, andenes, tarifas) se\n   registran antes de operar.",
              "3. El andén es un recurso\n   común: se asigna por franja\n   y por turno rotativo.",
              "4. Las salidas interprovinciales\n   se consolidan por destino; los\n   operadores se turnan.",
              "5. Los indicadores se publican\n   cada mes.",
              "6. Ninguna obra nueva sin un\n   disparador cumplido y medido.",
              "7. Controversias: primero la\n   Mesa; luego, la autoridad\n   competente (ATT o Gobernación)."]
    y = 60
    for r in reglas:
        d.texto(1148, y, r.replace("   ", "   "), clase="t", tam=13.5)
        y += 18 * (r.count("\n") + 1) + 14
    return d


@diagrama
def ruta_adaptativa():
    d = Diagrama(1440, 700)
    X0, X1, A0, A1 = 330, 1400, 2027, 2042
    X = lambda a: X0 + (a - A0) * (X1 - X0) / (A1 - A0)
    for a in range(A0, A1 + 1):
        d.linea([(X(a), 30), (X(a), 560)], color="#eceff3", flecha=False, ancho=1)
        if a % 1 == 0:
            d.texto(X(a), 584, str(a), anchor="middle", clase="chico", tam=12)
    filas = [(90, "Complejo noreste + despacho\n+ información única", AZ),
             (190, "Caza y Pesca en reserva activa\n(contingencia, temporada)", "#0f8a7a"),
             (290, "Caza y Pesca para el corredor\nsur en temporada (T1)", AM),
             (390, "Activación plena de Caza y\nPesca: accesos Bs 44 M (T2)", RO),
             (490, "Vía directa al sur,\nBs 100-140 M (T3)", "#7a8396")]
    for y, t, c in filas:
        d.texto(10, y - 4, t, clase="t tb", tam=13.5, color=c)
    def tramo(y, a0, a1, c, dash=None, w=9):
        d.bruto(f'<line x1="{X(a0)}" y1="{y + d.top}" x2="{X(a1)}" y2="{y + d.top}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"'
                + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")
    def estacion(x, y, c, txt=None, abajo=False):
        d.bruto(f'<circle cx="{x}" cy="{y + d.top}" r="11" fill="#fff" stroke="{c}" stroke-width="4"/>')
        if txt:
            d.texto(x, y + (32 if abajo else -18), txt, anchor="middle", clase="chico", tam=12)
    tramo(90, 2027, 2042, AZ); estacion(X(2027), 90, AZ, "F1 piloto"); estacion(X(2028.5), 90, AZ, "F2 integrado")
    tramo(190, 2028, 2042, "#0f8a7a"); estacion(X(2028), 190, "#0f8a7a")
    d.texto(X(2028) + 20, 168, "F3 reserva lista", clase="chico", tam=12)
    d.bruto(f'<line x1="{X(2028)}" y1="{90 + d.top}" x2="{X(2028)}" y2="{190 + d.top}" stroke="#0f8a7a" stroke-width="4"/>')
    tramo(290, 2028, 2037, AM, dash="2 16", w=6); tramo(290, 2037, 2042, AM)
    d.bruto(f'<line x1="{X(2037)}" y1="{190 + d.top}" x2="{X(2037)}" y2="{290 + d.top}" stroke="{AM}" stroke-width="4"/>')
    estacion(X(2037), 190, AM); estacion(X(2037), 290, AM, "T1 en el escenario alto (2037);\nbase: 2055; bajo: sin cruce", abajo=True)
    tramo(390, 2037, 2042, RO, dash="2 16", w=6)
    d.texto(X(2042) - 6, 372, "T2: sujeto a saturación recurrente o nueva evaluación del sur →", anchor="end", clase="chico", tam=12, color=RO)
    tramo(490, 2028, 2042, "#7a8396", dash="2 16", w=6)
    d.texto(X(2042) - 6, 472, "solo si aparece un financiador; el modelo no la elige en ningún escenario →", anchor="end", clase="chico", tam=12)
    # descartadas
    for y, t in ((640 - 60, None),):
        pass
    d.caja("des", X0, 612, 1070, 56, "Descartadas desde el inicio: una terminal nueva en el D-3 (no figura entre las ganadoras frecuentes) y mudar todo\nel interdepartamental a Caza y Pesca (el 82 % de la ciudad quedaría más de 1 km más lejos).", "zonaroja", tam=13)
    d.caja("ley", 10, 612, 300, 56, "○ estación = decisión que se toma\nsolo si su disparador se cumple", "gris", tam=12.5)
    return d

if __name__ == "__main__":
    nombres = sys.argv[1:] or list(DIAG)
    with Navegador(AQUI.parent.parent) as nav:
        for n in nombres:
            d = DIAG[n]()
            ruta = AQUI / f"{n}.html"
            ruta.write_text(d.html(), encoding="utf-8")
            nav.captura(ruta, FIG / f"{n}.png", ancho=d.w + 60)
            print("figura:", f"figuras/{n}.png")
