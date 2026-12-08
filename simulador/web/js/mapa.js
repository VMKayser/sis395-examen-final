// Mapa de Sucre en canvas: calles de OpenStreetMap, terminales con sus andenes, buses en movimiento,
// pasajeros que llegan desde los barrios, salidas de carretera (con bloqueos) y zonas de la ciudad.

import { fase, puntoEn, estadoTerminales, bloqueoActivo } from "./escena.js";
import { COLOR_TERM, STATUS, T, rgba, clamp, hora, lerp } from "./util.js";

// Mapa claro: calles blancas con borde gris sobre un fondo gris claro, ríos en azul pálido.
// [capa, relleno, ancho, borde]
const ESTILO_CAPAS = [
  ["que", "rgba(37,125,224,0.16)", 0.9, null],
  ["rio", "rgba(37,125,224,0.30)", 2.0, null],
  ["loc", "#ffffff", 0.8, "rgba(17,24,39,0.10)"],
  ["ter", "#ffffff", 1.05, "rgba(17,24,39,0.13)"],
  ["sec", "#ffffff", 1.45, "rgba(17,24,39,0.17)"],
  ["pri", "#fdfaf3", 2.0, "rgba(17,24,39,0.22)"],
  ["tru", "#fbf4e4", 2.6, "rgba(120,90,30,0.30)"],
];

// Texto sobre el mapa: tinta oscura con halo blanco para leerse sobre cualquier calle.
function rotular(ctx, texto, x, y, color = T.tinta, halo = 3.5) {
  ctx.save();
  ctx.lineJoin = "round"; ctx.lineWidth = halo; ctx.strokeStyle = "rgba(255,255,255,0.92)";
  ctx.strokeText(texto, x, y);
  ctx.fillStyle = color; ctx.fillText(texto, x, y);
  ctx.restore();
}

const ENCUADRES = {
  ciudad: [-7000, -6100, 5200, 6600],
  terminales: [-300, -2000, 3100, 900],
  sur: [-2400, 1200, 3200, 6200],
};

const ESCALA_FONDO = 1.32; // mismo tamaño que #fondoMapa

// Posición de la tarjeta de cada terminal respecto de su ubicación (en píxeles de pantalla)
const POS_TARJETA = {
  DEP: (w, h) => [-w - 30, -h / 2 + 46],
  INT: (w, h) => [30, -h - 10],
  NUE: (w, h) => [30, -h / 2],
  D3: (w, h) => [-w - 30, -h / 2],
};

export class Mapa {
  constructor(canvas, fondo, eventos) {
    this.cv = canvas;
    this.ctx = canvas.getContext("2d");
    this.fondo = fondo;
    this.ctxFondo = fondo.getContext("2d");
    this.ev = eventos;
    this.dpr = Math.min(2, window.devicePixelRatio || 1);
    this.W = 1; this.H = 1;
    this.cx = 0; this.cy = 0; this.k = 0.08;
    this.t = 1140;
    this.modo = "operacion";
    this.esc = null;
    this.capas = null;
    this.cat = null;
    this.hover = null;
    this.blancos = [];
    this.vuelo = null;
    this.territorio = null;
    this.resaltar = null; // salida vial resaltada por la interfaz
    this.vistaFondo = null;
    this._instalarEntrada();
    new ResizeObserver(() => this.redimensionar()).observe(canvas.parentElement);
    this.redimensionar();
  }

  // ---------- Datos ----------
  setMapa(m) {
    this.capas = {};
    for (const [id, color, ancho, borde] of ESTILO_CAPAS) {
      const p = new Path2D();
      for (const l of m.capas[id] || []) {
        if (l.length < 4) continue;
        p.moveTo(l[0], l[1]);
        for (let i = 2; i < l.length; i += 2) p.lineTo(l[i], l[i + 1]);
      }
      this.capas[id] = { p, color, ancho, borde };
    }
    this.invalidarFondo();
  }
  setCatalogo(cat) { this.cat = cat; this.ev.redibujar(); }
  setEscena(esc) { this.esc = esc; this.ev.redibujar(); }
  setTiempo(t) { this.t = t; }
  setModo(modo) {
    if (this.modo === modo) return;
    this.modo = modo;
    this.hover = null;
    this.invalidarFondo();
  }
  setTerritorio(datos) { this.territorio = datos; this.invalidarFondo(); }
  seguirVehiculo(id) { this.seguir = id; this.ev.redibujar(); }

  invalidarFondo() {
    this.vistaFondo = null;
    this.ev.redibujar();
  }

