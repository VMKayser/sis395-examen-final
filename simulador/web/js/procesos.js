// Vista "Procesos": los diagramas BPMN 2.0 del trabajo (hoy y propuesta) simulados caso por caso.
// Cada pasajero, bus o contingencia recorre el diagrama animado; las tareas muestran su cola en vivo y
// el cuello de botella. Debajo, cuánto tiempo y cuánto dinero se ahorra y en qué se va el tiempo.

import { h, svg, num, bs, hora, T, STATUS, ICONO, poner } from "./util.js";
import * as api from "./api.js";

// Clase de cada tarea (criterio de reingeniería). Escala divergente: azul agrega valor, gris es
// registro o control (neutro) y rojo es espera o búsqueda (desperdicio).
const CLASE = {
  valor: { nombre: "Agrega valor", color: "#257de0", suave: "#e6f0fc", texto: "#1757ac" },
  control: { nombre: "Registro o control", color: "#9ca3af", suave: "#f1f2f4", texto: "#4b5563" },
  espera: { nombre: "Espera o búsqueda", color: "#ec4647", suave: "#fdeaea", texto: "#b42324" },
};
const EVENTO_CONTINGENCIA = { bloqueo: "E1", complejo: "E5", temporada: "E2" };
const VELOCIDADES = [[1, "1 min por segundo"], [3, "3 min por segundo"], [8, "8 min por segundo"], [20, "20 min por segundo"]];
const VISIBLE_MIN = 0.8; // minutos simulados que dura, como mínimo, el paso de un nodo al siguiente
const ICONOS_TAREA = {
  usuario: '<circle cx="8" cy="5.5" r="2.6"/><path d="M3 14c.6-3 2.6-4.6 5-4.6s4.4 1.6 5 4.6"/>',
  servicio: '<circle cx="8" cy="8" r="2.3"/><path d="M8 1.8v2M8 12.2v2M1.8 8h2M12.2 8h2M3.6 3.6l1.4 1.4M11 11l1.4 1.4M3.6 12.4 5 11M11 5l1.4-1.4"/>',
  envio: '<rect x="2" y="4" width="12" height="8.5" rx="1" fill="currentColor"/><path d="m2.5 4.6 5.5 4.2 5.5-4.2" stroke="#fff"/>',
  recepcion: '<rect x="2" y="4" width="12" height="8.5" rx="1"/><path d="m2.5 4.6 5.5 4.2 5.5-4.2"/>',
};

