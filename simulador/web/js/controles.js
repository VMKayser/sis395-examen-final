// Panel izquierdo: el escenario se arma en seis pasos numerados. Cada paso se pliega y muestra en su
// cabecera lo que está elegido, así el escenario completo se lee de un vistazo sin abrir nada.

import { h, num, hora, duracion, ESTADOS, COLOR_TERM, esc, poner } from "./util.js";

const TERMS = ["DEP", "INT", "NUE"];
const POLITICA_CORTA = { horario_operador: "Horario propio de cada operador", rol_compartido: "Rol compartido entre operadores", por_llenado: "Sale cuando se llena" };
const POLITICA_BOTON = { horario_operador: "Horario propio", rol_compartido: "Rol compartido", por_llenado: "Al llenarse" };

export class Controles {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.filtro = "";
    this.abiertas = new Set(["Demanda"]);
    this.abiertos = new Set(["conf", "dia", "bloqueo"]);
  }

  configActual() {
    return this.app.cat.configuraciones.find((c) => c.id === this.app.entrada.configuracion);
  }
  asignacionEfectiva() {
    return { ...(this.configActual()?.asignacion || {}), ...(this.app.entrada.asignacion || {}) };
  }
  abrir(id) { this.abiertos.add(id); this.render(); if (id === "sup") this.app.cargarSensibilidad(); }

  render() {
    const { cat, entrada } = this.app;
    const sinMotor = this.app.modo !== "motor";
    const scroll = this.raiz.scrollTop;
    poner(this.raiz,
      sinMotor ? h("div", {
        class: "aviso-modo",
        html: `<b>Modo sin motor.</b> Se muestran resultados ya calculados con los valores base. Para mover supuestos, años o bloqueos, inicie el motor: <code>.venv/bin/python simulador/servidor.py</code>`,
      }) : null,
      h("div", { class: "intro-izq" },
        h("h2", {}, "Arme el escenario"),
        h("p", {}, "Elija cada parte. El mapa y los indicadores se recalculan solos.")),
      this.pasoConfig(cat, entrada, sinMotor),
      this.pasoEvento(cat, entrada),
      this.pasoBloqueo(cat, entrada, sinMotor),
      this.pasoInterprovincial(cat, entrada, sinMotor),
      this.pasoAnio(entrada, sinMotor),
      this.pasoSupuestos(cat, entrada, sinMotor),
    );
    this.raiz.scrollTop = scroll;
  }

  paso(n, id, titulo, resumen, modificado, ...cuerpo) {
    const abierto = this.abiertos.has(id);
    const armar = typeof cuerpo[0] === "function" ? cuerpo[0] : null;
    const panel = h("div", { class: "paso-cuerpo" }, armar ? (abierto ? armar() : null) : cuerpo);
    const cab = h("button", {
      class: "paso-cab", "aria-expanded": abierto ? "true" : "false",
      onclick: () => {
        const si = cab.getAttribute("aria-expanded") !== "true";
        cab.setAttribute("aria-expanded", si ? "true" : "false");
        si ? this.abiertos.add(id) : this.abiertos.delete(id);
        if (si && armar && !panel.firstChild) poner(panel, ...armar());
        if (si && id === "sup") this.app.cargarSensibilidad();
      },
    },
      h("span", { class: "paso-n" }, String(n)),
      h("span", { class: "paso-t" }, h("b", {}, titulo), h("small", { title: resumen }, resumen)));
    return h("section", { class: "paso", "data-paso": id, "data-modificado": modificado ? "1" : "0" },
      cab, panel);
  }

  // ---------- 1. Configuración ----------
  pasoConfig(cat, entrada, sinMotor) {
    const personal = !!(entrada.asignacion && Object.keys(entrada.asignacion).length) || entrada.despacho !== null || entrada.via_sur !== null;
    const conf = this.configActual() || {};
    const tarjetas = cat.configuraciones.map((c) => {
      const marcado = c.id === entrada.configuracion;
      const usa = new Set(Object.values(c.asignacion));
      return h("button", {
        class: "config", role: "radio", "aria-checked": marcado ? "true" : "false",
        onclick: () => this.app.cambiar({ configuracion: c.id, asignacion: null, despacho: null, via_sur: null, politica_interprovincial: null }),
      },
        h("span", { class: "id" }, c.id),
        h("div", { class: "nombre" }, c.nombre, c.es_propuesta ? h("span", { class: "pildora" }, "Propuesta") : null,
          marcado && personal ? h("span", { class: "pildora suave" }, "Modificada") : null),
        h("div", { class: "desc" }, c.descripcion),
        h("div", { class: "puntos", title: `Terminales con salidas: ${[...usa].map((t) => cat.terminales.find((x) => x.id === t)?.corto || t).join(", ")}` },
          TERMS.map((t) => h("i", { style: { background: usa.has(t) ? COLOR_TERM[t] : null } }))),
      );
    });

    const asig = this.asignacionEfectiva();
    const despacho = entrada.despacho ?? conf.despacho;
    const viaSur = entrada.via_sur ?? conf.via_sur;
    const tabla = h("table", { class: "asignacion" },
      h("thead", {}, h("tr", {}, h("th", {}, "Servicio"), TERMS.map((t) => h("th", { title: cat.terminales.find((x) => x.id === t)?.nombre }, cat.terminales.find((x) => x.id === t)?.corto?.split(" ")[0] || t)))),
      h("tbody", {}, cat.grupos.map((g) => h("tr", {},
        h("td", { title: (g.destinos || []).join(", ") }, g.nombre),
        TERMS.map((t) => h("td", {}, h("input", {
          type: "radio", name: `asig-${g.id}`, checked: asig[g.id] === t, disabled: sinMotor, style: { "--c": COLOR_TERM[t] },
          "aria-label": `${g.nombre} sale de ${t}`,
          onchange: () => this.app.cambiar({ asignacion: { ...(this.app.entrada.asignacion || {}), [g.id]: t } }),
        })))))),
    );
    const detalle = h("details", { class: "categoria", open: personal ? true : null },
      h("summary", {}, "Personalizar qué sale de dónde", personal ? h("span", { class: "cuenta" }, "cambiado") : null),
      tabla,
      h("label", { class: "interruptor" },
        h("span", {}, "Despacho coordinado", h("small", {}, "Turnos de andén e información única")),
        h("input", { type: "checkbox", checked: !!despacho, disabled: sinMotor, onchange: (e) => this.app.cambiar({ despacho: e.target.checked }) })),
      h("label", { class: "interruptor" },
        h("span", {}, "Vía directa al sur", h("small", {}, "De Caza y Pesca a la RN5 (Bs 100 a 140 M)")),
        h("input", { type: "checkbox", checked: !!viaSur, disabled: sinMotor, onchange: (e) => this.app.cambiar({ via_sur: e.target.checked }) })),
      personal ? h("button", { class: "enlace", onclick: () => this.app.cambiar({ asignacion: null, despacho: null, via_sur: null }) }, `Volver a la configuración ${conf.id}`) : null,
    );
    return this.paso(1, "conf", "Cómo se organizan las terminales",
      `${conf.id || "?"} · ${conf.nombre || "Personalizada"}${personal ? " (modificada)" : ""}`, entrada.configuracion !== "A0" || personal,
      h("div", { class: "configs", role: "radiogroup", "aria-label": "Configuración de las terminales" }, tarjetas),
      detalle);
  }

  // ---------- 2. Día ----------
  pasoEvento(cat, entrada) {
    const ev = cat.eventos.find((e) => e.id === entrada.evento);
    return this.paso(2, "dia", "Qué pasa ese día", ev?.nombre || entrada.evento, entrada.evento !== "E1",
      h("div", { class: "chips" }, cat.eventos.map((e) => h("button", {
        class: "chip", "aria-pressed": e.id === entrada.evento ? "true" : "false", title: e.descripcion,
        onclick: () => this.app.cambiar({ evento: e.id }),
      }, e.nombre))),
      ev ? h("p", { class: "ayuda" }, ev.descripcion, ev.fuente ? ` Fuente: ${ev.fuente}.` : "") : null);
  }

  // ---------- 3. Bloqueo ----------
  pasoBloqueo(cat, entrada, sinMotor) {
    const b = entrada.bloqueos?.[0] || null;
    const sb = b ? cat.salidas_viales.find((x) => x.id === b.salida_vial) : null;
    const opciones = [{ id: null, nombre: "Ninguno" }, ...cat.salidas_viales];
    const chips = h("div", { class: "chips" }, opciones.map((s) => {
      const activo = s.id === null ? !b : b?.salida_vial === s.id;
      const disponible = !sinMotor || s.id === null || this.app.disponibleSinMotor({ ...entrada, bloqueos: [{ salida_vial: s.id, inicio: 1140, duracion: 180 }] });
      return h("button", {
        class: `chip${s.id ? " critico" : ""}`, "aria-pressed": activo ? "true" : "false", disabled: !disponible || null,
        title: s.lleva_a ? `Lleva a: ${s.lleva_a}` : "Sin bloqueo",
        onclick: () => this.app.cambiar({ bloqueos: s.id ? [{ salida_vial: s.id, inicio: b?.inicio ?? 1140, duracion: b?.duracion ?? 180 }] : [] }),
      }, s.id ? s.nombre.split(" (")[0] : s.nombre);
    }));
    const campos = b ? [
      h("div", { class: "campo" },
        h("label", {}, "Empieza", h("b", {}, hora(b.inicio))),
        h("input", {
          type: "range", min: 300, max: 1380, step: 15, value: b.inicio, disabled: sinMotor, "aria-label": "Hora de inicio del bloqueo",
          oninput: (e) => { e.target.previousSibling.lastChild.textContent = hora(+e.target.value); },
          onchange: (e) => this.app.cambiar({ bloqueos: [{ ...b, inicio: +e.target.value }] }),
        })),
      h("div", { class: "campo" },
        h("label", {}, "Dura", h("b", {}, duracion(b.duracion))),
        h("input", {
          type: "range", min: 30, max: 600, step: 15, value: b.duracion, disabled: sinMotor, "aria-label": "Duración del bloqueo",
          oninput: (e) => { e.target.previousSibling.lastChild.textContent = duracion(+e.target.value); },
          onchange: (e) => this.app.cambiar({ bloqueos: [{ ...b, duracion: +e.target.value }] }),
        })),
    ] : [];
    return this.paso(3, "bloqueo", "Bloqueo de carretera",
      b ? `${sb?.nombre?.split(" (")[0] || b.salida_vial} · ${hora(b.inicio)} a ${hora(b.inicio + b.duracion)}` : "Ninguno", !!b,
      chips, ...campos,
      h("p", { class: "ayuda" }, "Mientras dura el bloqueo, ningún bus cruza esa salida. También puede hacer clic en una salida del mapa."));
  }

  // ---------- 4. Interprovincial ----------
  pasoInterprovincial(cat, entrada, sinMotor) {
    const pol = entrada.politica_interprovincial ?? this.app.politicaPorDefecto();
    const ficha = (cat.politicas_interprovincial || []).find((p) => p.id === pol);
    return this.paso(4, "ip", "Salidas interprovinciales", POLITICA_CORTA[pol] || ficha?.nombre || pol, entrada.politica_interprovincial !== null,
      h("div", { class: "segmentado", role: "group", "aria-label": "Cómo salen los buses interprovinciales" }, (cat.politicas_interprovincial || []).map((p) => h("button", {
        "aria-pressed": p.id === pol ? "true" : "false", disabled: sinMotor || null, title: p.nombre,
        onclick: () => this.app.cambiar({ politica_interprovincial: p.id }),
      }, POLITICA_BOTON[p.id] || p.nombre))),
      h("p", { class: "ayuda" }, ficha?.nombre || "",
        entrada.politica_interprovincial === null ? " (la que usa esta configuración)" : ""));
  }

  // ---------- 5. Año ----------
  pasoAnio(entrada, sinMotor) {
    return this.paso(5, "anio", "Año y crecimiento de la demanda", `${entrada.anio} · crecimiento ${entrada.crecimiento}`,
      entrada.anio !== 2026 || entrada.crecimiento !== "base",
      h("div", { class: "campo", style: { marginTop: 0 } },
        h("label", {}, "Año simulado", h("b", {}, String(entrada.anio))),
        h("input", {
          type: "range", min: 2026, max: 2050, step: 1, value: entrada.anio, disabled: sinMotor, "aria-label": "Año simulado",
          oninput: (e) => { e.target.previousSibling.lastChild.textContent = e.target.value; },
          onchange: (e) => this.app.cambiar({ anio: +e.target.value }),
        })),
      h("div", { class: "segmentado", style: { marginTop: "8px" } }, ["bajo", "base", "alto"].map((c) => h("button", {
        "aria-pressed": c === entrada.crecimiento ? "true" : "false", disabled: sinMotor || null,
        onclick: () => this.app.cambiar({ crecimiento: c }),
      }, `Crecimiento ${c}`))));
  }

  // ---------- 6. Supuestos ----------
  pasoSupuestos(cat, entrada, sinMotor) {
    const cambiados = Object.entries(entrada.parametros || {});
    return this.paso(6, "sup", "Supuestos del modelo",
      cambiados.length ? `${cambiados.length} cambiado${cambiados.length > 1 ? "s" : ""}: ${cambiados.map(([id]) => cat.parametros.find((x) => x.id === id)?.nombre || id).join(", ")}` : "Todos en su valor base",
      cambiados.length > 0, () => this.cuerpoSupuestos(cat, sinMotor, cambiados));
  }

  cuerpoSupuestos(cat, sinMotor, cambiados) {
    const buscar = h("input", {
      class: "buscar", type: "search", placeholder: `Buscar entre ${cat.parametros.length} supuestos…`, value: this.filtro, "aria-label": "Buscar un supuesto",
      oninput: (e) => { this.filtro = e.target.value; this.renderLista(lista); },
    });
    const lista = h("div", {});
    this.renderLista(lista);
    const chipsCambiados = cambiados.length ? h("div", { class: "cambiados" },
      cambiados.map(([id, v]) => {
        const p = cat.parametros.find((x) => x.id === id);
        return h("span", { class: "chip-x", title: `Base: ${fmtParam(p?.base, p || {})} ${p?.unidad || ""}` },
          p?.nombre || id, h("b", {}, `${fmtParam(v, p || {})}`),
          h("button", { "aria-label": `Volver ${p?.nombre || id} a su valor base`, onclick: () => { const n = { ...this.app.entrada.parametros }; delete n[id]; this.app.cambiar({ parametros: n }); } }, "×"));
      }),
      h("button", { class: "enlace", onclick: () => this.app.cambiar({ parametros: {} }) }, "Restablecer todos")) : null;
    return [
      this.app.vista !== "ysi" ? h("div", { class: "puente-ysi" },
        h("span", {}, h("b", {}, "¿Cuáles importan?"), " Vea qué supuestos pueden cambiar la conclusión."),
        h("button", { class: "boton chico", onclick: () => this.app.ponerVista("ysi") }, "¿Y si…?")) : null,
      chipsCambiados,
      h("div", { class: "chips", style: { marginBottom: "10px", gap: "5px" } },
        Object.entries(ESTADOS).map(([k, v]) => h("span", { class: "estado", "data-e": k, title: textoEstado(k) }, v))),
      buscar, lista,
    ];
  }

  // Peso de cada supuesto sobre el margen de la propuesta (0 a 3), según la sensibilidad cargada.
  pesos() {
    const sens = this.app.sens;
    if (!sens?.parametros) return null;
    const imp = Object.fromEntries(sens.parametros.map((q) => [q.id, Math.max(Math.abs(q.efecto_margen_bs_dia?.bajo || 0), Math.abs(q.efecto_margen_bs_dia?.alto || 0))]));
    const max = Math.max(1, ...Object.values(imp));
    return { imp, nivel: (id) => { const v = imp[id] || 0; return v <= 0.5 ? 0 : v >= 0.4 * max ? 3 : v >= 0.1 * max ? 2 : 1; }, fichas: Object.fromEntries(sens.parametros.map((q) => [q.id, q])) };
  }

  renderLista(contenedor) {
    const { cat, entrada } = this.app;
    const sinMotor = this.app.modo !== "motor";
    const pesos = this.pesos();
    const f = this.filtro.trim().toLowerCase();
    const cats = cat.categorias_parametros?.length ? cat.categorias_parametros : [...new Set(cat.parametros.map((p) => p.categoria))];
    const grupos = cats.map((c) => {
      let ps = cat.parametros.filter((p) => p.categoria === c && (!f || `${p.nombre} ${p.fuente} ${p.id} ${p.explicacion || ""}`.toLowerCase().includes(f)));
      if (!ps.length) return null;
      if (pesos) ps = [...ps].sort((a, b) => (pesos.imp[b.id] || 0) - (pesos.imp[a.id] || 0));
      const cambiados = ps.filter((p) => entrada.parametros?.[p.id] !== undefined).length;
      const d = h("details", { class: "categoria", open: f || this.abiertas.has(c) ? true : null },
        h("summary", {}, c, h("span", { class: "cuenta" }, cambiados ? `${cambiados} cambiado${cambiados > 1 ? "s" : ""} · ${ps.length}` : String(ps.length))),
        ps.map((p) => this.param(p, entrada.parametros?.[p.id], sinMotor, pesos)));
      d.addEventListener("toggle", () => { d.open ? this.abiertas.add(c) : this.abiertas.delete(c); });
      return d;
    });
    contenedor.replaceChildren(...grupos.filter(Boolean));
    if (!contenedor.children.length) contenedor.append(h("p", { class: "vacio" }, "Ningún supuesto coincide con la búsqueda."));
  }

  param(p, valorCambiado, sinMotor, pesos) {
    const val = valorCambiado ?? p.base;
    const lo = Math.min(p.bajo, p.base), hi = Math.max(p.alto, p.base);
    const fijo = lo === hi;
    const min = fijo ? p.base * 0.5 : lo, max = fijo ? p.base * 1.5 || 1 : hi;
    const enteros = [p.base, p.bajo, p.alto].every(Number.isInteger) && max - min <= 400;
    const paso = enteros ? Math.max(1, Math.round(p.paso || 1)) : p.paso || (max - min) / 100 || 1;
    const fmt = (x) => fmtParam(x, p);
    const pos = (x) => `${((x - min) / (max - min || 1)) * 100}%`;
    const valor = h("span", { class: "v" }, fmt(val), " ", h("small", {}, unidadLegible(p)));
    const rango = h("input", {
      type: "range", min, max, step: paso, value: val, disabled: sinMotor,
      "aria-label": p.nombre,
      oninput: (e) => { valor.firstChild.textContent = fmt(+e.target.value); },
      onchange: (e) => {
        const v = +e.target.value;
        const nuevos = { ...(this.app.entrada.parametros || {}) };
        if (Math.abs(v - p.base) < paso / 2) delete nuevos[p.id]; else nuevos[p.id] = v;
        this.app.cambiar({ parametros: nuevos });
      },
    });
    const ficha = pesos?.fichas?.[p.id];
    const nivel = pesos ? pesos.nivel(p.id) : null;
    const quiebres = (ficha?.quiebres || []).filter((q) => q.valor > min && q.valor < max);
    const textoPeso = nivel === null ? "" : ficha?.afecta === "operacion" ? "Solo cambia la operación del día, no el costo social."
      : ficha?.afecta === "procesos" ? "Cambia los tiempos de los procesos (vista «Procesos»), no el costo social."
      : nivel === 0 ? "Casi no mueve el costo social." : `Dentro de su rango mueve la ventaja de la propuesta hasta Bs ${num(pesos.imp[p.id], 0)} por día.`;
    return h("div", { class: "param", "data-cambiado": valorCambiado !== undefined ? "1" : "0" },
      h("div", { class: "cab" },
        h("span", { class: "n" }, p.nombre),
        valor,
        valorCambiado !== undefined ? h("button", {
          class: "restablecer", title: `Volver al valor base (${fmt(p.base)})`, "aria-label": "Restablecer",
          onclick: () => { const n = { ...this.app.entrada.parametros }; delete n[p.id]; this.app.cambiar({ parametros: n }); },
        }, "↺") : null),
      h("div", { class: "riel" },
        rango,
        h("div", { class: "marcas" },
          !fijo ? [h("i", { style: { left: pos(lo) } }), h("i", { class: "base", style: { left: pos(p.base) } }), h("i", { style: { left: pos(hi) } })] : [],
          quiebres.map((q) => h("i", { class: "quiebre", style: { left: pos(q.valor) }, title: `En ${fmt(q.valor)} pasa a ganar ${q.despues}` })))),
      h("div", { class: "pie" },
        h("span", { class: "estado", "data-e": p.estado, title: textoEstado(p.estado) }, ESTADOS[p.estado] || p.estado),
        nivel !== null && !["operacion", "procesos"].includes(ficha?.afecta) ? h("span", { class: "peso", title: textoPeso, "aria-label": `Peso ${nivel} de 3` },
          [1, 2, 3].map((i) => h("i", { class: i <= nivel ? "si" : null }))) : null,
        h("span", { class: "rango" }, fijo ? `Valor fijo ${fmt(p.base)}` : `${fmt(lo)} · ${fmt(p.base)} · ${fmt(hi)}`)),
      h("div", { class: "explica", title: p.fuente ? `Fuente: ${p.fuente}` : "" }, p.explicacion || "",
        quiebres.length ? h("span", { style: { color: "var(--critico-texto)", fontWeight: 600 } }, ` Si pasa de ${quiebres.map((q) => enteros ? num(q.valor, Math.abs(q.valor - Math.round(q.valor)) < 0.05 ? 0 : 1) : fmt(q.valor)).join(" o ")}, cambia la configuración más barata.`) : null,
        p.fuente ? h("span", { style: { color: "var(--tinta-3)" } }, ` Fuente: ${p.fuente}`) : null),
    );
  }
}

export function fmtParam(x, p) {
  if (x === null || x === undefined) return "—";
  const u = (p.unidad || "").toLowerCase();
  if (u.includes("fracci")) return `${num(x * 100, 0)} %`;
  if (u === "anual") return `${num(x * 100, 1)} %`;
  if (Math.abs(x) >= 1e6) return `${num(x / 1e6, 1)} M`;
  return num(x, Math.abs(x) >= 100 ? 0 : 2);
}

// La unidad tal como se lee junto al número (las fracciones ya se muestran en %).
export function unidadLegible(p) {
  const u = (p.unidad || "").toLowerCase();
  if (u.includes("fracci") || u === "anual") return "";
  return p.unidad || "";
}

function textoEstado(e) {
  return {
    verificado: "Dato con fuente oficial o publicada que se pudo comprobar.",
    reportado: "Dato aportado para el caso o por un actor; no se midió.",
    estimado: "Calculado a partir de datos parciales.",
    supuesto: "Valor razonado sin dato; el trabajo de campo (Anexo A) debe medirlo.",
  }[e] || "";
}

export { esc };
