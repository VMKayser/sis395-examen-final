// Modelo de máxima eficiencia y despacho de andenes, portado de modelo/optimizar.py y simular_andenes.py.
// Se usa en el gemelo digital (index.html) y se prueba con: node prueba_modelo.js
const TERM = ["DEP", "INT", "NUE"];
const GR = ["ID-Sur", "ID-La Paz", "ID-Norte", "IP-Este", "IP-Sur", "IP-Norte", "IP-Noroeste"];
const REP_IP = [0.55, 0.20, 0.15, 0.10];
const SAL_DE = [{ S: 1 }, null, { N: 1 }, { SE: 1 }, { S: 1 }, { N: 1 }, { NO: 1 }];
const ESC = {
  "Hoy": [["DEP", "DEP", "DEP", "INT", "INT", "INT", "INT"], 0, 0],
  "A Continuidad + despacho": [["DEP", "DEP", "DEP", "INT", "INT", "INT", "INT"], 1, 0],
  "D Propuesta": [["DEP", "DEP", "INT", "DEP", "DEP", "INT", "DEP"], 1, 0],
  "B1 Interdep. a Caza y Pesca": [["NUE", "NUE", "NUE", "INT", "INT", "INT", "INT"], 1, 0],
  "B2 Interprov. a Caza y Pesca": [["DEP", "DEP", "DEP", "NUE", "NUE", "NUE", "NUE"], 1, 0],
  "C1 Corredores": [["NUE", "NUE", "DEP", "NUE", "NUE", "INT", "INT"], 1, 0],
  "C2 Corredores + vía sur": [["NUE", "NUE", "DEP", "NUE", "NUE", "INT", "INT"], 1, 1],
};

function crf(r, n) { return r * (1 + r) ** n / ((1 + r) ** n - 1); }

function picoAndenes(D, mask, perm) {
  let t = [];
  ["ID-Sur", "ID-La Paz", "ID-Norte"].forEach((g, i) => { if (mask >> i & 1) t = t.concat(D.horas[g]); });
  if (!t.length) return 0;
  const ini = t.map(x => x - perm);
  let m = 0;
  for (const x of ini) { let c = 0; for (let k = 0; k < t.length; k++) if (ini[k] <= x && x < t[k]) c++; if (c > m) m = c; }
  return m;
}