export class Procesos {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.par = "despacho";
    this.lado = "as_is";
    this.contingencia = "bloqueo";
    this.vel = 3;
    this.jugando = true;
    this.t = null;
    this.res = null;
    this.resumen = {};
    this.trazas = {};
    this.corriendo = false;
  }

  parActual() { return this.cat?.pares.find((p) => p.id === this.par); }

  cuerpo(par = this.par) {
    const e = this.app.entrada;
    const c = { par, parametros: { ...e.parametros }, evento: e.evento, anio: e.anio, crecimiento: e.crecimiento };
    if (par === "contingencias") { c.contingencia = this.contingencia; c.evento = EVENTO_CONTINGENCIA[this.contingencia]; }
    return c;
  }

  async mostrar() {
    if (!this.cat) {
      try { this.cat = await api.procesos(); } catch (e) {
        if (this.app.vista === "procesos") poner(this.raiz, h("div", { class: "vista-int" }, h("p", { class: "vacio" }, `No se pudo cargar los procesos: ${e.message}`)));
        return;
      }
    }
    if (this.app.vista !== "procesos") return;
    if (!this.raizPropia || !this.raiz.contains(this.raizPropia)) this.raiz.replaceChildren(this.armar());
    await this.refrescar();
    this.arrancar();
  }

  // ---------- Esqueleto ----------
  armar() {
    this.cajaSelector = h("div", { class: "proc-selector", role: "tablist", "aria-label": "Proceso" });
    this.cajaResumen = h("div", { class: "proc-resumen" });
    this.cajaDiagrama = h("div", { class: "tarjeta proc-diagrama" });
    this.cajaTiempo = h("div", { class: "tarjeta" });
    this.cajaRecursos = h("div", { class: "tarjeta" });
    this.cajaSupuestos = h("div", { class: "tarjeta" });
    this.raizPropia = h("div", { class: "vista-int ancha" },
      h("h2", { class: "grande" }, "¿Cuánto tiempo y dinero se ahorra en cada proceso?"),
      h("p", { class: "bajada" }, "Los procesos del trabajo, dibujados en BPMN 2.0, se simulan caso por caso con los mismos pasajeros y buses del día: primero como funcionan hoy y luego como funcionarían con la propuesta. Cada punto que se mueve es un caso; los rojos esperan un recurso."),
      this.cajaSelector,
      h("div", { class: "pila" }, this.cajaResumen, this.cajaDiagrama,
        h("div", { class: "proc-dos" }, this.cajaTiempo, this.cajaRecursos),
        this.cajaSupuestos));
    this.pintarSelector();
    return this.raizPropia;
  }

  // ---------- Datos ----------
  async refrescar() {
    if (!this.raizPropia) return;
    const marca = (this._marca = (this._marca || 0) + 1);
    this.raizPropia.classList.add("cargando-proc");
    let r;
    try { r = await api.simularProcesos(this.cuerpo()); } catch (e) { r = { error: e.message }; }
    if (marca !== this._marca) return;
    this.raizPropia.classList.remove("cargando-proc");
    if (r.error) {
      this.res = null;
      poner(this.cajaResumen, h("div", { class: "tarjeta" }, h("p", { class: "vacio" }, `No se pudo simular: ${r.error}`)));
      return;
    }
    this.res = r;
    this.resumen[this.par] = r.mejora;
    this.prepararTrazas();
    const tr = this.traza();
    if (tr && this.alPico) { this.t = Math.max(tr.inicio, tr.pico - 15); this.alPico = false; } // el recorrido guiado abre con movimiento
    if (tr && (this.t === null || this.t < tr.inicio || this.t > tr.fin)) this.t = tr.inicio;
    this.pintarSelector();
    this.pintarResumen();
    this.pintarDiagrama();
    this.pintarTiempo();
    this.pintarRecursos();
    this.pintarSupuestos();
    this.precargarOtros();
  }

  // Los demás pares en segundo plano, para que cada tarjeta del selector muestre su mejora.
  async precargarOtros() {
    const clave = JSON.stringify(this.cuerpo("_"));
    if (this._clavePrecarga === clave) return;
    this._clavePrecarga = clave;
    for (const p of this.cat.pares) {
      if (this._clavePrecarga !== clave) return;
      if (this.app.vista !== "procesos") { this._clavePrecarga = null; return; }
      if (p.id === this.par) continue;
      try {
        const r = await api.simularProcesos(this.cuerpo(p.id));
        if (this._clavePrecarga !== clave) return;
        this.resumen[p.id] = r.mejora;
        this.pintarSelector();
      } catch { /* sin motor o sin dato guardado */ }
    }
  }

  traza(lado = this.lado) { return this.res?.[lado]?.traza || null; }
  diagrama(lado = this.lado) { return this.parActual()?.[lado]?.diagrama || null; }

  // Convierte los pasos de cada caso en tramos para animar: quieto en un nodo (esperando o en
  // servicio) o moviéndose por un flujo. Los nodos instantáneos (compuertas, eventos) se cruzan sin
  // detenerse y un paso instantáneo dura al menos VISIBLE_MIN, para que el ojo lo siga.
  prepararTrazas() {
    this.trazas = {};
    for (const lado of ["as_is", "to_be"]) {
      const tr = this.traza(lado), dg = this.diagrama(lado);
      if (!tr || !dg) continue;
      const nodos = new Map(dg.nodos.map((n) => [n.id, n]));
      const flujos = new Map(dg.flujos.map((f) => [f.id, f]));
      const instante = (p) => p.termina - p.llega < 1e-6;
      const casos = [];
      for (const c of tr.casos) {
        const P = c.pasos.map((p) => ({ ...p }));
        const tramos = [];
        for (let i = 0; i < P.length; i++) {
          const p = P[i];
          if (!nodos.has(p.nodo)) continue;
          if (!instante(p)) {
            const t0 = p._vis ?? p.llega;
            tramos.push({ tipo: "nodo", nodo: p.nodo, t0, ti: Math.max(p.inicia, t0), t1: p.termina });
          } else if (i === 0) {
            tramos.push({ tipo: "inicio", nodo: p.nodo, t0: p.llega - 0.5, t1: p.llega });
          }
          if (!p.flujo) continue;
          let pts = [...(flujos.get(p.flujo)?.puntos || [])];
          let j = i + 1;
          while (j < P.length && instante(P[j]) && P[j].flujo) { pts = pts.concat(flujos.get(P[j].flujo)?.puntos || []); j++; }
          const nj = P[j];
          if (!nj || !pts.length) continue;
          const t0 = p.termina;
          let t1 = nj.llega;
          if (t1 - t0 < VISIBLE_MIN) {
            const margen = instante(nj) ? VISIBLE_MIN : Math.max(0.15, (nj.termina - t0) * 0.5);
            t1 = t0 + Math.min(VISIBLE_MIN, margen);
          }
          tramos.push({ tipo: "mov", ...polilinea(pts), t0, t1 });
          if (instante(nj)) {
            tramos.push({ tipo: "fin", nodo: nj.nodo, t0: t1, t1: t1 + 1.5 });
            i = j;
          } else {
            nj._vis = Math.max(nj.llega, t1);
            i = j - 1;
          }
        }
        if (tramos.length) casos.push({ id: c.id, tipo: c.tipo, etiqueta: c.etiqueta, tramos, desde: tramos[0].t0, hasta: tramos[tramos.length - 1].t1 });
      }
      // Minuto con más casos esperando, para el botón "Ir al momento más cargado".
      let pico = tr.inicio, max = -1;
      for (let t = tr.inicio; t <= tr.fin; t += 2) {
        let n = 0;
        for (const c of casos) for (const s of c.tramos) if (s.tipo === "nodo" && t >= s.t0 && t < s.ti) n++;
        if (n > max) { max = n; pico = t; }
      }
      this.trazas[lado] = { casos, nodos, inicio: tr.inicio, fin: tr.fin, mensajes: tr.mensajes || [], pico };
    }
  }

  // ---------- Selector de proceso ----------
  pintarSelector() {
    if (!this.cajaSelector) return;
    poner(this.cajaSelector, this.cat.pares.map((p) => {
      const m = this.resumen[p.id];
      return h("button", {
        class: "proc-par", role: "tab", "aria-selected": p.id === this.par ? "true" : "false",
        onclick: () => { if (p.id === this.par) return; this.par = p.id; this.lado = "as_is"; this.t = null; this.refrescar(); },
      },
        h("span", { class: "n" }, p.nombre),
        h("span", { class: "ids" }, `${p.as_is.id ? `BPMN ${p.as_is.id.replace("P", "")}` : "Sin proceso formal"} → BPMN ${p.to_be.id.replace("P", "")}`),
        h("span", { class: "m" }, !m ? "—" : p.id === "contingencias"
          ? [h("b", {}, signoPct(m.costo_caso_pct)), " de costo por contingencia"]
          : [h("b", {}, signoPct(m.tiempo_ciclo_pct)), " de tiempo"]));
    }));
  }

  // ---------- Resumen: tiempo, espera, costo y ahorro ----------
  pintarResumen() {
    const r = this.res, p = this.parActual();
    const a = r.as_is.kpis, b = r.to_be.kpis, m = r.mejora;
    const u = p.unidad_caso || p.caso;
    const tile = (titulo, va, vb, fmt, pctCambio, nota) => h("div", { class: "proc-kpi" },
      h("div", { class: "t" }, titulo),
      h("div", { class: "par-v" },
        h("span", { class: "hoy" }, h("small", {}, "Hoy"), fmt(va)),
        h("span", { class: "flecha", "aria-hidden": "true" }, "→"),
        h("span", { class: "prop" }, h("small", {}, "Propuesta"), fmt(vb))),
      h("div", { class: `cambio ${pctCambio < -0.5 ? "mejor" : pctCambio > 0.5 ? "peor" : "igual"}`, html: `${pctCambio < -0.5 ? ICONO.abajo : pctCambio > 0.5 ? ICONO.arriba : ICONO.igual}${signoPct(pctCambio)}` }),
      nota ? h("div", { class: "nota" }, nota) : null);
    const min = (x) => `${num(x, x < 10 ? 1 : 0)} min`;
    const espPct = a.tiempo_espera_min ? ((b.tiempo_espera_min - a.tiempo_espera_min) / a.tiempo_espera_min) * 100 : 0;
    const cambio = (x, y) => (x ? ((y - x) / x) * 100 : 0);
    if (p.id === "contingencias") {
      // Una contingencia no es un caso que se repite cada día: importan la respuesta y el daño evitado.
      const ra = a.extra?.tiempo_respuesta_min, rb = b.extra?.tiempo_respuesta_min;
      const ia = this.res.as_is.impacto_operacion || {}, ib = this.res.to_be.impacto_operacion || {};
      poner(this.cajaResumen,
        m.resumen ? h("p", { class: "proc-frase" }, conMiles(m.resumen)) : null,
        h("div", { class: "proc-kpis" },
          tile("Tiempo de respuesta", ra, rb, min, cambio(ra, rb),
            `Hoy cada empresa reacciona por su cuenta; con la propuesta el comité evalúa, habilita y avisa a todos. Hasta cerrar: ${min(a.tiempo_ciclo_min.media)} → ${min(b.tiempo_ciclo_min.media)}`),
          (ia.pasajeros_varados_max || ib.pasajeros_varados_max)
            ? tile("Pasajeros varados a la vez", ia.pasajeros_varados_max, ib.pasajeros_varados_max, (x) => num(x, 0), cambio(ia.pasajeros_varados_max, ib.pasajeros_varados_max),
              `Buses esperando en la calle: ${num(ia.bus_min_en_calle, 0)} → ${num(ib.bus_min_en_calle, 0)} bus-min (operación del día, ${ia.configuracion || "A0"} frente a ${ib.configuracion || "D"})`)
            : tile("Buses esperando en la calle", ia.bus_min_en_calle, ib.bus_min_en_calle, (x) => `${num(x, 0)} bus-min`, cambio(ia.bus_min_en_calle, ib.bus_min_en_calle),
              `Suma de minutos que cada bus pasa en la calle sin andén (operación del día, ${ia.configuracion || "A0"} frente a ${ib.configuracion || "D"}). Este escenario no deja pasajeros varados.`),
          tile("Costo de cada contingencia", a.costo_caso_bs.total, b.costo_caso_bs.total, (x) => bs(x), m.costo_caso_pct,
            "Tiempo de las personas varadas, combustible de los buses detenidos y horas del personal"),
          h("div", { class: "proc-kpi ahorro" },
            h("div", { class: "t" }, "Ahorro con la propuesta"),
            h("div", { class: "grande-v" }, bs(m.ahorro_bs_dia), h("small", {}, " por contingencia")),
            h("div", { class: "nota" }, "Si ocurre una vez al año. Con más bloqueos al año, el ahorro se multiplica. Es ahorro para la sociedad, no plata en caja."))));
      return;
    }
    poner(this.cajaResumen,
      m.resumen ? h("p", { class: "proc-frase" }, conMiles(m.resumen)) : null,
      h("div", { class: "proc-kpis" },
        tile(`Tiempo por ${u}`, a.tiempo_ciclo_min.media, b.tiempo_ciclo_min.media, min, m.tiempo_ciclo_pct,
          `El 10 % más lento: ${min(a.tiempo_ciclo_min.p90)} → ${min(b.tiempo_ciclo_min.p90)}`),
        tile("Tiempo en esperas y búsquedas", a.tiempo_espera_min, b.tiempo_espera_min, min, m.espera_pct ?? espPct,
          `Agrega valor: ${num(a.pct_valor, 0)} % del tiempo hoy, ${num(b.pct_valor, 0)} % con la propuesta`),
        tile(`Costo por ${u}`, a.costo_caso_bs.total, b.costo_caso_bs.total, (x) => `Bs ${num(x, x < 100 ? 1 : 0)}`, m.costo_caso_pct,
          `Incluye el tiempo de las personas (Bs ${num(this.valorVot(), 2)} la hora)`),
        h("div", { class: "proc-kpi ahorro" },
          h("div", { class: "t" }, "Ahorro con la propuesta"),
          h("div", { class: "grande-v" }, `${bs(m.ahorro_bs_anio)}`, h("small", {}, " al año")),
          h("div", { class: "nota" }, `Bs ${num(m.ahorro_bs_dia, 0)} por día, sobre ${num(a.casos_dia, 0)} ${plural(u, a.casos_dia)} al día. Es ahorro para la sociedad (sobre todo tiempo de las personas), no plata en caja.`))));
  }

  valorVot() { return this.app.entrada.parametros?.vot ?? this.app.cat.parametros.find((q) => q.id === "vot")?.base; }

  // ---------- Diagrama animado ----------
  pintarDiagrama() {
    const p = this.parActual();
    const dg = this.diagrama();
    const nombreLado = (l) => l === "as_is" ? (p.as_is.id ? `Hoy · BPMN ${p.as_is.id.replace("P", "")}` : "Hoy · sin protocolo") : `Propuesta · BPMN ${p.to_be.id.replace("P", "")}`;
    const tr = this.trazas[this.lado];
    this.reloj = h("span", { class: "proc-reloj num" }, hora(this.t));
    this.enVivo = h("span", { class: "proc-vivo" });
    this.btnPlay = h("button", { class: "play chico", "aria-label": this.jugando ? "Pausar" : "Reproducir", html: this.jugando ? ICONO.pausa : ICONO.play, onclick: () => this.jugar(!this.jugando) });
    const barra = h("div", { class: "proc-barra" },
      h("div", { class: "segmentado", role: "group", "aria-label": "Proceso de hoy o propuesta" }, ["as_is", "to_be"].map((l) => h("button", {
        "aria-pressed": l === this.lado ? "true" : "false",
        onclick: () => { this.lado = l; const t2 = this.trazas[l]; if (t2 && (this.t < t2.inicio || this.t > t2.fin)) this.t = t2.inicio; this.pintarDiagrama(); },
      }, nombreLado(l)))),
      p.contingencias ? h("select", {
        "aria-label": "Contingencia", class: "proc-select",
        onchange: (e) => { this.contingencia = e.target.value; this.t = null; this.refrescar(); },
      }, p.contingencias.map((c) => h("option", { value: c.id, selected: c.id === this.contingencia || null }, c.nombre)))
        : h("select", {
          "aria-label": "Día simulado", class: "proc-select", title: "Día que se simula (cambia la cantidad de pasajeros y buses)",
          onchange: (e) => this.app.cambiar({ evento: e.target.value }),
        }, this.app.cat.eventos.map((ev) => h("option", { value: ev.id, selected: ev.id === this.app.entrada.evento || null }, ev.nombre))),
      h("span", { class: "espacio" }),
      tr ? [this.btnPlay, this.reloj,
        h("select", { class: "proc-select", "aria-label": "Velocidad", onchange: (e) => { this.vel = +e.target.value; } },
          VELOCIDADES.map(([v, t]) => h("option", { value: v, selected: v === this.vel || null }, t))),
        h("button", { class: "boton chico", title: "Saltar al minuto con más casos esperando un recurso", onclick: () => { this.t = tr.pico - 3; this.dibujarCuadro(); } }, "Ir al momento más cargado")] : null);

    if (!dg) {
      poner(this.cajaDiagrama, barra, this.sinProceso());
      return;
    }
    const nodos = new Map(dg.nodos.map((n) => [n.id, n]));
    const pt = this.res[this.lado].por_tarea || [];
    const porNodo = new Map(pt.map((x) => [x.nodo, x]));
    const cuello = [...pt].filter((x) => x.espera_media_min > 1).sort((a, b) => b.espera_media_min - a.espera_media_min)[0];
    const s = svg("svg", { viewBox: `-10 -10 ${dg.ancho + 20} ${dg.alto + 20}`, class: "bpmn", role: "img", "aria-label": `Diagrama BPMN: ${nombreLado(this.lado)}` });
    s.append(defs());
    const gFondo = svg("g"), gFlujos = svg("g"), gNodos = svg("g"), gNotas = svg("g"), gMarcas = svg("g"), gTokens = svg("g"), gSobre = svg("g");
    s.append(gFondo, gNotas, gFlujos, gNodos, gMarcas, gTokens, gSobre);
    for (const pool of dg.pools) dibujarPool(gFondo, pool);
    for (const f of dg.flujos) dibujarFlujo(gFlujos, f, false);
    for (const f of dg.mensajes || []) dibujarFlujo(gFlujos, f, true);
    for (const n of dg.notas || []) dibujarNota(gNotas, n);
    for (const n of dg.nodos) {
      const g = dibujarNodo(gNodos, n, n.id === cuello?.nodo);
      const st = porNodo.get(n.id);
      if (st || n.clase) {
        g.addEventListener("mousemove", (e) => this.app.globo(textoTarea(n, st, this.res[this.lado].recursos), e));
        g.addEventListener("mouseleave", () => this.app.globo(null));
      }
    }
    if (cuello) {
      const n = nodos.get(cuello.nodo);
      if (n) {
        const t = svg("text", { x: n.x + n.w / 2, y: n.y + n.h + 17, "text-anchor": "middle", class: "bpmn-cuello" });
        t.textContent = `Cuello de botella · espera ${num(cuello.espera_media_min, 1)} min`;
        gMarcas.append(t);
      }
    }
    this.svgTokens = gTokens;
    this.svgSobre = gSobre;
    this.nodosDg = nodos;
    this.mensajesDg = new Map((dg.mensajes || []).map((f) => [f.id, polilinea(f.puntos)]));
    this.fichas = [];
    const lienzo = h("div", { class: "bpmn-lienzo" }, s);
    const escala = () => {
      const w = lienzo.clientWidth || 1000;
      const k = Math.max(w / (dg.ancho + 20), 0.62);
      s.style.width = `${(dg.ancho + 20) * k}px`;
      s.style.height = `${(dg.alto + 20) * k}px`;
    };
    this._ro?.disconnect();
    this._ro = new ResizeObserver(escala);
    this._ro.observe(lienzo);
    poner(this.cajaDiagrama, barra, lienzo,
      h("div", { class: "leyenda-graf proc-leyenda" },
        ...Object.values(CLASE).map((c) => h("span", {}, h("i", { style: { background: c.color } }), c.nombre)),
        h("span", {}, h("i", { class: "tok" }), "Caso en curso"),
        h("span", {}, h("i", { class: "tok espera" }), "Esperando un recurso"),
        h("span", {}, h("i", { class: "tok-n" }, "3"), "En cola ahora"),
        this.enVivo));
    requestAnimationFrame(escala);
    this.dibujarCuadro();
  }

  sinProceso() {
    const p = this.parActual();
    const a = this.res.as_is, b = this.res.to_be;
    const ia = a.impacto_operacion, ib = b.impacto_operacion;
    const filas = [
      ["Buses esperando en la calle", "bus_min_en_calle", "bus-min"],
      ["Pasajeros varados a la vez", "pasajeros_varados_max", "personas"],
      ["Salidas canceladas", "salidas_canceladas", "salidas"],
      ["Buses retenidos en andén", "buses_retenidos", "buses"],
    ].filter(([, k]) => ia?.[k] !== undefined || ib?.[k] !== undefined);
    return h("div", { class: "proc-sin" },
      h("div", {},
        h("h3", {}, "Hoy no hay un protocolo"),
        h("p", {}, p.as_is.descripcion || "Cada empresa decide por su cuenta y los pasajeros se enteran en la terminal."),
        h("p", { class: "ayuda" }, "Por eso no hay diagrama de hoy: se compara el efecto en la operación del día, simulado con la situación actual (A0) y con la propuesta (D). Cambie a «Propuesta» para ver el protocolo animado.")),
      filas.length ? h("table", { class: "proc-tabla" },
        h("thead", {}, h("tr", {}, h("th", {}, "Efecto en la operación"), h("th", {}, `Hoy (${ia?.configuracion || "A0"})`), h("th", {}, `Propuesta (${ib?.configuracion || "D"})`))),
        h("tbody", {}, filas.map(([n, k, u]) => h("tr", {}, h("td", {}, n),
          h("td", { class: "num" }, `${num(ia?.[k], 0)} ${u}`),
          h("td", { class: "num fuerte" }, `${num(ib?.[k], 0)} ${u}`))))) : null,
      h("button", { class: "boton chico", onclick: () => this.app.irAEscenario({ configuracion: "A0", ...escenarioContingencia(this.contingencia) }) }, "Verlo en el mapa"));
  }

  jugar(si) {
    this.jugando = si;
    if (this.btnPlay) { this.btnPlay.innerHTML = si ? ICONO.pausa : ICONO.play; this.btnPlay.setAttribute("aria-label", si ? "Pausar" : "Reproducir"); }
    if (si) this.arrancar();
  }

  arrancar() {
    if (this.corriendo || !this.jugando || this.app.vista !== "procesos") return;
    this.corriendo = true;
    let antes = performance.now();
    const paso = (ahora) => {
      if (this.app.vista !== "procesos" || !this.jugando) { this.corriendo = false; return; }
      const dt = Math.min(0.1, (ahora - antes) / 1000);
      antes = ahora;
      const tr = this.trazas[this.lado];
      if (tr && this.t !== null) {
        this.t += dt * this.vel;
        if (this.t > tr.fin) this.t = tr.inicio;
      }
      this.dibujarCuadro();
      requestAnimationFrame(paso);
    };
    requestAnimationFrame(paso);
  }

  // Posiciona los casos del minuto actual: en cola (rojo, sobre la tarea), en servicio (dentro de la
  // tarea), en camino (sobre el flujo) o recién terminados (en el evento de fin, desvaneciéndose).
  dibujarCuadro() {
    const tr = this.trazas[this.lado];
    if (!tr || !this.svgTokens || this.t === null) return;
    const t = this.t;
    if (this.reloj) this.reloj.textContent = hora(t);
    const cola = new Map(), servicio = new Map();
    const vivos = [];
    for (const c of tr.casos) {
      if (t < c.desde || t >= c.hasta) continue;
      const s = c.tramos.find((x) => t >= x.t0 && t < x.t1);
      if (!s) continue;
      vivos.push([c, s]);
      if (s.tipo === "nodo") {
        const m = t < s.ti ? cola : servicio;
        m.set(s.nodo, (m.get(s.nodo) || 0) + 1);
      }
    }
    const usados = { cola: new Map(), servicio: new Map() };
    let i = 0;
    const ficha = () => {
      let f = this.fichas[i];
      if (!f) {
        f = svg("circle", { r: 5 });
        this.svgTokens.append(f);
        this.fichas[i] = f;
      }
      i++;
      return f;
    };
    let enCurso = 0, esperando = 0;
    for (const [c, s] of vivos) {
      let x, y, clase = "tok", opac = 1;
      if (s.tipo === "mov") {
        [x, y] = puntoEn(s, (t - s.t0) / Math.max(1e-6, s.t1 - s.t0));
        enCurso++;
      } else {
        const n = this.nodosDg.get(s.nodo);
        if (!n) continue;
        const esTarea = n.w > 50;
        if (s.tipo === "nodo" && t < s.ti) {
          const k = usados.cola.get(s.nodo) || 0;
          usados.cola.set(s.nodo, k + 1);
          esperando++;
          const porFila = Math.max(1, Math.floor((n.w - 12) / 11));
          if (k >= porFila * 2) continue;
          if (esTarea) { x = n.x + 8 + (k % porFila) * 11; y = n.y - 9 - Math.floor(k / porFila) * 11; }
          else { x = n.x + n.w / 2 - 14 - (k % 4) * 11; y = n.y - 8 - Math.floor(k / 4) * 11; }
          clase = "tok espera";
        } else if (s.tipo === "nodo") {
          const k = usados.servicio.get(s.nodo) || 0;
          usados.servicio.set(s.nodo, k + 1);
          enCurso++;
          if (esTarea) {
            const porFila = Math.max(1, Math.floor((n.w - 16) / 11));
            if (k >= porFila * 2) continue;
            x = n.x + 10 + (k % porFila) * 11; y = n.y + n.h - 10 - Math.floor(k / porFila) * 11;
          } else { x = n.x + n.w / 2 + 14 + (k % 4) * 11; y = n.y + n.h / 2 - Math.floor(k / 4) * 11; }
        } else {
          x = n.x + n.w / 2; y = n.y + n.h / 2;
          opac = s.tipo === "fin" ? 1 - (t - s.t0) / (s.t1 - s.t0) : (t - s.t0) / (s.t1 - s.t0);
          clase = "tok fin";
        }
      }
      const f = ficha();
      f.setAttribute("cx", x.toFixed(1)); f.setAttribute("cy", y.toFixed(1));
      f.setAttribute("class", `${clase} ${c.tipo || ""}`);
      f.setAttribute("opacity", opac.toFixed(2));
      f.style.display = "";
    }
    for (let j = i; j < this.fichas.length; j++) this.fichas[j].style.display = "none";
    // Mensajes en vuelo (sobres por los flujos de mensaje) y cantidad en cola por tarea.
    const sobre = [];
    for (const m of tr.mensajes) {
      if (t < m.t || t > m.t + 1.2) continue;
      const pl = this.mensajesDg.get(m.flujo);
      if (pl) sobre.push(puntoEn(pl, (t - m.t) / 1.2));
    }
    const piezas = [];
    for (const [nodo, n] of cola) {
      const nd = this.nodosDg.get(nodo);
      if (!nd) continue;
      const g = svg("g", { class: "bpmn-cola", transform: `translate(${nd.x + nd.w - 4},${nd.y - 2})` });
      g.append(svg("rect", { x: -13, y: -11, width: 26 + (n > 9 ? 7 : 0) + (n > 99 ? 7 : 0), height: 20, rx: 10 }));
      const tx = svg("text", { x: n > 9 ? 3 : 0, y: 4, "text-anchor": "middle" });
      tx.textContent = String(n);
      g.append(tx);
      piezas.push(g);
    }
    for (const [x, y] of sobre) {
      const g = svg("g", { transform: `translate(${x},${y})`, class: "bpmn-sobre" });
      g.append(svg("rect", { x: -8, y: -5.5, width: 16, height: 11, rx: 1.5 }), svg("path", { d: "M-7.5 -5 0 0.8 7.5 -5" }));
      piezas.push(g);
    }
    this.svgSobre.replaceChildren(...piezas);
    if (this.enVivo) {
      const u = this.parActual()?.unidad_caso || "caso";
      this.enVivo.textContent = `A las ${hora(t)}: ${enCurso + esperando} ${plural(u, enCurso + esperando)} en el proceso, ${esperando} esperando un recurso`;
    }
  }

  // ---------- ¿En qué se va el tiempo? ----------
  pintarTiempo() {
    const p = this.parActual(), u = p.unidad_caso || p.caso;
    const a = this.res.as_is, b = this.res.to_be;
    const maxCiclo = Math.max(a.kpis.tiempo_ciclo_min.media, b.kpis.tiempo_ciclo_min.media) || 1;
    const barra = (k, titulo) => {
      const partes = [["valor", k.tiempo_valor_min], ["control", k.tiempo_control_min], ["espera", k.tiempo_espera_min]];
      return h("div", { class: "proc-barra-t" },
        h("span", { class: "n" }, titulo),
        h("div", { class: "pista" }, partes.map(([c, v]) => {
          const w = (v / maxCiclo) * 100;
          return w > 0.2 ? h("span", { style: { width: `${w}%`, background: CLASE[c].color }, title: `${CLASE[c].nombre}: ${num(v, 1)} min` }, w > 9 ? `${num(v, v < 10 ? 1 : 0)}` : "") : null;
        })),
        h("span", { class: "v" }, `${num(k.tiempo_ciclo_min.media, 0)} min`));
    };
    const tareas = (lado) => {
      const pt = [...(this.res[lado].por_tarea || [])].filter((x) => x.clase && x.espera_media_min + x.duracion_media_min >= 0.05).sort((x, y) => (y.espera_media_min + y.duracion_media_min) - (x.espera_media_min + x.duracion_media_min)).slice(0, 7);
      return pt;
    };
    const ta = tareas("as_is"), tb = tareas("to_be");
    const maxT = Math.max(1, ...[...ta, ...tb].map((x) => x.espera_media_min + x.duracion_media_min));
    const lista = (pt, titulo) => h("div", { class: "proc-tareas" },
      h("div", { class: "cab" }, titulo),
      pt.length ? pt.map((x) => h("div", { class: "fila", title: `${x.nombre}\nEspera en cola: ${num(x.espera_media_min, 1)} min · Duración: ${num(x.duracion_media_min, 1)} min · ${num(x.casos_dia, 0)} casos al día` },
        h("span", { class: "n" }, x.nombre),
        h("div", { class: "pista" },
          x.espera_media_min > 0.05 ? h("span", { class: "cola", style: { width: `${(x.espera_media_min / maxT) * 100}%` } }) : null,
          h("span", { style: { width: `${(x.duracion_media_min / maxT) * 100}%`, background: CLASE[x.clase].color } })),
        h("span", { class: "v" }, `${num(x.espera_media_min + x.duracion_media_min, 1)}`))) : h("p", { class: "vacio" }, "Sin tareas con duración."));
    poner(this.cajaTiempo,
      h("h3", {}, `¿En qué se va el tiempo de cada ${u}?`),
      h("p", { class: "sub" }, `Minutos promedio por ${u}, del inicio al fin del proceso.`),
      barra(a.kpis, "Hoy"), barra(b.kpis, "Propuesta"),
      h("div", { class: "leyenda-graf", style: { marginTop: "8px" } },
        ...Object.values(CLASE).map((c) => h("span", {}, h("i", { style: { background: c.color } }), c.nombre)),
        h("span", {}, h("i", { class: "rayado" }), "Esperando un recurso (cola)")),
      h("div", { class: "proc-tareas-dos" }, lista(ta, "Tareas que más tiempo toman hoy (min)"), lista(tb, "Con la propuesta (min)")));
  }

  // ---------- Recursos ----------
  pintarRecursos() {
    const a = this.res.as_is.recursos || [], b = this.res.to_be.recursos || [];
    const fila = (r, lado) => h("tr", {},
      h("td", {}, h("span", { class: `lado ${lado}` }, lado === "hoy" ? "Hoy" : "Prop."), r.nombre, h("small", {}, ` × ${num(r.cantidad, 0)}`)),
      h("td", {}, h("div", { class: "uso", title: `Ocupado ${num(r.utilizacion * 100, 0)} % del tiempo; en la hora más cargada, ${num((r.utilizacion_pico ?? r.utilizacion) * 100, 0)} %` },
        h("i", { style: { width: `${Math.min(100, r.utilizacion * 100)}%` } }),
        r.utilizacion_pico !== undefined ? h("b", { style: { left: `${Math.min(100, r.utilizacion_pico * 100)}%` } }) : null),
        h("span", { class: "num" }, `${num(r.utilizacion * 100, 0)} %`)),
      h("td", { class: "num" }, r.cola_max ? num(r.cola_max, 0) : "—"),
      h("td", { class: "num" }, r.espera_media_min ? `${num(r.espera_media_min, 1)} min` : "—"));
    poner(this.cajaRecursos,
      h("h3", {}, "Recursos: quién trabaja y quién hace fila"),
      h("p", { class: "sub" }, "Barra: parte del día que el recurso está ocupado; marca: la hora más cargada. Un recurso cerca del 100 % es donde se forma la cola."),
      a.length || b.length ? h("table", { class: "proc-tabla recursos" },
        h("thead", {}, h("tr", {}, h("th", {}, "Recurso"), h("th", {}, "Ocupado"), h("th", {}, "Cola máx."), h("th", {}, "Espera"))),
        h("tbody", {}, a.map((r) => fila(r, "hoy")), b.map((r) => fila(r, "prop")))) : h("p", { class: "vacio" }, "Este proceso no usa recursos con capacidad limitada."),
      this.res.nota ? h("p", { class: "ayuda", style: { marginTop: "12px" } }, this.res.nota) : null);
  }

  // ---------- Supuestos del proceso ----------
  pintarSupuestos() {
    const p = this.parActual();
    const cat = this.app.cat;
    const propios = cat.parametros.filter((q) => q.categoria === p.categoria_parametros);
    const otros = (this.res.supuestos_usados || []).filter((id) => !propios.some((q) => q.id === id)).map((id) => cat.parametros.find((q) => q.id === id)).filter(Boolean);
    const sinMotor = this.app.modo !== "motor";
    const nSup = propios.filter((q) => q.estado === "supuesto").length;
    poner(this.cajaSupuestos,
      h("h3", {}, "Supuestos de este proceso"),
      h("p", { class: "sub" }, `${nSup} de ${propios.length} duraciones no tienen un promedio publicado para Sucre: son supuestos que el trabajo de campo (Anexo A) debe medir. Muévalos y vea si la mejora se sostiene.`),
      h("div", { class: "proc-params" }, propios.map((q) => this.app.controles.param(q, this.app.entrada.parametros?.[q.id], sinMotor, null))),
      otros.length ? [
        h("h4", { class: "proc-sub" }, "Supuestos compartidos con el resto del simulador"),
        h("p", { class: "ayuda", style: { margin: "0 0 4px" } }, "Si los cambia aquí, también cambian en las demás vistas."),
        h("div", { class: "proc-params" }, otros.map((q) => this.app.controles.param(q, this.app.entrada.parametros?.[q.id], sinMotor, null)))] : null);
  }
}