  // ---------- Vista ----------
  redimensionar() {
    const { width, height } = this.cv.parentElement.getBoundingClientRect();
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    if (!width || !height || (width === this.W && height === this.H && dpr === this.dpr)) return;
    this.W = width; this.H = height; this.dpr = dpr;
    this.cv.width = Math.round(width * dpr); this.cv.height = Math.round(height * dpr);
    this.fondo.width = Math.round(width * dpr * ESCALA_FONDO);
    this.fondo.height = Math.round(height * dpr * ESCALA_FONDO);
    if (!this._encuadrado) { this.encuadrar("ciudad", false); this._encuadrado = true; }
    this.invalidarFondo();
  }
  aPantalla(x, y) { return [(x - this.cx) * this.k + this.W / 2, (y - this.cy) * this.k + this.H / 2]; }
  aMundo(sx, sy) { return [(sx - this.W / 2) / this.k + this.cx, (sy - this.H / 2) / this.k + this.cy]; }

  encuadrar(nombre, animado = true, margen = 40) {
    const b = Array.isArray(nombre) ? nombre : ENCUADRES[nombre] || ENCUADRES.ciudad;
    const k = Math.max(0.01, Math.min((this.W - 2 * margen) / (b[2] - b[0]), (this.H - 2 * margen) / (b[3] - b[1])));
    const destino = { cx: (b[0] + b[2]) / 2, cy: (b[1] + b[3]) / 2, k };
    if (animado) this.vuelo = { de: { cx: this.cx, cy: this.cy, k: this.k }, a: destino, t0: performance.now(), dur: 900 };
    else { this.vuelo = null; Object.assign(this, destino); }
    this.ev.redibujar();
  }
  zoom(f, sx = this.W / 2, sy = this.H / 2) {
    const [wx, wy] = this.aMundo(sx, sy);
    this.k = clamp(this.k * f, 0.02, 1.2);
    this.cx = wx - (sx - this.W / 2) / this.k;
    this.cy = wy - (sy - this.H / 2) / this.k;
    this.ev.redibujar();
  }

  _instalarEntrada() {
    const cv = this.cv;
    let arrastre = null;
    cv.addEventListener("pointerdown", (e) => {
      arrastre = { x: e.clientX, y: e.clientY, cx: this.cx, cy: this.cy, movido: false };
      cv.setPointerCapture(e.pointerId);
    });
    cv.addEventListener("pointermove", (e) => {
      if (arrastre) {
        const dx = e.clientX - arrastre.x, dy = e.clientY - arrastre.y;
        if (Math.abs(dx) + Math.abs(dy) > 3) { arrastre.movido = true; cv.classList.add("arrastrando"); }
        if (arrastre.movido) {
          this.vuelo = null;
          this.seguir = null;
          this.cx = arrastre.cx - dx / this.k; this.cy = arrastre.cy - dy / this.k;
          this.arrastrando = true;
          this.ev.redibujar();
          this._ponerHover(null, e);
          return;
        }
      }
      const r = cv.getBoundingClientRect();
      this._ponerHover(this._buscar(e.clientX - r.left, e.clientY - r.top), e);
    });
    const terminarArrastre = (e) => {
      cv.classList.remove("arrastrando");
      this.arrastrando = false;
      if (e.type === "pointerup" && arrastre && !arrastre.movido) {
        const r = cv.getBoundingClientRect();
        const b = this._buscar(e.clientX - r.left, e.clientY - r.top);
        if (b && this.ev.clic) this.ev.clic(b, e);
      }
      arrastre = null;
      this.ev.redibujar();
    };
    cv.addEventListener("pointerup", terminarArrastre);
    cv.addEventListener("pointercancel", terminarArrastre);
    cv.addEventListener("pointerleave", () => this._ponerHover(null));
    cv.addEventListener("wheel", (e) => {
      e.preventDefault();
      this.vuelo = null;
      const r = cv.getBoundingClientRect();
      clearTimeout(this.rueda);
      this.rueda = setTimeout(() => { this.rueda = null; this.ev.redibujar(); }, 120);
      this.zoom(Math.exp(-e.deltaY * 0.0015), e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });
  }
  _ponerHover(b, e) {
    const igual = (b?.id || null) === (this.hover?.id || null);
    this.hover = b;
    if (!igual) {
      this.cv.style.cursor = b?.clic ? "pointer" : "";
      this.ev.redibujar();
    }
    if (this.ev.hover) this.ev.hover(b, e, !igual);
  }
  _buscar(sx, sy) {
    // Primero los blancos puntuales (buses, salidas, pines), después las áreas (tarjetas, zonas).
    let mejor = null, dm = Infinity;
    for (const b of this.blancos) {
      if (b.rect) continue;
      const d = Math.hypot(b.x - sx, b.y - sy);
      if (d < (b.r || 10) && d < dm) { dm = d; mejor = b; }
    }
    if (mejor) return mejor;
    for (const b of this.blancos) {
      if (!b.rect) continue;
      const [x, y, w, h] = b.rect;
      if (sx >= x && sx <= x + w && sy >= y && sy <= y + h) return b;
    }
    return null;
  }

  // ---------- Dibujo ----------
  dibujar(ahora = performance.now()) {
    if (this.vuelo) {
      const v = this.vuelo, u = clamp((ahora - v.t0) / v.dur, 0, 1);
      if (u === 1) {
        Object.assign(this, v.a);
        this.vuelo = null;
      } else {
        const s = u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2;
        this.cx = lerp(v.de.cx, v.a.cx, s);
        this.cy = lerp(v.de.cy, v.a.cy, s);
        this.k = Math.exp(lerp(Math.log(v.de.k), Math.log(v.a.k), s));
      }
    }
    const siguiendo = this._moverCamaraAlVehiculo();
    this._actualizarFondo(this.vuelo || siguiendo || this.arrastrando || this.rueda);
    const ctx = this.ctx, d = this.dpr;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.cv.width, this.cv.height);
    ctx.setTransform(d, 0, 0, d, 0, 0);
    this.blancos = [];
    if (this.cat) {
      this._dibujarReferencias(ctx);
      if (this.modo === "territorio") this._dibujarTerritorioEncima(ctx);
      else this._dibujarOperacion(ctx, ahora);
    }
    return Boolean(this.vuelo || siguiendo);
  }