// p: objeto {nombre: valor}; devuelve evaluador de una configuración (asig = índices 0..2, desp, via)
function preparar(D, p) {
  const salID = ["ID-Sur", "ID-La Paz", "ID-Norte"].map(g => D.horas[g].length * p.factor_salidas_id);
  const sal = salID.concat(REP_IP.map(r => p.salidas_ip * r));
  const pax = sal.map((s, i) => 2 * s * p.asientos * (i < 3 ? p.ocup_id : p.ocup_ip));
  const w = D.dist.w, W = w.reduce((a, b) => a + b, 0);
  const accKm = TERM.map(t => D.dist.pax[t].reduce((a, d, i) => a + d * w[i], 0) / W);
  const cAcc = accKm.map(k => p.vot * (p.espera_acceso + p.desvio_micro * k / p.v_micro * 60) / 60 + p.pasaje_micro);
  const salDe = SAL_DE.slice(); salDe[1] = { S: 1 - p.s_ravelo, NO: p.s_ravelo };
  const km = [0, 1].map(v => salDe.map(mix => TERM.map(t => {
    let k = 0;
    for (const [e, s] of Object.entries(mix)) {
      let d = D.dist.bus[t][e];
      if (v && t === "NUE" && e === "S") d = Math.min(d, D.dist.recta.NUE.S * p.factor_via);
      k += s * d;
    }
    return k;
  })));
  const cBus = p.diesel * p.consumo_bus * p.otros_bus;
  const t2t = TERM.map(a => TERM.map(b => D.dist.t2t[a][b]));
  const sumID = salID.reduce((a, b) => a + b, 0), sid = salID.map(s => s / sumID);
  const k20 = crf(p.tasa, 20), k5 = crf(p.tasa, 5);
  const picos = [...Array(8).keys()].map(m => picoAndenes(D, m, p.perm_id));
  const cap = [p.andenes_dep, p.andenes_int, p.andenes_nue];
  return function (asig, desp, via) {
    let acceso = 0, buskm = 0;
    for (let g = 0; g < 7; g++) { acceso += pax[g] * cAcc[asig[g]]; buskm += 2 * sal[g] * km[via][g][asig[g]]; }
    const operacion = buskm * cBus, externalidad = buskm * p.externalidad;
    const pen = desp ? p.penal_transb_sis : p.penal_transb;
    let transb = 0;
    for (let i = 0; i < 7; i++) for (let j = 0; j < 3; j++) {
      if (i === j) continue;
      const dkm = t2t[asig[i]][asig[j]];
      if (dkm > 0) transb += pax[i] * (i >= 3 ? p.transb_ip_id : p.transb_id_id) * sid[j] * (p.vot * (pen + p.desvio_micro * dkm / p.v_micro * 60) / 60 + p.pasaje_micro);
    }
    const ab = [0, 1, 2].map(t => asig.includes(t));
    let fijos = (ab[0] ? p.opex_dep : 0) + (ab[1] ? p.opex_int : 0);
    fijos += ab[2] ? (p.capex_accesos + p.capex_equip) * k20 / 365 + p.opex_nue : p.ocio_nue;
    fijos += via * p.capex_via_sur * k20 / 365;
    const sistema = desp * (p.capex_sistema * k5 / 365 + p.opex_sistema);
    let exceso = 0;
    for (let t = 0; t < 3; t++) {
      let m = 0; for (let g = 0; g < 3; g++) if (asig[g] === t) m |= 1 << g;
      const reqId = picos[m] * p.factor_salidas_id;
      let reqIp = 0; for (let g = 3; g < 7; g++) if (asig[g] === t) reqIp += sal[g] * p.pico_ip * p.perm_ip / 60;
      const req = (reqId + p.solape * reqIp) * (desp ? p.red_despacho : 1);
      exceso += Math.max(0, req - cap[t]);
    }
    const andenes = exceso * p.penal_anden;
    const comp = { acceso, operacion, externalidad, transbordos: transb, fijos, sistema, andenes };
    return { total: Object.values(comp).reduce((a, b) => a + b, 0), comp, exceso };
  };
}

// Todas las configuraciones: 3^7 asignaciones x despacho x vía (vía solo si se usa Caza y Pesca) = 8.492
function optimizar(D, p) {
  const ev = preparar(D, p);
  let mejor = null, mejorNue = null, n = 0;
  const asig = new Array(7).fill(0);
  for (let code = 0; code < 2187; code++) {
    let c = code; for (let g = 0; g < 7; g++) { asig[g] = c % 3; c = Math.floor(c / 3); }
    const usaNue = asig.includes(2);
    for (const desp of [0, 1]) for (const via of (usaNue ? [0, 1] : [0])) {
      const r = ev(asig, desp, via); n++;
      if (!mejor || r.total < mejor.total) mejor = { ...r, asig: asig.slice(), desp, via };
      if (usaNue && (!mejorNue || r.total < mejorNue.total)) mejorNue = { ...r, asig: asig.slice(), desp, via };
    }
  }
  const esc = {};
  for (const [k, [a, d, v]] of Object.entries(ESC)) esc[k] = ev(a.map(t => TERM.indexOf(t)), d, v);
  return { mejor, mejorNue, esc, n };
}

// Despacho de andenes: turnos con corrimiento mínimo (simular_andenes.turnos)
function turnos(salidas, andenes, perm = 25, paso = 5, maxCorr = 30) {
  const ocup = new Int16Array(24 * 60 + 180);
  const opciones = []; for (let c = -maxCorr; c <= maxCorr; c += paso) opciones.push(c);
  opciones.sort((a, b) => Math.abs(a) - Math.abs(b) || a - b);
  const res = [];
  for (const t of salidas.slice().sort((a, b) => a - b)) {
    let ok = false;
    for (const c of opciones) {
      const a = t + c - perm, b = t + c;
      if (a < 0) continue;
      let mx = 0; for (let x = a; x < b; x++) if (ocup[x] > mx) mx = ocup[x];
      if (mx < andenes) { for (let x = a; x < b; x++) ocup[x]++; res.push({ t, c, ok: true }); ok = true; break; }
    }
    if (!ok) res.push({ t, c: 0, ok: false });
  }
  return res;
}

if (typeof module !== "undefined") module.exports = { preparar, optimizar, turnos, ESC, TERM, GR };