// ---------- Dibujo BPMN ----------
function defs() {
  const d = svg("defs");
  const flecha = svg("marker", { id: "bpmn-flecha", viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 9, markerHeight: 9, orient: "auto-start-reverse" });
  flecha.append(svg("path", { d: "M0 0 10 5 0 10z", fill: "#374151" }));
  const abierta = svg("marker", { id: "bpmn-flecha-msj", viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 10, markerHeight: 10, orient: "auto-start-reverse" });
  abierta.append(svg("path", { d: "M0 0 10 5 0 10z", fill: "#fff", stroke: "#6b7280", "stroke-width": 1.2 }));
  const circulo = svg("marker", { id: "bpmn-origen-msj", viewBox: "0 0 10 10", refX: 5, refY: 5, markerWidth: 8, markerHeight: 8 });
  circulo.append(svg("circle", { cx: 5, cy: 5, r: 3.5, fill: "#fff", stroke: "#6b7280", "stroke-width": 1.2 }));
  d.append(flecha, abierta, circulo);
  return d;
}

function dibujarPool(g, pool) {
  g.append(svg("rect", { x: pool.x, y: pool.y, width: pool.w, height: pool.h, class: "bpmn-pool" }));
  g.append(textoVertical(pool.nombre, pool.x + 15, pool.y + pool.h / 2, pool.h - 10, "bpmn-pool-t"));
  for (const c of pool.carriles || []) {
    g.append(svg("rect", { x: c.x, y: c.y, width: c.w, height: c.h, class: "bpmn-carril" }));
    if (c.nombre && (pool.carriles.length > 1 || c.nombre !== pool.nombre)) g.append(textoVertical(c.nombre, c.x + 14, c.y + c.h / 2, c.h - 8, "bpmn-carril-t"));
  }
}

