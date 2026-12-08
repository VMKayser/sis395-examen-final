// Textos de los globos de información, escritos para alguien que no lee código.

import { esc, hora, num, COLOR_TERM } from "./util.js";

const ESTADO_VEH = {
  normal: "Sale a su hora",
  corrido: "El despacho le movió la hora para que tenga andén",
  atrasado: "Sale con más de 5 minutos de atraso",
  retenido_bloqueo: "Retenido por el bloqueo: no puede salir",
  a_reserva: "Sale desde Caza y Pesca, la reserva, por la contingencia",
  cancelado: "Cancelado",
};

export function textoVehiculo(v, cat) {
  const term = cat.terminales.find((t) => t.id === v.terminal);
  const sal = cat.salidas_viales.find((s) => s.id === v.salida_vial);
  const filas = [
    ["Sale de", term?.corto || v.terminal],
    ["Hora publicada", hora(v.hora_programada)],
    v.hora_asignada !== undefined && v.hora_asignada !== v.hora_programada ? ["Hora con turno", hora(v.hora_asignada)] : null,
    ["Llega a la terminal", hora(v.llega_terminal)],
    v.espera_calle_min > 0.5 ? ["Esperó en la calle", `${num(v.espera_calle_min, 0)} min`] : null,
    v.anden ? ["Andén", `${v.anden} · de ${hora(v.inicio_anden)} a ${hora(v.sale_anden)}`] : null,
    v.cruza_salida_vial !== null && v.cruza_salida_vial !== undefined ? ["Deja la ciudad por", `${sal?.nombre || v.salida_vial} a las ${hora(v.cruza_salida_vial)}`] : null,
    v.pasajeros ? ["Pasajeros", `${num(v.pasajeros, 0)} de ${num(v.capacidad, 0)} asientos`] : null,
  ].filter(Boolean);
  return `<div class="t"><span class="dot" style="background:${COLOR_TERM[v.terminal]}"></span>${esc(v.destino || v.grupo)}${v.empresa ? ` · ${esc(v.empresa)}` : ""}</div>
    <div style="margin-bottom:5px">${v.tipo === "interprovincial" ? "Interprovincial" : "Interdepartamental"} · ${esc(ESTADO_VEH[v.estado] || v.estado)}</div>
    ${filas.map(([a, b]) => `<div class="fila"><span>${a}</span><span>${esc(b)}</span></div>`).join("")}`;
}

export function textoTerminal(term, estado, cat, res) {
  const n = res?.kpis?.andenes?.[term.id] ?? term.andenes_base;
  const serieT = res?.traza?.serie?.en_anden?.[term.id] || [];
  const pico = serieT.length ? Math.max(...serieT) : undefined;
  const demanda = res?.kpis?.pico_buses_anden?.[term.id];
  return `<div class="t"><span class="dot" style="background:${COLOR_TERM[term.id]}"></span>${esc(term.nombre)}</div>
    <div class="fila"><span>Andenes</span><span>${n} (${esc(term.estado || "")})</span></div>
    ${term.puestos_frente ? `<div class="fila"><span>Puestos de espera al frente</span><span>${term.puestos_frente}</span></div>` : ""}
    ${estado ? `<div class="fila"><span>Buses en andén ahora</span><span>${estado.anden}</span></div><div class="fila"><span>Esperando en la calle</span><span>${estado.calle}</span></div><div class="fila"><span>Pasajeros en la terminal</span><span>${num(estado.pax, 0)}</span></div>` : ""}
    ${pico !== undefined ? `<div class="fila"><span>Máximo de buses en andén a la vez</span><span>${num(pico, 0)}</span></div>` : ""}
    ${demanda ? `<div class="fila"><span>Andenes que pide el horario en la punta</span><span>${num(demanda, 0)}</span></div>` : ""}
    ${term.fuente ? `<div style="margin-top:5px;color:var(--tinta-3)">Fuente: ${esc(term.fuente)}</div>` : ""}`;
}

export function textoSalida(s, bloqueo) {
  return `<div class="t">${esc(s.nombre)}</div><div>Lleva a: ${esc(s.lleva_a || "—")}</div>
    ${bloqueo ? `<div style="margin-top:5px;color:var(--critico-texto)">Bloqueada de ${hora(bloqueo.inicio)} a ${hora(bloqueo.inicio + bloqueo.duracion)}</div>` : ""}
    <div style="margin-top:6px;color:var(--tinta-3)">Clic para simular un bloqueo aquí</div>`;
}

// Frase corta junto al reloj grande: qué está pasando ahora.
export function queEstaPasando(est, esc, cat, t) {
  const partes = [];
  const bloq = esc.bloqueos.filter((b) => t >= b.inicio && t < b.inicio + b.duracion);
  for (const b of bloq) {
    const s = cat.salidas_viales.find((x) => x.id === b.salida_vial);
    partes.push(`<b style="color:var(--critico-texto)">Bloqueo en ${esc_(s?.nombre?.split(" (")[0] || b.salida_vial)}</b>`);
  }
  let enAnden = 0, enCalle = 0, pax = 0;
  for (const e of Object.values(est)) { enAnden += e.anden; enCalle += e.calle; pax += e.pax; }
  partes.push(`<b>${enAnden}</b> buses en andén`);
  if (enCalle) partes.push(`<b style="color:var(--serio)">${enCalle}</b> esperando en la calle`);
  partes.push(`<b>${num(pax, 0)}</b> pasajeros en las terminales`);
  return partes.join(" · ");
}

function esc_(s) { return esc(s); }
