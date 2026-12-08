"""Procesos AS-IS y TO-BE en BPMN 2.0: escribe los .bpmn, los valida contra el XSD oficial de la OMG
y dibuja una vista previa PNG con bpmn-js (Chromium headless).

Los AS-IS se reconstruyeron con fuentes secundarias (prensa, ATT, horarios en línea) y deben
validarse en campo con la matriz del Anexo A. Las notas numeradas marcan los puntos críticos.
Uso: python generar_procesos.py
"""
import json, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parent / "herramientas"))
from bpmn import Proceso

P = []


def proc(f):
    P.append(f)
    return f


# =========================================================================== AS-IS
@proc
def p10():
    p = Proceso("P10", "10 AS-IS Venta de pasaje y embarque interdepartamental")
    a = p.pool("Venta y embarque interdepartamental (AS-IS, terminal departamental)",
               ["Pasajero", "Ventanilla de la empresa", "Administración de la terminal", "Chofer o ayudante"], [220, 150, 130, 150])
    a.nodo("s", "inicio", "Necesita viajar a otro departamento", 0, 0, dy=35)
    a.nodo("t1", "tarea", "Averiguar horarios y precios por su cuenta", 0, 1, dy=35)
    a.nodo("t2", "tarea", "Ir a la terminal y recorrer ventanillas", 0, 2, dy=35)
    a.nodo("g1", "xor", "¿Hay asiento en la salida deseada?", 1, 3)
    a.nodo("t3", "tarea", "Elegir otra salida, otra empresa u otro día", 0, 3, dy=35)
    a.nodo("t4", "tarea", "Vender el pasaje y cobrar (talonario o sistema propio)", 1, 4)
    a.nodo("t5", "tarea", "Anotar al pasajero en la planilla de papel", 1, 5)
    a.nodo("t6", "tarea", "Cobrar la tasa de uso de terminal", 2, 5)
    a.nodo("t7", "tarea", "Esperar en la sala sin saber el andén", 0, 6, dy=35)
    a.nodo("t8", "tarea", "Llamar a embarcar de viva voz", 3, 6)
    a.nodo("t9", "tarea", "Buscar el bus y embarcar", 0, 7, dy=35)
    a.nodo("t10", "tarea", "Cargar el equipaje y recibir la planilla", 3, 7)
    a.nodo("e", "fin", "Pasajero embarcado", 3, 8)
    N = p.nodos
    for x, y in (("s", "t1"), ("t1", "t2"), ("t4", "t5"), ("t5", "t6"), ("t6", "t7"), ("t7", "t8"),
                 ("t8", "t9"), ("t9", "t10"), ("t10", "e")):
        p.flujo(x, y)
    p.flujo("t2", "g1", salida="s", entrada="o", via=[(N["t2"].cx, N["g1"].cy)])
    p.flujo("g1", "t3", "No", salida="n", entrada="s", etq_xy=(N["g1"].cx + 6, N["g1"].cy - 60))
    p.flujo("g1", "t4", "Sí", etq_xy=(N["g1"].cx + 30, N["g1"].cy - 22))
    p.flujo("t3", "t2", None, salida="n", entrada="n", via=[(N["t3"].cx, N["t3"].cy - 72), (N["t2"].cx, N["t3"].cy - 72)])
    p.nota("t1", "① No hay horario único: en línea figuran 53 salidas de algunas empresas", dy=-100, w=200)
    p.nota("t5", "② Triple registro en papel: boleto, planilla y hoja de ruta", dy=-125, w=190)
    p.nota("t7", "③ El andén y la hora real no se anuncian", dy=-100, w=175)
    p.nota("t8", "④ Llamado de viva voz; en picos se puede embarcar al frente de forma excepcional", dx=-175, dy=0, w=165)
    return p


