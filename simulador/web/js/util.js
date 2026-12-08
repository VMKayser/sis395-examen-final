// Utilidades compartidas: formato en español de Bolivia, horas, DOM y colores.

const nf0 = new Intl.NumberFormat("es-BO", { maximumFractionDigits: 0 });
const nf1 = new Intl.NumberFormat("es-BO", { maximumFractionDigits: 1, minimumFractionDigits: 0 });
const nf2 = new Intl.NumberFormat("es-BO", { maximumFractionDigits: 2, minimumFractionDigits: 0 });

export function num(x, dec = null) {
  if (x === null || x === undefined || Number.isNaN(x)) return "—";
  if (dec === 0) return nf0.format(x);
  if (dec === 1) return nf1.format(x);
  if (dec === 2) return nf2.format(x);
  const a = Math.abs(x);
  return (a >= 100 ? nf0 : a >= 10 ? nf1 : nf2).format(x);
}

export function compacto(x) {
  if (x === null || x === undefined) return "—";
  const a = Math.abs(x);
  if (a >= 1e6) return `${nf1.format(x / 1e6)} M`;
  if (a >= 1e4) return `${nf0.format(x / 1e3)} mil`;
  return num(x);
}

export function bs(x) {
  if (x === null || x === undefined) return "—";
  return Math.abs(x) >= 1e6 ? `Bs ${nf1.format(x / 1e6)} M` : `Bs ${nf0.format(x)}`;
}

export function pct(x, dec = 1) {
  if (x === null || x === undefined) return "—";
  return `${new Intl.NumberFormat("es-BO", { maximumFractionDigits: dec }).format(x)} %`;
}

export function hora(min) {
  if (min === null || min === undefined || Number.isNaN(min)) return "--:--";
  const m = Math.round(min);
  const dia = Math.floor(m / 1440);
  const r = ((m % 1440) + 1440) % 1440;
  const s = `${String(Math.floor(r / 60)).padStart(2, "0")}:${String(r % 60).padStart(2, "0")}`;
  return dia > 0 ? `${s} (+1)` : s;
}

export function duracion(min) {
  if (min === null || min === undefined) return "—";
  if (min < 60) return `${nf0.format(min)} min`;
  const h = Math.floor(min / 60), m = Math.round(min % 60);
  return m ? `${h} h ${m} min` : `${h} h`;
}

export const ESTADOS = {
  verificado: "Verificado",
  reportado: "Reportado",
  estimado: "Estimado",
  supuesto: "Supuesto",
};

// Tema claro. Identidad de terminal: azul, naranja y aqua validados (CVD y visión normal) sobre blanco y
// sobre el fondo del mapa; naranja y aqua quedan bajo 3:1, por eso siempre van con su nombre escrito.
export const COLOR_TERM = { DEP: "#257de0", INT: "#f47230", NUE: "#00b894", D3: "#6a4ce2" };
export const STATUS = { bueno: "#0aac23", aviso: "#fbb315", serio: "#f18a59", critico: "#dc3c3d" };
// Tintas y superficies para lo que se dibuja en canvas y SVG (mismos valores que las variables CSS).
export const T = {
  plano: "#f3f4f6", panel: "#ffffff", panel2: "#f7f8fa", panel3: "#eceef2",
  tinta: "#111827", tinta2: "#4b5563", tinta3: "#6b7280",
  linea: "rgba(17,24,39,0.08)", linea2: "rgba(17,24,39,0.16)",
  criticoTexto: "#b42324", serioTexto: "#b4501f", avisoTexto: "#8a5a00", buenoTexto: "#006c10",
  gana: "#257de0", pierde: "#ec4647", neutro: "#e3e6ea",
  referencia: "#c27c00",
  mapa: "#e9ecef",
};

export function h(tag, attrs = {}, ...hijos) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "html") el.innerHTML = v;
    else if (k === "style" && typeof v === "object") Object.assign(el.style, v);
    else if (k.startsWith("on") && typeof v === "function") el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of hijos.flat()) {
    if (c === null || c === undefined || c === false) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}