function textoVertical(texto, x, y, largo, clase) {
  // La columna del título mide ~28 px: caben dos renglones. Si el texto pide tres, se achica la letra.
  const base = clase === "bpmn-pool-t" ? 13.5 : 13;
  const cabe = (fs) => Math.ceil((String(texto).length * 0.6 * fs * 1.15) / Math.max(20, largo - 8)) * fs * 1.1 <= 30; // 15 % de holgura por cortes de palabra
  const fs = [base, 12, 11, 10].find(cabe) || 10;
  const fo = svg("foreignObject", { x: x - largo / 2, y: y - 15, width: largo, height: 30, transform: `rotate(-90 ${x} ${y})` });
  fo.append(h("div", { class: clase, style: fs < base ? { fontSize: `${fs}px`, lineHeight: "1.05" } : null }, texto));
  return fo;
}

function dibujarFlujo(g, f, mensaje) {
  if (!f.puntos?.length) return;
  g.append(svg("polyline", {
    points: f.puntos.map((p) => p.join(",")).join(" "), class: mensaje ? "bpmn-msj" : "bpmn-flujo",
    "marker-end": mensaje ? "url(#bpmn-flecha-msj)" : "url(#bpmn-flecha)", "marker-start": mensaje ? "url(#bpmn-origen-msj)" : null,
  }));
  if (f.nombre) {
    const e = f.etiqueta?.w ? f.etiqueta : null;
    const [x, y] = e ? [e.x, e.y] : medio(f.puntos);
    const fo = svg("foreignObject", { x, y, width: Math.max(e?.w || 0, 70), height: Math.max(e?.h || 0, 20) });
    fo.append(h("div", { class: mensaje ? "bpmn-etq msj" : "bpmn-etq" }, f.nombre));
    g.append(fo);
  }
}

