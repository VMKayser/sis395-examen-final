// Controlador de la interfaz: estado del escenario, pedidos al motor y bucle de animación.

import * as api from "./api.js";
import { Mapa } from "./mapa.js";
import { construirEscena, estadoTerminales, bloqueoActivo } from "./escena.js";
import { Controles } from "./controles.js";
import { Indicadores } from "./indicadores.js";
import { Linea } from "./linea.js";
import { Gantt } from "./gantt.js";
import { Territorio, textoZona } from "./territorio.js";
import { Futuro } from "./futuro.js";
import { Incertidumbre } from "./incertidumbre.js";
import { YSi } from "./ysi.js";
import { Procesos } from "./procesos.js";
import { Verificacion } from "./verificacion.js";
import { Guia } from "./guia.js";
import { textoVehiculo, textoTerminal, textoSalida, queEstaPasando } from "./textos.js";
import { h, hora, duracion, debounce, ICONO, COLOR_TERM, STATUS, poner } from "./util.js";

const $ = (id) => document.getElementById(id);

class App {
  constructor() {
    this.entrada = {
      configuracion: "A0", asignacion: null, despacho: null, via_sur: null, evento: "E1", parametros: {}, bloqueos: [],
      politica_interprovincial: null, anio: 2026, crecimiento: "base", semilla: 11, replicas: 200,
    };
    this.t = 18 * 60 + 30;
    this.jugando = true;
    this.vel = 4;
    this.vista = "operacion";
    this.res = null;
    this.escena = null;
    this.cuadro = this.cuadro.bind(this);
    this.simularPronto = debounce(() => { if (this.vistaMapa()) this.simular(); }, 160);
  }

  async iniciar() {
    this.mapa = new Mapa($("lienzo"), $("fondoMapa"), {
      hover: (b, e) => this.hoverMapa(b, e),
      clic: (b, e) => this.clicMapa(b, e),
      redibujar: () => this.pedirCuadro(),
    });
    this.controles = new Controles($("panelIzq"), this);
    this.indicadores = new Indicadores($("panelDer"), this);
    this.linea = new Linea($("graficoLinea"), this);
    this.gantt = new Gantt($("cajon"), this);
    this.territorio = new Territorio(this);
    this.futuro = new Futuro($("vista"), this);
    this.incertidumbre = new Incertidumbre($("vista"), this);
    this.ysi = new YSi($("vista"), this);
    this.procesos = new Procesos($("vista"), this);
    this.verificacion = new Verificacion($("vista"), this);
    this.guia = new Guia(this);
    this.instalarControles();

    try {
      const c = await api.conectar();
      this.modo = c.modo;
      const em = $("estadoMotor");
      em.dataset.modo = c.modo;
      em.querySelector(".txt").textContent = c.modo === "motor" ? "Motor conectado" : "Sin motor: resultados guardados";
      em.title = c.modo === "motor" ? `Motor de simulación en Python (SimPy ${c.info?.simpy || ""}) respondiendo.` : `Instantánea generada: ${c.info?.generado || "—"}`;
      const [m, cat] = await Promise.all([api.mapa(), api.catalogo()]);
      this.cat = cat;
      this.mapa.setMapa(m);
      this.mapa.setCatalogo(cat);
      $("cargandoMapa").remove();
      this.controles.render();
      await this.simular();
      const q = new URLSearchParams(location.search);
      if (q.get("guia") === "1") this.guia.ir(0);
      else if (q.get("portada") !== "0") this.portada();
    } catch (e) {
      const carga = $("cargandoMapa");
      if (carga) carga.textContent = e.message;
      else this.error(e.message);
      $("estadoMotor").querySelector(".txt").textContent = "Sin conexión";
      console.error(e);
    }
  }

  // ---------- Estado y simulación ----------
  politicaPorDefecto() {
    return this.cat?.configuraciones.find((c) => c.id === this.entrada.configuracion)?.es_propuesta ? "rol_compartido" : "horario_operador";
  }

