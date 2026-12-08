// Vista "Futuro y transición": las fases del plan, los disparadores que activan Caza y Pesca y en qué
// año se cumplirían con cada ritmo de crecimiento de la demanda.

import { h, svg, num, bs, COLOR_TERM, T, rgba } from "./util.js";
import * as api from "./api.js";

// Rampa ordinal azul (bajo claro → alto oscuro), con el paso más claro ≥ 2:1 sobre blanco.
const COLOR_CREC = { bajo: "#84b9f3", base: "#257de0", alto: "#0f4a96" };

export class Futuro {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.crec = "base";
    this.anio = 2030;
    this.datos = null;
    this.solicitud = 0;
  }

  async mostrar() {
    const marca = ++this.solicitud;
    this.raiz.replaceChildren(h("div", { class: "vista-int" }, h("p", { class: "vacio" }, "Calculando la transición…")));
    try {
      const cuerpo = { crecimiento: this.crec, parametros: this.app.entrada.parametros || {}, desde: 2026, hasta: 2050 };
      const clave = JSON.stringify(cuerpo);
      if (this.clave !== clave) {
        const datos = await api.transicion(cuerpo);
        if (marca !== this.solicitud) return;
        this.datos = datos;
        this.clave = clave;
      }
      if (this.app.vista === "futuro") this.render();
    } catch (e) {
      if (marca !== this.solicitud || this.app.vista !== "futuro") return;
      this.raiz.replaceChildren(h("div", { class: "vista-int" }, h("p", { class: "vacio" }, `No se pudo calcular: ${e.message}`)));
    }
  }

  render() {
    const d = this.datos;
    if (!d) return;
    const anios = d.anios || [];
    this.anio = Math.max(anios[0] || 2026, Math.min(anios[anios.length - 1] || 2050, this.anio));

    this.contFases = h("div", { class: "fases" });
    this.contGrafico = h("div", {});
    this.contResumen = h("div", { style: { marginTop: "14px" } });
    const etiqueta = h("b", {}, String(this.anio));

    const disp = h("div", { class: "disparadores" }, (d.disparadores || []).map((t) => h("div", { class: "disp" },
      h("div", { class: "cab" }, h("b", {}, t.id), t.nombre),
      h("p", {}, t.condicion),
      h("div", { class: "anios" }, ["bajo", "base", "alto"].map((c) => {
        const a = t.anio_estimado?.[c];
        return h("span", { class: "etq", title: `Crecimiento ${c}` }, `${c}: ${a ? a : t.umbral ? `no antes de ${anios[anios.length - 1]}` : "no depende de la demanda"}`);
      })))));

    const sel = h("div", { class: "segmentado", style: { width: "330px" } }, ["bajo", "base", "alto"].map((c) => h("button", {
      "aria-pressed": c === this.crec ? "true" : "false", onclick: () => { this.crec = c; this.mostrar(); },
    }, `Crecimiento ${c}`)));
    sel.style.width = "auto";
    const deslizador = h("input", {
      type: "range", min: anios[0], max: anios[anios.length - 1], step: 1, value: this.anio, style: { width: "100%" }, "aria-label": "Año",
      oninput: (e) => { this.anio = +e.target.value; etiqueta.textContent = e.target.value; this.actualizar(); },
    });

    this.raiz.replaceChildren(h("div", { class: "vista-int" },
      h("h2", { class: "grande" }, "¿Cuándo conviene activar Caza y Pesca?"),
      h("p", { class: "bajada" }, "El plan no muda nada por inauguración: cada fase empieza con un piloto y solo avanza si cumple su criterio. Caza y Pesca se activa cuando un disparador medido lo justifica. Mueva el año y el ritmo de crecimiento para ver cuándo pasaría."),
      h("div", { class: "pila" },
        h("div", { class: "tarjeta" }, h("h3", {}, "Hoja de ruta por fases"), h("p", { class: "sub" }, "Sección 8.5 del documento. Cada fase puede volver al modo anterior en menos de un día."), this.contFases),
        h("div", { class: "tarjeta" },
          h("div", { style: { display: "flex", alignItems: "center", gap: "16px", flexWrap: "wrap", marginBottom: "12px" } },
            h("div", {}, h("h3", { style: { margin: 0 } }, "Demanda frente al umbral del disparador T1"), h("p", { class: "sub", style: { margin: "2px 0 0" } }, "Factor de demanda de la punta de temporada (2026 = 100 %).")),
            h("span", { style: { flex: 1 } }), sel),
          this.contGrafico,
          h("div", { class: "campo" }, h("label", {}, "Año", etiqueta), deslizador),
          this.contResumen),
        h("div", { class: "tarjeta" }, h("h3", {}, "Disparadores"), h("p", { class: "sub" }, "Año estimado en que se cumpliría cada uno según el ritmo de crecimiento."), disp),
      )));
    this.actualizar();
  }

  actualizar() {
    const d = this.datos;
    const pa = (d.por_anio || []).find((p) => p.anio === this.anio) || {};
    const actual = faseDelAnio(d, this.anio);
    this.contFases.replaceChildren(...(d.fases || []).map((f) => h("div", { class: "fase", "data-actual": actual === f.id ? "1" : "0" },
      h("div", { class: "cod" }, h("b", {}, f.id), f.plazo),
      h("h4", {}, f.nombre),
      h("div", { class: "que" }, f.que_se_hace),
      f.costo_bs ? h("div", { class: "costo" }, bs(f.costo_bs)) : null,
      h("div", { class: "crits" },
        h("div", { class: "crit" }, h("b", {}, "Para pasar a la siguiente"), f.criterio_avance),
        f.criterio_reversion && f.criterio_reversion !== "—" ? h("div", { class: "crit" }, h("b", {}, "Si falla, se vuelve atrás"), f.criterio_reversion) : null),
      f.configuracion ? h("button", { class: "boton chico ver", onclick: () => this.app.irAEscenario({ configuracion: f.configuracion }) }, `Ver la operación (${f.configuracion})`) : null,
    )));
    this.contGrafico.replaceChildren(this.grafico(d));
    const cumplidos = pa.disparador_cumplido || [];
    const calle = pa.bus_min_en_calle_temporada || {};
    this.contResumen.replaceChildren(h("div", { class: "mosaicos", style: { gridTemplateColumns: "repeat(4, 1fr)", borderRadius: "12px", overflow: "hidden", border: "1px solid var(--linea)" } },
      tile(`Demanda en ${this.anio}`, `${num((pa.factor ?? 1) * 100, 0)} %`, "de la de 2026"),
      tile("Punta de temporada frente a los andenes", pa.pico_temporada_vs_andenes !== undefined ? `${num(pa.pico_temporada_vs_andenes * 100, 0)} %` : "—", "de los andenes del complejo"),
      ...Object.entries(calle).slice(0, 1).map(([c, v]) => tile(`Buses en la calle en temporada · ${c}`, num(v, 0), "bus-min por día")),
      tile("Disparadores cumplidos", cumplidos.length ? cumplidos.join(", ") : "Ninguno", cumplidos.length ? "Caza y Pesca puede activarse" : "Caza y Pesca sigue de reserva"),
    ));
  }

  grafico(d) {
    const W = 1100, H = 280, M = { izq: 52, der: 70, arr: 16, aba: 28 };
    const anios = d.anios || [];
    const esc = d.escenarios_crecimiento || { [this.crec]: d.factor_demanda };
    const umbral = (d.disparadores || []).find((t) => t.id === "T1")?.umbral ?? 1.35;
    const ymax = Math.max(umbral * 1.15, ...Object.values(esc).flat());
    const x = (a) => M.izq + ((a - anios[0]) / Math.max(1, anios[anios.length - 1] - anios[0])) * (W - M.izq - M.der);
    const y = (v) => H - M.aba - ((v - 0.9) / (ymax - 0.9)) * (H - M.arr - M.aba);
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", role: "img", "aria-label": "Demanda por año según el crecimiento" });
    for (let v = 1; v <= ymax + 1e-9; v += 0.1) {
      s.append(svg("line", { class: Math.abs(v - 1) < 1e-9 ? "base" : "rejilla", x1: M.izq, x2: W - M.der, y1: y(v), y2: y(v) }));
      s.append(Object.assign(svg("text", { x: M.izq - 8, y: y(v) + 4, "text-anchor": "end" }), { textContent: `${num(v * 100, 0)} %` }));
    }
    for (let a = anios[0]; a <= anios[anios.length - 1]; a += 4) s.append(Object.assign(svg("text", { x: x(a), y: H - 8, "text-anchor": "middle" }), { textContent: a }));
    // umbral
    s.append(svg("line", { x1: M.izq, x2: W - M.der, y1: y(umbral), y2: y(umbral), stroke: T.referencia, "stroke-width": 1.5, "stroke-dasharray": "5 4" }));
    s.append(Object.assign(svg("text", { x: M.izq + 8, y: y(umbral) - 7, class: "fuerte" }), { textContent: `Umbral del disparador T1: ${num(umbral * 100, 0)} %` }));
    // año elegido
    s.append(svg("line", { x1: x(this.anio), x2: x(this.anio), y1: M.arr, y2: H - M.aba, stroke: "rgba(17,24,39,0.35)", "stroke-width": 1 }));
    for (const c of ["bajo", "base", "alto"]) {
      const serie = esc[c];
      if (!serie) continue;
      const sel = c === this.crec;
      s.append(svg("path", { d: `M${serie.map((v, i) => `${x(anios[i])},${y(v)}`).join(" L")}`, fill: "none", stroke: COLOR_CREC[c], "stroke-width": sel ? 2.5 : 1.5, opacity: sel ? 1 : 0.6, "stroke-linejoin": "round" }));
      const i = serie.length - 1;
      s.append(svg("circle", { cx: x(anios[i]), cy: y(serie[i]), r: 4, fill: COLOR_CREC[c], stroke: "#fff", "stroke-width": 2 }));
      s.append(Object.assign(svg("text", { x: x(anios[i]) + 8, y: y(serie[i]) + 4, class: sel ? "fuerte" : "" }), { textContent: c }));
      const ic = serie.findIndex((v) => v >= umbral);
      if (ic >= 0) {
        s.append(svg("circle", { cx: x(anios[ic]), cy: y(umbral), r: 5, fill: T.referencia, stroke: "#fff", "stroke-width": 2 }));
        s.append(Object.assign(svg("text", { x: x(anios[ic]), y: y(umbral) - 10, "text-anchor": "middle", class: "fuerte" }), { textContent: anios[ic] }));
      }
    }
    return s;
  }
}

function tile(rot, valor, sub) {
  return h("div", { class: "mosaico" }, h("div", { class: "rotulo" }, rot), h("div", { class: "valor num" }, valor), h("div", { class: "ayuda", style: { margin: "2px 0 0" } }, sub));
}

function faseDelAnio(d, anio) {
  const meses = (anio - (d.anios?.[0] || 2026)) * 12 + 6;
  let actual = null;
  for (const f of d.fases || []) if (f.desde_mes !== null && f.desde_mes !== undefined && meses >= f.desde_mes) actual = f.id;
  const pa = (d.por_anio || []).find((p) => p.anio === anio);
  if (pa?.disparador_cumplido?.length) actual = (d.fases || []).find((f) => f.desde_mes === null || f.desde_mes === undefined)?.id || actual;
  return actual;
}

export { COLOR_TERM, rgba };
