/* Recorrido de la defensa: índice-ruta, escenario, fichas, laboratorio y Monte Carlo. */
{
const PARTS = window.PARTS, STEPS = window.STEPS, DOC = window.DOC, M = window.ViajeModelo, RED = window.RED;
const $ = s => document.querySelector(s);
const stage = $("#stage"), toc = $("#toc");
const IMG = f => "img/" + f + ".png";
const esc = s => String(s).replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[ch]));
const color = p => `var(${PARTS[p].c})`;
const idxOf = t => STEPS.findIndex(s => s.title === t);
const nf1 = new Intl.NumberFormat("es-BO", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const nf0 = new Intl.NumberFormat("es-BO", { maximumFractionDigits: 0 });
const hhmm = m => { const x = ((Math.round(m) % 1440) + 1440) % 1440; return String(Math.floor(x / 60)).padStart(2, "0") + ":" + String(x % 60).padStart(2, "0"); };
const dur = m => { m = Math.round(m); const h = Math.floor(m / 60), r = m % 60; return h ? `${h} h${r ? " " + String(r).padStart(2, "0") + " min" : ""}` : `${r} min`; };
const list = items => `<ul>${items.map(x => `<li>${x}</li>`).join("")}</ul>`;
const ST = { v: "Verificado", c: "Corregido", p: "Por verificar", n: "Nuevo" };
const stTag = k => `<span class="st ${k}">${ST[k]}</span>`;
let cur = 0, imgIdx = 0, ro = null, seen = new Set();
let lab = { c: "lapaz", d: 35, alta: true, k: 4 };
let mcCase = "lapaz_alta", mcCache = null, despCase = "E3|Propuesta";
const destino = c => M.COR[c].nombre.split("–")[1];
const COR_BTN = { lapaz: "La Paz: el que más pesa", potosi: "Potosí: rotación del bus", oruro: "Oruro: sale después de la punta" };
const corOpts = sel => Object.keys(M.COR).map(c => `<option value="${c}"${c === sel ? " selected" : ""}>${COR_BTN[c] || destino(c) + ": mismas reglas"}</option>`).join("");

/* ---------- índice ---------- */
function buildToc() {
  let html = "", last = null;
  STEPS.forEach((s, i) => {
    if (s.part !== last) { html += `<h2 style="--cl:${PARTS[s.part].cl}">${esc(PARTS[s.part].name)}</h2>`; last = s.part; }
    html += `<button data-i="${i}" style="--cl:${PARTS[s.part].cl}"><span class="stop" aria-hidden="true"></span><span>${esc(s.title)}</span></button>`;
  });
  toc.innerHTML = html;
}
toc.addEventListener("click", e => {
  const b = e.target.closest("button[data-i]");
  if (b) { go(+b.dataset.i); document.body.classList.remove("menu"); }
});

/* ---------- piezas especiales ---------- */
function renderCover() {
  const parts = [["p1", "Parte I", "¿Qué es el sistema y qué le pasa?", "El sistema y su entorno"],
                 ["p2", "Parte II", "¿Cómo funciona hoy y dónde falla?", "Doce macroprocesos: dónde falla cada uno"],
                 ["p3", "Parte III", "¿Qué configuración conviene y cómo se llega?", "Cambiar la pregunta y medir el territorio"],
                 ["p4", "El viaje completo", "¿La mejora de Sucre se sostiene en la otra ciudad, en las diez rutas?", "Hasta dónde llega el modelo"]];
  return `
  <div class="parts">${parts.map(([p, n, d, t]) => `<button class="part" data-go="${esc(t)}" style="--c:${color(p)}"><h4>${n}</h4><p>${d}</p></button>`).join("")}</div>
  <div class="tbl"><table class="stack">
    <thead><tr><th>Comparación (parámetros base)</th><th class="n">Situación actual</th><th class="n">B1: interdepartamental a Caza y Pesca</th><th class="n">D: propuesta</th></tr></thead>
    <tbody>${DOC.resumen.map(r => `<tr><td>${r[0]}</td><td class="n">${r[1]}</td><td class="n">${r[2]}</td><td class="n"><b>${r[3]}</b></td></tr>`).join("")}</tbody>
  </table></div>
  <div class="sheet">
    <div class="card"><h3>La propuesta en una línea</h3><p>Complejo noreste con andenes por franja y despacho coordinado; Caza y Pesca en reserva activa con disparadores; plataforma común con capa anticorrupción; Mesa de coordinación por convenio (Ley 492).</p></div>
    <div class="card"><h3>Cómo leer cada paso</h3>${list(["<b>Qué se hizo:</b> el método y los datos", "<b>Qué muestra:</b> el hecho que se ve en la figura", "<b>Qué significa:</b> la conclusión, separada del hecho", "<b>Revisión:</b> lo que corregimos o falta verificar", "Clic en una figura para verla en grande"])}</div>
  </div>`;
}

function renderMethod() {
  return `
  <div class="tbl"><table class="stack"><thead><tr><th>Parte</th><th>Pregunta</th><th>Técnicas</th></tr></thead>
  <tbody>${DOC.metodo.map(r => `<tr><td><b>${r[0]}</b></td><td>${r[1]}</td><td>${r[2]}</td></tr>`).join("")}</tbody></table></div>
  <div class="sheet">
    <div class="card"><h3>Calidad de los datos</h3>${list(["<b>Verificado:</b> fuente pública identificable (norma, estadística oficial, prensa con fecha, OpenStreetMap).", "<b>Estimado:</b> calculado a partir de fuentes verificadas, o rango de las fuentes.", "<b>Supuesto:</b> valor didáctico razonado, con rango, que entra al análisis de sensibilidad."])}</div>
    <div class="card"><h3>Herramientas</h3>${list(["Python: NumPy para la optimización, SimPy para la simulación, Matplotlib para las figuras.", "BPMN 2.0 en XML validado contra el esquema de la OMG y dibujado con bpmn-js.", "Datos abiertos: OpenStreetMap, GTFS, ATT, INE y prensa local.", "Fuentes secundarias hasta el 30-11-2026; el trabajo de campo del Anexo A calibra los supuestos."])}</div>
  </div>`;
}

function renderInventory() {
  return `
  <div class="tbl"><table class="stack"><thead><tr><th>Macroproceso</th><th>Cómo funciona hoy</th><th>Punto crítico</th><th>Evidencia</th></tr></thead>
  <tbody>${DOC.inventario.map(r => `<tr${r[0].startsWith("6.") ? ' class="hl" style="--c:var(--p4)"' : ""}><td><b>${r[0]}</b></td><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td></tr>`).join("")}</tbody></table></div>
  <div class="sheet">
    <div class="card"><h3>Qué muestra</h3>${list(["Cinco de los doce macroprocesos; el inventario completo está en la sección 4.1.", "Los procesos críticos elegidos explican la mayor parte del Pareto: venta y embarque, despacho en la punta y salida interprovincial."])}</div>
    <div class="card"><h3>Qué significa</h3><p>Planificación, información, despacho, embarque y control pueden ser procesos comunes a los dos servicios, con parámetros distintos. El macroproceso 6, marcado en rojo, es el que extendemos en «El viaje completo».</p></div>
  </div>`;
}

function renderUmbrales() {
  return `
  <div class="tbl"><table><thead><tr><th>Supuesto llevado al extremo</th><th>¿Pasa a ser óptima?</th><th class="n">Le faltan (Bs por día)</th></tr></thead>
  <tbody>${DOC.umbrales.map(r => `<tr><td>${r[0]}</td><td>No</td><td class="n">${r[1]}</td></tr>`).join("")}</tbody></table></div>
  <div class="sheet">
    <div class="card"><h3>Qué se hizo</h3><p>Cada supuesto se llevó, uno por uno, a su valor más favorable para la terminal nueva, y se volvió a buscar el óptimo entre las 8.492 configuraciones (<code>modelo/umbrales.py</code>).</p></div>
    <div class="card"><h3>Qué significa</h3><p>La causa de fondo es la ubicación: el acceso de los pasajeros es el 53 % del costo y Caza y Pesca lo sube un 20 %. En el gemelo digital, el modo desafío deja mover varios supuestos a la vez.</p></div>
  </div>`;
}

function renderScope(s) {
  return `<pre><code><span style="color:var(--muted)"># modelo/optimizar.py</span>
118  pax = 2 * sal * p["asientos"] * ocup          # pasajeros/día (salen + llegan)
140  buskm = (2 * sal[None, :] * kmsel).sum(1)      # ida y vuelta hasta la salida vial
165  picos = {m: pico_andenes(m, p["perm_id"]) for m in range(8)}   # andén de SALIDA</code></pre>` + sheet(s);
}

function renderQuestion() {
  return `
  <p class="big-q">¿Qué pasa si mejoramos la salida de Sucre, pero el bus llega a un andén ocupado en la otra ciudad y con ese retraso compromete otro viaje?</p>
  <div class="sheet">
    <div class="card"><h3>Tres políticas</h3>${list(["<b>Hoy:</b> llegada libre al andén en Sucre; en el destino, por orden de llegada; nadie avisa.", "<b>Solo en Sucre:</b> el despacho coordinado del documento. Sale puntual; el destino sigue igual.", "<b>Entre terminales:</b> la hora estimada de llegada viaja en el registro del viaje. El destino confirma un andén (puede prestar andenes de salida, ociosos de madrugada), el pasajero recibe aviso y el operador revisa el siguiente servicio."])}</div>
    <div class="card"><h3>Tres corredores, cada uno por una razón</h3>${list(["<b>Sucre–La Paz, el que más pesa:</b> 7 salidas entre las 19:00 y las 20:00, 6 de ellas en el pico de Sucre; llegan entre las 06:00 y las 07:00. El riesgo está en el andén de destino y en la conexión de la mañana.", "<b>Sucre–Potosí, prueba de rotación:</b> llega a las 11:00 y las vueltas publicadas de las mismas empresas salen a las 12:30 (Trans Emperador) y a las 13:00 (Dil Rey). Que las cubra el mismo bus no está verificado: hay que seguir la matrícula. Por eso Potosí es una prueba de sensibilidad, no un hecho.", "<b>Sucre–Oruro, ya no es el centro:</b> sale después de la punta. Para medir no hace falta elegir un corredor: RutaStar ya registra salida y recepción en las dos puntas en varias rutas del país, y crece.", "<b>Los otros seis</b> (Santa Cruz, Cochabamba, Uyuni, Tupiza, Villazón y Tarija) se corren con las mismas reglas, sin ajustar ninguno a mano: así se ve si el resultado depende del corredor elegido."])}</div>
    <div class="card wide"><h3>Qué se mide</h3><p>Espera fuera de andén en las dos puntas, buses que desembarcan en la calle, pasajeros que pierden la conexión con y sin aviso, y siguientes servicios atrasados. Si la cola baja en Sucre a costa de hacer esperar más en destino, tiene que verse.</p></div>
  </div>`;
}

function renderLab() {
  const ks = [2, 3, 4, 5, 6].map(k => `<option value="${k}"${k === lab.k ? " selected" : ""}>${k} posiciones${k === 4 ? " (supuesto base)" : ""}</option>`).join("");
  return `
  <div class="lab">
    <div class="ctl">
      <div><label for="labC">Corredor (los tres primeros, elegidos por criterio)</label><select id="labC">${corOpts(lab.c)}</select></div>
      <div><label id="la">Día</label><div class="seg" role="group" aria-labelledby="la">
        <button data-lab-a="0" aria-pressed="${!lab.alta}">Día normal</button>
        <button data-lab-a="1" aria-pressed="${lab.alta}">Temporada alta</button></div></div>
      <div><label for="labD">Atraso en carretera de un bus de las ${M.COR[lab.c].salidas[0]}: <output id="labDo">${dur(lab.d)}</output></label>
        <input type="range" id="labD" min="0" max="240" step="5" value="${lab.d}">
        <div class="presets">${[[0, "Sin atraso"], [35, "Obras o control"], [90, "Falla menor"], [150, "Bloqueo parcial"]].map(([d, n]) => `<button class="chip" data-lab-d="${d}" aria-pressed="${lab.d === d}" style="--c:var(--accent)">${n}</button>`).join("")}</div></div>
      <div><label for="labK">Posiciones de desembarque en ${destino(lab.c)}</label><select id="labK">${ks}</select></div>
    </div>
    <div class="duo">
      <section class="pane"><h4>Sin andén confirmado</h4><p class="sub">Hoy, y también con el despacho solo en Sucre</p><div class="fig" id="g0"><svg role="img" aria-label="Andenes de destino sin coordinación"></svg></div><dl class="met" id="m0"></dl></section>
      <section class="pane"><h4>Con andén confirmado</h4><p class="sub">Coordinación entre terminales</p><div class="fig" id="g1"><svg role="img" aria-label="Andenes de destino con coordinación"></svg></div><dl class="met" id="m1"></dl></section>
    </div>
    <div class="legend"><span><i style="background:var(--accent)"></i>Bus atrasado</span><span><i style="background:var(--sucre)"></i>Otros buses de Sucre</span><span><i style="background:var(--otro)"></i>Buses de otros orígenes</span><span>- - - espera fuera de andén</span></div>
    <p class="note">${labNote()}</p>
  </div>`;
}

function labNote() {
  const X = M.COR[lab.c], d = destino(lab.c);
  return `Modelo didáctico (<code>modelo/viaje_completo.py</code>). <b>Datos</b> (Tickets Bolivia, 02-12-2026): salidas ${[...new Set(X.salidas)].sort().join(", ")} del CSV, viaje de ${(() => { const ds = X.durs || [X.dur], a = Math.min(...ds), b = Math.max(...ds); return a === b ? dur(a) : dur(a) + " a " + dur(b); })()} y vuelta ${X.nombre.split("–").reverse().join("–")} a las ${X.regreso}. <b>Supuestos</b>: ${X.otras.length} llegadas de otros orígenes, ${X.K} posiciones de desembarque${X.R ? ` y ${X.R} andenes de salida prestables` : ""} en ${d}, 20 min de descarga con equipaje${X.conexion ? `, enlace de las ${X.conexion} con 15 min de margen que toman 4 pasajeros por bus` : ""} y ${dur(X.prep[1])} de preparación antes de la vuelta. En temporada alta se duplican las salidas de Sucre y las llegadas de otros orígenes.`;
}

function drawGantt(svg, v, red) {
  const C = v.C, W = svg.clientWidth, H = svg.clientHeight;
  if (!W || !H) return;
  const nRows = C.k + C.rx, narrow = W < 520;
  const L = narrow ? 30 : 130, R = 10, T = 6, B = 26, rowH = (H - T - B) / nRows;
  const fin = Math.max(...v.lls.map(b => b.fin));
  const t0 = Math.floor((Math.min(...v.lls.map(b => b.prog)) - 20) / 30) * 30, t1 = Math.max(t0 + 240, Math.ceil((fin + 10) / 30) * 30);
  const x = t => L + (t - t0) / (t1 - t0) * (W - L - R);
  let g = "";
  for (let i = 0; i < nRows; i++) {
    const y = T + i * rowH, prest = i >= C.k;
    g += `<rect x="${L}" y="${y + 1}" width="${W - L - R}" height="${rowH - 2}" fill="${prest ? "none" : "var(--tint)"}" stroke="${prest ? "var(--line)" : "none"}" stroke-dasharray="${prest ? "4 3" : ""}"/>`;
    const lbl = prest ? (narrow ? "S" + (i - C.k + 1) : (red ? "Salida " + (i - C.k + 1) + ": prestado" : "Salida " + (i - C.k + 1) + ": ocioso")) : (narrow ? "P" + (i + 1) : "Posición " + (i + 1));
    g += `<text x="${L - 6}" y="${y + rowH / 2 + 4}" text-anchor="end">${lbl}</text>`;
  }
  const step = narrow || (t1 - t0) > 300 ? 60 : 30;
  for (let t = Math.ceil(t0 / step) * step; t <= t1; t += step) {
    const xt = x(t), anc = xt > W - 24 ? "end" : "middle";
    g += `<line x1="${xt}" x2="${xt}" y1="${T}" y2="${H - B + 4}" stroke="var(--line)"/><text x="${anc === "end" ? W - 2 : xt}" y="${H - 8}" text-anchor="${anc}">${hhmm(t)}</text>`;
  }
  const mk = C.X.conexion ? M.hm(C.X.conexion) - M.P.margen_conexion : M.hm(C.X.regreso);
  if (mk <= t1) g += `<line x1="${x(mk)}" x2="${x(mk)}" y1="${T}" y2="${H - B}" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="5 3"/>`;
  const orden = v.lls.slice().sort((a, b) => (a.nuestro ? 1 : 0) - (b.nuestro ? 1 : 0));
  for (const b of orden) {
    const y = T + b.j * rowH, cy = y + rowH / 2, fill = b.nuestro ? "var(--accent)" : b.sucre ? "var(--sucre)" : "var(--otro)";
    if (b.espera > 0.5) g += `<line x1="${x(b.t)}" x2="${x(b.ini)}" y1="${cy}" y2="${cy}" stroke="${fill}" stroke-width="2" stroke-dasharray="4 3"/><circle cx="${x(b.t)}" cy="${cy}" r="3.5" fill="${fill}"/>`;
    g += `<rect x="${x(b.ini)}" y="${y + 4}" width="${Math.max(2, x(b.fin) - x(b.ini))}" height="${Math.max(4, rowH - 8)}" rx="2" fill="${fill}"${b.nuestro ? ' stroke="var(--ink)" stroke-width="1.5"' : ""}/>`;
  }
  svg.innerHTML = g;
}

function labMetrics(v, base, red) {
  const n = v.nuestro, C = v.C, row = (k, val) => `<div><dt>${k}</dt><dd>${val}</dd></div>`;
  let h = row("Llega a la terminal", `${hhmm(n.t)} <span class="hint">(programado ${hhmm(n.prog)})</span>`);
  h += row("Espera fuera de andén", n.espera > 0.5 ? `<b class="bad">${dur(n.espera)}</b>${n.espera > M.P.calle_min ? ", los pasajeros bajan en la calle" : ""}` : `<b class="good">No espera</b>${red && n.j >= C.k ? ", usa un andén de salida prestado" : ""}`);
  const extra = v.otrosEspera - base;
  h += row("Espera de los demás buses", `${nf0.format(v.otrosEspera)} bus-min en la franja${extra > 0.5 ? `; <b class="bad">+${nf0.format(extra)}</b> por este atraso` : ""}`);
  const X = C.X, vu = X.regreso;
  if (X.conexion) h += row(`Enlace de las ${X.conexion}`, !v.conexionPerdida ? `<b class="good">Lo alcanzan</b>` : red ? `4 pasajeros lo pierden, <b class="good">avisados</b> al menos 1 h antes: pueden reprogramar` : `<b class="bad">4 pasajeros lo pierden sin aviso</b>`);
  h += row("Siguiente servicio del bus", v.holgura >= 0 ? `Vuelta de las ${vu} <b class="good">a tiempo</b> (holgura de ${dur(v.holgura)})` : red ? `El operador lo sabe al menos 1 h antes: con otro bus sale a las ${vu}; sin él, sale ${dur(-v.holgura)} tarde <b class="good">con aviso</b>` : `Vuelta de las ${vu} <b class="bad">sale ${dur(-v.holgura)} tarde</b> y nadie avisa a quienes esperan`);
  return h;
}

function updateLab() {
  const k = lab.k;
  ["g0", "g1"].forEach((id, i) => {
    const red = i === 1, v = M.viaje(lab.c, lab.d, lab.alta, red, k), base = M.viaje(lab.c, 0, lab.alta, red, k).otrosEspera;
    const fig = $("#" + id), rows = v.C.k + v.C.rx;
    fig.style.height = (rows * 30 + 34) + "px";
    drawGantt(fig.querySelector("svg"), v, red);
    $(i ? "#m1" : "#m0").innerHTML = labMetrics(v, base, red);
  });
  $("#labDo").textContent = dur(lab.d);
  stage.querySelectorAll("[data-lab-d]").forEach(b => b.setAttribute("aria-pressed", +b.dataset.labD === lab.d));
}

function bindLab() {
  updateLab();
  ro = new ResizeObserver(() => updateLab());
  ro.observe($("#g0"));
  $("#labD").addEventListener("input", e => { lab.d = +e.target.value; updateLab(); });
  $("#labK").addEventListener("change", e => { lab.k = +e.target.value; updateLab(); });
  $("#labC").addEventListener("change", e => { lab.c = e.target.value; render(); });
}


/* ---------- las diez rutas ---------- */
function renderRutas() {
  const F = RED.ficha, by = d => F.find(f => f.destino === d);
  const cols = [["salidas", "Salidas por día"], ["buses_en_el_pico_de_sucre", `En el pico de Sucre (${RED.pico.minuto})`],
                ["bus_min_de_exceso_atribuidos", "Bus-min sobre 12 andenes"], ["max_llegadas_en_30min", "Llegan juntos en 30 min"],
                ["llegadas_antes_05", "Llegan antes de 05:00"], ["salidas_de_dia", "Salidas de día"]];
  const mx = Object.fromEntries(cols.map(([k]) => [k, Math.max(...F.map(f => f[k]))]));
  const lleg = f => f.llegada_min ? (f.llegada_min === f.llegada_max ? f.llegada_min : `${f.llegada_min}–${f.llegada_max}`) : "sin dato";
  const cell = (f, k) => { const v = f[k], t = typeof v === "number" && !Number.isInteger(v) ? nf1.format(v) : v; return v > 0 && v === mx[k] ? `<b class="top">${t}</b>` : t; };
  const lp = by("La Paz"), po = by("Potosí"), tu = by("Tupiza"), or = by("Oruro");
  const casos = [
    ["Peso en la punta de Sucre", "La Paz", `${lp.buses_en_el_pico_de_sucre} de los ${RED.pico.buses} buses del pico y ${nf1.format(lp.bus_min_de_exceso_atribuidos)} bus-min sobre los 12 andenes: el mayor de las diez rutas.`],
    ["Llegadas juntas en destino", "La Paz", `${lp.max_llegadas_en_30min} buses de Sucre llegan en 30 min (${lleg(lp)}).`],
    ["Rotación del vehículo", "Potosí", `${po.salidas_de_dia} salidas de día y ${po.duracion_h} h de viaje: llega a las 11:00 y las vueltas de las mismas empresas salen a las 12:30 y a las 13:00. Si las cubre el mismo bus (sin verificar), es el único caso de rotación en el día.`],
    ["Llegada de madrugada", "Tupiza", `${tu.llegadas_antes_05} de ${tu.salidas} llegan antes de las 05:00 (también Uyuni). No se simula: lo que falta ahí es saber qué encuentra el pasajero al bajar.`],
    ["Dónde medir", "Toda ruta con RutaStar", `No depende de un corredor: RutaStar registra las dos puntas en varias rutas del país y crece. Oruro, con ${or.buses_en_el_pico_de_sucre} buses en el pico de Sucre, no es un caso.`]];
  return `
  <div class="tbl"><table class="stack rutas"><thead><tr><th>Destino</th><th>Empresas</th><th class="n">Viaje</th><th class="n">Llega</th>${cols.map(c => `<th class="n">${c[1]}</th>`).join("")}</tr></thead>
  <tbody>${F.map(f => `<tr${f.destino === "La Paz" ? ' class="hl"' : ""}><td><b>${esc(f.destino)}</b></td><td>${f.empresas.length || "—"}</td><td class="n">${f.duracion_h ? nf1.format(f.duracion_h) + " h" : "—"}</td><td class="n">${lleg(f)}</td>${cols.map(([k]) => `<td class="n">${cell(f, k)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
  <p class="note">En negrita, el máximo de cada columna. Bus-min sobre 12 andenes: en cada minuto con más buses que andenes, el exceso se reparte entre los buses presentes. Permanencia de 40 min, como en el documento.</p>
  <div class="sheet">${casos.map(([m, d, t]) => `<div class="card"><h3>${m} → ${d}</h3><p>${t}</p></div>`).join("")}</div>`;
}

/* ---------- la punta se decide en el destino ---------- */
function renderImportada(s) {
  const P = RED.punta, coma = v => String(v).replace(".", ",").replace("-", "−");
  s.shows = [
    `En los ${P.servicios_nocturnos} servicios nocturnos, por cada hora más de viaje la salida se adelanta ${Math.round(-P.pendiente_h_por_h * 60)} min (pendiente ${coma(P.pendiente_h_por_h)}; R² = ${coma(P.r2)}).`,
    `${P.llegan_entre_04_y_07} de ${P.servicios_nocturnos} llegan entre las 04:00 y las 07:00; las salidas se reparten de las 16:00 a las 22:00.`,
    `La duración explica el ${Math.round(P.r2 * 100)} % de la dispersión de las salidas. El resto responde a otras razones (competencia entre empresas, costumbre) que el modelo no mide.`];
  return `
  <div class="fig" id="sc" style="height:380px"><svg role="img" aria-label="Hora de salida de cada servicio nocturno frente a la duración del viaje"></svg></div>
  <div class="legend"><span><i style="background:var(--accent)"></i>Servicio publicado (el círculo crece si coinciden varios)</span><span><i style="background:var(--tint);outline:1px solid var(--line)"></i>Franja: llegan entre las 04:00 y las 07:00</span><span>- - - recta de regresión</span></div>`;
}
function drawScatter() {
  const svg = $("#sc svg"); if (!svg) return;
  const W = svg.clientWidth, H = svg.clientHeight; if (!W || !H) return;
  const P = RED.punta, narrow = W < 560, L = 52, R = 14, T = 14, B = 40;
  const x0 = 6.5, x1 = 13.5, y0 = 15.5, y1 = 22.5;
  const x = v => L + (v - x0) / (x1 - x0) * (W - L - R), y = v => T + (y1 - v) / (y1 - y0) * (H - T - B);
  const hm = h => +h.slice(0, 2) + +h.slice(3) / 60;
  let g = `<defs><clipPath id="scClip"><rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}"/></clipPath></defs>`;
  const band = [[x0, 28 - x0], [x1, 28 - x1], [x1, 31 - x1], [x0, 31 - x0]].map(([a, b]) => `${x(a)},${y(b)}`).join(" ");
  g += `<polygon points="${band}" fill="var(--tint)" clip-path="url(#scClip)"/>`;
  for (let h = 7; h <= 13; h++) g += `<line x1="${x(h)}" x2="${x(h)}" y1="${T}" y2="${H - B}" stroke="var(--line)"/><text x="${x(h)}" y="${H - B + 18}" text-anchor="middle">${h} h</text>`;
  for (let h = 16; h <= 22; h++) g += `<line x1="${L}" x2="${W - R}" y1="${y(h)}" y2="${y(h)}" stroke="var(--line)"/><text x="${L - 8}" y="${y(h) + 4}" text-anchor="end">${h}:00</text>`;
  g += `<text x="${(L + W - R) / 2}" y="${H - 4}" text-anchor="middle">Duración del viaje</text>`;
  if (!narrow) g += `<text x="${x(12)}" y="${y(16.3)}" text-anchor="middle">franja de llegada 04:00–07:00</text>`;
  const a = P.ordenada_h, b = P.pendiente_h_por_h;
  g += `<line x1="${x(7)}" y1="${y(a + b * 7)}" x2="${x(13)}" y2="${y(a + b * 13)}" stroke="var(--ink)" stroke-width="1.5" stroke-dasharray="6 4"/>`;
  const grupos = new Map();
  P.puntos.forEach(p => { const k = p.duracion_h + "|" + p.salida; if (!grupos.has(k)) grupos.set(k, []); grupos.get(k).push(p); });
  for (const [k, ps] of grupos) {
    const [d, sal] = k.split("|"), r = 5 + 2.5 * Math.sqrt(ps.length - 1);
    g += `<circle cx="${x(+d)}" cy="${y(hm(sal))}" r="${r}" fill="var(--accent)" fill-opacity=".75" stroke="var(--surface)"><title>${ps.map(p => `${p.destino} · ${p.empresa}: ${p.salida} → ${p.llegada}`).join("\n")}</title></circle>`;
  }
  if (!narrow) {
    const cols = new Map();
    P.puntos.forEach(p => { const c = cols.get(p.duracion_h) || { top: 0, d: new Set() }; c.top = Math.max(c.top, hm(p.salida)); c.d.add(p.destino); cols.set(p.duracion_h, c); });
    for (const [d, c] of cols) g += `<text x="${x(d)}" y="${y(c.top) - 12}" text-anchor="middle" style="fill:var(--ink)">${[...c.d].join(" · ")}</text>`;
  }
  svg.innerHTML = g;
}

/* ---------- el despacho visto desde el destino ---------- */
const DESP_CASES = [["E2|A1", "Temporada alta · 12 andenes"], ["E2|Propuesta", "Temporada alta · propuesta"], ["E3|A1", "Todos Santos · 12 andenes"], ["E3|Propuesta", "Todos Santos · propuesta"]];
/* Tabla genérica de estudio: s.cols, s.rows; una celda {go: [títulos]} se vuelve botones que llevan al paso. */
function renderTabla(s) {
  const L = window.STEPS, celda = c => c && c.go ? c.go.map(t => { const i = L.findIndex(x => x.title === t);
    if (i < 0) console.warn("paso inexistente:", t);
    return `<button class="btn go" data-go="${esc(t)}" title="${esc(t)}">Paso ${i + 1}</button>`; }).join(" ") : c;
  return `<div class="tbl"><table class="stack estudio"><thead><tr>${s.cols.map(c => `<th>${c}</th>`).join("")}</tr></thead><tbody>${s.rows.map(r => `<tr>${r.map(c => `<td>${celda(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${s.note ? `<p class="note">${s.note}</p>` : ""}`;
}
function renderCyp() {
  const C = RED.cyp, T = C.tamanos, bs = v => "Bs " + nf0.format(v), g = C.gap, coma = v => String(v).replace(".", ",");
  const tot = Object.values(g).reduce((a, b) => a + b, 0), mx = Math.max(...Object.values(g));
  const NOM = { acceso: "Viaje extra de los pasajeros hasta la terminal", fijos: "Accesos por construir y operación de la terminal", operacion: "Kilómetros extra de los buses",
                transbordos: "Transbordos entre terminales", externalidad: "Tráfico y emisiones", andenes: "Falta de andenes (lo único que mejora)" };
  const esc = p => Object.keys(C.crec).find(k => k.startsWith(p)), anio = p => 2026 + C.anios[esc(p)];
  return `
  <dl class="met kpi">
    <div><dt>Diferencia con andenes ilimitados</dt><dd><b class="bad">${bs(T["999"].B1 - T["999"].A1)}</b> por día más que la continuidad</dd></div>
    <div><dt>Monte Carlo, andenes ilimitados</dt><dd><b>${coma(C.mc["999"])} %</b> de 1.000 corridas usa Caza y Pesca</dd></div>
    <div><dt>Desde cuándo paga su tamaño</dt><dd><b>×${coma(C.disparador)}</b> las salidas nocturnas de hoy</dd></div>
  </dl>
  <div class="tbl"><table class="stack"><thead><tr><th>Andenes que le damos a Caza y Pesca</th><th class="n">Todo el interdepartamental allá (B1)</th><th class="n">Continuidad con despacho (A1)</th><th class="n">Diferencia</th><th class="n">Puesto de B1 entre 8.492</th></tr></thead><tbody>${Object.entries(T).map(([n, d]) =>
    `<tr><td>${n === "999" ? "Ilimitados" : n}${n === "12" ? ' <span class="hint">(supuesto del documento)</span>' : ""}</td><td class="n">${bs(d.B1)}</td><td class="n">${bs(d.A1)}</td><td class="n"><b class="bad">+${nf0.format(d.B1 - d.A1)}</b></td><td class="n">${nf0.format(d.puesto)}</td></tr>`).join("")}</tbody></table></div>
  <div class="tbl"><table class="stack"><thead><tr><th>Con andenes ilimitados, de dónde sale la diferencia</th><th class="n">Bs por día</th><th></th></tr></thead><tbody>${Object.entries(g).sort((a, b) => b[1] - a[1]).map(([k, v]) =>
    `<tr><td>${NOM[k]}</td><td class="n">${v < 0 ? "−" : "+"}${nf0.format(Math.abs(v))}</td><td style="width:35%"><span class="bar" style="display:block;height:8px;border-radius:4px;width:${Math.abs(v) / mx * 100}%;background:${v < 0 ? "var(--good, #1f7a5a)" : "var(--accent)"}"></span></td></tr>`).join("")}
    <tr><td><b>Total</b></td><td class="n"><b>+${nf0.format(tot)}</b></td><td></td></tr></tbody></table></div>
  <p class="note">Con la demanda creciendo como la población (${coma(C.crec[esc("Base")])} % al año), ×${coma(C.disparador)} llega hacia ${anio("Base")}; en el escenario alto (${coma(C.crec[esc("Alto")])} % al año), hacia ${anio("Alto")}. No hay cifra oficial de andenes de Caza y Pesca: la prensa da un lote de 7 ha, cinco módulos, Bs 150 M y la falta de accesos externos, agua, alcantarillado y electricidad. Por eso probamos todos los tamaños. Fuente: <code>modelo/caza_y_pesca.py</code>.</p>`;
}
function renderDespacho() {
  return `
  <div class="chips" role="group" aria-label="Escenario">${DESP_CASES.map(([k, n]) => `<button class="chip" data-desp="${k}" aria-pressed="${despCase === k}" style="--c:var(--accent)">${n}</button>`).join("")}</div>
  <dl class="met kpi" id="dpM"></dl>
  <div class="tbl mc" id="dpT"></div>
  <p class="note">«12 andenes»: todo el interdepartamental en la departamental con despacho (alternativa A1). «Propuesta»: complejo noreste. 300 réplicas por escenario, con la misma generación de salidas que <code>modelo/estres.py</code>. La llegada de cada salida es la publicada por su empresa o, si la hora no coincide, la duración mediana de la ruta.</p>`;
}
function updateDespacho() {
  const [E, cfg] = despCase.split("|");
  const pick = m => RED.despacho.find(e => e.escenario.startsWith(E) && e.configuracion.startsWith(cfg) && e.minimo === m);
  const d = pick(null), w = pick("05:00"), row = (k, v) => `<div><dt>${k}</dt><dd>${v}</dd></div>`;
  $("#dpM").innerHTML = row("Salidas que el despacho corre", `<b>${nf1.format(d.salidas_corridas)}</b> de ${nf0.format(d.salidas)}`) +
    row("Hacia más tarde", `${nf0.format(d.salidas_corridas ? d.atrasadas / d.salidas_corridas * 100 : 0)} % (${nf1.format(d.atrasadas)} atrasadas, ${nf1.format(d.adelantadas)} adelantadas)`) +
    row("Corrimiento medio", d.salidas_corridas ? `${nf1.format(d.corrimiento_medio_abs_min)} min` : "—") +
    row("Llegan antes de las 05:00 por el corrimiento", `<b class="good">${nf1.format(d.adelantadas_que_llegan_antes_05)}</b> por noche`) +
    row("Espera fuera de andén en Sucre", `${nf1.format(d.bus_min_en_calle)} bus-min; con la regla que conoce la llegada, ${nf1.format(w.bus_min_en_calle)}`);
  const pd = Object.entries(d.por_destino).sort((a, b) => b[1].corrimiento_neto_min - a[1].corrimiento_neto_min);
  const mx = Math.max(1, ...pd.map(([, v]) => Math.abs(v.corrimiento_neto_min)));
  $("#dpT").innerHTML = pd.length ? `<table><thead><tr><th>Destino que recibe el corrimiento</th><th class="pol">Salidas atrasadas</th><th class="pol">Salidas adelantadas</th><th class="pol">Minutos netos por noche</th></tr></thead><tbody>${pd.map(([dn, v]) =>
    `<tr><td>${esc(dn)}</td><td class="n">${nf1.format(v.atrasadas)}</td><td class="n">${nf1.format(v.adelantadas)}</td><td class="v"><div class="cellbar" style="--c:var(--accent)"><span>${v.corrimiento_neto_min > 0 ? "+" : ""}${nf0.format(v.corrimiento_neto_min)}</span><i style="width:${Math.round(Math.abs(v.corrimiento_neto_min) / mx * 100)}%"></i></div></td></tr>`).join("")}</tbody></table>` : `<p class="note">En este escenario el despacho no corre ninguna salida.</p>`;
  stage.querySelectorAll("[data-desp]").forEach(x => x.setAttribute("aria-pressed", x.dataset.desp === despCase));
}

/* Monte Carlo */
const MC_ROWS = [
  ["sucre", "Espera fuera de andén en Sucre, todo el sistema", "bus-min/día", "documento, estrés E1 y E2"],
  ["espera_destino", "Espera fuera de andén en destino, todos los buses de la franja", "bus-min/día"],
  ["espera_destino_sucre", "…de ella, buses que salieron de Sucre", "bus-min/día"],
  ["calle", "Buses que esperan más de 10 min (desembarque en la calle)", "buses/día"],
  ["conex_sin_aviso", "Pasajeros que pierden el enlace sin aviso", "pax/día"],
  ["conex_con_aviso", "Pasajeros que lo pierden con aviso previo", "pax/día"],
  ["siguiente_atrasada", "Siguientes servicios atrasados más de 15 min", "buses/día"],
  ["siguiente_atraso_min", "Atraso acumulado de esos servicios", "min/día"]
];
function mcData() {
  if (!mcCache) {
    mcCache = {};
    for (const c of Object.keys(M.COR)) for (const a of [false, true]) mcCache[`${c}_${a ? "alta" : "normal"}`] = M.resumen(c, a);
  }
  return mcCache;
}
function renderMc() {
  const [c0, a0] = mcCase.split("_");
  return `
  <div class="ctl"><div><label for="mcC">Corredor</label><select id="mcC">${corOpts(c0)}</select></div>
    <div><label id="mcA">Día</label><div class="seg" role="group" aria-labelledby="mcA"><button data-mc-a="normal" aria-pressed="${a0 === "normal"}">Día normal</button><button data-mc-a="alta" aria-pressed="${a0 === "alta"}">Temporada alta</button></div></div></div>
  <div class="tbl mc" id="mcT"></div>
  <div class="sheet" id="mcR"></div>
  <div class="tbl" id="mcAll"></div>
  <p class="note">Promedio de 2.000 noches por política, con el mismo generador y la misma semilla que <code>modelo/viaje_completo.py</code> (los números coinciden exactamente). Atraso en carretera: 80 % de −10 a 15 min, 15 % de 15 a 90 min y 5 % de 90 a 300 min (supuesto). En temporada alta, hoy, 21 % de las salidas de Sucre salen con 5 a 35 min de atraso (calibrado con el escenario E2). El 80 % de los atrasos se conoce al menos 1 h antes de llegar; el operador tiene otro bus para la vuelta la mitad de las veces.</p>`;
}
function updateMc() {
  const R = mcData()[mcCase], alta = mcCase.endsWith("alta"), c = mcCase.split("_")[0], X = M.COR[c], larga = X.larga, d = destino(c);
  const pols = [["HOY", "Hoy"], ["LOCAL", "Solo en Sucre"], ["RED", "Entre terminales"]];
  const val = (k, p) => k === "sucre" ? DOC.sucre[alta ? "alta" : "normal"][p] : R[p][k];
  const rows = MC_ROWS.filter(r => X.conexion || !r[0].startsWith("conex"));
  $("#mcT").innerHTML = `<table><thead><tr><th>Indicador</th>${pols.map(p => `<th class="pol">${p[1]}</th>`).join("")}</tr></thead><tbody>${rows.map(([k, n, u, nota]) => {
    const vs = pols.map(p => val(k, p[0])), mx = Math.max(...vs, 1e-9);
    return `<tr><td>${n} <span class="hint">(${u}${nota ? "; " + nota : ""})</span></td>${vs.map(v => `<td class="v"><div class="cellbar" style="--c:${k === "sucre" ? "var(--p3)" : "var(--accent)"}"><span>${nf1.format(v)}</span><i style="width:${Math.round(v / mx * 100)}%"></i></div></td>`).join("")}</tr>`;
  }).join("")}</tbody></table>`;
  const H = R.HOY, L = R.LOCAL, N = R.RED, s = DOC.sucre[alta ? "alta" : "normal"], buses = H.buses_sucre;
  let a, b;
  const libre = Math.max(...X.salidas.map(M.hm)) + X.dur - (larga ? 1440 : 0) + M.P.descarga[1] + X.prep[1];
  const holg = Math.round((M.hm(X.regreso) - libre) / 60);
  let c3;
  if (larga && !alta) {
    a = `En un día normal el andén de ${d} no es el cuello de botella: la espera total en destino es de ${nf1.format(H.espera_destino)} bus-min por noche, y la mejora de Sucre (de ${nf1.format(s.HOY)} a ${nf1.format(s.LOCAL)}) no la cambia.`;
    b = `Lo que sí se pierde es el enlace de las ${X.conexion}: ${nf1.format(H.conex_sin_aviso)} pasajeros por noche lo pierden sin aviso. Entre terminales quedan ${nf1.format(N.conex_sin_aviso)} sin aviso y ${nf1.format(N.conex_con_aviso)} avisados con tiempo para reprogramar.`;
    c3 = `El siguiente servicio del bus no corre riesgo: la vuelta sale a las ${X.regreso}, unas ${holg} h después de que el bus queda libre.`;
  } else if (larga) {
    a = `En temporada alta el destino se satura: ${nf0.format(H.espera_destino)} bus-min fuera de andén por noche y ${nf1.format(H.calle)} buses desembarcando en la calle. ${L.espera_destino > H.espera_destino ? `Con el despacho solo en Sucre, la espera en ${d} sube a ${nf0.format(L.espera_destino)} bus-min: los buses salen puntuales y llegan más juntos.` : `Con el despacho solo en Sucre, la espera en ${d} baja un poco (${nf0.format(L.espera_destino)} bus-min): aquí los buses puntuales no se cruzan con los atrasados.`}`;
    b = L.espera_destino > H.espera_destino ? `Ese costo es chico frente a lo que se gana en Sucre (de ${nf0.format(s.HOY)} a ${nf1.format(s.LOCAL)} bus-min), pero existe y queda a la vista.` : `En este corredor la mejora de Sucre no carga al destino; en la tabla de abajo se ve en cuáles sí.`;
    c3 = `Entre terminales, prestando ${X.R} andenes de salida que a esa hora están vacíos, la espera en destino baja a ${nf0.format(N.espera_destino)} bus-min, la de los buses de Sucre a ${nf1.format(N.espera_destino_sucre)} y los desembarques en la calle a ${nf1.format(N.calle)}. Mejoran también los buses de otros orígenes, porque los de Sucre liberan las posiciones habituales.`;
  } else if (!alta) {
    a = `En ${d} el andén de destino casi no espera (${nf1.format(H.espera_destino)} bus-min). El riesgo está en la vuelta: ${nf1.format(H.siguiente_atrasada / buses * 100)} % de las vueltas de las ${X.regreso} salen más de 15 min tarde.`;
    b = `El despacho solo en Sucre no lo cambia en un día normal, porque hoy las salidas ya son puntuales.`;
    c3 = `Entre terminales, el operador conoce el atraso antes de que el bus llegue y cubre la vuelta con otro bus cuando puede: quedan ${nf1.format(N.siguiente_atrasada / buses * 100)} % de vueltas atrasadas, y el resto sale con aviso.`;
  } else {
    a = `En temporada alta hay un intercambio: con el despacho solo en Sucre los buses salen puntuales, así que las vueltas atrasadas bajan de ${nf1.format(H.siguiente_atrasada)} a ${nf1.format(L.siguiente_atrasada)} por día.`;
    b = `Pero llegan más juntos a ${d} y esperan más en destino: de ${nf1.format(H.espera_destino_sucre)} a ${nf1.format(L.espera_destino_sucre)} bus-min. Es el efecto que el tribunal podría señalar, y el modelo lo muestra.`;
    c3 = `Entre terminales las vueltas atrasadas bajan a ${nf1.format(N.siguiente_atrasada)} por día. La espera en destino no baja, porque en ${d} no supusimos andenes prestables: ahí haría falta medir si existen.`;
  }
  $("#mcR").innerHTML = `<div class="card"><h3>Qué muestra</h3>${list([a, b])}</div><div class="card conc" style="--c:var(--p4)"><h3>Qué significa</h3><p>${c3}</p></div>`;
  stage.querySelectorAll("[data-mc-a]").forEach(x => x.setAttribute("aria-pressed", mcCase.endsWith(x.dataset.mcA)));
  const D = mcData(), filas = Object.keys(M.COR).map(k => { const r = D[k + "_alta"]; return [k, r.HOY.espera_destino, r.LOCAL.espera_destino, r.RED.espera_destino]; });
  $("#mcAll").innerHTML = `<table class="stack"><thead><tr><th>Temporada alta, los nueve corredores: espera fuera de andén en destino (bus-min por noche)</th><th class="n">Hoy</th><th class="n">Solo en Sucre</th><th class="n">Entre terminales</th><th class="n">Cambio entre terminales</th></tr></thead><tbody>${filas.map(([k, h, l, n]) =>
    `<tr${k === c ? ' class="hl"' : ""}><td>${esc(M.COR[k].nombre)}${COR_BTN[k] ? "" : ' <span class="hint">(mismas reglas)</span>'}</td><td class="n">${nf1.format(h)}</td><td class="n">${l > h + 0.05 ? `<b class="bad">${nf1.format(l)}</b>` : nf1.format(l)}</td><td class="n">${nf1.format(n)}</td><td class="n">${h > 0.05 ? (n > h ? "+" : "−") + nf0.format(Math.abs(n / h - 1) * 100) + " %" + (M.COR[k].R ? "" : ' <span class="hint">(sin andenes prestables)</span>') : "—"}</td></tr>`).join("")}</tbody></table>`;
}

function renderCsv(s) {
  const L = RED.lecturas, R = RED.repetidas, M6 = v => nf1.format(v / 1e6) + " M";
  const dist = R.detalle.filter(r => r.veredicto === "empresas distintas");
  const dup = R.detalle.filter(r => r.veredicto.startsWith("posible duplicado"));
  const tag = v => v === "empresas distintas" ? `<b class="good">${v}</b>` : v.startsWith("posible") ? `<b class="bad">${v}</b>` : `<span class="hint">${v}</span>`;
  return `
  <div class="tbl"><table class="stack lect"><thead><tr><th>Lectura del CSV</th><th class="n">Salidas</th><th class="n">Pico (buses para 12 andenes)</th><th class="n">Espera hoy (bus-min/día)</th><th>Óptimo del modelo</th><th class="n">Ahorro frente a hoy (Bs/año)</th><th class="n">Monte Carlo: usa Caza y Pesca</th></tr></thead>
  <tbody>${L.map((r, i) => `<tr${i === L.length - 1 ? ' class="hl"' : ""}><td>${i === 0 ? r.n.replace("(documento)", "(la del documento)") : r.n}</td><td class="n">${r.sal}</td><td class="n">${r.pico}</td><td class="n">${nf1.format(r.bm)}</td><td>${r.mejor}</td><td class="n">${M6(r.ahorro)}</td><td class="n">${nf1.format(r.cyp)} %</td></tr>`).join("")}</tbody></table></div>
  <div class="tbl"><table class="stack"><thead><tr><th>Hora repetida en el CSV</th><th class="n">Filas</th><th>Empresas publicadas a esa hora (Tickets Bolivia)</th><th>Veredicto</th></tr></thead>
  <tbody>${R.detalle.map(r => `<tr><td><b>${esc(r.destino)} ${r.hora}</b></td><td class="n">${r.filas_csv}</td><td>${r.empresas_publicadas.length ? r.empresas_publicadas.map(esc).join(", ") : "—"}</td><td>${tag(r.veredicto)}</td></tr>`).join("")}</tbody></table></div>
  <div class="sheet">
    <div class="card"><h3>Qué muestra</h3>${list([
      `${R.filas_en_horas_repetidas} de las 53 filas comparten destino y hora (${R.horas_repetidas} horas). En ${dist.length} de esas horas las empresas publicadas son distintas (${R.filas_confirmadas_empresas_distintas} filas); solo ${dup.map(r => r.destino + " " + r.hora).join(", ")} parece un duplicado.`,
      `Con una salida por empresa publicada: ${L[3].sal} salidas y un pico de ${L[3].pico} buses para 12 andenes. Hay cola en un día normal (${nf1.format(L[3].bm)} bus-min).`,
      `El extremo de «todo duplicado» (pico de ${L[2].pico}, sin cola) queda descartado por los propios horarios con empresa.`,
      "Caza y Pesca no entra al óptimo en ninguna de las cuatro lecturas."])}</div>
    <div class="card conc"><h3>Qué significa</h3><p><b>Robusto:</b> no mandar pasajeros a Caza y Pesca; en la punta hay más buses que andenes y el despacho por turnos hace falta. <b>Sensible:</b> el tamaño del ahorro (Bs ${M6(L[3].ahorro)} a ${M6(L[0].ahorro)} al año) y qué grupo interdepartamental comparte la interprovincial. Falta contar una noche normal en la terminal: ¿${L[3].sal} o 53 salidas?</p></div>
  </div>` + checks(s) + `<p class="note">Óptimo con 600 corridas de Monte Carlo en las lecturas 2 a 4; la primera fila usa los resultados del documento (3.000 corridas). Espera simulada con 300 réplicas. Lecturas 2 y 3: fusionar filas repetidas; lectura 4: una salida por empresa distinta publicada a esa hora, y una por cada hora que solo publica 12Go.</p>`;
}

function renderRefs() {
  return `
  <div class="tbl"><table class="stack"><thead><tr><th>Referencia</th><th>Qué podemos aplicar en Sucre</th><th>Qué condición hace falta</th><th>Estado de la fuente</th></tr></thead>
  <tbody>${DOC.ciudades.map(r => `<tr><td><b>${r[0]}</b></td><td>${r[1]}</td><td>${r[2]}</td><td>${stTag(r[3])}${r[4]}</td></tr>`).join("")}</tbody></table></div>
  <div class="card"><h3>Regla para la defensa</h3><p>Solo citamos en voz alta lo que tenga su enlace o su copia en la carpeta del trabajo. Lo marcado «por verificar» se presenta como idea, no como dato.</p></div>`;
}

function renderPlataformas() {
  return `
  <div class="sheet">
    <div class="card"><h3>Tickets Bolivia</h3><p>${stTag("v")}Su FAQ distingue la confirmación del pago de la confirmación del viaje e indica presentar el boleto impreso en ventanilla para el check-in. Los cambios dependen de la disponibilidad del operador. <a href="https://www.ticketsbolivia.com.bo/preguntas-frecuentes.php" target="_blank" rel="noopener">Preguntas frecuentes de Tickets Bolivia</a>.</p></div>
    <div class="card"><h3>12Go</h3><p>${stTag("v")}Lista el Trans Azul de las 21:00 a Oruro como <i>sleeper</i> (cama), con llegada a las 05:00. ${stTag("p")}Que Tickets Bolivia lo describa como semicama no se pudo ver: la categoría real se confirma con el operador.</p></div>
    <div class="card"><h3>Busbud</h3><p>${stTag("v")}Sucre–Oruro: primera y última salida a las 21:00, duración media de 8 h. Sirve para contrastar la oferta publicada, no para medir cobertura: hay que cotejarla con las ventanillas y el despacho.</p></div>
    <div class="card conc" style="--c:var(--p4)"><h3>Qué cambia en nuestro modelo</h3><p>Una salida se identifica por <b>operador, servicio, fecha y origen</b>, y se verifica con el despacho. Con el operador se resuelve: las dos filas de las 21:00 a Oruro son Trans Azul y Flota Challapata, y Tupiza 19:30 es la misma empresa publicada dos veces.</p></div>
  </div>`;
}

function renderRutastar() {
  return `
  <div class="sheet">
    <div class="card"><h3>Qué puede hacer RutaStar</h3>${list(["Ser el primer operador integrado al piloto: hoy registra encomiendas y su expansión prevista es la venta de pasajes. Con ese módulo, la venta llega a la plataforma sin adaptador.", "Que la ventanilla y el canal digital consulten el mismo inventario de asientos del operador.", "Que un cambio de bus, sede u horario llegue al pasajero y a las dos terminales desde el mismo registro del viaje. Cada terminal sigue asignando sus andenes."])}</div>
    <div class="card"><h3>Qué decisión desencadena la información</h3>${list(["Cambia la hora de llegada → el destino confirma otro andén o comunica la espera prevista.", "El operador revisa la siguiente salida del vehículo: otro bus o aviso.", "El pasajero recibe la actualización por el canal que usa."])}</div>
    <div class="card check wide"><h3>Revisión</h3><ul>
      <li>${stTag("v")}En su rendición inicial de 2023, la ATT propuso manifiestos digitales de salida con QR y presentó un modelo de registro de salida y arribo. La implementación en el corredor queda por verificar. <a href="https://www.att.gob.bo/sites/default/files/2025-09/Informe%20Rendicio%CC%81n%20Pu%CC%81blica%20Inicial%202023%20-%20ATT%20.pdf#page=21" target="_blank" rel="noopener">Informe de la ATT, página 21</a>.</li>
      <li>${stTag("n")}RutaStar ya registra despachos y recepciones de encomiendas en las dos puntas, en varias rutas del país, y sigue sumando empresas. Con permiso de la empresa y en forma agregada, esas horas medirían la duración real del viaje, el primer parámetro de este modelo.</li>
      <li>${stTag("v")}RutaStar es software de un integrante del equipo; el documento lo declara y lo usa solo como ejemplo de arquitectura.</li></ul></div>
  </div>`;
}

function renderPlan() {
  return `
  <div class="sheet">
    <div class="card"><h3>1. AS-IS de ida y vuelta</h3><p>Seguir al pasajero y al mismo vehículo en Sucre–La Paz (el corredor que más pesa) y Sucre–Potosí (rotación), empezando por las rutas donde RutaStar ya registra las dos puntas. Registrar, con el operador: salida, paso por control, llegada a la terminal, inicio y fin de la descarga, entrega de equipaje, conexión del pasajero y bus listo para el siguiente servicio.</p></div>
    <div class="card"><h3>2. BPMN de colaboración</h3><p>Pools para operador, terminal de origen, terminal de destino y pasajero. Modelar la excepción: el bus salió a tiempo, se atrasó en carretera y perdió su ventana de recepción. El diagrama muestra quién decide (destino), quién reasigna (destino), quién avisa (plataforma y operador) y quién revisa la siguiente salida (operador).</p></div>
    <div class="card"><h3>3. Comparar las tres políticas</h3><p>Hoy, solo en Sucre y entre terminales, con los indicadores del Monte Carlo: espera fuera de andén en las dos puntas, desembarques en la calle, conexiones perdidas con y sin aviso, siguientes salidas atrasadas y discrepancias entre venta y embarque.</p></div>
    <div class="card conc" style="--c:var(--p4)"><h3>Antes de todo: el campo</h3><p>Ya cruzamos los horarios con la empresa: el pico está entre 15 y 17. Falta contar en la terminal las salidas de una noche normal (¿49 o 53?) y medir la permanencia real en el andén. Ese dato fija el tamaño del beneficio, entre Bs 3,5 y 5,6 M al año.</p></div>
  </div>
  <div class="card"><h3>Con qué se conecta en la materia</h3><p>La revisión fundamental cambia dónde empieza y termina el proceso: ya no en el andén de salida, sino en el bus listo para el siguiente viaje. El rediseño cambia quién decide cuando el viaje se desvía. Y la mejora de desempeño se comprueba en resultados para el pasajero y en la continuidad de la operación, no en un indicador local.</p></div>`;
}

const QA = [
  ["¿De dónde salen los 12 andenes?", "Es un dato reportado de la operación, no publicado. El trabajo de campo de F0 lo confirma; el modelo lo usa fijo y por eso lo declaramos «reportado».", "La punta nocturna: 17 buses para 12 andenes"],
  ["¿Y si las 53 salidas tienen duplicados?", "Lo contrastamos con los horarios que traen la empresa: la mayoría de las repetidas son empresas distintas y solo Tupiza 19:30 parece un duplicado. Con una salida por empresa hay 49 salidas y un pico de 15 para 12 andenes; el ahorro baja de Bs 5,6 M a 3,5 M al año. Caza y Pesca no conviene en ninguna de las cuatro lecturas.", "Antes de defender el pico: las salidas repetidas"],
  ["¿Por qué eligieron La Paz, Potosí y Oruro?", "Por mecanismo, no por costumbre. La Paz pone 6 de los 17 buses del pico de Sucre y sus buses llegan juntos. Potosí es el único corredor donde el bus podría volver en el día (vueltas a las 12:30 y a las 13:00); si es el mismo bus se verifica con la matrícula. Oruro no pesa en la punta. Y para medir no hace falta elegir corredor: RutaStar ya registra las dos puntas en varias rutas del país y está creciendo.", "Diez rutas, no una: cómo elegimos los casos"],
  ["Si el despacho corre salidas, ¿no perjudica a quien llega?", "Lo medimos. En Todos Santos la propuesta corre una de cada cuatro salidas, casi todas hacia más tarde (unos 20 min), y ninguna llega antes de las 05:00 por su culpa. Esos minutos caen sobre todo en La Paz, Villazón y Oruro: por eso el convenio de turnos incluye al destino.", "Nuestro despacho, visto desde el destino"],
  ["¿Por qué no usar la terminal nueva, si ya costó Bs 174 M?", "Porque es costo hundido: se gastó decida lo que se decida. Lo que se compara es lo que falta gastar (Bs 44 a 56 M en accesos) y lo que cuesta a los pasajeros: el 86 % de la ciudad quedaría más lejos. La obra no se abandona: es reserva activa con disparadores.", "8.492 configuraciones: gana el complejo noreste"],
  ["¿No eligieron los supuestos para que gane su propuesta?", "Los 32 supuestos varían a la vez en 3.000 corridas; cada uno se llevó a su extremo a favor de Caza y Pesca, y el gemelo digital deja mover varios en vivo.", "Ningún supuesto aislado salva el traslado"],
  ["¿Mejorar Sucre no traslada la cola a la otra ciudad?", "Un poco, en temporada alta: los buses salen puntuales y llegan más juntos. Es chico frente a lo que se gana en Sucre, y la coordinación entre terminales lo revierte: en La Paz la espera en destino baja de 964 a 244 bus-min por noche si el destino presta dos andenes que a esa hora están vacíos. La capacidad del destino es un supuesto.", "2.000 noches: ¿la mejora de Sucre traslada la cola?"],
  ["¿Qué pasa si la Federación no comparte sus andenes?", "En un día normal la departamental con despacho funciona sola (alternativa A). El complejo hace falta para la temporada alta; por eso la Federación recibe compensación y un lugar en la Mesa.", "Transición por disparadores"],
  ["¿RutaStar no es un conflicto de interés?", "Es software del autor y el documento lo declara. Se usa como ejemplo de que la integración por API es posible con sistemas que ya existen en Sucre; sus datos solo con permiso de la empresa y agregados.", "RutaStar y el registro del viaje"],
  ["¿Qué falta para que esto sea más que un modelo?", "El trabajo de campo: salidas reales con su operador, permanencia en el andén, andenes de la interprovincial y, para la extensión, horas reales de llegada y descarga en La Paz, Potosí y Oruro.", "Cómo llevarlo al trabajo"]
];
function renderQa() {
  return QA.map(([q, a, t], i) => `<details class="qa"${i < 2 ? " open" : ""}><summary>${q}</summary><div><p style="margin:0">${a}</p><button class="btn go" data-go="${esc(t)}">Ir al paso «${esc(t)}» →</button></div></details>`).join("");
}

function renderClose() {
  const concl = [
    ["p1", "Diagnóstico", "El problema es de coordinación, no de infraestructura: 12 de 26 dependencias sin canal formal y el 90 % de los reclamos de proceso e información."],
    ["p2", "Procesos", "Nadie responde por la información, los andenes, las contingencias ni los indicadores; el despacho por turnos saca a los buses de la calle."],
    ["p3", "Solución", "Una terminal en tres edificios: no mudar pasajeros a Caza y Pesca resiste todas las pruebas; la obra queda como reserva activa con disparadores."],
    ["p4", "Viaje completo", "La punta de Sucre se decide en parte en el destino: cada salida que se corre aquí llega corrida allá. En un día normal el riesgo en destino es la conexión del pasajero; en temporada alta, coordinar con La Paz, el corredor que más pesa, es parte de la propuesta."],
    ["p4", "Nuestros datos", "Con la empresa de cada horario, el pico es de 15 buses para 12 andenes y el ahorro de Bs 3,5 M al año: menor que el del documento, con la misma conclusión."]
  ];
  return `
  <div class="sheet">${concl.map(([p, h, t]) => `<div class="card conc" style="--c:${color(p)}"><h3>${h}</h3><p>${t}</p></div>`).join("")}
    <div class="card"><h3>Límites</h3>${list([
      "Fuentes secundarias hasta el 30-11-2026; los procesos AS-IS se validan en campo (Anexo A).",
      "La cantidad exacta de salidas (49 o 53) se confirma contando una noche en la terminal; Yacuiba no tiene horario publicado.",
      "El modelo del viaje completo es didáctico: son datos las salidas, las duraciones y las vueltas publicadas; la capacidad del destino, la conexión y los atrasos son supuestos.",
      "Varias referencias externas (Medellín, La Paz, ATT) no se pudieron verificar y no se citan como dato.",
      "No hay población por distrito del Censo 2024: se usan metros de calle como aproximación."])}</div>
  </div>`;
}

const RENDER = { cover: renderCover, method: renderMethod, inventory: renderInventory, umbrales: renderUmbrales, scope: renderScope,
  question: renderQuestion, lab: renderLab, mc: renderMc, csv: renderCsv, rutas: renderRutas, importada: renderImportada, despacho: renderDespacho, cyp: renderCyp, tabla: renderTabla, refs: renderRefs, plataformas: renderPlataformas,
  rutastar: renderRutastar, plan: renderPlan, qa: renderQa, close: renderClose };

function checks(s) {
  if (!s.check) return "";
  return `<div class="card check"><h3>Revisión</h3><ul>${s.check.map(([k, t]) => `<li>${stTag(k)}${t}</li>`).join("")}</ul></div>`;
}
function sheet(s) {
  if (!s.did && !s.shows && !s.means) return "";
  return `<div class="sheet">
    ${s.did ? `<div class="card"><h3>Qué se hizo</h3>${list(s.did)}</div>` : ""}
    ${s.shows ? `<div class="card"><h3>Qué muestra</h3>${list(s.shows)}</div>` : ""}
    ${s.means ? `<div class="card wide"><h3>Qué significa</h3><p>${s.means}</p></div>` : ""}
  </div>`;
}
function renderShots(s) {
  if (!s.imgs || !s.imgs.length) return "";
  const im = s.imgs[imgIdx];
  const thumbs = s.imgs.length > 1 ? `<div class="thumbs" role="group" aria-label="Figuras de este paso">${s.imgs.map((x, k) =>
    `<button data-k="${k}" aria-pressed="${k === imgIdx}"><img src="${IMG(x.f)}" alt="" loading="lazy"><span>${k + 1}. ${esc(x.cap)}</span></button>`).join("")}</div>` : "";
  return `<div class="viewer">
    <div class="shot" id="shot" tabindex="0" role="button" aria-label="Ampliar figura"><img src="${IMG(im.f)}" alt="${esc(im.cap)}"><span class="zoom">Ampliar ⤢</span></div>
    <p class="caption">${imgIdx + 1} de ${s.imgs.length} · ${esc(im.cap)}</p>${thumbs}</div>`;
}

/* ---------- escenario ---------- */
function render() {
  if (ro) { ro.disconnect(); ro = null; }
  const s = STEPS[cur];
  document.documentElement.style.setProperty("--c", color(s.part));
  stage.style.setProperty("--c", color(s.part));
  let body;
  if (s.kind === "scope" || s.kind === "csv") body = RENDER[s.kind](s);
  else if (s.kind) body = RENDER[s.kind](s) + sheet(s) + (["question", "rutas", "importada", "despacho", "cyp"].includes(s.kind) ? checks(s) : "");
  else body = renderShots(s) + sheet(s) + checks(s);
  if (s.kind === "scope") body += checks(s);
  stage.innerHTML = `
    <div class="head">
      <div class="eyebrow"><span>Paso ${cur + 1} de ${STEPS.length}</span><span>${esc(PARTS[s.part].name)}</span></div>
      <h2>${esc(s.title)}</h2>
      <p class="q">${s.q}</p>
    </div>
    ${body}
    ${s.conc ? `<div class="card conc"><h3>Respuesta a la pregunta</h3><p>${s.conc}</p></div>` : ""}
    ${s.link ? `<p style="margin:0"><a class="btn" href="${s.link[1]}" target="_blank" rel="noopener">${s.link[0]} ↗</a></p>` : ""}
    <div class="card say"><h3>Para decir al exponer</h3><p>${esc(s.say)}</p></div>
    <div class="pager">
      <button class="btn" id="prevBtn" ${cur === 0 ? "disabled" : ""}>← ${cur > 0 ? esc(STEPS[cur - 1].title) : "Anterior"}</button>
      <span class="hint">Teclas <kbd>←</kbd> <kbd>→</kbd> pasos · <kbd>Z</kbd> ampliar</span>
      <button class="btn primary" id="nextBtn" ${cur === STEPS.length - 1 ? "disabled" : ""}>${cur < STEPS.length - 1 ? esc(STEPS[cur + 1].title) : "Fin"} →</button>
    </div>`;
  if (s.kind === "lab") bindLab();
  if (s.kind === "mc") { updateMc(); $("#mcC").addEventListener("change", e => { mcCase = e.target.value + "_" + mcCase.split("_")[1]; updateMc(); }); }
  if (s.kind === "despacho") updateDespacho();
  if (s.kind === "importada") { drawScatter(); ro = new ResizeObserver(() => drawScatter()); ro.observe($("#sc")); }
  seen.add(cur);
  toc.querySelectorAll("button[data-i]").forEach(b => { b.setAttribute("aria-current", +b.dataset.i === cur); b.classList.toggle("seen", seen.has(+b.dataset.i) && +b.dataset.i !== cur); });
  const active = toc.querySelector(`button[data-i="${cur}"]`);
  if (active) active.scrollIntoView({ block: "nearest" });
  $("#prog").style.width = ((cur + 1) / STEPS.length * 100) + "%";
  $("#count").textContent = `${String(cur + 1).padStart(2, "0")} / ${STEPS.length}`;
}

function go(i, keepImg) {
  cur = Math.max(0, Math.min(STEPS.length - 1, i));
  if (!keepImg) imgIdx = 0;
  const h = "#paso-" + (cur + 1);
  if (location.hash !== h) history.replaceState(null, "", h);
  render();
  window.scrollTo({ top: 0 });
}

stage.addEventListener("click", e => {
  if (e.target.closest("#prevBtn")) return go(cur - 1);
  if (e.target.closest("#nextBtn")) return go(cur + 1);
  const t = e.target.closest(".thumbs button[data-k]");
  if (t) { imgIdx = +t.dataset.k; render(); return; }
  if (e.target.closest("#shot")) return openLb();
  const lc = e.target.closest("[data-lab-c]");
  if (lc) { lab.c = lc.dataset.labC; render(); return; }
  const la = e.target.closest("[data-lab-a]");
  if (la) { lab.alta = la.dataset.labA === "1"; render(); return; }
  const ld = e.target.closest("[data-lab-d]");
  if (ld) { lab.d = +ld.dataset.labD; $("#labD").value = lab.d; updateLab(); return; }
  const ma = e.target.closest("[data-mc-a]");
  if (ma) { mcCase = mcCase.split("_")[0] + "_" + ma.dataset.mcA; updateMc(); return; }
  const dp = e.target.closest("[data-desp]");
  if (dp) { despCase = dp.dataset.desp; updateDespacho(); return; }
  const j = e.target.closest("[data-go]");
  if (j) { const k = idxOf(j.dataset.go); if (k >= 0) go(k); }
});
stage.addEventListener("keydown", e => {
  if ((e.key === "Enter" || e.key === " ") && e.target.id === "shot") { e.preventDefault(); openLb(); }
});

/* ---------- visor ampliado ---------- */
const lb = $("#lb"), lbImg = $("#lbImg"), lbBody = $("#lbBody");
function lbShow() {
  const s = STEPS[cur], im = s.imgs[imgIdx];
  lbImg.src = IMG(im.f); lbImg.alt = im.cap;
  $("#lbTitle").textContent = `${imgIdx + 1}/${s.imgs.length} · ${im.cap}`;
  $("#lbPrev").disabled = imgIdx === 0; $("#lbNext").disabled = imgIdx === s.imgs.length - 1;
}
function openLb() { if (!STEPS[cur].imgs) return; lbBody.classList.remove("full"); $("#lbZoom").textContent = "Tamaño real"; lb.hidden = false; lbShow(); $("#lbClose").focus(); }
function closeLb() { lb.hidden = true; render(); const sh = $("#shot"); if (sh) sh.focus(); }
function toggleZoom() { const f = lbBody.classList.toggle("full"); $("#lbZoom").textContent = f ? "Ajustar a pantalla" : "Tamaño real"; }
$("#lbClose").onclick = closeLb;
$("#lbZoom").onclick = toggleZoom;
lbImg.onclick = toggleZoom;
$("#lbPrev").onclick = () => { if (imgIdx > 0) { imgIdx--; lbShow(); } };
$("#lbNext").onclick = () => { if (imgIdx < STEPS[cur].imgs.length - 1) { imgIdx++; lbShow(); } };
lb.addEventListener("click", e => { if (e.target === lbBody) closeLb(); });

document.addEventListener("keydown", e => {
  if (e.target.matches && e.target.matches("input, select, textarea")) return;
  if (!lb.hidden) {
    if (e.key === "Escape") closeLb();
    else if (e.key === "ArrowRight") $("#lbNext").click();
    else if (e.key === "ArrowLeft") $("#lbPrev").click();
    return;
  }
  if (e.key === "ArrowRight") { e.preventDefault(); go(cur + 1); }
  else if (e.key === "ArrowLeft") { e.preventDefault(); go(cur - 1); }
  else if (e.key === "z" || e.key === "Z") openLb();
  else if (e.key === "Escape") document.body.classList.remove("menu");
});

$("#menuBtn").onclick = () => document.body.classList.toggle("menu");
$("#presentBtn").onclick = e => {
  const on = document.body.classList.toggle("present");
  e.currentTarget.setAttribute("aria-pressed", on);
  e.currentTarget.textContent = on ? "Mostrar índice" : "Modo exposición";
};

/* ---------- cronómetro ---------- */
let t0 = null, acum = 0, tick = null;
const showClock = () => { const s = Math.floor((acum + (t0 ? Date.now() - t0 : 0)) / 1000); $("#clock").textContent = String(Math.floor(s / 60)).padStart(2, "0") + ":" + String(s % 60).padStart(2, "0"); };
$("#clockBtn").onclick = e => {
  if (t0) { acum += Date.now() - t0; t0 = null; clearInterval(tick); }
  else { t0 = Date.now(); tick = setInterval(showClock, 500); }
  e.currentTarget.setAttribute("aria-pressed", !!t0);
  showClock();
};
$("#clockReset").onclick = () => { acum = 0; if (t0) t0 = Date.now(); showClock(); };

function fromHash() { const m = /^#paso-(\d+)$/.exec(location.hash); return m ? +m[1] - 1 : 0; }
window.addEventListener("hashchange", () => { const k = fromHash(); if (k !== cur) go(k); });
buildToc();
go(fromHash());
}