  peticion() {
    const e = this.entrada;
    const r = {
      configuracion: e.configuracion, evento: e.evento, parametros: { ...e.parametros }, bloqueos: e.bloqueos,
      politica_interprovincial: e.politica_interprovincial ?? this.politicaPorDefecto(),
      anio: e.anio, crecimiento: e.crecimiento, semilla: e.semilla, replicas: e.replicas,
    };
    if (e.asignacion && Object.keys(e.asignacion).length) r.asignacion = e.asignacion;
    if (e.despacho !== null) r.despacho = e.despacho;
    if (e.via_sur !== null) r.via_sur = e.via_sur;
    const and = {};
    for (const [p, t] of [["andenes_dep", "DEP"], ["andenes_int", "INT"], ["andenes_nue", "NUE"]]) if (e.parametros[p] !== undefined) and[t] = Math.round(e.parametros[p]);
    if (Object.keys(and).length) r.andenes = and;
    return r;
  }

  disponibleSinMotor(e) { return this.modo === "motor" || api.disponibleEnInstantanea(e); }

  cambiar(parcial) {
    if (this.modo !== "motor" && !api.disponibleEnInstantanea({ ...this.entrada, ...parcial })) {
      this.aviso("Sin motor solo están guardados los escenarios base y el bloqueo de la RN5 sur de 19:00 a 22:00. Inicie el motor para calcular este.");
      return;
    }
    Object.assign(this.entrada, parcial);
    this.controles.render();
    if (this.vista === "futuro") this.futuro.mostrar();
    if (this.vista === "ysi") this.ysi.refrescar();
    else if (this.vista === "procesos") this.procesos.refrescar();
    else if (this.controles.abiertos.has("sup")) this.cargarSensibilidad();
    if (this.vistaMapa()) this.simularPronto();
  }

  // Sensibilidad de cada supuesto con el escenario actual (una sola petición por combinación).
  async cargarSensibilidad() {
    const e = this.entrada;
    const cuerpo = { parametros: { ...e.parametros }, evento: e.evento, anio: e.anio, crecimiento: e.crecimiento, puntos: 81 };
    const clave = JSON.stringify(cuerpo);
    if (this._claveSens === clave) return this.sens;
    try {
      const s = await api.sensibilidad(cuerpo);
      if (JSON.stringify({ parametros: { ...this.entrada.parametros }, evento: this.entrada.evento, anio: this.entrada.anio, crecimiento: this.entrada.crecimiento, puntos: 81 }) !== clave) return this.sens;
      this.sens = s;
      this._claveSens = clave;
      if (this.controles.abiertos.has("sup")) this.controles.render();
      return s;
    } catch (err) {
      console.warn("Sensibilidad:", err.message);
      return null;
    }
  }

  simular() {
    const pedido = this.peticion();
    const clave = JSON.stringify(pedido);
    if (this._simulacion?.clave === clave) return this._simulacion.promesa;
    const promesa = this.calcularEscenario(pedido, clave);
    this._simulacion = { clave, promesa };
    return promesa;
  }

  async calcularEscenario(pedido, clave) {
    const marca = (this._marca = (this._marca || 0) + 1);
    const em = $("estadoMotor");
    em.dataset.calculando = "1";
    const aviso = setTimeout(() => { if (marca === this._marca) this.mostrarCalculando(true); }, 250);
    try {
      const r = await api.simular(pedido);
      if (marca !== this._marca || clave !== JSON.stringify(this.peticion())) return null;
      if (r === this.res) {
        this._claveEscena = clave;
        return r;
      }
      this.escena = construirEscena(r, this.cat);
      this.res = r;
      this._claveEscena = clave;
      this._minuto = undefined;
      this.mapa.setEscena(this.escena);
      this.linea.setEscena(this.escena);
      this.pintarPanel();
      this.gantt.render();
      this.leyenda();
      return r;
    } catch (e) {
      if (marca === this._marca && clave === JSON.stringify(this.peticion()) && e.name !== "AbortError") this.error(e.message);
      return null;
    } finally {
      clearTimeout(aviso);
      if (marca === this._marca) {
        this._simulacion = null;
        this.mostrarCalculando(false);
        delete em.dataset.calculando;
      }
    }
  }

