// Cajón de andenes: cada fila es un andén y cada barra un bus ocupándolo. Debajo, los buses que
// esperan en la calle. Muestra a simple vista dónde falta andén y qué lo ocupa.

import { svg, h, hora, num, COLOR_TERM, STATUS, T, rgba } from "./util.js";
import { textoVehiculo } from "./textos.js";

export class Gantt {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.term = "DEP";
    this.ventana = "noche";
  }

  abrir(abierto) {
    this.raiz.hidden = !abierto;
    if (abierto) this.render();
  }

  render() {
    if (this.raiz.hidden) return;
    const esc = this.app.escena;
    if (!esc) return;
    const activas = this.app.cat.terminales.filter((t) => esc.activas.has(t.id));
    if (!activas.some((t) => t.id === this.term)) this.term = activas[0]?.id || "DEP";
    const term = this.app.cat.terminales.find((t) => t.id === this.term);
    const n = esc.andenes?.[this.term] ?? term?.andenes_base ?? 12;
    const vs = esc.vehiculos.filter((v) => v.terminal === this.term);
    const [t0, t1] = this.ventana === "noche" ? [14 * 60, 24 * 60 + 30] : [300, 1470];

    // carriles para la calle (asignación voraz)
    const esperas = vs.filter((v) => v.inicio_anden - v.llega_terminal > 0.5).sort((a, b) => a.llega_terminal - b.llega_terminal);
    const finCarril = [];
    const carril = new Map();
    for (const v of esperas) {
      let c = finCarril.findIndex((f) => f <= v.llega_terminal);
      if (c < 0) { c = finCarril.length; finCarril.push(0); }
      finCarril[c] = v.inicio_anden; carril.set(v.id, c);
    }
    const nCalle = finCarril.length;

    const W = Math.max(600, this.raiz.getBoundingClientRect().width || 900);
    const izq = 86, der = 16, fila = 16, arr = 26;
    const H = arr + n * fila + (nCalle ? 22 + nCalle * fila : 0) + 30;
    const x = (t) => izq + ((t - t0) / (t1 - t0)) * (W - izq - der);
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, height: H, role: "img", "aria-label": `Ocupación de andenes en ${term?.corto}` });

    for (let hh = Math.ceil(t0 / 60); hh * 60 <= t1; hh++) {
      s.append(svg("line", { class: "rejilla", x1: x(hh * 60), x2: x(hh * 60), y1: arr - 4, y2: H - 24 }));
      s.append(Object.assign(svg("text", { x: x(hh * 60), y: arr - 10, "text-anchor": "middle" }), { textContent: `${String(hh % 24).padStart(2, "0")}:00` }));
    }
    for (let a = 0; a < n; a++) {
      const yy = arr + a * fila;
      s.append(Object.assign(svg("text", { x: izq - 10, y: yy + 11.5, "text-anchor": "end" }), { textContent: `Andén ${a + 1}` }));
      s.append(svg("line", { class: "rejilla", x1: izq, x2: W - der, y1: yy + fila, y2: yy + fila }));
    }
    for (const b of esc.bloqueos) {
      s.append(svg("rect", { x: x(b.inicio), y: arr - 4, width: Math.max(1, x(b.inicio + b.duracion) - x(b.inicio)), height: H - arr - 20, fill: rgba(STATUS.critico, 0.08) }));
    }
    const col = COLOR_TERM[this.term];
    const blancos = [];
    for (const v of vs) {
      if (v.sale_anden < t0 || v.inicio_anden > t1) continue;
      const a = Math.max(0, Math.min(n - 1, (v.anden || 1) - 1));
      const yy = arr + a * fila + 3;
      const xa = x(Math.max(t0, v.inicio_anden)), xb = x(Math.min(t1, v.sale_anden));
      const prog = v.hora_asignada ?? v.hora_programada;
      const g = svg("g", { style: "cursor: pointer" });
      g.append(svg("rect", { x: xa + 1, y: yy, width: Math.max(2, xb - xa - 2), height: fila - 6, rx: 3, fill: rgba(col, v.tipo === "interprovincial" ? 0.55 : 0.85) }));
      if (v.estado === "retenido_bloqueo" && prog < v.sale_anden) {
        const xr = x(Math.max(t0, prog));
        g.append(svg("rect", { x: xr, y: yy, width: Math.max(2, xb - xr - 1), height: fila - 6, rx: 3, fill: STATUS.critico }));
      }
      s.append(g);
      blancos.push([g, v]);
    }
    if (nCalle) {
      const y0 = arr + n * fila + 22;
      s.append(Object.assign(svg("text", { x: izq - 10, y: y0 - 6, "text-anchor": "end", class: "fuerte" }), { textContent: "En la calle" }));
      s.append(svg("line", { class: "base", x1: izq, x2: W - der, y1: y0 - 3, y2: y0 - 3 }));
      for (const v of esperas) {
        if (v.inicio_anden < t0 || v.llega_terminal > t1) continue;
        const c = carril.get(v.id);
        const yy = y0 + c * fila + 2;
        const xa = x(Math.max(t0, v.llega_terminal)), xb = x(Math.min(t1, v.inicio_anden));
        const g = svg("g", { style: "cursor: pointer" });
        g.append(svg("rect", { x: xa, y: yy, width: Math.max(2, xb - xa), height: fila - 6, rx: 3, fill: rgba(STATUS.serio, 0.85) }));
        s.append(g); blancos.push([g, v]);
      }
    }
    this.cab = svg("line", { y1: arr - 4, y2: H - 24, stroke: T.tinta, "stroke-width": 1.5 });
    s.append(this.cab);
    this.x = x; this.t0 = t0; this.t1 = t1;
    for (const [g, v] of blancos) {
      g.addEventListener("pointermove", (e) => this.app.globo(textoVehiculo(v, this.app.cat), e));
      g.addEventListener("pointerleave", () => this.app.globo(null));
      g.addEventListener("click", () => this.app.buscarTiempo(v.inicio_anden + 1));
    }

    const ocupMax = Math.max(0, ...(esc.serie?.en_anden?.[this.term] || [0]));
    const cab = h("div", { class: "cab" },
      h("h3", {}, "Andenes minuto a minuto"),
      h("div", { class: "segmentado", style: { width: "auto" } }, activas.map((t) => h("button", {
        "aria-pressed": t.id === this.term ? "true" : "false", onclick: () => { this.term = t.id; this.render(); },
      }, t.corto))),
      h("div", { class: "segmentado", style: { width: "auto" } },
        h("button", { "aria-pressed": this.ventana === "noche" ? "true" : "false", onclick: () => { this.ventana = "noche"; this.render(); } }, "Tarde y noche"),
        h("button", { "aria-pressed": this.ventana === "dia" ? "true" : "false", onclick: () => { this.ventana = "dia"; this.render(); } }, "Todo el día")),
      h("span", { class: "sub" }, `${n} andenes · máximo ocupado a la vez: ${num(ocupMax, 0)} · ${esperas.length} buses esperaron en la calle`),
      h("span", { style: { flex: 1 } }),
      h("span", { class: "sub", style: { display: "flex", gap: "12px", alignItems: "center" } },
        h("span", {}, h("i", { style: { display: "inline-block", width: "12px", height: "8px", borderRadius: "2px", background: col, marginRight: "5px" } }), "Bus en el andén"),
        h("span", {}, h("i", { style: { display: "inline-block", width: "12px", height: "8px", borderRadius: "2px", background: STATUS.critico, marginRight: "5px" } }), "Retenido por bloqueo"),
        h("span", {}, h("i", { style: { display: "inline-block", width: "12px", height: "8px", borderRadius: "2px", background: STATUS.serio, marginRight: "5px" } }), "Esperando en la calle")),
      h("button", { class: "boton chico", onclick: () => this.app.abrirAndenes(false) }, "Cerrar"));
    const cuerpo = h("div", { class: "cuerpo" }); cuerpo.append(s);
    this.raiz.replaceChildren(cab, cuerpo);
    this.moverCabezal(this.app.t);
  }

  moverCabezal(t) {
    if (!this.cab || this.raiz.hidden) return;
    const xx = this.x(Math.max(this.t0, Math.min(this.t1, t)));
    this.cab.setAttribute("x1", xx); this.cab.setAttribute("x2", xx);
  }
}
