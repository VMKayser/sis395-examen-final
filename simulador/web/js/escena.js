// Escena animada: a partir de la traza del motor calcula, para cualquier minuto, dónde está cada
// vehículo (llegando, en la calle, en el andén, en ruta) y cada grupo de pasajeros. Todo es función
// del tiempo, así que se puede adelantar y rebobinar sin volver a simular.

import { rng, hashTexto, suave, clamp } from "./util.js";

export const APROX_MIN = 5;      // minutos de aproximación visibles antes de llegar a la terminal
export const SALIDA_FADE = 2;    // minutos que el bus sigue visible después de la salida vial
const PAX_POR_PUNTO = 4;         // cada partícula representa ~4 pasajeros

export function polilinea(pts) {
  if (!pts || pts.length < 2) return null;
  const acum = [0];
  for (let i = 1; i < pts.length; i++) acum.push(acum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { pts, acum, L: acum[acum.length - 1] || 1 };
}

export function puntoEn(pl, f) {
  const d = clamp(f, 0, 1) * pl.L;
  let i = 1;
  while (i < pl.acum.length - 1 && pl.acum[i] < d) i++;
  const a = pl.pts[i - 1], b = pl.pts[i];
  const seg = pl.acum[i] - pl.acum[i - 1] || 1;
  const u = (d - pl.acum[i - 1]) / seg;
  return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, Math.atan2(b[1] - a[1], b[0] - a[0])];
}

function invertir(pl) { return pl ? polilinea([...pl.pts].reverse()) : null; }

export function construirEscena(res, cat) {
  const geo = cat.geometria || {};
  const T = Object.fromEntries(cat.terminales.map((t) => [t.id, t]));
  const S = Object.fromEntries(cat.salidas_viales.map((s) => [s.id, s]));
  const viaSur = !!res.entrada?.via_sur;
  const cacheRutas = new Map();

  function ruta(term, salida) {
    const k = `${term}>${salida}`;
    if (cacheRutas.has(k)) return cacheRutas.get(k);
    let pts = (viaSur && term === "NUE" && salida === "S" && geo.rutas_bus?.["NUE>S_via"]) || geo.rutas_bus?.[k];
    if (!pts && T[term] && S[salida]) pts = [T[term].xy, S[salida].xy];
    const pl = polilinea(pts);
    cacheRutas.set(k, pl);
    return pl;
  }

  const accesos = {};
  for (const t of cat.terminales) {
    const pts = geo.accesos_anden?.[t.id];
    accesos[t.id] = pts && pts.length > 1 ? polilinea(pts) : null;
  }

  const vehiculos = (res.traza?.vehiculos || []).map((v) => {
    const rt = v.cruza_salida_vial !== null && v.cruza_salida_vial !== undefined ? ruta(v.terminal, v.salida_vial) : null;
    return { ...v, _ruta: rt, _acceso: accesos[v.terminal] };
  });

  // Rutas en uso (para dibujar los corredores de la configuración)
  const corredores = new Map();
  for (const v of vehiculos) {
    if (!v._ruta) continue;
    const k = `${v.terminal}>${v.salida_vial}`;
    const c = corredores.get(k) || { terminal: v.terminal, salida: v.salida_vial, ruta: v._ruta, n: 0 };
    c.n++;
    corredores.set(k, c);
  }

  // Terminales activas: las que tienen al menos un vehículo en la traza
  const activas = new Set(vehiculos.map((v) => v.terminal));

  // Partículas de pasajeros: viajan desde una zona de la ciudad (sorteada por su peso) hasta la
  // terminal de su bus, y llegan entre 15 y 70 minutos antes de la salida programada.
  const zonas = cat.zonas || [];
  const pesoTot = zonas.reduce((a, z) => a + z.peso, 0);
  const acumZ = [];
  let s = 0;
  for (const z of zonas) { s += z.peso / pesoTot; acumZ.push(s); }
  const particulas = [];
  for (const v of vehiculos) {
    if (!v.pasajeros || !T[v.terminal]) continue;
    const r = rng(hashTexto(v.id + v.terminal));
    const n = Math.max(1, Math.round(v.pasajeros / PAX_POR_PUNTO));
    const destino = T[v.terminal].xy;
    for (let i = 0; i < n; i++) {
      const u = r();
      let iz = acumZ.findIndex((a) => a >= u);
      if (iz < 0) iz = zonas.length - 1;
      const z = zonas[iz];
      if (!z) continue;
      const o = [z.xy[0] + (r() - 0.5) * 380, z.xy[1] + (r() - 0.5) * 380];
      const dist = Math.hypot(destino[0] - o[0], destino[1] - o[1]);
      const viaje = clamp((dist / 1000) / 14 * 60 * 1.2, 6, 40);   // micro a ~14 km/h
      const llega = (v.hora_programada ?? v.sale_anden) - (15 + r() * 55);
      const curva = (r() - 0.5) * 0.5;
      particulas.push({ o, d: destino, t0: llega - viaje, t1: llega, curva, term: v.terminal });
    }
  }
  particulas.sort((a, b) => a.t0 - b.t0);

  const vehOrden = [...vehiculos].sort((a, b) => (a.llega_terminal ?? 0) - (b.llega_terminal ?? 0));

  return {
    vehiculos, vehOrden, particulas, corredores: [...corredores.values()], activas, T, S,
    serie: res.traza?.serie, eventos: res.traza?.eventos || [], inicio: res.traza?.inicio ?? 300, fin: res.traza?.fin ?? 1470,
    bloqueos: res.entrada?.bloqueos || [],
    andenes: res.kpis?.andenes || res.entrada?.andenes || null,
  };
}