  pintarPanel() {
    if (!this.res) return;
    if (this.vista === "territorio") {
      this.mapa.setTerritorio(this.territorio.datosMapa(this.res));
      poner($("panelDer"), ...this.territorio.panel(this.res, () => { this.pintarPanel(); this.leyenda(); }));
    } else {
      this.indicadores.render(this.res);
    }
  }

  mostrarCalculando(si) {
    let el = document.querySelector(".calculando");
    if (si && !el) $("centro").append(h("div", { class: "calculando" }, h("i"), "Simulando…"));
    if (!si && el) el.remove();
  }

  aviso(msg, tipo = "") {
    let pila = document.querySelector(".avisos-mapa");
    if (!pila) { pila = h("div", { class: "avisos-mapa", "aria-live": "polite" }); $("centro").append(pila); }
    const el = h("div", { class: `aviso-mapa ${tipo}` }, msg);
    pila.prepend(el);
    while (pila.children.length > 3) pila.lastChild.remove();
    setTimeout(() => { el.classList.add("sale"); setTimeout(() => el.remove(), 400); }, 4200);
  }

  error(msg) {
    document.querySelector(".error-flot")?.remove();
    const el = h("div", { class: "error-flot", role: "alert" }, msg);
    $("centro").append(el);
    setTimeout(() => el.remove(), 6000);
  }

  // ---------- Vistas ----------
  vistaMapa() { return this.vista === "operacion" || this.vista === "territorio"; }

  async ponerVista(v) {
    this.vista = v;
    this.ultimo = null;
    this.globo(null);
    $("app").dataset.vista = v;
    document.querySelectorAll(".pestanas button").forEach((b) => b.setAttribute("aria-selected", b.dataset.vista === v ? "true" : "false"));
    $("vista").hidden = !["futuro", "procesos", "ysi", "verificacion"].includes(v);
    if (this.cat) this.controles.render();
    this.mapa.setModo(v === "territorio" ? "territorio" : "operacion");
    if (this.cat && this.vistaMapa()) {
      this.pintarPanel();
      this.leyenda();
      this.mapa.redimensionar();
      this.pedirCuadro();
      if (this._claveEscena !== JSON.stringify(this.peticion())) this.simular();
    }
    if (v === "futuro") await this.futuro.mostrar();
    if (v === "ysi") await this.ysi.mostrar();
    if (v === "procesos") await this.procesos.mostrar();
    if (v === "verificacion") await this.verificacion.mostrar();
  }

  irAEscenario(parcial) {
    this.cambiar({ asignacion: null, despacho: null, via_sur: null, ...parcial });
    this.ponerVista("operacion");
  }

  async aplicarPaso(p) {
    Object.assign(this.entrada, p.entrada);
    p.antes?.(this);
    this.controles.render();
    const r = await this.simular();
    if (!r) return null;
    await this.ponerVista(p.vista);
    if (p.encuadre) this.mapa.encuadrar(p.encuadre);
    if (r && p.tiempo) this.buscarTiempo(p.tiempo(r));
    if (p.velocidad) { this.vel = p.velocidad; $("velocidad").value = String(p.velocidad); }
    if (p.vista === "operacion") this.jugar(true);
    return r;
  }