@proc
def p11():
    p = Proceso("P11", "11 AS-IS Recepción y despacho de buses en la punta nocturna")
    a = p.pool("Recepción y despacho de buses interdepartamentales (AS-IS)",
               ["Chofer", "Control de andén (administración)", "Oficina de la empresa", "Control (ATT o Tránsito)"], [230, 150, 160, 150])
    a.nodo("s", "inicio_tiempo", "40 min antes de su salida", 0, 0, dy=45)
    a.nodo("t1", "tarea", "Llegar a la terminal por la Av. Ostria Gutiérrez", 0, 1, dy=45)
    a.nodo("m", "xor", "", 1, 2)
    a.nodo("g1", "xor", "¿Hay andén libre?", 1, 3)
    a.nodo("t2", "tarea", "Esperar en uno de 3 puestos al frente o fuera de la fila si se llena", 0, 3, dy=45)
    a.nodo("g3", "xor", "¿Embarque excepcional al frente?", 0, 4, dy=45)
    a.nodo("t3", "tarea", "Asignar andén a ojo, por orden de llegada", 1, 4)
    a.nodo("t4", "tarea", "Estacionar en el andén", 0, 5, dy=45)
    a.nodo("t5", "tarea", "Embarcar y llenar hoja de ruta y planilla en papel", 2, 5)
    a.nodo("t6", "tarea", "Revisar hoja de ruta y planilla (por muestreo)", 3, 5)
    a.nodo("g2", "xor", "¿Documentos en orden?", 3, 6)
    a.nodo("t7", "tarea", "Corregir los documentos (la salida se atrasa)", 2, 6)
    a.nodo("t8", "tarea", "Autorizar la salida y anotarla en el cuaderno", 1, 7)
    a.nodo("t9", "tarea", "Salir hacia la carretera", 0, 7, dy=45)
    a.nodo("e", "fin", "Bus despachado", 0, 8, dy=45)
    N = p.nodos
    for x, y in (("s", "t1"), ("t1", "m"), ("m", "g1"), ("t2", "g3"), ("t3", "t4"), ("t4", "t5"), ("t5", "t6"), ("t6", "g2"), ("t7", "t8"),
                 ("t8", "t9"), ("t9", "e")):
        p.flujo(x, y)
    p.flujo("g1", "t2", "No", salida="n", entrada="s", etq_xy=(N["g1"].cx + 6, N["g1"].cy - 60))
    p.flujo("g3", "m", "No", salida="n", entrada="n",
            via=[(N["g3"].cx, N["g3"].cy - 85), (N["m"].cx, N["g3"].cy - 85)])
    x_ex = N["t5"].cx - 77
    p.flujo("g3", "t5", "Sí", salida="e", entrada="o",
            via=[(x_ex, N["g3"].cy), (x_ex, N["t5"].cy)],
            etq_xy=(N["g3"].cx + 36, N["g3"].cy - 15))
    p.flujo("g1", "t3", "Sí", etq_xy=(N["g1"].cx + 30, N["g1"].cy - 22))
    p.flujo("g2", "t7", "No", salida="n", entrada="s", etq_xy=(N["g2"].cx + 6, N["g2"].cy - 60))
    p.flujo("g2", "t8", "Sí", salida="e", entrada="s", via=[(N["t8"].cx, N["g2"].cy)], etq_xy=(N["g2"].cx + 30, N["g2"].cy - 22))
    p.nota("g1", "⑤ 12 andenes oficiales y tres puestos frontales de espera. El embarque allí se reporta en picos con retrasos.", dx=-106, dy=160, w=215)
    p.nota("t3", "⑥ Sin plan: la hora de llegada la decide cada chofer", dy=155, w=180)
    p.nota("t6", "⑦ Control en papel: no deja datos para planificar", dx=-180, dy=0, w=160)
    return p


