// Vista "Incertidumbre": se sortean todos los supuestos entre su valor bajo y alto y se mira si la
// conclusión resiste. Cada fila es una configuración con su rango de costo social.

import { h, svg, num, bs, T } from "./util.js";
import * as api from "./api.js";

const ORDEN = ["A0", "A1", "B1", "B2", "C1", "C2", "D"];

export class Incertidumbre {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.n = 1000;
    this.datos = null;
  }

  async mostrar(forzar = false) {
    if (!this.datos || forzar) await this.correr();
    else this.render();
  }

  async correr() {
    this.raiz.replaceChildren(h("div", { class: this.embebido ? "tarjeta" : "vista-int" }, h("p", { class: "vacio" }, `Sorteando ${num(this.n, 0)} escenarios…`)));
    const t0 = performance.now();
    try {
      const configs = this.app.cat.configuraciones.map((c) => c.id);
      this.datos = await api.montecarlo({ configuraciones: configs, n: this.n, semilla: 7, parametros_fijos: {} });
      this.ms = performance.now() - t0;
      this.render();
    } catch (e) {
      this.raiz.replaceChildren(h("div", { class: this.embebido ? "tarjeta" : "vista-int" }, h("p", { class: "vacio" }, `No se pudo calcular: ${e.message}`)));
    }
  }

  render() {
    const d = this.datos;
    const cat = this.app.cat;
    const ids = Object.keys(d.por_config || {}).sort((a, b) => d.por_config[a].p50 - d.por_config[b].p50);
    const min = Math.min(...ids.map((i) => d.por_config[i].histograma?.bordes?.[0] ?? d.por_config[i].p5));
    const max = Math.max(...ids.map((i) => { const b = d.por_config[i].histograma?.bordes; return b ? b[b.length - 1] : d.por_config[i].p95; }));
    const span = max - min || 1;
    const lo = min - span * 0.03, hi = max + span * 0.03;
    const W = 640, Hf = 46;
    const x = (v) => ((v - lo) / (hi - lo)) * W;
    const mejor = ids[0];

    const filas = ids.map((id) => {
      const c = cat.configuraciones.find((q) => q.id === id) || { nombre: id };
      const p = d.por_config[id];
      const prop = !!c.es_propuesta;
      const tinta = prop ? T.tinta : T.tinta3;
      const s = svg("svg", { viewBox: `0 0 ${W} ${Hf}`, width: "100%", height: Hf, preserveAspectRatio: "none", role: "img", "aria-label": `${c.nombre}: entre ${num(p.p5, 0)} y ${num(p.p95, 0)} Bs/día` });
      const hist = p.histograma;
      if (hist?.conteos?.length) {
        const mx = Math.max(...hist.conteos);
        hist.conteos.forEach((n, i) => {
          const xa = x(hist.bordes[i]), xb = x(hist.bordes[i + 1]);
          const hh = (n / mx) * (Hf - 16);
          if (n > 0) s.append(svg("rect", { x: xa + 0.5, y: Hf / 2 + 4 - hh / 2, width: Math.max(0.5, xb - xa - 1), height: hh, fill: prop ? "rgba(17,24,39,0.14)" : "rgba(17,24,39,0.07)" }));
        });
      }
      s.append(svg("line", { x1: x(p.p5), x2: x(p.p95), y1: Hf / 2 + 4, y2: Hf / 2 + 4, stroke: tinta, "stroke-width": 2, "stroke-linecap": "round" }));
      s.append(svg("circle", { cx: x(p.p50), cy: Hf / 2 + 4, r: 5, fill: tinta, stroke: "#fff", "stroke-width": 2 }));
      if (c.costo_documento_bs_dia) s.append(svg("line", { x1: x(c.costo_documento_bs_dia), x2: x(c.costo_documento_bs_dia), y1: Hf / 2 - 4, y2: Hf / 2 + 12, stroke: T.referencia, "stroke-width": 2 }));
      const fila = h("div", { class: "rango-fila", "data-propuesta": prop ? "1" : "0",
        title: `${c.nombre}\nMediana ${num(p.p50, 0)} Bs/día · 90 % de los escenarios entre ${num(p.p5, 0)} y ${num(p.p95, 0)}` },
        h("div", { class: "n" }, h("span", { class: "id" }, id), h("span", {}, c.nombre)),
        h("div", {}, s),
        h("div", { class: "p" }, `${num(d.pct_mejor?.[id] ?? 0, 1)} %`));
      return fila;
    });

    const eje = svg("svg", { viewBox: `0 0 ${W} 20`, width: "100%", height: 20, preserveAspectRatio: "none" });
    const paso = escalon(span / 5);
    for (let v = Math.ceil(lo / paso) * paso; v <= hi; v += paso) {
      eje.append(Object.assign(svg("text", { x: x(v), y: 14, "text-anchor": "middle" }), { textContent: num(v / 1000, 0) + " mil" }));
    }

    const ganador = cat.configuraciones.find((c) => c.id === mejor);
    const prop = cat.configuraciones.find((c) => c.es_propuesta);
    const resumen = `Cada supuesto se sorteó entre su valor bajo y su valor alto, ${num(d.n, 0)} veces, y en cada sorteo se calculó el costo social de todas las configuraciones. ${prop ? `La propuesta (${prop.id}) es la de menor costo en el ${num(d.pct_mejor?.[prop.id] ?? 0, 1)} % de los escenarios.` : ""}`;
    const tarjeta = h("div", { class: "tarjeta" },
        h("div", { style: { display: "flex", alignItems: "center", gap: "12px", marginBottom: "10px", flexWrap: "wrap" } },
          h("div", {}, h("h3", { style: { margin: 0 } }, this.embebido ? "Si todos los supuestos varían a la vez" : "Costo social por configuración (Bs por día)"),
            h("p", { class: "sub", style: { margin: "2px 0 0", maxWidth: "760px" } }, this.embebido ? `${resumen} Costo social en Bs por día.` : "",
              " Silueta: cómo se reparten los escenarios. Línea: el 90 % central. Punto: la mediana. Marca ocre: el valor del documento con los valores base.")),
          h("span", { style: { flex: 1 } }),
          h("div", { class: "segmentado", style: { width: "300px" } }, [500, 1000, 3000].map((n) => h("button", {
            "aria-pressed": n === this.n ? "true" : "false", disabled: this.app.modo !== "motor" || null,
            onclick: () => { this.n = n; this.correr(); },
          }, `${num(n, 0)} sorteos`)))),
        h("div", { class: "rango-fila", style: { borderTop: 0, paddingBottom: 0, color: "var(--tinta-3)", fontSize: "11px", letterSpacing: ".06em", textTransform: "uppercase", fontWeight: 650 } },
          h("span", {}, "Configuración"), h("span", {}, "Menor costo a la izquierda"), h("span", { style: { textAlign: "right" } }, "Es la mejor")),
        h("div", {}, filas),
        h("div", { class: "rango-fila", style: { borderTop: "1px solid var(--linea-2)" } }, h("span"), h("div", {}, eje), h("span")),
        h("p", { class: "ayuda" }, `Menor mediana: ${ganador?.nombre || mejor}. ${d.nota || ""} ${this.ms ? `Cálculo: ${this.ms < 1000 ? "menos de 1 s" : `${num(this.ms / 1000, 1)} s`}.` : ""}`));
    this.raiz.replaceChildren(this.embebido ? tarjeta : h("div", { class: "vista-int" },
      h("h2", { class: "grande" }, "¿La conclusión resiste si los supuestos fallan?"),
      h("p", { class: "bajada" }, resumen),
      tarjeta));
  }
}

function escalon(x) {
  const p = 10 ** Math.floor(Math.log10(x));
  const m = x / p;
  return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
}

export { ORDEN, bs };