  portada() {
    const n = this.res?.kpis?.salidas_dia;
    const cerrar = () => { el.classList.add("sale"); setTimeout(() => el.remove(), 350); };
    const el = h("div", { class: "portada", role: "dialog", "aria-label": "Bienvenida" },
      h("div", { class: "portada-tarjeta" },
        h("div", { class: "portada-logo", html: document.querySelector(".marca svg").outerHTML }),
        h("h2", {}, "Una terminal en tres edificios"),
        h("p", {}, "Simulador hecho a medida para el caso de Sucre. Sigue cada bus y cada pasajero por las calles reales de la ciudad, prueba bloqueos y temporadas, y compara las configuraciones de la departamental, la interprovincial y Caza y Pesca."),
        h("div", { class: "portada-datos" },
          h("div", {}, h("b", {}, n ? String(n) : "—"), h("span", {}, "salidas en un día")),
          h("div", {}, h("b", {}, String(this.cat?.parametros?.length ?? "—")), h("span", {}, "supuestos que se pueden mover")),
          h("div", {}, h("b", {}, String(this.cat?.zonas?.length ?? "—")), h("span", {}, "zonas de la ciudad"))),
        h("div", { class: "portada-acciones" },
          h("button", { class: "boton primario", onclick: () => { cerrar(); this.guia.ir(0); } }, "Empezar el recorrido guiado"),
          h("button", { class: "boton", onclick: cerrar }, "Explorar por mi cuenta")),
        h("p", { class: "portada-pie" }, this.modo === "motor" ? "Motor de simulación en Python (SimPy) conectado." : "Sin motor: se muestran resultados ya calculados.")));
    document.body.append(el);
    el.querySelector(".boton.primario").focus();
  }

  // ---------- Tiempo ----------
  buscarTiempo(t) {
    const esc = this.escena;
    const a = esc?.inicio ?? 300, b = esc?.fin ?? 1470;
    this.t = Math.max(a, Math.min(b, t));
    this.indicadores.ultimoEvento = -1;
    this._ultVivo = null;
    this.pedirCuadro();
  }
  jugar(si) {
    this.jugando = si;
    this.ultimo = null;
    $("btnPlay").innerHTML = si ? ICONO.pausa : ICONO.play;
    $("btnPlay").setAttribute("aria-label", si ? "Pausar" : "Reproducir");
    this.pedirCuadro();
  }

  pedirCuadro() {
    if (this._cuadro == null && this.vistaMapa()) {
      this._cuadro = requestAnimationFrame(this.cuadro);
    }
  }

  cuadro(ahora) {
    this._cuadro = null;
    const operacion = this.vista === "operacion";
    if (!operacion && this.vista !== "territorio") return;
    const reproduciendo = operacion && this.jugando && this.escena;
    const anterior = this.t;
    if (reproduciendo) {
      const dt = Math.min(0.1, (ahora - (this.ultimo ?? ahora)) / 1000);
      this.ultimo = ahora;
      this.t += dt * this.vel;
      if (this.t > this.escena.fin) this.t = 16 * 60;
    }
    this.mapa.setTiempo(this.t);
    const camaraActiva = this.mapa.dibujar(ahora);
    const minuto = Math.floor(this.t);
    if (reproduciendo && this.t > anterior) {
      for (const ev of this.escena.eventos) {
        if (ev.t > anterior && ev.t <= this.t && (ev.tipo.startsWith("bloqueo") || ev.tipo === "desborde")) this.aviso(`${hora(ev.t)} · ${ev.texto}`, ev.tipo.startsWith("bloqueo") ? "critico" : "serio");
      }
    }
    if (operacion && minuto !== this._minuto && this.escena) {
      this._minuto = minuto;
      $("horaLinea").textContent = hora(this.t);
      const rel = $("reloj");
      rel.querySelector(".hora").textContent = hora(this.t);
      rel.querySelector(".que").innerHTML = queEstaPasando(estadoTerminales(this.escena, this.t), this.escena, this.cat, this.t);
    }
    if (operacion && this._tiempoCabezal !== this.t) {
      this._tiempoCabezal = this.t;
      this.linea.moverCabezal(this.t);
      this.gantt.moverCabezal(this.t);
    }
    if (operacion && (!this._ultVivo || (reproduciendo && ahora - this._ultVivo > 150))) {
      this._ultVivo = ahora;
      this.indicadores.actualizarVivo(this.t);
    }
    if (reproduciendo || camaraActiva) this.pedirCuadro();
  }

  // ---------- Mapa: globos y clics ----------
  globo(html, e) {
    const g = $("globo");
    if (!html) { g.hidden = true; return; }
    if (this._htmlGlobo !== html) {
      g.innerHTML = html;
      this._htmlGlobo = html;
    }
    g.hidden = false;
    const r = g.getBoundingClientRect();
    let x = e.clientX + 16, y = e.clientY + 14;
    if (x + r.width > innerWidth - 8) x = e.clientX - r.width - 16;
    if (y + r.height > innerHeight - 8) y = e.clientY - r.height - 14;
    g.style.left = `${x}px`; g.style.top = `${y}px`;
  }