@proc
def p12():
    p = Proceso("P12", "12 AS-IS Salida interprovincial")
    a = p.pool("Pasajero de provincia", ["Pasajero"], [200])
    b = p.pool("Operador interprovincial (uno de 3 a 6 por destino)", ["Voceador o boletería", "Chofer"], [190, 190])
    a.nodo("s", "inicio", "Necesita viajar a su comunidad", 0, 0, dy=30)
    a.nodo("t1", "tarea", "Llegar a la terminal interprovincial", 0, 1, dy=30)
    a.nodo("t2", "tarea", "Preguntar qué bus sale a su destino", 0, 2, dy=30)
    a.nodo("t3", "envio", "Pedir y pagar el pasaje", 0, 3, dy=30)
    a.nodo("t4", "tarea", "Esperar en el bus hasta que salga", 0, 4, dy=30)
    a.nodo("e", "fin", "Viaja", 0, 6, dy=30)
    b.nodo("bs", "inicio", "El bus entra a cargar", 0, 1, dy=20)
    b.nodo("m", "xor", "", 0, 2, dy=20)
    b.nodo("t5", "recepcion", "Vocear el destino y vender pasajes", 0, 3, dy=20)
    b.nodo("g1", "xor", "¿Bus lleno o llegó su hora?", 0, 4, dy=20, etq="ne")
    b.nodo("ti", "tiempo", "Esperar 10 min más", 1, 4)
    b.nodo("t6", "tarea", "Salir con los pasajeros que tenga", 1, 5)
    b.nodo("be", "fin", "Bus en ruta", 1, 6)
    N = p.nodos
    for x, y in (("s", "t1"), ("t1", "t2"), ("t2", "t3"), ("t3", "t4"), ("t4", "e"), ("bs", "m"), ("m", "t5"), ("t5", "g1"),
                 ("t6", "be")):
        p.flujo(x, y)
    p.flujo("g1", "ti", "No", salida="s", entrada="n", etq_xy=(N["g1"].cx + 8, N["g1"].cy + 30))
    p.flujo("ti", "m", None, salida="o", entrada="s", via=[(N["m"].cx, N["ti"].cy)])
    p.flujo("g1", "t6", "Sí", salida="e", entrada="n", via=[(N["t6"].cx, N["g1"].cy)], etq_xy=(N["g1"].cx + 32, N["g1"].cy - 22))
    p.mensaje("t3", "t5", "pedido y pago", xa=N["t3"].cx - 30, xb=N["t3"].cx - 30, etq_xy=(N["t3"].cx - 150, N["t3"].cy + 80))
    p.mensaje("t5", "t4", "boleto", xa=N["t5"].cx + 35, xb=N["t4"].cx, etq_xy=(N["t4"].cx + 8, N["t4"].cy + 80))
    p.nota("bs", "⑧ Otros operadores vocean el mismo destino a la vez: la demanda llenaba solo el 30 % de los asientos (2023)", dy=200, w=230)
    p.nota("t4", "⑨ Espera sin hora fija: 35 min en promedio (simulación)", dy=-100, w=190)
    return p


