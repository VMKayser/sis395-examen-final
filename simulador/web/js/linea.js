// Línea de tiempo del día: buses en andén por terminal, buses en la calle, bloqueos y el cabezal
// de reproducción. Se arrastra para adelantar o rebobinar.

import { svg, h, hora, num, COLOR_TERM, STATUS, T, rgba } from "./util.js";

const M = { izq: 40, der: 16, arr: 34, aba: 24 };

export class Linea {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.esc = null;
    new ResizeObserver(() => this.render()).observe(raiz);
  }

  setEscena(esc) { this.esc = esc; this.render(); }

  render() {
    const esc = this.esc;
    const r = this.raiz.getBoundingClientRect();
    const W = Math.max(200, r.width), H = Math.max(80, r.height);
    this.W = W; this.H = H;
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Buses en andén y en la calle a lo largo del día" });
    this.raiz.replaceChildren(s);
    if (!esc?.serie?.t?.length) return;
    const serie = esc.serie;
    const t0 = 300, t1 = Math.max(1440, serie.t[serie.t.length - 1]);
    this.t0 = t0; this.t1 = t1;
    const activas = this.app.cat.terminales.map((t) => t.id).filter((id) => esc.activas.has(id));
    const calle = serie.t.map((_, i) => activas.reduce((a, id) => a + (serie.en_calle?.[id]?.[i] || 0), 0));
    const cap = esc.andenes || {};
    const maxAnden = Math.max(...activas.map((id) => Math.max(...(serie.en_anden?.[id] || [0]))), ...activas.map((id) => cap[id] ?? 0));
    const ymax = Math.max(4, Math.ceil((Math.max(maxAnden, ...calle) + 1) / 4) * 4);
    const x = (t) => M.izq + ((t - t0) / (t1 - t0)) * (W - M.izq - M.der);
    const y = (v) => H - M.aba - (v / ymax) * (H - M.arr - M.aba);
    this.x = x;

    // rejilla
    const g = svg("g", { class: "ejes" });
    for (let v = 0; v <= ymax; v += ymax / 4) {
      g.append(svg("line", { class: v === 0 ? "base" : "rejilla", x1: M.izq, x2: W - M.der, y1: y(v), y2: y(v) }));
      g.append(Object.assign(svg("text", { x: M.izq - 8, y: y(v) + 4, "text-anchor": "end" }), { textContent: num(v, 0) }));
    }
    for (let hh = 6; hh <= 24; hh += 2) {
      const tx = x(hh * 60);
      g.append(Object.assign(svg("text", { x: tx, y: H - 7, "text-anchor": "middle" }), { textContent: `${String(hh % 24).padStart(2, "0")}:00` }));
    }
    s.append(g);

    // bloqueos
    for (const b of esc.bloqueos) {
      const xa = x(b.inicio), xb = x(Math.min(t1, b.inicio + b.duracion));
      s.append(svg("rect", { x: xa, y: M.arr - 6, width: Math.max(2, xb - xa), height: H - M.arr - M.aba + 6, fill: rgba(STATUS.critico, 0.08) }));
      s.append(svg("rect", { x: xa, y: M.arr - 6, width: Math.max(2, xb - xa), height: 3, fill: STATUS.critico, rx: 1.5 }));
      const sv = this.app.cat.salidas_viales.find((q) => q.id === b.salida_vial);
      s.append(Object.assign(svg("text", { x: xa + 5, y: M.arr + 9, class: "fuerte", style: "fill: var(--critico-texto)" }), { textContent: `Bloqueo ${sv?.nombre?.split(" (")[0] || b.salida_vial}` }));
    }

    // capacidad de la terminal más cargada
    const principal = activas.slice().sort((a, b) => Math.max(...(serie.en_anden?.[b] || [0])) - Math.max(...(serie.en_anden?.[a] || [0])))[0];
    if (principal && cap[principal]) {
      const yc = y(cap[principal]);
      s.append(svg("line", { x1: M.izq, x2: W - M.der, y1: yc, y2: yc, stroke: rgba(COLOR_TERM[principal], 0.55), "stroke-width": 1 }));
      const term = this.app.cat.terminales.find((t) => t.id === principal);
      s.append(Object.assign(svg("text", { x: M.izq + 6, y: yc - 5 }), { textContent: `${cap[principal]} andenes · ${term?.corto}` }));
    }

    // buses en la calle (área)
    const pts = serie.t.map((t, i) => `${x(t)},${y(calle[i])}`);
    s.append(svg("path", { d: `M${x(serie.t[0])},${y(0)} L${pts.join(" L")} L${x(serie.t[serie.t.length - 1])},${y(0)} Z`, fill: rgba(STATUS.serio, 0.3) }));
    s.append(svg("path", { d: `M${pts.join(" L")}`, fill: "none", stroke: STATUS.serio, "stroke-width": 1.5, "stroke-linejoin": "round" }));

    // buses en andén por terminal
    for (const id of activas) {
      const a = serie.en_anden?.[id];
      if (!a) continue;
      s.append(svg("path", { d: `M${serie.t.map((t, i) => `${x(t)},${y(a[i])}`).join(" L")}`, fill: "none", stroke: COLOR_TERM[id], "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }));
    }

    // eventos de desborde
    for (const e of esc.eventos.filter((e) => e.tipo === "desborde")) {
      s.append(svg("path", { d: `M${x(e.t)},${M.arr - 2} l-4,-6 h8 z`, fill: STATUS.serio }));
    }

    // cabezal
    this.cab = svg("g", {});
    this.cabLinea = svg("line", { y1: M.arr - 8, y2: H - M.aba, stroke: T.tinta, "stroke-width": 1.5 });
    this.cabPunto = svg("circle", { r: 5, cy: M.arr - 8, fill: T.tinta, stroke: "#fff", "stroke-width": 2 });
    this.cab.append(this.cabLinea, this.cabPunto);
    s.append(this.cab);

    // guía de hover
    this.guia = svg("line", { y1: M.arr, y2: H - M.aba, stroke: "rgba(17,24,39,0.3)", "stroke-width": 1, visibility: "hidden" });
    s.append(this.guia);

    // leyenda
    const ley = h("div", { class: "leyenda-linea" },
      h("span", { style: { color: "var(--tinta-3)" } }, "Buses en andén:"),
      activas.map((id) => h("span", {}, h("i", { style: { background: COLOR_TERM[id] } }), this.app.cat.terminales.find((t) => t.id === id)?.corto)),
      h("span", {}, h("i", { class: "area", style: { background: STATUS.serio } }), "Buses en la calle"));
    this.raiz.append(ley);

    // interacción
    const zona = svg("rect", { x: M.izq, y: 0, width: W - M.izq - M.der, height: H, fill: "transparent", style: "cursor: ew-resize" });
    s.append(zona);
    const tDe = (ev) => {
      const rr = s.getBoundingClientRect();
      const px = ((ev.clientX - rr.left) / rr.width) * W;
      return t0 + ((px - M.izq) / (W - M.izq - M.der)) * (t1 - t0);
    };
    let arr = false;
    zona.addEventListener("pointerdown", (ev) => { arr = true; zona.setPointerCapture(ev.pointerId); this.app.buscarTiempo(tDe(ev)); });
    zona.addEventListener("pointermove", (ev) => {
      const t = tDe(ev);
      if (arr) this.app.buscarTiempo(t);
      this.guia.setAttribute("x1", x(t)); this.guia.setAttribute("x2", x(t)); this.guia.setAttribute("visibility", "visible");
      const i = Math.max(0, Math.min(serie.t.length - 1, Math.round((t - serie.t[0]) / (serie.paso || 5))));
      const filas = activas.map((id) => `<div class="fila"><span><i class="dot" style="background:${COLOR_TERM[id]}"></i> En andén · ${this.app.cat.terminales.find((q) => q.id === id)?.corto}</span><span>${num(serie.en_anden?.[id]?.[i] ?? 0, 0)}</span></div>`).join("");
      this.app.globo(`<div class="t">${hora(serie.t[i])}</div>${filas}<div class="fila"><span>En la calle</span><span>${num(calle[i], 0)}</span></div><div style="margin-top:4px;color:var(--tinta-3)">Clic o arrastre para ir a esa hora</div>`, ev);
    });
    zona.addEventListener("pointerup", () => { arr = false; });
    zona.addEventListener("pointerleave", () => { this.guia.setAttribute("visibility", "hidden"); this.app.globo(null); });
    this.moverCabezal(this.app.t);
  }

  moverCabezal(t) {
    if (!this.cab || !this.x) return;
    const xx = this.x(Math.max(this.t0, Math.min(this.t1, t)));
    this.cabLinea.setAttribute("x1", xx); this.cabLinea.setAttribute("x2", xx);
    this.cabPunto.setAttribute("cx", xx);
  }
}