  hoverMapa(b, e) {
    if (!b) return this.globo(null);
    if (b.tipo === "vehiculo") return this.globo(textoVehiculo(b.dato, this.cat), e);
    if (b.tipo === "terminal") {
      const est = this.escena ? estadoTerminales(this.escena, this.t)[b.dato.id] : null;
      return this.globo(textoTerminal(b.dato, this.vista === "operacion" ? est : null, this.cat, this.res) + (this.vista === "operacion" ? `<div style="margin-top:6px;color:var(--tinta-3)">Clic para ver sus andenes minuto a minuto</div>` : ""), e);
    }
    if (b.tipo === "salida") return this.globo(textoSalida(b.dato, this.escena ? bloqueoActivo(this.escena, b.dato.id, this.t) || this.entrada.bloqueos.find((x) => x.salida_vial === b.dato.id) : null), e);
    if (b.tipo === "zona" && this.res) return this.globo(textoZona(b.indice, this.res, this.cat), e);
    this.globo(null);
  }

  clicMapa(b, e) {
    if (b.tipo === "vehiculo") {
      const seguir = this.mapa.seguir === b.dato.id ? null : b.dato.id;
      this.mapa.seguirVehiculo(seguir);
      if (seguir) {
        if (this.mapa.k < 0.18) { const [x, y] = this.mapa.aMundo(b.x, b.y); this.mapa.encuadrar([x - 1500, y - 1000, x + 1500, y + 1000]); }
        this.aviso(`Siguiendo a ${b.dato.destino || b.dato.grupo}${b.dato.empresa ? ` · ${b.dato.empresa}` : ""}. Arrastre el mapa para soltarlo.`);
      }
    }
    if (b.tipo === "salida") this.ventanaBloqueo(b.dato, e);
    if (b.tipo === "terminal" && this.vista === "operacion") { this.gantt.term = b.dato.id; this.abrirAndenes(true); }
  }

  ventanaBloqueo(s, e) {
    document.querySelector(".ventana-bloqueo")?.remove();
    this.globo(null);
    const actual = this.entrada.bloqueos.find((b) => b.salida_vial === s.id);
    let ini = actual?.inicio ?? 1140, dur = actual?.duracion ?? 180;
    const sinMotor = this.modo !== "motor";
    const rIni = h("b", {}, hora(ini)), rDur = h("b", {}, duracion(dur));
    const v = h("div", { class: "ventana-bloqueo", role: "dialog", "aria-label": `Bloqueo en ${s.nombre}` },
      h("h3", {}, s.nombre),
      h("p", {}, `Lleva a: ${s.lleva_a || "—"}`),
      h("div", { class: "campo" }, h("label", {}, "Empieza", rIni),
        h("input", { type: "range", min: 300, max: 1380, step: 15, value: ini, disabled: sinMotor, oninput: (ev) => { ini = +ev.target.value; rIni.textContent = hora(ini); } })),
      h("div", { class: "campo" }, h("label", {}, "Dura", rDur),
        h("input", { type: "range", min: 30, max: 600, step: 15, value: dur, disabled: sinMotor, oninput: (ev) => { dur = +ev.target.value; rDur.textContent = duracion(dur); } })),
      sinMotor ? h("p", { class: "ayuda" }, "Sin motor solo está guardado el bloqueo de 19:00 a 22:00.") : null,
      h("div", { class: "acciones" },
        h("button", { class: "boton primario", disabled: !this.disponibleSinMotor({ ...this.entrada, bloqueos: [{ salida_vial: s.id, inicio: ini, duracion: dur }] }) || null,
          onclick: () => { v.remove(); this.cambiar({ bloqueos: [{ salida_vial: s.id, inicio: ini, duracion: dur }] }); this.buscarTiempo(ini - 20); this.jugar(true); } },
          actual ? "Actualizar bloqueo" : "Simular bloqueo"),
        actual ? h("button", { class: "boton", onclick: () => { v.remove(); this.cambiar({ bloqueos: [] }); } }, "Quitar") : null,
        h("button", { class: "boton", onclick: () => v.remove() }, "Cancelar")));
    $("centro").append(v);
    const rc = $("centro").getBoundingClientRect();
    const x = Math.min(rc.width - 285, Math.max(10, e.clientX - rc.left + 14));
    const y = Math.min(rc.height - 260, Math.max(10, e.clientY - rc.top - 40));
    v.style.left = `${x}px`; v.style.top = `${y}px`;
  }

