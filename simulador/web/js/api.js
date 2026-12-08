// Comunicación con el motor (Python) y modo sin servidor con la instantánea precalculada.

let modo = "buscando"; // "motor" | "instantanea"
let base = "";
let instantanea = null;
let controlSimular = null;
const cache = new Map();

async function pedir(ruta, cuerpo = null, señal = null) {
  const op = cuerpo === null
    ? { method: "GET", signal: señal }
    : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(cuerpo), signal: señal };
  const r = await fetch(base + ruta, op);
  let datos = null;
  try { datos = await r.json(); } catch (e) { if (r.ok || e.name === "AbortError") throw e; }
  if (!r.ok) throw new Error(datos?.error || `El motor respondió ${r.status}`);
  return datos;
}

export async function conectar() {
  const params = new URLSearchParams(location.search);
  if (params.get("motor")) base = params.get("motor").replace(/\/$/, "");
  if (params.get("modo") !== "instantanea") {
    try {
      const c = new AbortController();
      const t = setTimeout(() => c.abort(), 2500);
      const s = await pedir("/api/salud", null, c.signal).finally(() => clearTimeout(t));
      if (s?.ok) { modo = "motor"; return { modo, info: s }; }
    } catch { /* sin motor */ }
  }
  const r = await fetch("datos/instantanea.json");
  if (!r.ok) throw new Error("No se encontró el motor ni la instantánea (datos/instantanea.json).");
  instantanea = await r.json();
  modo = "instantanea";
  return { modo, info: { generado: instantanea.generado } };
}

export function modoActual() { return modo; }

export async function mapa() {
  return modo === "motor" ? pedir("/api/mapa") : instantanea.mapa;
}

export async function catalogo() {
  return modo === "motor" ? pedir("/api/catalogo") : instantanea.catalogo;
}

// Clave de la instantánea para una entrada: "D|E1" o "D|E1|bloqueo_S".
export function claveInstantanea(e) {
  let k = `${e.configuracion}|${e.evento || "E1"}`;
  if (e.bloqueos?.length) k += `|bloqueo_${e.bloqueos[0].salida_vial}`;
  return k;
}

export function disponibleEnInstantanea(e) {
  const r = instantanea?.simulaciones?.[claveInstantanea(e)];
  if (!r) return false;
  // El bloqueo guardado es uno solo (hora y duración fijas): otro horario necesita el motor.
  const [b] = e.bloqueos || [], [g] = r.entrada?.bloqueos || [];
  return !b || (g && b.inicio === g.inicio && b.duracion === g.duracion);
}

export async function simular(entrada) {
  if (modo === "instantanea") {
    const r = disponibleEnInstantanea(entrada) ? instantanea.simulaciones[claveInstantanea(entrada)] : null;
    if (!r) throw new Error("Esta combinación no está guardada. Inicie el motor para calcularla.");
    return r;
  }
  const clave = JSON.stringify(entrada);
  controlSimular?.abort();
  if (cache.has(clave)) return cache.get(clave);
  controlSimular = new AbortController();
  const control = controlSimular;
  try {
    const r = await pedir("/api/simular", entrada, control.signal);
    cache.set(clave, r);
    if (cache.size > 40) cache.delete(cache.keys().next().value);
    return r;
  } finally {
    if (controlSimular === control) controlSimular = null;
  }
}

export async function montecarlo(cuerpo) {
  if (modo === "instantanea") return instantanea.montecarlo;
  return pedir("/api/montecarlo", cuerpo);
}

export async function transicion(cuerpo) {
  if (modo === "instantanea") return instantanea.transicion?.[cuerpo.crecimiento || "base"] || instantanea.transicion?.base;
  return pedir("/api/transicion", cuerpo);
}

export async function verificar(rapido = false) {
  if (modo === "instantanea") return instantanea.verificacion;
  return pedir(`/api/verificar${rapido ? "?rapido=1" : ""}`);
}

// ¿Y si…? — costo de las 7 configuraciones con los valores dados (modelo analítico, milisegundos) y
// sensibilidad de un supuesto a la vez. Sin motor solo hay resultados con los valores base.
function esBase(c) {
  return !Object.keys(c.parametros || {}).length && (c.anio ?? 2026) === 2026 && (c.crecimiento ?? "base") === "base";
}
let controlComparar = null;
const cacheComparar = new Map();
export async function comparar(cuerpo, { cancelable = false } = {}) {
  if (modo === "instantanea") {
    const r = esBase(cuerpo) ? instantanea.comparar?.[cuerpo.evento || "E1"] : null;
    if (!r) throw new Error("Sin motor solo están guardados los resultados con los valores base.");
    return r;
  }
  const clave = JSON.stringify(cuerpo);
  if (cacheComparar.has(clave)) return cacheComparar.get(clave);
  let señal = null;
  if (cancelable) { controlComparar?.abort(); controlComparar = new AbortController(); señal = controlComparar.signal; }
  const r = await pedir("/api/comparar", cuerpo, señal);
  cacheComparar.set(clave, r);
  if (cacheComparar.size > 200) cacheComparar.delete(cacheComparar.keys().next().value);
  return r;
}
const cacheSens = new Map();
export async function sensibilidad(cuerpo) {
  if (modo === "instantanea") {
    const r = esBase(cuerpo) ? instantanea.sensibilidad?.[cuerpo.evento || "E1"] : null;
    if (!r) throw new Error("Sin motor solo está guardada la sensibilidad del día normal con los valores base.");
    return r;
  }
  const clave = JSON.stringify(cuerpo);
  if (!cacheSens.has(clave)) {
    cacheSens.set(clave, pedir("/api/sensibilidad", cuerpo).catch((e) => { cacheSens.delete(clave); throw e; }));
    if (cacheSens.size > 12) cacheSens.delete(cacheSens.keys().next().value);
  }
  return cacheSens.get(clave);
}

// Procesos AS-IS y TO-BE: diagramas BPMN y su simulación caso por caso.
let catProcesos = null;
export async function procesos() {
  if (modo === "instantanea") {
    if (!instantanea.procesos) throw new Error("La instantánea no tiene los procesos. Inicie el motor.");
    return instantanea.procesos;
  }
  catProcesos ??= pedir("/api/procesos").catch((e) => { catProcesos = null; throw e; });
  return catProcesos;
}
const cacheProcesos = new Map();
export async function simularProcesos(cuerpo) {
  if (modo === "instantanea") {
    const k = cuerpo.par === "contingencias" ? `${cuerpo.par}|${cuerpo.evento}|${cuerpo.contingencia}` : `${cuerpo.par}|${cuerpo.evento || "E1"}`;
    const r = esBase(cuerpo) ? instantanea.procesos_simulados?.[k] : null;
    if (!r) throw new Error("Sin motor solo están guardados los procesos con los valores base y el día normal.");
    return r;
  }
  const clave = JSON.stringify(cuerpo);
  if (!cacheProcesos.has(clave)) {
    cacheProcesos.set(clave, pedir("/api/procesos/simular", cuerpo).catch((e) => { cacheProcesos.delete(clave); throw e; }));
    if (cacheProcesos.size > 30) cacheProcesos.delete(cacheProcesos.keys().next().value);
  }
  return cacheProcesos.get(clave);
}

export function generadoInstantanea() { return instantanea?.generado || null; }
