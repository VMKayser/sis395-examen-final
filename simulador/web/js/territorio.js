// Vista "Quién gana y quién pierde": cada zona de 400 m de la ciudad pintada según cuánto se le
// acerca o se le aleja la terminal que usa, frente a la situación actual.

import { h, num, pct, mezcla, delta, htmlDelta } from "./util.js";

// Divergente azul ↔ rojo con gris claro al medio (tema claro); distancia: rampa azul de claro a oscuro.
const NEUTRO = "#e3e6ea";
const GANA = "#257de0";
const PIERDE = "#ec4647";
const LEJOS = "#0f4a96";
const CERCA = "#dbeafc";

export const BINS = [
  [-Infinity, -2, "Se acerca más de 2 km", GANA, 1],
  [-2, -1, "Se acerca de 1 a 2 km", GANA, 0.65],
  [-1, -0.25, "Se acerca hasta 1 km", GANA, 0.35],
  [-0.25, 0.25, "Casi igual (±250 m)", NEUTRO, 0],
  [0.25, 1, "Se aleja hasta 1 km", PIERDE, 0.35],
  [1, 2, "Se aleja de 1 a 2 km", PIERDE, 0.65],
  [2, Infinity, "Se aleja más de 2 km", PIERDE, 1],
];

export function colorDelta(v) {
  if (v === null || v === undefined) return "transparent";
  if (Math.abs(v) < 0.25) return mezcla(NEUTRO, NEUTRO, 0);
  const u = Math.min(1, (Math.abs(v) - 0.25) / 3) * 0.85 + 0.15;
  return mezcla(NEUTRO, v < 0 ? GANA : PIERDE, u);
}
export function colorDistancia(v) {
  return mezcla(CERCA, LEJOS, Math.min(1, v / 12));
}

export class Territorio {
  constructor(app) {
    this.app = app;
    this.capa = "delta";
  }

  datosMapa(res) {
    const cat = this.app.cat;
    const tr = res.territorial || {};
    const valores = this.capa === "delta" ? tr.delta_km_por_zona : tr.acceso_km_por_zona;
    const usadas = new Set(Object.values(res.entrada?.asignacion || {}));
    const rol = {};
    for (const g of cat.grupos) {
      const t = res.entrada?.asignacion?.[g.id];
      if (!t) continue;
      rol[t] = rol[t] || new Set();
      rol[t].add(g.tipo === "interdepartamental" ? "interdepartamental" : "interprovincial");
    }
    const rolTxt = Object.fromEntries(Object.entries(rol).map(([t, s]) => [t,
      s.size === 2 ? "Salidas interdepartamentales e interprovinciales" : s.has("interdepartamental") ? "Salidas interdepartamentales" : "Salidas interprovinciales"]));
    return {
      zonas: cat.zonas, valores: valores || [], version: Math.random(),
      color: this.capa === "delta" ? colorDelta : colorDistancia,
      terminalesUsadas: usadas, rol: rolTxt,
    };
  }

  leyenda() {
    if (this.capa === "delta") {
      return [
        h("h3", {}, "Cambio de distancia a su terminal"),
        h("div", { class: "escala", style: { background: `linear-gradient(90deg, ${GANA}, ${mezcla(NEUTRO, GANA, 0.35)}, ${NEUTRO}, ${mezcla(NEUTRO, PIERDE, 0.35)}, ${PIERDE})` } }),
        h("div", { class: "escala-rot" }, h("span", {}, "se acerca 3 km"), h("span", {}, "igual"), h("span", {}, "se aleja 3 km")),
        h("div", { class: "fila", style: { marginTop: "4px" } }, "Cada cuadro es una zona de 400 m de la mancha urbana."),
      ];
    }
    return [
      h("h3", {}, "Distancia por calle a su terminal"),
      h("div", { class: "escala", style: { background: `linear-gradient(90deg, ${CERCA}, ${LEJOS})` } }),
      h("div", { class: "escala-rot" }, h("span", {}, "0 km"), h("span", {}, "6 km"), h("span", {}, "12 km o más")),
    ];
  }