  abrirAndenes(si) {
    $("btnAndenes").setAttribute("aria-expanded", si ? "true" : "false");
    this.gantt.abrir(si);
  }

  leyenda() {
    const el = $("leyenda");
    if (this.vista === "territorio") { poner(el, ...this.territorio.leyenda()); return; }
    const activas = this.escena ? [...this.escena.activas] : [];
    const fila = (muestra, texto) => h("div", { class: "fila" }, muestra, texto);
    const plegada = el.dataset.plegada ?? (innerHeight < 900 ? "1" : "0");
    el.dataset.plegada = plegada;
    poner(el,
      h("button", { class: "leyenda-cab", "aria-expanded": plegada === "1" ? "false" : "true",
        onclick: () => { el.dataset.plegada = el.dataset.plegada === "1" ? "0" : "1"; this.leyenda(); } }, "Cómo leer el mapa"),
      ...this.cat.terminales.filter((t) => activas.includes(t.id)).map((t) => fila(h("span", { class: "muestra bus", style: { background: COLOR_TERM[t.id] } }), `Bus que sale de ${t.corto}`)),
      fila(h("span", { class: "muestra punto", style: { background: "#6b7280" } }), "Pasajeros yendo a su terminal (color de su terminal)"),
      fila(h("span", { class: "muestra anillo", style: { borderColor: STATUS.serio } }), "Esperando en la calle"),
      fila(h("span", { class: "muestra anillo", style: { borderColor: STATUS.critico } }), "Retenido por un bloqueo"),
      fila(h("span", { class: "muestra anillo", style: { borderColor: STATUS.aviso } }), "Atrasado más de 5 min"),
    );
  }

  instalarControles() {
    document.querySelectorAll(".pestanas button").forEach((b) => b.addEventListener("click", () => this.ponerVista(b.dataset.vista)));
    $("btnPlay").addEventListener("click", () => this.jugar(!this.jugando));
    this.jugar(true);
    $("velocidad").value = String(this.vel);
    $("velocidad").addEventListener("change", (e) => { this.vel = +e.target.value; });
    $("btnPico").addEventListener("click", () => { if (this.res) this.buscarTiempo((this.res.kpis.hora_pico ?? 1160) - 5); });
    $("btnAndenes").addEventListener("click", () => this.abrirAndenes($("cajon").hidden));
    $("zoomMas").addEventListener("click", () => this.mapa.zoom(1.4));
    $("zoomMenos").addEventListener("click", () => this.mapa.zoom(1 / 1.4));
    $("zoomCasa").addEventListener("click", () => this.mapa.encuadrar("ciudad"));
    $("zoomTerminales").addEventListener("click", () => this.mapa.encuadrar("terminales"));
    $("btnGuia").addEventListener("click", () => this.guia.ir(0));
    addEventListener("keydown", (e) => {
      if (e.target.closest("input, select, textarea")) return;
      if (e.code === "Space") { e.preventDefault(); if (this.vista === "procesos") this.procesos.jugar(!this.procesos.jugando); else this.jugar(!this.jugando); }
      if (e.code === "ArrowRight") this.buscarTiempo(this.t + (e.shiftKey ? 30 : 5));
      if (e.code === "ArrowLeft") this.buscarTiempo(this.t - (e.shiftKey ? 30 : 5));
      if (e.code === "Escape") { document.querySelector(".ventana-bloqueo")?.remove(); this.abrirAndenes(false); }
    });
  }
}

const app = new App();
window.__app = app;
app.iniciar();