export function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function svg(tag, attrs = {}) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) if (v !== null && v !== undefined) el.setAttribute(k, v);
  return el;
}

// Delta frente a la referencia: "menor es mejor" por defecto.
export function delta(valor, ref, { menorEsMejor = true, fmt = num, unidad = "", umbral = 1e-9 } = {}) {
  if (valor === null || valor === undefined || ref === null || ref === undefined) return null;
  const d = valor - ref;
  const rel = ref ? d / Math.abs(ref) : null;
  let clase = "igual";
  if (Math.abs(d) > umbral) clase = (d < 0) === menorEsMejor ? "mejor" : "peor";
  if (clase === "igual") return { d, rel, clase, texto: "igual" };
  return { d, rel, clase, texto: `${d > 0 ? "+" : "−"}${fmt(Math.abs(d))}${unidad}` };
}

export const ICONO = {
  abajo: '<svg viewBox="0 0 12 12" fill="currentColor"><path d="M6 10 1.5 4h9z"/></svg>',
  arriba: '<svg viewBox="0 0 12 12" fill="currentColor"><path d="M6 2 10.5 8h-9z"/></svg>',
  igual: '<svg viewBox="0 0 12 12" fill="currentColor"><rect x="2" y="5" width="8" height="2" rx="1"/></svg>',
  ok: '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><circle cx="8" cy="8" r="6.5"/><path d="m5 8.2 2 2 4-4.2"/></svg>',
  no: '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2"><circle cx="8" cy="8" r="6.5"/><path d="m5.6 5.6 4.8 4.8m0-4.8-4.8 4.8"/></svg>',
  alerta: '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 2 1.8 13h12.4L8 2Z"/><path d="M8 6.5v3M8 11.3v.2"/></svg>',
  play: '<svg viewBox="0 0 16 16" fill="currentColor"><path d="M4.5 2.5v11L13.5 8z"/></svg>',
  pausa: '<svg viewBox="0 0 16 16" fill="currentColor"><rect x="3.5" y="2.5" width="3" height="11" rx="1"/><rect x="9.5" y="2.5" width="3" height="11" rx="1"/></svg>',
};

export function flecha(clase) {
  return clase === "mejor" ? ICONO.abajo : clase === "peor" ? ICONO.arriba : ICONO.igual;
}

// Delta con flecha según la dirección del número (no según si es bueno).
export function htmlDelta(dl, sufijo = "frente a hoy") {
  if (!dl) return "";
  const icono = dl.clase === "igual" ? ICONO.igual : dl.d > 0 ? ICONO.arriba : ICONO.abajo;
  return `<span class="delta ${dl.clase}">${icono}${dl.texto}${sufijo ? ` <span style="color:var(--tinta-3);font-weight:500">${sufijo}</span>` : ""}</span>`;
}

export function debounce(fn, ms) {
  let t = null;
  return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

// Generador pseudoaleatorio determinista (mulberry32) para que la animación sea igual al rebobinar.
export function rng(semilla) {
  let a = semilla >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function hashTexto(s) {
  let x = 2166136261;
  for (let i = 0; i < s.length; i++) { x ^= s.charCodeAt(i); x = Math.imul(x, 16777619); }
  return x >>> 0;
}

export function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
export function lerp(a, b, t) { return a + (b - a) * t; }
export function suave(t) { return t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2; }

// Interpolación de color para escalas (hex → rgb)
export function hexRgb(hx) {
  const n = parseInt(hx.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
export function mezcla(c1, c2, t) {
  const a = hexRgb(c1), b = hexRgb(c2);
  return `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], t))).join(",")})`;
}
export function rgba(hx, a) {
  const [r, g, b] = hexRgb(hx);
  return `rgba(${r},${g},${b},${a})`;
}

// replaceChildren que ignora null/undefined/false (el nativo los convierte en texto "null").
export function poner(el, ...hijos) {
  el.replaceChildren(...hijos.flat().filter((x) => x !== null && x !== undefined && x !== false));
  return el;
}