function dibujarNota(g, n) {
  if (n.puntos?.length) g.append(svg("polyline", { points: n.puntos.map((p) => p.join(",")).join(" "), class: "bpmn-asoc" }));
  g.append(svg("path", { d: `M${n.x + 12} ${n.y} H${n.x} V${n.y + n.h} H${n.x + 12}`, class: "bpmn-nota-borde" }));
  const fo = svg("foreignObject", { x: n.x + 4, y: n.y, width: n.w - 4, height: n.h });
  fo.append(h("div", { class: "bpmn-nota" }, n.texto));
  g.append(fo);
}

function dibujarNodo(raiz, n, esCuello) {
  const g = svg("g", { class: `bpmn-nodo t-${n.tipo}${n.clase ? ` c-${n.clase}` : ""}` });
  const cx = n.x + n.w / 2, cy = n.y + n.h / 2, r = Math.min(n.w, n.h) / 2;
  const tarea = ["tarea", "usuario", "servicio", "envio", "recepcion"].includes(n.tipo);
  if (tarea) {
    const c = CLASE[n.clase];
    g.append(svg("rect", { x: n.x, y: n.y, width: n.w, height: n.h, rx: 10, class: "bpmn-tarea", fill: c ? c.suave : "#fff" }));
    if (c) g.append(svg("rect", { x: n.x + 10, y: n.y, width: n.w - 20, height: 3.5, rx: 1.5, fill: c.color }));
    if (esCuello) g.append(svg("rect", { x: n.x - 5, y: n.y - 5, width: n.w + 10, height: n.h + 10, rx: 14, class: "bpmn-cuello-marco" }));
    if (ICONOS_TAREA[n.tipo]) {
      const ic = svg("g", { transform: `translate(${n.x + 7},${n.y + 8}) scale(0.95)`, class: "bpmn-icono" });
      ic.innerHTML = ICONOS_TAREA[n.tipo];
      g.append(ic);
    }
    const fo = svg("foreignObject", { x: n.x + 4, y: n.y + 4, width: n.w - 8, height: n.h - 8 });
    fo.append(h("div", { class: "bpmn-tarea-t" }, n.nombre));
    g.append(fo);
  } else if (n.tipo === "xor") {
    g.append(svg("path", { d: `M${cx} ${n.y} L${n.x + n.w} ${cy} L${cx} ${n.y + n.h} L${n.x} ${cy} Z`, class: "bpmn-xor" }));
    g.append(svg("path", { d: `M${cx - 7} ${cy - 7} l14 14 M${cx + 7} ${cy - 7} l-14 14`, class: "bpmn-xor-x" }));
  } else {
    const fin = n.tipo.startsWith("fin");
    const intermedio = n.tipo === "tiempo";
    g.append(svg("circle", { cx, cy, r, class: `bpmn-evento${fin ? " fin" : ""}` }));
    if (intermedio) g.append(svg("circle", { cx, cy, r: r - 3.5, class: "bpmn-evento-int" }));
    if (n.tipo.includes("tiempo")) {
      g.append(svg("circle", { cx, cy, r: r * 0.55, class: "bpmn-reloj" }));
      g.append(svg("path", { d: `M${cx} ${cy - r * 0.4} V${cy} L${cx + r * 0.3} ${cy + r * 0.15}`, class: "bpmn-reloj" }));
    } else if (n.tipo.includes("mensaje")) {
      const lleno = n.tipo === "fin_mensaje";
      g.append(svg("rect", { x: cx - 8, y: cy - 5.5, width: 16, height: 11, rx: 1, class: lleno ? "bpmn-sobre-lleno" : "bpmn-reloj" }));
      g.append(svg("path", { d: `M${cx - 7.5} ${cy - 5} ${cx} ${cy + 0.5} ${cx + 7.5} ${cy - 5}`, class: lleno ? "bpmn-sobre-linea" : "bpmn-reloj" }));
    } else if (n.tipo.includes("senal")) {
      g.append(svg("path", { d: `M${cx} ${cy - 8} L${cx + 8} ${cy + 6} L${cx - 8} ${cy + 6} Z`, class: "bpmn-reloj" }));
    }
  }
  if (!tarea && n.nombre) {
    const e = n.etiqueta?.w ? n.etiqueta : { x: n.x - 45, y: n.y + n.h + 4, w: n.w + 90, h: 34 };
    const fo = svg("foreignObject", { x: e.x, y: e.y, width: e.w, height: Math.max(e.h, 30) });
    fo.append(h("div", { class: "bpmn-etq centro" }, n.nombre));
    g.append(fo);
  }
  raiz.append(g);
  return g;
}