// Fase de un vehículo en el minuto t. Devuelve null si no se ve.
export function fase(v, t) {
  const llega = v.llega_terminal ?? v.inicio_anden;
  const ini = v.inicio_anden ?? llega;
  const sale = v.sale_anden ?? ini;
  if (t < llega - APROX_MIN) return null;
  if (t < llega) return { f: "llegando", u: (t - (llega - APROX_MIN)) / APROX_MIN };
  if (t < ini) return { f: "calle", espera: t - llega };
  if (t < sale) {
    const retenido = v.estado === "retenido_bloqueo" && t >= (v.hora_asignada ?? v.hora_programada ?? sale);
    return { f: "anden", retenido, embarque: (t - ini) / Math.max(1, sale - ini) };
  }
  if (v.cruza_salida_vial === null || v.cruza_salida_vial === undefined || !v._ruta) {
    if (t < sale + 3) return { f: "cancelado", u: (t - sale) / 3 };
    return null;
  }
  const cruza = v.cruza_salida_vial;
  if (t < cruza) return { f: "ruta", u: suave((t - sale) / Math.max(0.5, cruza - sale)) };
  if (t < cruza + SALIDA_FADE) return { f: "saliendo", u: (t - cruza) / SALIDA_FADE };
  return null;
}

export function valorSerie(serie, clave, term, t) {
  if (!serie?.t?.length) return 0;
  const arr = serie[clave]?.[term];
  if (!arr) return 0;
  const i = (t - serie.t[0]) / (serie.paso || 5);
  const a = Math.floor(i);
  if (a < 0) return arr[0] ?? 0;
  if (a >= arr.length - 1) return arr[arr.length - 1] ?? 0;
  return arr[a] + (arr[a + 1] - arr[a]) * (i - a);
}

// Estado instantáneo de cada terminal, calculado de los vehículos (coincide con la animación).
export function estadoTerminales(esc, t) {
  const out = {};
  for (const id of Object.keys(esc.T)) out[id] = { anden: 0, calle: 0, retenidos: 0, pax: 0 };
  for (const v of esc.vehiculos) {
    const f = fase(v, t);
    if (!f || !out[v.terminal]) continue;
    if (f.f === "anden") { out[v.terminal].anden++; if (f.retenido) out[v.terminal].retenidos++; }
    else if (f.f === "calle") out[v.terminal].calle++;
  }
  for (const id of Object.keys(out)) out[id].pax = Math.round(valorSerie(esc.serie, "pasajeros_en_terminal", id, t));
  return out;
}

export function bloqueoActivo(esc, salida, t) {
  return esc.bloqueos.find((b) => b.salida_vial === salida && t >= b.inicio && t < b.inicio + b.duracion) || null;
}