# =========================================================================== TO-BE
@proc
def p20():
    p = Proceso("P20", "20 TO-BE Despacho coordinado con turno de andén")
    a = p.pool("Despacho coordinado en el complejo noreste (TO-BE)",
               ["Operador (portal)", "Plataforma de coordinación (sistema)", "Despachador de andén", "Chofer"], [180, 150, 150, 150])
    a.nodo("s", "inicio_tiempo", "Día anterior, 18:00", 0, 0, dy=20)
    a.nodo("t1", "usuario", "Confirmar en el portal las salidas y buses de mañana", 0, 1, dy=20)
    a.nodo("t2", "servicio", "Asignar turnos de andén por franja dentro de la ventana de recepción acordada con cada destino", 1, 1)
    a.nodo("t3", "servicio", "Publicar horario y andén en todos los canales", 1, 2)
    a.nodo("ti", "tiempo", "25 min antes de la salida", 1, 3)
    a.nodo("t4", "envio", "Enviar el llamado a andén al chofer", 1, 4)
    a.nodo("t5", "tarea", "Ingresar al complejo y al andén asignado", 3, 4)
    a.nodo("g1", "xor", "¿Andén libre?", 2, 5)
    a.nodo("t6", "servicio", "Reasignar el andén libre más cercano", 1, 5)
    a.nodo("t7", "usuario", "Embarcar pasajeros con la lista digital", 0, 6, dy=20)
    a.nodo("t8", "usuario", "Autorizar la salida en la tableta", 2, 6)
    a.nodo("t9", "tarea", "Salir hacia la carretera", 3, 7)
    a.nodo("t10", "envio", "Registrar la salida, enviar la planilla a la ATT y la hora estimada al destino", 1, 8)
    a.nodo("t11", "recepcion", "Recibir el andén confirmado en destino y avisar al chofer y a los pasajeros", 1, 12)
    a.nodo("e", "fin", "Salida registrada y llegada coordinada", 1, 13)
    d = p.pool("Terminal de destino", ["Recepción"], [240])
    d.nodo("ds", "inicio_mensaje", "Hora estimada recibida", 0, 8)
    d.nodo("d1", "servicio", "Buscar posición de desembarque dentro de la ventana acordada", 0, 9)
    d.nodo("gx", "xor", "¿Hay posición libre?", 0, 10, etq="nw")
    d.nodo("d3", "tarea", "Prestar un andén de salida vacío o asignar espera fuera de la vía", 0, 11, dy=70)
    d.nodo("d2", "envio", "Confirmar el andén al origen", 0, 12)
    d.nodo("de", "fin", "Llegada esperada", 0, 13)
    N = p.nodos
    for x, y in (("s", "t1"), ("t1", "t2"), ("t2", "t3"), ("t3", "ti"), ("ti", "t4"), ("t4", "t5"), ("t5", "g1"),
                 ("t7", "t8"), ("t8", "t9"), ("t9", "t10"), ("t10", "t11"), ("t11", "e"), ("ds", "d1"), ("d1", "gx"), ("d2", "de")):
        p.flujo(x, y)
    p.flujo("gx", "d2", "Sí", etq_xy=(N["gx"].cx + 30, N["gx"].cy - 26))
    p.flujo("gx", "d3", "No", salida="s", entrada="o", via=[(N["gx"].cx, N["d3"].cy)], etq_xy=(N["gx"].cx + 6, N["gx"].cy + 34))
    p.flujo("d3", "d2", None, salida="e", entrada="s", via=[(N["d2"].cx, N["d3"].cy)])
    p.mensaje("t10", "ds", "hora estimada de llegada", etq_xy=(N["t10"].cx + 8, N["t10"].cy + 250))
    p.mensaje("d2", "t11", "andén confirmado", etq_xy=(N["d2"].cx + 8, N["t10"].cy + 250))
    p.flujo("g1", "t6", "No", salida="n", entrada="s", etq_xy=(N["g1"].cx + 6, N["g1"].cy - 60))
    p.flujo("g1", "t7", "Sí", salida="e", entrada="o", via=[(N["g1"].cx + 86, N["g1"].cy), (N["g1"].cx + 86, N["t7"].cy)],
            etq_xy=(N["g1"].cx + 32, N["g1"].cy - 22))
    p.flujo("t6", "t7", None, salida="n", entrada="o", via=[(N["t6"].cx, N["t7"].cy)])
    p.nota("t4", "Llamado 25 min antes en vez de 40. Con 12 andenes, la punta estimada baja de 17 a 11 solicitudes simultáneas.", dx=-30, dy=-135, w=250)
    p.nota("e", "Un solo registro digital alimenta a la ATT, al tablero y al plan del mes", dx=-10, dy=150, w=200)
    p.nota("t2", "El turno casi siempre atrasa la salida unos 20 min; ese atraso cae en La Paz, Villazón y Oruro (red_destinos.py)", dx=40, dy=215, w=300)
    p.nota("ds", "Con este aviso, en temporada alta Sucre–La Paz la espera fuera de andén en destino baja de 964 a 244 bus-min por noche (viaje_completo.py)", dx=-600, dy=15, w=560, h=70)
    return p


@proc
def p21():
    p = Proceso("P21", "21 TO-BE Venta e información integradas")
    a = p.pool("Pasajero", ["Pasajero"], [150])
    b = p.pool("Empresa operadora", ["Empresa"], [150])
    c = p.pool("Plataforma de coordinación", ["Plataforma"], [150])
    a.nodo("s", "inicio", "Necesita viajar", 0, 0)
    a.nodo("t1", "usuario", "Consultar el horario único (web, WhatsApp, mapas)", 0, 1)
    a.nodo("t2", "envio", "Elegir la salida y comprar en la empresa", 0, 2)
    a.nodo("t3", "recepcion", "Recibir andén, hora y llamado a embarcar", 0, 6)
    a.nodo("t4", "tarea", "Ir al andén indicado y embarcar", 0, 7)
    a.nodo("e", "fin", "Pasajero embarcado", 0, 8)
    b.nodo("bs", "inicio_mensaje", "Pedido de pasaje", 0, 2)
    b.nodo("t5", "tarea", "Vender con su propio sistema", 0, 3)
    b.nodo("be", "fin_mensaje", "Venta informada", 0, 4)
    c.nodo("cs", "inicio_mensaje", "Venta recibida", 0, 4)
    c.nodo("t6", "servicio", "Actualizar ocupación, lista digital y andén", 0, 5)
    c.nodo("t7", "envio", "Confirmar y, a su hora, llamar a embarcar", 0, 6)
    c.nodo("ce", "fin", "Pasajero informado", 0, 7)
    N = p.nodos
    for x, y in (("s", "t1"), ("t1", "t2"), ("t2", "t3"), ("t3", "t4"), ("t4", "e"), ("bs", "t5"), ("t5", "be"),
                 ("cs", "t6"), ("t6", "t7"), ("t7", "ce")):
        p.flujo(x, y)
    p.mensaje("t2", "bs", "pedido", etq_xy=(N["t2"].cx + 8, N["t2"].cy + 62))
    p.mensaje("be", "cs", "venta por API o app ligera", etq_xy=(N["be"].cx + 8, N["be"].cy + 70))
    p.mensaje("t7", "t3", "andén, hora y llamado", etq_xy=(N["t7"].cx + 8, N["t7"].cy - 190))
    p.nota("t5", "Nadie reemplaza su sistema: un adaptador (capa anticorrupción) traduce cada venta al modelo común", dx=345, dy=0, w=225)
    return p


