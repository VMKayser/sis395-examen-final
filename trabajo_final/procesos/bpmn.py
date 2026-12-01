"""Generador de BPMN 2.0 (XML estándar + diagrama DI) a partir de una descripción por carriles y columnas.

    p = Proceso("P10", "Venta de pasaje (AS-IS)")
    pool = p.pool("Terminal departamental", ["Pasajero", "Ventanilla"], alturas=[150, 130])
    pool.nodo("s", "inicio", "Necesita viajar", carril=0, col=0)
    pool.nodo("t1", "tarea", "Averiguar horarios", 0, 1)
    p.flujo("s", "t1")
    p.mensaje("t1", "x", "pedido")          # entre pools
    p.nota("t1", "① Sin horario único", dx=0, dy=-90)
    p.xml()  → texto .bpmn
"""
from xml.sax.saxutils import escape, quoteattr

CW, X0, CAB = 165, 105, 30           # ancho de columna, x de la columna 0, ancho de la cabecera del pool/carril
TAM = {"tarea": (140, 88), "usuario": (140, 88), "servicio": (140, 88), "manual": (140, 88), "envio": (140, 88),
       "recepcion": (140, 88), "inicio": (36, 36), "inicio_tiempo": (36, 36), "inicio_mensaje": (36, 36),
       "inicio_senal": (36, 36), "fin": (36, 36), "fin_mensaje": (36, 36), "tiempo": (36, 36), "msg_espera": (36, 36),
       "xor": (50, 50), "and": (50, 50)}
TAG = {"tarea": "task", "usuario": "userTask", "servicio": "serviceTask", "manual": "manualTask", "envio": "sendTask",
       "recepcion": "receiveTask", "inicio": "startEvent", "inicio_tiempo": "startEvent", "inicio_mensaje": "startEvent",
       "inicio_senal": "startEvent", "fin": "endEvent", "fin_mensaje": "endEvent", "tiempo": "intermediateCatchEvent",
       "msg_espera": "intermediateCatchEvent", "xor": "exclusiveGateway", "and": "parallelGateway"}
DEF = {"inicio_tiempo": "timerEventDefinition", "tiempo": "timerEventDefinition", "inicio_mensaje": "messageEventDefinition",
       "msg_espera": "messageEventDefinition", "fin_mensaje": "messageEventDefinition", "inicio_senal": "signalEventDefinition"}


class Nodo:
    def __init__(self, pool, id, tipo, nombre, carril, col, dy=0, etq=None):
        self.pool, self.id, self.tipo, self.nombre, self.carril, self.col, self.dy = pool, id, tipo, nombre, carril, col, dy
        self.etq = etq or ("s" if tipo in ("xor", "and") else "s")
        self.w, self.h = TAM[tipo]
        self.entra, self.sale = [], []

    @property
    def cx(self):
        return X0 + self.col * CW

    @property
    def cy(self):
        y0, h = self.pool.carril_y(self.carril)
        return y0 + h / 2 + self.dy

    @property
    def caja(self):
        return self.cx - self.w / 2, self.cy - self.h / 2, self.w, self.h

    def lado(self, s):
        x, y, w, h = self.caja
        return {"e": (x + w, self.cy), "o": (x, self.cy), "n": (self.cx, y), "s": (self.cx, y + h)}[s]


class Pool:
    def __init__(self, proc, id, nombre, carriles, alturas, y, caja_negra=False):
        self.proc, self.id, self.nombre, self.carriles, self.alturas, self.y = proc, id, nombre, carriles, alturas, y
        self.caja_negra = caja_negra
        self.nodos = []

    @property
    def alto(self):
        return sum(self.alturas)

    def carril_y(self, i):
        return self.y + sum(self.alturas[:i]), self.alturas[i]

    def nodo(self, id, tipo, nombre, carril, col, dy=0, etq=None):
        n = Nodo(self, id, tipo, nombre, carril, col, dy, etq)
        self.nodos.append(n)
        self.proc.nodos[id] = n
        return n


