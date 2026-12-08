"""Lee el modelo y la geometría BPMNDI de los procesos publicados."""

from functools import cache
from xml.etree import ElementTree as ET

from .datos import RAIZ

NS = {
    "b": "http://www.omg.org/spec/BPMN/20100524/MODEL",
    "bd": "http://www.omg.org/spec/BPMN/20100524/DI",
    "dc": "http://www.omg.org/spec/DD/20100524/DC",
    "di": "http://www.omg.org/spec/DD/20100524/DI",
}
TIPOS = {
    "task": "tarea", "userTask": "usuario", "serviceTask": "servicio",
    "sendTask": "envio", "receiveTask": "recepcion", "exclusiveGateway": "xor",
    "intermediateCatchEvent": "tiempo",
}


def tipo(nodo):
    tag = nodo.tag.rsplit("}", 1)[-1]
    if tag == "startEvent":
        for evento, nombre in (("timer", "tiempo"), ("message", "mensaje"), ("signal", "senal")):
            if nodo.find(f"b:{evento}EventDefinition", NS) is not None:
                return f"inicio_{nombre}"
        return "inicio"
    if tag == "endEvent":
        return "fin_mensaje" if nodo.find("b:messageEventDefinition", NS) is not None else "fin"
    return TIPOS.get(tag)


def limite(elemento, ruta="dc:Bounds"):
    caja = elemento.find(ruta, NS)
    if caja is not None:
        return dict(zip(("x", "y", "w", "h"), (float(caja.attrib[k]) for k in ("x", "y", "width", "height"))))
    return None


def etiqueta(elemento):
    return limite(elemento, "bd:BPMNLabel/dc:Bounds")


def puntos(arista):
    return [[float(p.attrib["x"]), float(p.attrib["y"])] for p in arista.findall("di:waypoint", NS)]


def flujo(elem, arista):
    return {"id": elem.attrib["id"], "de": elem.attrib["sourceRef"], "a": elem.attrib["targetRef"],
            "nombre": elem.get("name"), "puntos": puntos(arista), "etiqueta": etiqueta(arista)}


@cache
def leer(id_):
    ruta, = (RAIZ / "trabajo_final/procesos").glob(f"{id_[1:]}_*.bpmn")
    raiz = ET.parse(ruta).getroot()
    plano = raiz.find("bd:BPMNDiagram/bd:BPMNPlane", NS)
    formas = {elem.attrib["bpmnElement"]: elem for elem in plano.findall("bd:BPMNShape", NS)}
    aristas = {elem.attrib["bpmnElement"]: elem for elem in plano.findall("bd:BPMNEdge", NS)}
    pools, nodos, flujos, mensajes, notas = [], [], [], [], []
    colaboracion = raiz.find("b:collaboration", NS)
    procesos = {p.attrib["id"]: p for p in raiz.findall("b:process", NS)}
    for participante in colaboracion.findall("b:participant", NS):
        id_pool = participante.attrib["id"]
        proceso = procesos[participante.attrib["processRef"]]
        carriles, carril_de = [], {}
        for carril in proceso.findall("b:laneSet/b:lane", NS):
            id_carril = carril.attrib["id"]
            carriles.append(dict(id=id_carril, nombre=carril.get("name"), **limite(formas[id_carril])))
            carril_de.update((ref.text, id_carril) for ref in carril.findall("b:flowNodeRef", NS))
        pools.append(dict(id=id_pool, nombre=participante.get("name"), carriles=carriles, **limite(formas[id_pool])))
        for elem in proceso:
            clase = tipo(elem)
            if clase:
                id_nodo = elem.attrib["id"]
                forma = formas[id_nodo]
                nodos.append(dict(id=id_nodo, tipo=clase, nombre=elem.get("name", ""),
                                  pool=id_pool, carril=carril_de.get(id_nodo), etiqueta=etiqueta(forma), **limite(forma)))
        for elem in proceso.findall("b:sequenceFlow", NS):
            flujos.append(flujo(elem, aristas[elem.attrib["id"]]))
    for elem in colaboracion.findall("b:messageFlow", NS):
        mensajes.append(flujo(elem, aristas[elem.attrib["id"]]))

    textos = {elem.attrib["id"]: elem.findtext("b:text", namespaces=NS)
              for elem in raiz.findall(".//b:textAnnotation", NS)}
    for elem in raiz.findall(".//b:association", NS):
        id_nota = elem.attrib["targetRef"]
        notas.append(dict(id=id_nota, texto=textos[id_nota], a=elem.attrib["sourceRef"],
                          puntos=puntos(aristas[elem.attrib["id"]]), **limite(formas[id_nota])))

    # Incluye las notas y etiquetas que sobresalen del rectángulo de los pools.
    cajas = [*pools, *nodos, *notas, *(e["etiqueta"] for e in [*nodos, *flujos, *mensajes] if e["etiqueta"])]
    coordenadas = [p for e in [*flujos, *mensajes, *notas] for p in e["puntos"]]
    xmin = min(0, *(c["x"] for c in cajas), *(p[0] for p in coordenadas))
    ymin = min(0, *(c["y"] for c in cajas), *(p[1] for p in coordenadas))
    xmax = max(*(c["x"] + c["w"] for c in cajas), *(p[0] for p in coordenadas))
    ymax = max(*(c["y"] + c["h"] for c in cajas), *(p[1] for p in coordenadas))
    return dict(ancho=xmax - xmin, alto=ymax - ymin, origen=[xmin, ymin], pools=pools, nodos=nodos,
                flujos=flujos, mensajes=mensajes, notas=notas)