@proc
def p22():
    p = Proceso("P22", "22 TO-BE Rol interprovincial compartido")
    a = p.pool("Rol compartido por destino en el complejo noreste (TO-BE)",
               ["Unidad técnica de coordinación", "Plataforma de coordinación (sistema)", "Operador en turno"], [160, 150, 210])
    a.nodo("s", "inicio_tiempo", "Cada mes", 0, 0)
    a.nodo("t1", "servicio", "Consolidar la demanda por destino y hora", 1, 1)
    a.nodo("t2", "servicio", "Proponer el horario consolidado (ocupación meta 50 %)", 1, 2)
    a.nodo("t3", "usuario", "Revisar y aprobar el horario y el rol", 0, 2)
    a.nodo("t4", "servicio", "Publicar el horario único y avisar el rol", 1, 3)
    a.nodo("ti", "tiempo", "Hora de cada salida", 2, 3, dy=-30)
    a.nodo("t5", "tarea", "Cargar pasajeros en el andén del destino", 2, 4, dy=-30)
    a.nodo("g1", "xor", "¿Bus lleno antes de la hora?", 2, 5, dy=-30, etq="ne")
    a.nodo("ti2", "tiempo", "Hora publicada", 2, 6, dy=50)
    a.nodo("t6", "tarea", "Salir; el siguiente en turno pasa al andén", 2, 7, dy=-30)
    a.nodo("t7", "servicio", "Registrar salida y ocupación (alimenta el próximo plan)", 1, 7)
    a.nodo("e", "fin", "Salida registrada", 1, 8)
    N = p.nodos
    for x, y in (("s", "t1"), ("t1", "t2"), ("t2", "t3"), ("t3", "t4"), ("t4", "ti"), ("ti", "t5"), ("t5", "g1"),
                 ("t6", "t7"), ("t7", "e")):
        p.flujo(x, y)
    p.flujo("g1", "t6", "Sí", etq_xy=(N["g1"].cx + 32, N["g1"].cy - 22))
    p.flujo("g1", "ti2", "No", salida="s", entrada="o", via=[(N["g1"].cx, N["ti2"].cy)], etq_xy=(N["g1"].cx + 8, N["g1"].cy + 30))
    p.flujo("ti2", "t6", None, salida="e", entrada="s", via=[(N["t6"].cx, N["ti2"].cy)])
    p.nota("t4", "Con 50 % de ocupación meta: 28 salidas en vez de 48 y la espera baja de 35 a 31 min (simulación)", dx=215, dy=0, w=200)
    return p