  panel(res, alCambiarCapa) {
    const k = res.kpis, ref = res.referencia?.kpis || {};
    const tr = res.territorial || {};
    const zonas = this.app.cat.zonas;
    const peso = zonas.reduce((a, z) => a + z.peso, 0) || 1;
    const dist = BINS.map(([a, b]) => (tr.delta_km_por_zona || []).reduce((s, v, i) => s + (v >= a && v < b ? zonas[i]?.peso || 0 : 0), 0) / peso * 100);
    const conf = this.app.cat.configuraciones.find((c) => c.id === this.app.entrada.configuracion);
    const esHoy = this.app.entrada.configuracion === "A0" && !this.app.entrada.asignacion;
    const tile = (rot, v, r, u, dec, ayuda, menorEsMejor = true) => h("div", { class: "mosaico", title: ayuda || null },
      h("div", { class: "rotulo" }, rot), h("div", { class: "valor num" }, num(v, dec), h("small", {}, u)),
      esHoy ? null : h("div", { html: htmlDelta(delta(v, r, { fmt: (x) => num(x, dec), umbral: 0.005, menorEsMejor }), "") }));
    const maxD = Math.max(...dist, 1);
    return [
      h("div", { class: "titulo-escenario" },
        h("div", { class: "sobre" }, `Configuración ${conf?.id || ""}`),
        h("h2", {}, conf?.nombre || "Personalizada"),
        h("p", { class: "ayuda", style: { margin: "4px 0 0" } }, "Cambiar de terminal no mueve a la población: cambia cuánto tiene que viajar cada barrio para tomar su bus.")),
      h("div", { class: "seccion" },
        h("div", { class: "segmentado" },
          h("button", { "aria-pressed": this.capa === "delta" ? "true" : "false", onclick: () => { this.capa = "delta"; alCambiarCapa(); } }, "Cambio frente a hoy"),
          h("button", { "aria-pressed": this.capa === "dist" ? "true" : "false", onclick: () => { this.capa = "dist"; alCambiarCapa(); } }, "Distancia a la terminal"))),
      h("div", { class: "mosaicos" },
        tile("Distancia media a la terminal", k.acceso_medio_km, ref.acceso_medio_km, "km", 2, "Por calle, pesada por el tamaño de cada zona."),
        tile("El 5 % más lejano viaja más de", k.acceso_p95_km, ref.acceso_p95_km, "km", 1),
        tile("Ciudad que queda más de 1 km más lejos", k.pct_pierde_mas_1km, ref.pct_pierde_mas_1km, "%", 1),
        tile("Ciudad que queda más de 1 km más cerca", k.pct_gana_mas_1km, ref.pct_gana_mas_1km, "%", 1, null, false)),
      h("div", { class: "bloque" },
        h("h3", {}, "¿Cuánta ciudad gana y cuánta pierde?"),
        h("p", { class: "sub" }, "Porcentaje de la mancha urbana (aproximado por metros de calle local) en cada tramo."),
        h("div", { class: "desglose" }, BINS.map(([, , nombre, color, u], i) => h("div", { class: "fila", style: { gridTemplateColumns: "1fr 120px" } },
          h("span", { class: "n" }, nombre, h("b", {}, pct(dist[i], 1))),
          h("div", { class: "barra-div" }, h("div", { class: "b", style: { left: 0, width: `${(dist[i] / maxD) * 100}%`, background: u ? mezcla(NEUTRO, color, 0.15 + u * 0.85) : "#c4c9d0", borderRadius: "0 4px 4px 0" } }))))),
        esHoy ? h("p", { class: "ayuda" }, "Elija otra configuración para ver quién gana y quién pierde frente a hoy.") : null),
      h("div", { class: "bloque", style: { borderBottom: 0 } },
        h("p", { class: "sub", style: { margin: 0 } }, "No hay población por distrito publicada del Censo 2024: el peso de cada zona son los metros de calle local que tiene (indicador aproximado). Distancias por calle sobre OpenStreetMap; el grafo no respeta el sentido de las vías.")),
    ];
  }
}

export function textoZona(i, res, cat) {
  const tr = res.territorial || {};
  const d = tr.delta_km_por_zona?.[i], a = tr.acceso_km_por_zona?.[i];
  const z = cat.zonas[i];
  return `<div class="t">Zona ${i + 1}</div>
    <div class="fila"><span>Distancia a su terminal</span><span>${num(a, 1)} km</span></div>
    <div class="fila"><span>Frente a hoy</span><span>${d === undefined ? "—" : `${d > 0 ? "+" : d < 0 ? "−" : ""}${num(Math.abs(d), 2)} km`}</span></div>
    <div class="fila"><span>Peso (m de calle local)</span><span>${num(z?.peso, 0)}</span></div>`;
}