  _moverCamaraAlVehiculo() {
    if (!this.seguir || !this.esc || this.vuelo || this.modo !== "operacion") return false;
    const v = this.esc.vehiculos.find((q) => q.id === this.seguir);
    if (!v) return false;
    const f = fase(v, this.t);
    if (f?.f !== "ruta" && f?.f !== "saliendo") return false;
    const [x, y] = puntoEn(v._ruta, f.f === "ruta" ? f.u : 1);
    if (Math.hypot(x - this.cx, y - this.cy) * this.k < 0.5) return false;
    this.cx = lerp(this.cx, x, 0.12);
    this.cy = lerp(this.cy, y, 0.12);
    return true;
  }

  _actualizarFondo(moviendo) {
    if (!this.capas) return;
    const { cx, cy, k, W, H } = this;
    const vista = this.vistaFondo;
    if (vista?.cx === cx && vista.cy === cy && vista.k === k) {
      if (this.fondo.style.transform) this.fondo.style.transform = "";
      return;
    }
    const cubreVista = (fondo) => fondo
      && Math.abs(fondo.cx - cx) + W / (2 * k) <= W * ESCALA_FONDO / (2 * fondo.k)
      && Math.abs(fondo.cy - cy) + H / (2 * k) <= H * ESCALA_FONDO / (2 * fondo.k);
    let fondo = vista;
    if (!moviendo || !cubreVista(fondo)) {
      // Al alejarse, el encuadre final puede cubrir también el actual.
      const destino = this.vuelo?.a;
      fondo = destino?.k < k && cubreVista(destino) ? destino : { cx, cy, k };
      this._dibujarEstatico(fondo);
    }
    if (fondo.cx === cx && fondo.cy === cy && fondo.k === k) {
      this.fondo.style.transform = "";
      return;
    }
    this.fondo.style.transform = `translate(${(fondo.cx - cx) * k}px, ${(fondo.cy - cy) * k}px) scale(${k / fondo.k})`;
  }