class Proceso:
    def __init__(self, id, nombre):
        self.id, self.nombre = id, nombre
        self.pools, self.nodos, self.flujos, self.mensajes, self.notas = [], {}, [], [], []
        self._y = 0
        self.ancho_cols = 0

    def pool(self, nombre, carriles, alturas=None, separacion=40):
        alturas = alturas or [140] * len(carriles)
        p = Pool(self, f"{self.id}_pool{len(self.pools)}", nombre, carriles, alturas, self._y)
        self._y += p.alto + separacion
        self.pools.append(p)
        return p

    def flujo(self, a, b, nombre=None, via=None, salida=None, entrada=None, etq_xy=None):
        f = {"id": f"{self.id}_f{len(self.flujos)}", "a": a, "b": b, "nombre": nombre, "via": via, "salida": salida,
             "entrada": entrada, "etq_xy": etq_xy}
        self.flujos.append(f)
        self.nodos[a].sale.append(f["id"]); self.nodos[b].entra.append(f["id"])

    def mensaje(self, a, b, nombre=None, xa=None, xb=None, etq_xy=None):
        self.mensajes.append({"id": f"{self.id}_m{len(self.mensajes)}", "a": a, "b": b, "nombre": nombre, "xa": xa, "xb": xb,
                              "etq_xy": etq_xy})

    def nota(self, a, texto, dx=0, dy=-95, w=190, h=None):
        h = h or 18 + 16 * (len(texto) // 26 + 1)
        self.notas.append({"id": f"{self.id}_n{len(self.notas)}", "a": a, "texto": texto, "dx": dx, "dy": dy, "w": w, "h": h})

    # ------------------------------------------------------------ rutas
    def ruta(self, f):
        A, B = self.nodos[f["a"]], self.nodos[f["b"]]
        if f["via"]:
            pa = A.lado(f["salida"] or "e"); pb = B.lado(f["entrada"] or "o")
            return [pa] + f["via"] + [pb]
        if f["salida"] or f["entrada"]:
            pa = A.lado(f["salida"] or "e"); pb = B.lado(f["entrada"] or "o")
            if pa[0] == pb[0] or pa[1] == pb[1]:
                return [pa, pb]
            if (f["salida"] or "e") in ("n", "s"):
                return [pa, (pa[0], pb[1]), pb]
            return [pa, (pb[0], pa[1]), pb]
        dx, dy = B.cx - A.cx, B.cy - A.cy
        if abs(dx) < 2:                               # misma columna: vertical
            return [A.lado("s"), B.lado("n")] if dy > 0 else [A.lado("n"), B.lado("s")]
        if abs(dy) < 2:
            return [A.lado("e"), B.lado("o")] if dx > 0 else [A.lado("o"), B.lado("e")]
        if dx > 0:
            if A.tipo in ("xor", "and"):              # compuerta: sale por arriba o abajo y entra por la izquierda
                pa = A.lado("s") if dy > 0 else A.lado("n")
                return [pa, (pa[0], B.cy), B.lado("o")]
            pa, pb = A.lado("e"), B.lado("o")
            mx = (pa[0] + pb[0]) / 2
            return [pa, (mx, pa[1]), (mx, pb[1]), pb]
        # hacia atrás: por debajo
        pa, pb = A.lado("s"), B.lado("s")
        yb = max(pa[1], pb[1]) + 28
        return [pa, (pa[0], yb), (pb[0], yb), pb]

    def ruta_mensaje(self, m):
        A, B = self.nodos[m["a"]], self.nodos[m["b"]]
        abajo = B.cy > A.cy
        pa = A.lado("s") if abajo else A.lado("n")
        pb = B.lado("n") if abajo else B.lado("s")
        if m["xa"] is not None:
            pa = (m["xa"], pa[1])
        if m["xb"] is not None:
            pb = (m["xb"], pb[1])
        if abs(pa[0] - pb[0]) < 2:
            return [pa, pb]
        ym = (pa[1] + pb[1]) / 2
        return [pa, (pa[0], ym), (pb[0], ym), pb]

    # ------------------------------------------------------------ XML
    def xml(self):
        ncol = max(n.col for n in self.nodos.values()) + 1
        ancho = X0 + (ncol - 1) * CW + 110
        o = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
             'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
             'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" '
             f'id="{self.id}_defs" targetNamespace="http://usfx.bo/sis395/transporte-sucre" exporter="generar_procesos.py" exporterVersion="1.0">']
        o.append(f'<bpmn:collaboration id="{self.id}_colab">')
        for p in self.pools:
            ref = "" if p.caja_negra else f' processRef="{p.id}_proc"'
            o.append(f'<bpmn:participant id="{p.id}" name={quoteattr(p.nombre)}{ref}/>')
        for m in self.mensajes:
            nom = f" name={quoteattr(m['nombre'])}" if m["nombre"] else ""
            o.append(f'<bpmn:messageFlow id="{m["id"]}"{nom} sourceRef="{m["a"]}" targetRef="{m["b"]}"/>')
        o.append("</bpmn:collaboration>")
        for p in self.pools:
            if p.caja_negra:
                continue
            o.append(f'<bpmn:process id="{p.id}_proc" name={quoteattr(p.nombre)} isExecutable="false">')
            if len(p.carriles) > 1:
                o.append(f'<bpmn:laneSet id="{p.id}_ls">')
                for i, c in enumerate(p.carriles):
                    o.append(f'<bpmn:lane id="{p.id}_L{i}" name={quoteattr(c)}>')
                    for n in p.nodos:
                        if n.carril == i:
                            o.append(f"<bpmn:flowNodeRef>{n.id}</bpmn:flowNodeRef>")
                    o.append("</bpmn:lane>")
                o.append("</bpmn:laneSet>")
            ids = {n.id for n in p.nodos}
            for n in p.nodos:
                tag = TAG[n.tipo]
                o.append(f'<bpmn:{tag} id="{n.id}" name={quoteattr(n.nombre)}>')
                o += [f"<bpmn:incoming>{x}</bpmn:incoming>" for x in n.entra]
                o += [f"<bpmn:outgoing>{x}</bpmn:outgoing>" for x in n.sale]
                if n.tipo in DEF:
                    o.append(f'<bpmn:{DEF[n.tipo]} id="{n.id}_def"/>')
                o.append(f"</bpmn:{tag}>")
            for f in self.flujos:
                if f["a"] in ids:
                    nom = f" name={quoteattr(f['nombre'])}" if f["nombre"] else ""
                    o.append(f'<bpmn:sequenceFlow id="{f["id"]}"{nom} sourceRef="{f["a"]}" targetRef="{f["b"]}"/>')
            for t in self.notas:
                if t["a"] in ids:
                    o.append(f'<bpmn:textAnnotation id="{t["id"]}"><bpmn:text>{escape(t["texto"])}</bpmn:text></bpmn:textAnnotation>')
                    o.append(f'<bpmn:association id="{t["id"]}_a" sourceRef="{t["a"]}" targetRef="{t["id"]}"/>')
            o.append("</bpmn:process>")
        # ----------------------------------------------------- DI
        o.append(f'<bpmndi:BPMNDiagram id="{self.id}_dia" name={quoteattr(self.nombre)}><bpmndi:BPMNPlane id="{self.id}_plane" bpmnElement="{self.id}_colab">')
        for p in self.pools:
            o.append(f'<bpmndi:BPMNShape id="{p.id}_di" bpmnElement="{p.id}" isHorizontal="true">'
                     f'<dc:Bounds x="0" y="{p.y}" width="{ancho}" height="{p.alto}"/></bpmndi:BPMNShape>')
            if not p.caja_negra and len(p.carriles) > 1:
                for i in range(len(p.carriles)):
                    y, h = p.carril_y(i)
                    o.append(f'<bpmndi:BPMNShape id="{p.id}_L{i}_di" bpmnElement="{p.id}_L{i}" isHorizontal="true">'
                             f'<dc:Bounds x="{CAB}" y="{y}" width="{ancho - CAB}" height="{h}"/></bpmndi:BPMNShape>')
            for n in p.nodos:
                x, y, w, h = n.caja
                lab = ""
                if n.tipo in ("xor", "and") or n.tipo in DEF or n.tipo in ("inicio", "fin"):
                    lw = 130
                    lx, ly = {"s": (n.cx - lw / 2, y + h + 4), "n": (n.cx - lw / 2, y - 40), "ne": (n.cx + 10, y - 36),
                              "se": (n.cx + 12, y + h - 4), "sw": (n.cx - lw - 10, y + h - 4), "nw": (n.cx - lw - 10, y - 36),
                              "o": (n.cx - w / 2 - lw - 6, n.cy - 16)}[n.etq]
                    lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx:.0f}" y="{ly:.0f}" width="{lw}" height="34"/></bpmndi:BPMNLabel>'
                o.append(f'<bpmndi:BPMNShape id="{n.id}_di" bpmnElement="{n.id}"><dc:Bounds x="{x}" y="{y}" width="{w}" height="{h}"/>{lab}</bpmndi:BPMNShape>')
        for f in self.flujos:
            pts = self.ruta(f)
            wp = "".join(f'<di:waypoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in pts)
            lab = ""
            if f["nombre"] and f["etq_xy"]:
                ew = f["etq_xy"][2] if len(f["etq_xy"]) > 2 else max(22, int(7.4 * len(f["nombre"])) + 6)
                eh = 16 if ew >= 7.4 * len(f["nombre"]) else 32
                lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{f["etq_xy"][0]:.0f}" y="{f["etq_xy"][1]:.0f}" width="{ew}" height="{eh}"/></bpmndi:BPMNLabel>'
            elif f["nombre"]:
                (x0, y0), (x1, y1) = pts[0], pts[1]
                if abs(x1 - x0) > abs(y1 - y0):
                    lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x0 + 6:.0f}" y="{y0 - 20:.0f}" width="60" height="16"/></bpmndi:BPMNLabel>'
                else:
                    lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{x0 + 6:.0f}" y="{(y0 + y1) / 2 - 8 if abs(y1 - y0) < 60 else y0 + (8 if y1 > y0 else -24):.0f}" width="60" height="16"/></bpmndi:BPMNLabel>'
            o.append(f'<bpmndi:BPMNEdge id="{f["id"]}_di" bpmnElement="{f["id"]}">{wp}{lab}</bpmndi:BPMNEdge>')
        for m in self.mensajes:
            pts = self.ruta_mensaje(m)
            wp = "".join(f'<di:waypoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in pts)
            lab = ""
            if m["nombre"] and m["etq_xy"]:
                lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{m["etq_xy"][0]:.0f}" y="{m["etq_xy"][1]:.0f}" width="130" height="30"/></bpmndi:BPMNLabel>'
            elif m["nombre"]:
                xm = pts[-1][0] + 6
                ym = (pts[0][1] + pts[-1][1]) / 2 - 8
                lab = f'<bpmndi:BPMNLabel><dc:Bounds x="{xm:.0f}" y="{ym:.0f}" width="110" height="30"/></bpmndi:BPMNLabel>'
            o.append(f'<bpmndi:BPMNEdge id="{m["id"]}_di" bpmnElement="{m["id"]}">{wp}{lab}</bpmndi:BPMNEdge>')
        for t in self.notas:
            n = self.nodos[t["a"]]
            x, y = n.cx + t["dx"] - t["w"] / 2, n.cy + t["dy"] - t["h"] / 2
            o.append(f'<bpmndi:BPMNShape id="{t["id"]}_di" bpmnElement="{t["id"]}"><dc:Bounds x="{x:.0f}" y="{y:.0f}" width="{t["w"]}" height="{t["h"]}"/></bpmndi:BPMNShape>')
            # asociación: del borde del nodo al centro del borde cercano de la nota
            ay = y + t["h"] if y + t["h"] < n.cy else y
            o.append(f'<bpmndi:BPMNEdge id="{t["id"]}_a_di" bpmnElement="{t["id"]}_a"><di:waypoint x="{n.cx:.0f}" y="{n.cy - n.h / 2 if ay < n.cy else n.cy + n.h / 2:.0f}"/>'
                     f'<di:waypoint x="{x + t["w"] / 2:.0f}" y="{ay:.0f}"/></bpmndi:BPMNEdge>')
        o.append("</bpmndi:BPMNPlane></bpmndi:BPMNDiagram></bpmn:definitions>")
        return "\n".join(o)