@proc
def p23():
    p = Proceso("P23", "23 TO-BE Gestión de contingencias con Caza y Pesca como reserva")
    a = p.pool("Gestión de contingencias del sistema de terminales (TO-BE)",
               ["Comité de operaciones y contingencias", "Plataforma de coordinación (sistema)", "Administración de Caza y Pesca", "Operadores y choferes"],
               [170, 150, 240, 150])
    a.nodo("s", "inicio_senal", "Alerta", 0, 0)
    a.nodo("t1", "usuario", "Evaluar el escenario con el tablero de simulación", 0, 1)
    a.nodo("g1", "xor", "¿Qué contingencia es?", 0, 2, etq="nw")
    a.nodo("t2", "tarea", "Suspender salidas del corredor y reprogramar", 0, 3)
    a.nodo("t3", "tarea", "Abrir Caza y Pesca para todo el corredor sur", 2, 3, dy=-58)
    a.nodo("t4", "tarea", "Abrir andenes para unidades extra del sur", 2, 3, dy=58)
    a.nodo("m", "xor", "", 1, 4)
    a.nodo("t5", "servicio", "Reasignar turnos y avisar a choferes y pasajeros", 1, 5)
    a.nodo("t6", "tarea", "Operar desde la instalación asignada", 3, 6)
    a.nodo("t7", "usuario", "Cerrar la contingencia y registrar lecciones", 0, 7)
    a.nodo("e", "fin", "Servicio normalizado", 0, 8)
    N = p.nodos
    for x, y in (("s", "t1"), ("t1", "g1"), ("m", "t5"), ("t5", "t6"), ("t6", "t7"), ("t7", "e")):
        p.flujo(x, y)
    p.flujo("g1", "t2", "Bloqueo de ruta", etq_xy=(N["g1"].cx + 26, N["g1"].cy - 36, 64))
    p.flujo("g1", "t3", "Complejo no disponible", salida="s", entrada="o", via=[(N["g1"].cx, N["t3"].cy)], etq_xy=(N["g1"].cx - 160, N["t3"].cy - 20, 152))
    p.flujo("g1", "t4", "Temporada alta", salida="s", entrada="o", via=[(N["g1"].cx, N["t4"].cy)], etq_xy=(N["g1"].cx - 112, N["t4"].cy - 20, 104))
    for t in ("t2", "t3", "t4"):
        p.flujo(t, "m", None, salida="e", entrada="o", via=[(N["m"].cx - 60, N[t].cy), (N["m"].cx - 60, N["m"].cy)])
    p.nota("t6", "Con el plan, si la departamental no está disponible no queda ningún bus en la calle (simulación E5)", dx=250, dy=0, w=220)
    p.nota("t3", "Más grande no basta: aun con andenes ilimitados cuesta Bs 26 mil por día más que la continuidad. Como sede fija conviene recién con 2,2 veces las salidas de hoy (caza_y_pesca.py)", dx=260, dy=100, w=300, h=130)
    return p


# =========================================================================== salida
def render(archivos):
    from navegador import Navegador
    raiz = AQUI.parent.parent
    vendor = "../../herramientas/vendor"
    with Navegador(raiz) as nav:
        for nombre, xml in archivos:
            html = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{vendor}/assets/diagram-js.css"><link rel="stylesheet" href="{vendor}/assets/bpmn-js.css">
<style>body{{margin:0;background:#fff}} #c{{width:3000px;height:2000px;position:absolute;left:-5000px}} #lienzo{{display:inline-block;padding:10px;background:#fff}}
#lienzo svg{{display:block}}</style>
<script src="{vendor}/bpmn-viewer.production.min.js"></script></head><body><div id="c"></div><div id="lienzo"></div>
<script>
const xml = {json.dumps(xml)};
window.__listo = (async () => {{
  await document.fonts.load('14px "Fira Sans"');
  const v = new BpmnJS({{ container: '#c', textRenderer: {{ defaultStyle: {{ fontFamily: '"Fira Sans", sans-serif', fontSize: 13.5, lineHeight: 1.16 }},
                                                           externalStyle: {{ fontFamily: '"Fira Sans", sans-serif', fontSize: 12.5 }} }} }});
  await v.importXML(xml);
  const {{ svg }} = await v.saveSVG();
  document.getElementById('lienzo').innerHTML = svg;
}})();
</script></body></html>"""
            ruta = AQUI / "vista_previa" / f"{nombre}.html"
            ruta.write_text(html, encoding="utf-8")
            nav.captura(ruta, AQUI / "vista_previa" / f"{nombre}.png", ancho=1700)
            ruta.unlink()
            print("vista previa:", f"procesos/vista_previa/{nombre}.png")


if __name__ == "__main__":
    from lxml import etree
    xsd = etree.XMLSchema(etree.parse(str(AQUI.parent / "herramientas/vendor/xsd/BPMN20.xsd")))
    archivos = []
    filtro = sys.argv[1:]
    for f in P:
        pr = f()
        nombre = pr.nombre.split(" ")[0] + "_" + "_".join(pr.nombre.split(" ")[1:]).lower()
        nombre = nombre.translate(str.maketrans("áéíóúñ", "aeioun"))
        if filtro and not any(nombre.startswith(x) for x in filtro):
            continue
        xml = pr.xml()
        (AQUI / f"{nombre}.bpmn").write_text(xml, encoding="utf-8")
        ok = xsd.validate(etree.fromstring(xml.encode()))
        print(nombre, "XSD OK" if ok else xsd.error_log.last_error)
        archivos.append((nombre, xml))
    render(archivos)