  _dibujarEstatico(vista) {
    this.vistaFondo = vista;
    const { cx, cy, k } = vista;
    const c = this.ctxFondo, d = this.dpr;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, this.fondo.width, this.fondo.height);
    c.setTransform(d * k, 0, 0, d * k, this.fondo.width / 2 - d * cx * k, this.fondo.height / 2 - d * cy * k);
    if (this.modo === "territorio" && this.territorio) this._dibujarZonas(c);
    const f = clamp(k / 0.09, 0.75, 2.4);
    c.lineCap = "round"; c.lineJoin = "round";
    const tenue = this.modo === "territorio" ? 0.55 : 1;
    // Primero todos los bordes, después los rellenos: así los cruces quedan limpios.
    for (const [id] of ESTILO_CAPAS) {
      const capa = this.capas[id];
      if (!capa?.borde) continue;
      c.globalAlpha = tenue;
      c.strokeStyle = capa.borde;
      c.lineWidth = (capa.ancho * f + 1.6) / k;
      c.stroke(capa.p);
    }
    for (const [id] of ESTILO_CAPAS) {
      const capa = this.capas[id];
      if (!capa) continue;
      c.globalAlpha = tenue;
      c.strokeStyle = capa.color;
      c.lineWidth = (capa.ancho * f) / k;
      c.stroke(capa.p);
    }
    c.globalAlpha = 1;
  }

  _dibujarReferencias(c) {
    c.font = "11px system-ui, sans-serif";
    c.textAlign = "center";
    for (const p of this.cat?.puntos || []) {
      const [sx, sy] = this.aPantalla(p.xy[0], p.xy[1]);
      if (sx < -50 || sy < -50 || sx > this.W + 50 || sy > this.H + 50) continue;
      if (p.tipo === "parada_informal") {
        c.fillStyle = T.tinta2;
        c.beginPath(); c.arc(sx, sy, 2.6, 0, 7); c.fill();
        c.strokeStyle = "rgba(75,85,99,0.45)"; c.lineWidth = 1;
        c.beginPath(); c.arc(sx, sy, 5.5, 0, 7); c.stroke();
        if (this.k > 0.07) rotular(c, p.nombre, sx, sy + 17, T.tinta3, 3);
      } else {
        c.font = "italic 11px system-ui, sans-serif";
        rotular(c, p.nombre, sx, sy + 4, T.tinta3, 3);
        c.font = "11px system-ui, sans-serif";
      }
    }
  }

  _dibujarZonas(c) {
    const { zonas, valores, color } = this.territorio;
    const lado = 400;
    for (let i = 0; i < zonas.length; i++) {
      const v = valores[i];
      if (v === null || v === undefined) continue;
      c.fillStyle = color(v);
      c.globalAlpha = 0.9;
      c.fillRect(zonas[i].xy[0] - lado / 2 + 12, zonas[i].xy[1] - lado / 2 + 12, lado - 24, lado - 24);
    }
    c.globalAlpha = 1;
  }

  _bloqueado(salida) { return this.esc ? bloqueoActivo(this.esc, salida, this.t) : null; }

  _dibujarOperacion(ctx, ahora) {
    const esc = this.esc, t = this.t;
    // 1. Corredores de la configuración
    if (esc) {
      for (const c of esc.corredores) {
        const col = COLOR_TERM[c.terminal] || T.tinta;
        const bloq = esc.bloqueos.some((b) => b.salida_vial === c.salida);
        this._trazo(ctx, c.ruta.pts, rgba(col, 0.14), 7);
        this._trazo(ctx, c.ruta.pts, rgba(bloq && this._bloqueado(c.salida) ? STATUS.critico : col, 0.7), 1.8);
      }
    }
    // 2. Salidas viales
    this._dibujarSalidas(ctx, ahora);
    // 3. Pasajeros en camino
    if (esc) this._dibujarPasajeros(ctx, t);
    // 4. Terminales (pines, multitud) y tarjetas con andenes
    const est = esc ? estadoTerminales(esc, t) : {};
    const tarjetas = this._dibujarTerminales(ctx, est, ahora);
    // 5. Vehículos
    if (esc) this._dibujarVehiculos(ctx, t, tarjetas, ahora);
  }

  _trazo(ctx, pts, color, ancho) {
    ctx.beginPath();
    pts.forEach((p, i) => { const [x, y] = this.aPantalla(p[0], p[1]); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); });
    ctx.strokeStyle = color; ctx.lineWidth = ancho; ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.stroke();
  }

  _dibujarSalidas(ctx, ahora) {
    const centro = [800, 0];
    for (const s of this.cat.salidas_viales) {
      const [x, y] = this.aPantalla(s.xy[0], s.xy[1]);
      const ang = Math.atan2(s.xy[1] - centro[1], s.xy[0] - centro[0]);
      const bloq = this._bloqueado(s.id);
      const programado = this.esc?.bloqueos.find((b) => b.salida_vial === s.id);
      const res = this.resaltar === s.id || this.hover?.id === `salida:${s.id}`;
      ctx.save();
      ctx.translate(x, y);
      if (bloq) {
        const edad = this.t - bloq.inicio;
        if (edad >= 0 && edad < 12) {
          for (let k = 0; k < 3; k++) {
            const u = ((edad / 12) * 3 + k / 3) % 1;
            ctx.strokeStyle = rgba(STATUS.critico, 0.6 * (1 - u)); ctx.lineWidth = 2;
            ctx.beginPath(); ctx.arc(0, 0, 16 + u * 70, 0, 7); ctx.stroke();
          }
        }
        const p = (Math.sin(ahora / 260) + 1) / 2;
        ctx.fillStyle = rgba(STATUS.critico, 0.14 + 0.1 * p);
        ctx.beginPath(); ctx.arc(0, 0, 22 + 6 * p, 0, 7); ctx.fill();
        this._octogono(ctx, 13, STATUS.critico);
        ctx.fillStyle = "#fff"; ctx.fillRect(-7, -2, 14, 4);
      } else {
        ctx.rotate(ang);
        ctx.beginPath(); ctx.arc(0, 0, 13, 0, 7); ctx.fillStyle = "#fff"; ctx.fill();
        ctx.strokeStyle = res ? T.tinta : "rgba(17,24,39,0.25)"; ctx.lineWidth = res ? 1.5 : 1; ctx.stroke();
        ctx.fillStyle = res ? T.tinta : T.tinta2;
        ctx.beginPath(); ctx.moveTo(8, 0); ctx.lineTo(-4.5, -6.5); ctx.lineTo(-1.5, 0); ctx.lineTo(-4.5, 6.5); ctx.closePath(); ctx.fill();
        if (programado) { ctx.strokeStyle = STATUS.critico; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(0, 0, 16, 0, 7); ctx.stroke(); }
      }
      ctx.restore();
      // Rótulo
      // Rótulo hacia afuera: debajo de las salidas del sur, encima de las del norte, al costado si es lateral
      const vertical = Math.abs(Math.sin(ang)) > 0.6;
      const lx = vertical ? x : x + (Math.cos(ang) >= 0 ? -22 : 22);
      const ly = vertical ? (Math.sin(ang) > 0 ? y + 30 : y - 34) : y - 4;
      ctx.textAlign = vertical ? "center" : Math.cos(ang) >= 0 ? "right" : "left";
      ctx.font = "650 12px system-ui, sans-serif";
      rotular(ctx, bloq ? `BLOQUEO · ${s.nombre}` : s.nombre, lx, ly, bloq ? T.criticoTexto : T.tinta);
      ctx.font = "11px system-ui, sans-serif";
      const terminado = programado && this.t >= programado.inicio + programado.duracion;
      const sub = bloq ? `hasta las ${hora(bloq.inicio + bloq.duracion)}`
        : terminado ? `Bloqueo de ${hora(programado.inicio)} a ${hora(programado.inicio + programado.duracion)}: ya abrió`
        : programado ? `Bloqueo programado: ${hora(programado.inicio)}` : res || this.W > 1100 ? s.lleva_a : "";
      if (sub) rotular(ctx, sub, lx, ly + 14, bloq || programado ? T.criticoTexto : T.tinta2);
      this.blancos.push({ id: `salida:${s.id}`, tipo: "salida", dato: s, x, y, r: 24, clic: true });
    }
  }

  _octogono(ctx, r, color) {
    ctx.beginPath();
    for (let i = 0; i < 8; i++) {
      const a = Math.PI / 8 + (i * Math.PI) / 4;
      i ? ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r) : ctx.moveTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    ctx.closePath(); ctx.fillStyle = color; ctx.fill();
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke();
  }

  _dibujarPasajeros(ctx, t) {
    const ps = this.esc.particulas;
    ctx.save();
    for (const p of ps) {
      if (p.t0 > t) break;
      if (t >= p.t1) continue;
      const u = (t - p.t0) / (p.t1 - p.t0);
      const dx = p.d[0] - p.o[0], dy = p.d[1] - p.o[1];
      const nx = -dy * p.curva, ny = dx * p.curva;
      const b = 4 * u * (1 - u);
      const wx = p.o[0] + dx * u + nx * b * 0.5, wy = p.o[1] + dy * u + ny * b * 0.5;
      const [x, y] = this.aPantalla(wx, wy);
      const a = Math.min(1, u * 5, (1 - u) * 6) * 0.8;
      ctx.fillStyle = rgba(COLOR_TERM[p.term] || T.tinta, a);
      ctx.fillRect(x - 1.3, y - 1.3, 2.6, 2.6);
    }
    ctx.restore();
  }

  _geomTarjeta(id, nAnd) {
    const cols = nAnd <= 12 ? 6 : nAnd <= 20 ? 10 : 12;
    const filas = Math.ceil(nAnd / cols);
    const cw = 17, ch = 11;
    const w = Math.max(168, cols * cw + 22), h = 38 + filas * ch + 30;
    return { cols, filas, cw, ch, w, h };
  }

  _dibujarTerminales(ctx, est, ahora) {
    const tarjetas = {};
    const esc = this.esc;
    for (const term of this.cat.terminales) {
      const [px, py] = this.aPantalla(term.xy[0], term.xy[1]);
      const col = COLOR_TERM[term.id] || T.tinta;
      const activa = esc ? esc.activas.has(term.id) : true;
      const e = est[term.id] || { anden: 0, calle: 0, pax: 0, retenidos: 0 };
      // multitud de pasajeros
      if (e.pax > 0) {
        const r = clamp(Math.sqrt(e.pax) * 1.6, 6, 48);
        const g = ctx.createRadialGradient(px, py, 0, px, py, r);
        g.addColorStop(0, rgba(col, 0.35)); g.addColorStop(1, rgba(col, 0));
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(px, py, r, 0, 7); ctx.fill();
      }
      // pin
      ctx.beginPath(); ctx.arc(px, py, activa ? 6.5 : 5, 0, 7);
      ctx.fillStyle = activa ? col : "#fff"; ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = activa ? "#fff" : col; ctx.stroke();
      if (!activa) {
        ctx.font = "650 12px system-ui, sans-serif"; ctx.textAlign = "left";
        rotular(ctx, term.corto, px + 12, py - 2, T.tinta2);
        ctx.font = "11px system-ui, sans-serif";
        rotular(ctx, term.id === "NUE" ? "Sin salidas en este escenario" : "Sin salidas", px + 12, py + 12, T.tinta3);
        this.blancos.push({ id: `term:${term.id}`, tipo: "terminal", dato: term, x: px, y: py, r: 14 });
        continue;
      }
      const nAnd = esc?.andenes?.[term.id] ?? term.andenes_base;
      const g = this._geomTarjeta(term.id, nAnd);
      const [ox, oy] = (POS_TARJETA[term.id] || POS_TARJETA.NUE)(g.w, g.h);
      const x = Math.round(px + ox), y = Math.round(py + oy);
      tarjetas[term.id] = { x, y, g, nAnd };
      // línea guía
      ctx.strokeStyle = rgba(col, 0.8); ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(px, py);
      ctx.lineTo(ox < 0 ? x + g.w : x, clamp(py, y + 8, y + g.h - 8)); ctx.stroke();
      // tarjeta
      ctx.save();
      ctx.shadowColor = "rgba(17,24,39,0.16)"; ctx.shadowBlur = 14; ctx.shadowOffsetY = 3;
      ctx.fillStyle = "rgba(255,255,255,0.97)";
      this._rect(ctx, x, y, g.w, g.h, 9); ctx.fill();
      ctx.restore();
      const lleno = e.anden >= nAnd;
      ctx.strokeStyle = lleno ? STATUS.aviso : "rgba(17,24,39,0.12)"; ctx.lineWidth = lleno ? 1.5 : 1; ctx.stroke();
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x + 12, y + 14, 4, 0, 7); ctx.fill();
      ctx.font = "650 12px system-ui, sans-serif"; ctx.textAlign = "left"; ctx.fillStyle = T.tinta;
      ctx.fillText(term.corto, x + 21, y + 18);
      ctx.textAlign = "right"; ctx.font = "700 12px system-ui, sans-serif";
      ctx.fillStyle = lleno ? T.avisoTexto : T.tinta;
      ctx.fillText(`${e.anden}/${nAnd}`, x + g.w - 10, y + 18);
      ctx.font = "10.5px system-ui, sans-serif"; ctx.fillStyle = lleno ? T.avisoTexto : T.tinta3;
      ctx.fillText(lleno ? "andenes llenos" : "andenes", x + g.w - 10, y + 30);
      // casillas de andén
      for (let i = 0; i < nAnd; i++) {
        const cx = x + 11 + (i % g.cols) * g.cw, cy = y + 38 + Math.floor(i / g.cols) * g.ch;
        ctx.fillStyle = T.panel2; ctx.strokeStyle = "rgba(17,24,39,0.16)"; ctx.lineWidth = 1;
        this._rect(ctx, cx + 0.5, cy + 0.5, g.cw - 4, g.ch - 4, 2); ctx.fill(); ctx.stroke();
      }
      // pie: pasajeros y calle
      ctx.textAlign = "left"; ctx.font = "11px system-ui, sans-serif"; ctx.fillStyle = T.tinta2;
      const pieY = y + 38 + g.filas * g.ch + 14;
      ctx.fillText(`${e.pax.toLocaleString("es-BO")} ${e.calle > 0 ? "pasajeros" : "pasajeros esperando"}`, x + 11, pieY);
      if (e.calle > 0) {
        ctx.fillStyle = T.serioTexto; ctx.textAlign = "right"; ctx.font = "650 11px system-ui, sans-serif";
        ctx.fillText(`${e.calle} en la calle`, x + g.w - 10, pieY);
      }
      this.blancos.push({ id: `term:${term.id}`, tipo: "terminal", dato: term, rect: [x, y, g.w, g.h], estado: e });
    }
    return tarjetas;
  }

  _rect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
  }

  _bus(ctx, x, y, ang, col, { largo = 10, ancho = 5, alfa = 1, anillo = null, brillo = true } = {}) {
    ctx.save();
    ctx.translate(x, y); ctx.rotate(ang); ctx.globalAlpha = alfa;
    if (brillo) { ctx.shadowColor = "rgba(17,24,39,0.35)"; ctx.shadowBlur = 3; ctx.shadowOffsetY = 1; }
    ctx.fillStyle = col;
    this._rect(ctx, -largo / 2, -ancho / 2, largo, ancho, 1.6); ctx.fill();
    ctx.shadowBlur = 0; ctx.shadowOffsetY = 0;
    ctx.strokeStyle = "rgba(255,255,255,0.9)"; ctx.lineWidth = 0.8; ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,0.7)";
    ctx.fillRect(largo / 2 - 2.2, -ancho / 2 + 1, 1.2, ancho - 2);
    ctx.restore();
    if (anillo) {
      ctx.strokeStyle = anillo; ctx.lineWidth = 2; ctx.globalAlpha = alfa;
      ctx.beginPath(); ctx.arc(x, y, largo * 0.85, 0, 7); ctx.stroke();
      ctx.globalAlpha = 1;
    }
  }

  _dibujarVehiculos(ctx, t, tarjetas, ahora) {
    const esc = this.esc;
    const foco = this.hover?.tipo === "vehiculo" ? this.hover.dato.id : this.seguir;
    if (foco) {
      const v = esc.vehiculos.find((q) => q.id === foco);
      if (v?._ruta) {
        this._trazo(ctx, v._ruta.pts, "rgba(17,24,39,0.10)", 8);
        this._trazo(ctx, v._ruta.pts, "rgba(17,24,39,0.8)", 1.6);
      }
    }
    const colas = {};
    const pulso = (Math.sin(ahora / 220) + 1) / 2;
    for (const v of esc.vehOrden) {
      const f = fase(v, t);
      if (!f) continue;
      const col = COLOR_TERM[v.terminal] || T.tinta;
      const ip = v.tipo === "interprovincial";
      const dims = ip ? { largo: 8, ancho: 4 } : { largo: 11, ancho: 5.2 };
      const tj = tarjetas[v.terminal];
      const term = esc.T[v.terminal];
      if (!term) continue;
      if (f.f === "llegando") {
        let wx, wy, ang = 0;
        if (v._acceso) { [wx, wy, ang] = puntoEn(v._acceso, f.u); } else { [wx, wy] = term.xy; }
        const [x, y] = this.aPantalla(wx, wy);
        this._bus(ctx, x, y, ang, col, { ...dims, alfa: 0.35 + 0.5 * f.u, brillo: false });
        continue;
      }
      if (f.f === "calle") {
        const i = (colas[v.terminal] = (colas[v.terminal] ?? -1) + 1);
        if (!tj) continue;
        const frente = i < (term.puestos_frente || 0);
        const x = tj.x + 14 + i * 15, y = tj.y + tj.g.h + 12;
        const xr = Math.min(x, tj.x + tj.g.w + 200);
        this._bus(ctx, xr, y, 0, col, { ...dims, anillo: frente ? rgba(STATUS.aviso, 0.9) : STATUS.serio, brillo: false });
        if (i === 0) {
          ctx.font = "650 10.5px system-ui, sans-serif"; ctx.textAlign = "left";
          rotular(ctx, "Esperando en la calle", tj.x + 6, y + 19, T.serioTexto, 3);
        }
        this.blancos.push({ id: `veh:${v.id}`, tipo: "vehiculo", dato: v, fase: f, x: xr, y, r: 9 });
        continue;
      }
      if (f.f === "anden" || f.f === "cancelado") {
        if (!tj) continue;
        const a = clamp((v.anden || 1) - 1, 0, tj.nAnd - 1);
        const x = tj.x + 11 + (a % tj.g.cols) * tj.g.cw + (tj.g.cw - 4) / 2;
        const y = tj.y + 38 + Math.floor(a / tj.g.cols) * tj.g.ch + (tj.g.ch - 4) / 2;
        const ret = f.f === "anden" && f.retenido;
        const alfa = f.f === "cancelado" ? 1 - f.u : 1;
        this._bus(ctx, x, y, 0, col, { largo: tj.g.cw - 6, ancho: tj.g.ch - 6, alfa, brillo: false });
        if (ret) {
          ctx.strokeStyle = rgba(STATUS.critico, 0.55 + 0.45 * pulso); ctx.lineWidth = 2;
          this._rect(ctx, x - (tj.g.cw - 2) / 2, y - (tj.g.ch - 2) / 2, tj.g.cw - 2, tj.g.ch - 2, 3); ctx.stroke();
        } else if (v.estado === "atrasado" && f.embarque > 0.8) {
          ctx.strokeStyle = STATUS.aviso; ctx.lineWidth = 1.8;
          this._rect(ctx, x - (tj.g.cw - 2) / 2, y - (tj.g.ch - 2) / 2, tj.g.cw - 2, tj.g.ch - 2, 3); ctx.stroke();
        }
        this.blancos.push({ id: `veh:${v.id}`, tipo: "vehiculo", dato: v, fase: f, x, y, r: 8 });
        continue;
      }
      if (f.f === "ruta" || f.f === "saliendo") {
        const u = f.f === "ruta" ? f.u : 1;
        const [wx, wy, ang] = puntoEn(v._ruta, u);
        const [x, y] = this.aPantalla(wx, wy);
        // estela
        if (f.f === "ruta") {
          ctx.beginPath();
          for (let j = 0; j <= 6; j++) {
            const [ex, ey] = puntoEn(v._ruta, Math.max(0, u - j * 0.012));
            const [sx, sy] = this.aPantalla(ex, ey);
            j ? ctx.lineTo(sx, sy) : ctx.moveTo(sx, sy);
          }
          ctx.strokeStyle = rgba(col, 0.45); ctx.lineWidth = 2.5; ctx.lineCap = "round"; ctx.stroke();
        }
        const anillo = v.estado === "a_reserva" ? T.tinta : v.estado === "atrasado" ? STATUS.aviso : null;
        this._bus(ctx, x, y, ang, col, { ...dims, alfa: f.f === "saliendo" ? 1 - f.u : 1, anillo });
        this.blancos.push({ id: `veh:${v.id}`, tipo: "vehiculo", dato: v, fase: f, x, y, r: 10 });
      }
    }
  }

  _dibujarTerritorioEncima(ctx) {
    for (const term of this.cat.terminales) {
      const [px, py] = this.aPantalla(term.xy[0], term.xy[1]);
      const usa = this.territorio?.terminalesUsadas?.has(term.id);
      ctx.beginPath(); ctx.arc(px, py, usa ? 8 : 6, 0, 7);
      ctx.fillStyle = usa ? T.tinta : "#fff"; ctx.fill();
      ctx.lineWidth = 2; ctx.strokeStyle = usa ? "#fff" : T.tinta3; ctx.stroke();
      const izq = term.id === "DEP" || term.id === "D3";
      const lx = izq ? px - 13 : px + 13, ly = term.id === "INT" ? py - 8 : term.id === "DEP" ? py + 8 : py;
      ctx.font = "700 12.5px system-ui, sans-serif"; ctx.textAlign = izq ? "right" : "left";
      rotular(ctx, term.corto, lx, ly - 1, T.tinta);
      ctx.font = "11px system-ui, sans-serif";
      rotular(ctx, usa ? (this.territorio.rol?.[term.id] || "Con salidas") : "Sin salidas de pasajeros", lx, ly + 13, T.tinta2);
      this.blancos.push({ id: `term:${term.id}`, tipo: "terminal", dato: term, x: px, y: py, r: 14 });
    }
    if (this.territorio) {
      const { zonas } = this.territorio;
      const lado = 400 * this.k;
      for (let i = 0; i < zonas.length; i++) {
        const [x, y] = this.aPantalla(zonas[i].xy[0], zonas[i].xy[1]);
        if (x < -20 || y < -20 || x > this.W + 20 || y > this.H + 20) continue;
        this.blancos.push({ id: `zona:${i}`, tipo: "zona", indice: i, dato: zonas[i], rect: [x - lado / 2, y - lado / 2, lado, lado] });
      }
      const hz = this.hover?.tipo === "zona" ? this.hover : null;
      if (hz) {
        const [x, y, w, hh] = hz.rect;
        ctx.strokeStyle = T.tinta; ctx.lineWidth = 2; ctx.strokeRect(x + 1, y + 1, w - 2, hh - 2);
      }
    }
  }
}