function textoTarea(n, st, recursos) {
  const c = CLASE[n.clase];
  const rec = recursos?.find((r) => r.id === (st?.recurso ?? n.recurso));
  return `<div class="t">${esc(n.nombre)}</div>`
    + (c ? `<div style="color:${c.texto};font-weight:650">${c.nombre}</div>` : "")
    + (st ? `<div>Espera en cola: <b>${num(st.espera_media_min, 1)} min</b> · duración: <b>${num(st.duracion_media_min, 1)} min</b></div>`
      + `<div>${num(st.casos_dia, 0)} casos al día${st.cola_max ? ` · cola máxima ${num(st.cola_max, 0)}` : ""}</div>` : "")
    + (rec ? `<div>Recurso: ${esc(rec.nombre)} (${num(rec.cantidad, 0)}), ocupado ${num(rec.utilizacion * 100, 0)} %</div>` : "");
}

// ---------- Geometría ----------
function polilinea(pts) {
  const acum = [0];
  for (let i = 1; i < pts.length; i++) acum.push(acum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { pts, acum, largo: acum[acum.length - 1] || 0 };
}

function puntoEn(pl, u) {
  const { pts, acum, largo } = pl;
  if (pts.length === 1 || !largo) return pts[0];
  const d = Math.max(0, Math.min(1, u)) * largo;
  let i = 1;
  while (i < acum.length - 1 && acum[i] < d) i++;
  const a = pts[i - 1], b = pts[i];
  const k = (d - acum[i - 1]) / ((acum[i] - acum[i - 1]) || 1);
  return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
}

function medio(pts) {
  const pl = polilinea(pts);
  const [x, y] = puntoEn(pl, 0.5);
  return [x + 4, y - 20];
}

function escenarioContingencia(c) {
  if (c === "bloqueo") return { evento: "E1", bloqueos: [{ salida_vial: "S", inicio: 1140, duracion: 180 }] };
  return { evento: c === "complejo" ? "E5" : "E2", bloqueos: [] };
}

// El motor escribe cifras sin separador de miles ("Bs 5502"): se muestran como en el resto ("5.502").
function conMiles(texto) { return String(texto).replace(/\d{4,}(?:[.,]\d+)?/g, (x) => num(Number(x.replace(",", ".")), 0)); }

function signoPct(x) {
  if (x === null || x === undefined || Number.isNaN(x)) return "—";
  return `${x > 0 ? "+" : x < 0 ? "−" : ""}${num(Math.abs(x), 0)} %`;
}

function plural(u, n) {
  if (Math.round(n) === 1) return u;
  return /[aeiou]$/.test(u) ? `${u}s` : `${u}es`;
}

function esc(s) { return String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]); }
