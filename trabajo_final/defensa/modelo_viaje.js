/* Modelo del viaje completo: copia exacta de modelo/viaje_completo.py (mismo generador, mismos supuestos).
   Se comprueba con: node comprobar.js  (compara contra resultados/viaje_completo.json). */
(function (raiz) {
  "use strict";
  const hm = s => +s.slice(0, 2) * 60 + +s.slice(3);
  const P = {
    descarga: [12, 20, 30], calle_min: 10, margen_conexion: 15, pax_conexion: 4,
    deteccion: 0.8, bus_reserva: 0.5, atraso_salida_alta: [0.21, [5, 10, 35]]
  };
  const OTRAS_ORURO = [240, 255, 270, 280, 290, 310, 320, 335, 345, 360, 360, 375, 390, 405, 420];
  /* Corredores elegidos por criterio (modelo/red_destinos.py). Datos: salidas, duración y vuelta (Tickets Bolivia). */
  const COR = {
    lapaz: { nombre: "Sucre–La Paz", larga: true, semilla: 211, salidas: ["20:00", "20:00", "20:00", "20:00", "19:00", "19:30", "19:30"],
             dur: 660, K: 4, R: 2, conexion: "08:00", regreso: "18:45", prep: [60, 90, 150], otras: OTRAS_ORURO.map(t => t + 90) },
    potosi: { nombre: "Sucre–Potosí", larga: false, semilla: 101, salidas: ["07:00", "07:00"],
              dur: 240, K: 4, R: 0, conexion: null, regreso: "12:30", prep: [15, 25, 40], otras: [620, 645, 670, 690, 715, 740] },
    oruro: { nombre: "Sucre–Oruro", larga: true, semilla: 0, salidas: ["21:00", "21:00", "21:30"],
             dur: 480, K: 4, R: 2, conexion: "06:30", regreso: "21:30", prep: [60, 90, 150], otras: OTRAS_ORURO }
  };
  /* Los otros seis corredores nocturnos los genera viaje_completo.py con reglas comunes y llegan en datos_red.js. */
  const EXTRA = (raiz.RED && raiz.RED.cor) || {};
  for (const k in EXTRA) if (!COR[k]) COR[k] = EXTRA[k];
  const REPS = 2000, SEMILLA = 20261202;

  class Rng {
    constructor(s) { this.s = s % 2147483647 || 1; }
    u() { this.s = this.s * 16807 % 2147483647; return (this.s - 1) / 2147483646; }
    tri(a, m, b) {
      const u = this.u(), f = (m - a) / (b - a);
      return u < f ? a + Math.sqrt(u * (b - a) * (m - a)) : b - Math.sqrt((1 - u) * (b - a) * (b - m));
    }
  }

  function atrasoRuta(r, larga) {
    const u = r.u();
    if (larga) return u < 0.80 ? r.tri(-10, 0, 15) : u < 0.95 ? r.tri(15, 35, 90) : r.tri(90, 150, 300);
    return u < 0.85 ? r.tri(-5, 0, 10) : u < 0.97 ? r.tri(10, 25, 60) : r.tri(60, 120, 240);
  }

  function cola(lls, k, rx) {
    const libres = new Array(k + rx).fill(0);
    const orden = lls.slice().sort((a, b) => a.t - b.t);
    for (const b of orden) {
      const n = b.red ? k + rx : k;
      let j = 0;
      for (let i = 1; i < n; i++) if (libres[i] < libres[j]) j = i;
      b.ini = Math.max(b.t, libres[j]);
      b.espera = b.ini - b.t;
      b.fin = b.ini + b.d;
      b.j = j;
      libres[j] = b.fin;
    }
    return lls;
  }

  function corredor(c, alta) {
    const X = COR[c];
    let sal = X.salidas.map(hm);
    let otras = X.otras.slice(), durs = X.durs ? X.durs.slice() : sal.map(() => X.dur);
    if (alta) { sal = sal.concat(sal); durs = durs.concat(durs); otras = otras.concat(otras.map(t => t + 7)).sort((a, b) => a - b); }
    return { X, larga: X.larga, sal, durs, otras, dur: X.dur, k: X.K, rx: X.R };
  }

  function noche(r, pol, alta, c) {
    const C = corredor(c, alta);
    const [pAtr, triAtr] = P.atraso_salida_alta;
    const lls = [];
    C.sal.forEach((s, i) => {
      let atrSal = 0;
      if (alta && pol === "HOY" && r.u() < pAtr) atrSal = r.tri(...triAtr);
      const atrRuta = atrasoRuta(r, C.larga);
      const detect = r.u() < P.deteccion;
      const prog = s + C.durs[i] - (C.larga ? 1440 : 0);
      lls.push({ sucre: true, prog, t: prog + atrSal + atrRuta, d: r.tri(...P.descarga), red: pol === "RED", detect });
    });
    for (const t of C.otras) {
      const tt = t + atrasoRuta(r, true);
      lls.push({ sucre: false, prog: t, t: tt, d: r.tri(...P.descarga), red: false, detect: false });
    }
    cola(lls, C.k, pol === "RED" ? C.rx : 0);
    const m = { espera_destino: 0, espera_destino_sucre: 0, calle: 0, conex_sin_aviso: 0, conex_con_aviso: 0,
                siguiente_atrasada: 0, siguiente_atraso_min: 0, avisados_siguiente: 0 };
    for (const b of lls) {
      m.espera_destino += b.espera;
      m.calle += b.espera > P.calle_min ? 1 : 0;
      if (!b.sucre) continue;
      m.espera_destino_sucre += b.espera;
      if (C.X.conexion && b.fin > hm(C.X.conexion) - P.margen_conexion) {
        if (pol === "RED" && b.detect) m.conex_con_aviso += P.pax_conexion; else m.conex_sin_aviso += P.pax_conexion;
      }
      const disp = b.fin + r.tri(...C.X.prep), sig = hm(C.X.regreso);
      let atr = Math.max(0, disp - sig);
      if (atr > 15 && pol === "RED" && b.detect && r.u() < P.bus_reserva) atr = 0;
      if (atr > 15) { m.siguiente_atrasada += 1; m.siguiente_atraso_min += atr; if (pol === "RED" && b.detect) m.avisados_siguiente += 1; }
    }
    m.buses_sucre = C.sal.length;
    return m;
  }

  function resumen(c, alta, reps = REPS) {
    const out = {};
    for (const pol of ["HOY", "LOCAL", "RED"]) {
      const r = new Rng(SEMILLA + (alta ? 17 : 0) + COR[c].semilla);
      let acc = null;
      for (let i = 0; i < reps; i++) {
        const m = noche(r, pol, alta, c);
        if (!acc) acc = Object.assign({}, m); else for (const k in m) acc[k] += m[k];
      }
      out[pol] = {};
      for (const k in acc) out[pol][k] = acc[k] / reps;
    }
    return out;
  }

  /* Un solo viaje, sin azar: solo se atrasa el primer bus de Sucre; descarga y preparación en su moda. */
  function viaje(c, atraso, alta, red, k) {
    const C = corredor(c, alta);
    if (k) C.k = k;
    const lls = [];
    C.sal.forEach((s, i) => {
      const prog = s + C.durs[i] - (C.larga ? 1440 : 0);
      lls.push({ sucre: true, nuestro: i === 0, prog, t: prog + (i === 0 ? atraso : 0), d: P.descarga[1], red });
    });
    C.otras.forEach(t => lls.push({ sucre: false, nuestro: false, prog: t, t, d: P.descarga[1], red: false }));
    cola(lls, C.k, red ? C.rx : 0);
    const nuestro = lls[0];
    const sig = hm(C.X.regreso);
    const disp = nuestro.fin + C.X.prep[1];
    return { C, lls, nuestro, otrosEspera: lls.filter(b => !b.nuestro).reduce((s, b) => s + b.espera, 0),
             conexionPerdida: !!C.X.conexion && nuestro.fin > hm(C.X.conexion) - P.margen_conexion,
             disponible: disp, siguiente: sig, holgura: sig - disp };
  }

  /* Salidas del CSV (datos/salidas_interdepartamentales.csv): destino, hora, fuente (1 = 12Go, 2 = las dos plataformas). */
  const SALIDAS = [
    ["Potosí","06:00",2],["Potosí","07:00",2],["Potosí","07:00",2],["Potosí","10:00",2],["Potosí","10:00",2],["Potosí","12:30",2],
    ["Potosí","13:00",2],["Potosí","16:00",2],["Potosí","17:00",2],["Potosí","17:00",2],["Potosí","18:00",2],["Potosí","18:00",2],
    ["Potosí","19:00",2],["Uyuni","20:00",1],["Uyuni","20:30",1],["Uyuni","21:00",1],["Uyuni","21:00",1],["Uyuni","21:00",1],
    ["Uyuni","22:00",1],["Tupiza","19:30",1],["Tupiza","19:30",1],["Tupiza","20:00",1],["Tupiza","20:30",1],["Villazón","20:00",1],
    ["Villazón","20:30",1],["Villazón","20:30",1],["Villazón","20:30",1],["Tarija","19:30",2],["Tarija","20:00",2],["Yacuiba","19:00",1],
    ["Oruro","21:00",2],["Oruro","21:00",2],["Oruro","21:30",2],["La Paz","19:00",2],["La Paz","19:30",2],["La Paz","19:30",2],
    ["La Paz","20:00",2],["La Paz","20:00",2],["La Paz","20:00",2],["La Paz","20:00",2],["Santa Cruz","16:00",2],["Santa Cruz","16:30",2],
    ["Santa Cruz","16:30",2],["Santa Cruz","19:00",2],["Santa Cruz","19:00",2],["Santa Cruz","19:30",2],["Santa Cruz","20:00",2],
    ["Santa Cruz","20:00",2],["Santa Cruz","20:00",2],["Cochabamba","21:00",2],["Cochabamba","21:00",2],["Cochabamba","21:00",2],
    ["Cochabamba","21:00",2]];
  function pico(horas, perm = 40) {
    const t = horas.map(hm);
    let best = 0;
    for (const x of t.map(s => s - perm)) best = Math.max(best, t.filter(a => a - perm <= x && x < a).length);
    return best;
  }

  const api = { P, COR, REPS, SEMILLA, SALIDAS, hm, pico, Rng, cola, noche, resumen, viaje };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else raiz.ViajeModelo = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
