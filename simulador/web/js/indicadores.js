// Panel derecho: el resultado del escenario frente a la situación actual, y el estado en vivo de
// cada terminal mientras corre la animación.

import { h, num, bs, pct, hora, delta, htmlDelta, COLOR_TERM, STATUS, ICONO, poner } from "./util.js";
import { estadoTerminales } from "./escena.js";

const COMPONENTES = [
  ["acceso_pasajeros", "Viaje de los pasajeros a la terminal"],
  ["recorrido_buses", "Recorrido de los buses por la ciudad"],
  ["externalidad_urbana", "Congestión y emisiones en la ciudad"],
  ["transbordos", "Cambios de terminal con equipaje"],
  ["terminales_fijo", "Operación de las terminales y obras"],
  ["sistema_despacho", "Sistema de despacho"],
  ["falta_andenes", "Falta de andenes en la hora punta"],
];

export class Indicadores {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.vivo = null;
    this.ultimoEvento = -1;
  }

  render(res) {
    const { cat, entrada } = this.app;
    const k = res.kpis, ref = res.referencia?.kpis || {};
    const conf = cat.configuraciones.find((c) => c.id === entrada.configuracion);
    const ev = cat.eventos.find((e) => e.id === entrada.evento);
    const esHoy = entrada.configuracion === "A0" && !entrada.asignacion && entrada.despacho === null;
    const sufijo = esHoy ? "" : "frente a hoy";

    const etiquetas = [ev?.nombre, entrada.anio !== 2026 ? `Año ${entrada.anio}` : null];
    for (const b of entrada.bloqueos || []) {
      const s = cat.salidas_viales.find((x) => x.id === b.salida_vial);
      etiquetas.push({ critico: true, t: `Bloqueo ${s?.nombre?.split(" (")[0] || b.salida_vial} ${hora(b.inicio)}–${hora(b.inicio + b.duracion)}` });
    }
    const cambiados = Object.keys(entrada.parametros || {}).length;
    if (cambiados) etiquetas.push(`${cambiados} supuesto${cambiados > 1 ? "s" : ""} cambiado${cambiados > 1 ? "s" : ""}`);

    const dCosto = delta(k.costo_social_bs_dia, ref.costo_social_bs_dia, { fmt: (x) => num(x, 0) });
    const heroe = h("div", { class: "heroe" },
      h("div", { class: "rotulo", title: "Suma de lo que cuesta el sistema en un día a pasajeros, operadores y ciudad (tiempo, pasajes, combustible, congestión, operación de terminales e inversión anualizada)." },
        "Costo social del sistema", h("span", { style: { color: "var(--tinta-3)" } }, "· por día")),
      h("div", { class: "valor num" }, num(k.costo_social_bs_dia, 0), h("small", {}, "Bs")),
      h("div", { html: esHoy ? `<span class="delta igual">Es la línea base de comparación</span>` : htmlDelta(dCosto, sufijo) }),
      !esHoy && dCosto && dCosto.clase !== "igual" ? h("div", { class: "nota" },
        dCosto.d < 0 ? `Ahorra unos ${bs(-dCosto.d * 365)} al año (${pct(-dCosto.rel * 100)} menos que hoy).` : `Cuesta unos ${bs(dCosto.d * 365)} más al año que hoy.`) : null,
      (entrada.bloqueos || []).length ? h("div", { class: "nota" }, "Es el costo de un día tipo según el modelo de eficiencia del documento; el efecto del bloqueo se mide abajo, en la operación.") : null,
    );

    const mosaicos = h("div", { class: "mosaicos" },
      this.mosaico("Buses esperando en la calle", k.bus_min_en_calle, ref.bus_min_en_calle, "bus-min", { dec: 1, ayuda: "Suma de minutos que los buses pasan esperando un andén libre, fuera de él. 60 bus-min = un bus parado una hora o 6 buses 10 minutos.", sufijo }),
      this.mosaico("Cola máxima en la calle", k.cola_max_calle, ref.cola_max_calle, "buses", { dec: 1, ayuda: "El mayor número de buses esperando a la vez.", sufijo }),
      this.mosaico("Salidas con más de 5 min de atraso", k.salidas_atrasadas_5min, ref.salidas_atrasadas_5min, "salidas", { dec: 1, sufijo }),
      this.mosaico("Distancia media del pasajero a su terminal", k.acceso_medio_km, ref.acceso_medio_km, "km", { dec: 2, ayuda: "Por calle, desde las 233 zonas de la ciudad, pesadas por su tamaño.", sufijo }),
      this.mosaico("Ciudad que queda a más de 1 km extra", k.pct_pierde_mas_1km, ref.pct_pierde_mas_1km, "%", { dec: 1, ayuda: "Porcentaje de la mancha urbana cuya terminal queda más de 1 km más lejos que hoy.", sufijo }),
      this.mosaico("Inversión pendiente", k.capex_pendiente_bs, ref.capex_pendiente_bs, "", { fmt: bs, ayuda: "CAPEX que falta gastar. Los Bs 174 M ya gastados en Caza y Pesca no cuentan: es costo hundido.", sufijo }),
    );

    poner(this.raiz, 
      h("div", { class: "titulo-escenario" },
        h("div", { class: "sobre" }, `Configuración ${conf?.id || ""}${conf?.es_propuesta ? " · propuesta del trabajo" : ""}`),
        h("h2", {}, conf?.nombre || "Configuración personalizada"),
        h("div", { class: "etiquetas" }, etiquetas.filter(Boolean).map((e) => typeof e === "string" ? h("span", { class: "etq" }, e) : h("span", { class: `etq${e.critico ? " critico" : ""}` }, e.t)))),
      heroe,
      mosaicos,
      this.bloqueEnVivo(res),
      (entrada.bloqueos || []).length ? this.bloqueBloqueo(k, ref) : null,
      this.bloqueDesglose(k, ref, esHoy),
      this.bloqueInterprovincial(k),
      this.bloqueBitacora(),
      res.avisos?.length ? h("div", { class: "bloque" }, h("h3", {}, "Lo que hay que saber de este resultado"), h("ul", { class: "avisos" }, res.avisos.map((a) => h("li", {}, a)))) : null,
      h("div", { class: "bloque", style: { borderBottom: 0 } }, h("p", { class: "sub", style: { margin: 0 } },
        `Promedio de ${num(res.entrada?.replicas ?? entrada.replicas, 0)} días simulados; la animación muestra uno (semilla ${res.traza?.semilla ?? entrada.semilla}). Cálculo: ${num(res.tiempo_calculo_ms ?? 0, 0)} ms.`)),
    );
    this.ultimoEvento = -1;
    this.actualizarVivo(this.app.t, true);
  }

  mosaico(rotulo, v, r, unidad, { dec = 1, fmt = null, ayuda = null, sufijo = "frente a hoy", menorEsMejor = true } = {}) {
    const f = fmt || ((x) => num(x, dec));
    const dl = delta(v, r, { fmt: f, menorEsMejor, umbral: 0.05 });
    return h("div", { class: "mosaico", "data-ayuda": ayuda ? "1" : null, title: ayuda || null },
      h("div", { class: "rotulo" }, rotulo),
      h("div", { class: "valor num" }, f(v), unidad ? h("small", {}, unidad) : null),
      sufijo && dl ? h("div", { html: htmlDelta(dl, "") }) : null);
  }

  bloqueDesglose(k, ref, esHoy) {
    const d = k.desglose_costo || {}, dr = ref.desglose_costo || {};
    const filas = COMPONENTES.filter(([c]) => (d[c] ?? 0) !== 0 || (dr[c] ?? 0) !== 0);
    const difs = filas.map(([c]) => (d[c] ?? 0) - (dr[c] ?? 0));
    const max = Math.max(1, ...difs.map(Math.abs));
    return h("div", { class: "bloque" },
      h("h3", {}, esHoy ? "¿De qué está hecho el costo?" : "¿Dónde está la diferencia con hoy?"),
      h("p", { class: "sub" }, esHoy ? "Bolivianos por día, por componente." : "Azul: se ahorra frente a hoy. Rojo: cuesta más. Bolivianos por día."),
      h("div", { class: "desglose" }, filas.map(([c, nombre], i) => {
        const df = difs[i];
        const ancho = (Math.abs(df) / max) * 50;
        return h("div", { class: "fila", title: `${nombre}: ${num(d[c] ?? 0, 0)} Bs/día (hoy ${num(dr[c] ?? 0, 0)})` },
          h("span", { class: "n" }, nombre, h("b", {}, esHoy ? num(d[c] ?? 0, 0) : `${df > 0 ? "+" : df < 0 ? "−" : ""}${num(Math.abs(df), 0)}`)),
          esHoy ? h("div", { class: "barra-div" }, h("div", { class: "b peor", style: { left: "0", width: `${((d[c] ?? 0) / Math.max(1, ...filas.map(([x]) => d[x] ?? 0))) * 100}%`, background: "var(--tinta-3)", borderRadius: "0 4px 4px 0" } }))
            : h("div", { class: "barra-div" }, h("div", { class: "eje" }),
              Math.abs(df) > 0.5 ? h("div", { class: `b ${df < 0 ? "mejor" : "peor"}`, style: df < 0 ? { right: "50%", width: `${ancho}%` } : { left: "50%", width: `${ancho}%` } }) : null));
      })),
      esHoy ? null : h("div", { class: "ejes" }, h("span", {}, "ahorra"), h("span", {}, "cuesta más")),
    );
  }

  bloqueBloqueo(k, ref) {
    const b = k.bloqueo || {}, br = ref.bloqueo || {};
    const fila = (n, v, r, unidad = "") => h("div", { class: "fila" }, h("span", {}, n), h("b", {}, `${num(v ?? 0, 0)}${unidad}`, r !== undefined && r !== null && r !== v ? h("span", { style: { color: "var(--tinta-3)", fontWeight: 500 } }, ` · hoy ${num(r, 0)}`) : null));
    return h("div", { class: "bloque" },
      h("h3", {}, h("span", { class: "icono-estado", style: { color: STATUS.critico }, html: ICONO.alerta }), "Efecto del bloqueo"),
      h("p", { class: "sub" }, "Un bus que no puede salir se queda en su andén con los pasajeros a bordo y deja sin lugar a los demás corredores."),
      h("div", { class: "lista-datos" },
        fila("Buses retenidos en andén", b.buses_retenidos, br.buses_retenidos),
        fila("Minutos de andén ocupados por buses retenidos", b.bus_min_retenidos_en_anden, br.bus_min_retenidos_en_anden),
        fila("Pasajeros varados a la vez (máximo)", b.pasajeros_varados_max, br.pasajeros_varados_max),
        fila("Salidas reprogramadas", b.salidas_reprogramadas, br.salidas_reprogramadas),
        fila("Salidas que usaron Caza y Pesca como reserva", b.salidas_a_reserva, br.salidas_a_reserva)));
  }

  bloqueInterprovincial(k) {
    const ip = k.interprovincial;
    if (!ip) return null;
    const pol = (this.app.cat.politicas_interprovincial || []).find((p) => p.id === ip.politica);
    return h("div", { class: "bloque" },
      h("h3", {}, "Interprovincial"),
      h("p", { class: "sub" }, pol?.nombre || ip.politica),
      h("div", { class: "lista-datos" },
        h("div", { class: "fila" }, h("span", {}, "Salidas por día"), h("b", {}, num(ip.salidas, 0))),
        h("div", { class: "fila" }, h("span", {}, "Asientos ocupados"), h("b", {}, pct(ip.ocupacion_pct, 0))),
        h("div", { class: "fila" }, h("span", {}, "Espera media del pasajero"), h("b", {}, `${num(ip.espera_media_min, 0)} min`)),
        ip.espera_p95_min ? h("div", { class: "fila" }, h("span", {}, "Espera del 5 % que más espera"), h("b", {}, `${num(ip.espera_p95_min, 0)} min`)) : null,
        ip.costo_por_pasajero_bs ? h("div", { class: "fila" }, h("span", {}, "Costo de operación por pasajero"), h("b", {}, `Bs ${num(ip.costo_por_pasajero_bs, 2)}`)) : null));
  }

  bloqueEnVivo(res) {
    const terms = this.app.cat.terminales;
    const activas = new Set((res.traza?.vehiculos || []).map((v) => v.terminal));
    const andenes = res.kpis?.andenes || {};
    this.vivo = {};
    const tarjetas = terms.map((t) => {
      const n = andenes[t.id] ?? t.andenes_base;
      const pista = h("div", { class: "pista" }, Array.from({ length: n }, () => h("i")));
      const rot = h("b", { class: "num" }, `0/${n}`);
      const datos = h("div", { class: "datos" });
      this.vivo[t.id] = { pista, rot, datos, n };
      const serieT = res.traza?.serie?.en_anden?.[t.id] || [];
      const pico = serieT.length ? Math.max(...serieT) : undefined;
      return h("div", { class: "term", "data-activa": activas.has(t.id) ? "1" : "0" },
        h("div", { class: "cab" }, h("span", { class: "dot", style: { background: COLOR_TERM[t.id] } }), t.corto,
          h("span", { class: "rol" }, activas.has(t.id) ? (pico !== undefined ? `máximo a la vez: ${num(pico, 0)}` : "") : "sin salidas")),
        activas.has(t.id) ? h("div", { class: "medidor" }, h("div", { class: "rot" }, h("span", {}, "Andenes ocupados ahora"), rot), pista) : null,
        activas.has(t.id) ? datos : null);
    });
    this.relojVivo = h("span", { class: "num" }, "");
    return h("div", { class: "bloque" },
      h("h3", {}, "Las terminales a las ", this.relojVivo),
      h("p", { class: "sub" }, "Sigue a la animación del mapa."),
      h("div", { class: "terms" }, tarjetas));
  }

  bloqueBitacora() {
    this.bitacora = h("ul", { class: "bitacora" });
    return h("div", { class: "bloque" }, h("h3", {}, "Lo que va pasando"), this.bitacora);
  }

  actualizarVivo(t, forzar = false) {
    const esc = this.app.escena;
    if (!esc || !this.vivo) return;
    if (this.relojVivo) this.relojVivo.textContent = hora(t);
    const est = estadoTerminales(esc, t);
    for (const [id, v] of Object.entries(this.vivo)) {
      const e = est[id] || { anden: 0, calle: 0, pax: 0, retenidos: 0 };
      v.rot.textContent = `${e.anden}/${v.n}`;
      const col = COLOR_TERM[id];
      [...v.pista.children].forEach((c, i) => {
        c.style.background = i < e.anden - e.retenidos ? col : i < e.anden ? STATUS.critico : "";
      });
      v.datos.innerHTML = `<span><b>${num(e.pax, 0)}</b> pasajeros</span>` +
        (e.calle ? `<span class="alerta"><b style="color:inherit">${e.calle}</b> en la calle</span>` : `<span>Nadie en la calle</span>`) +
        (e.retenidos ? `<span style="color:var(--critico-texto)"><b style="color:inherit">${e.retenidos}</b> retenidos</span>` : "");
    }
    // bitácora: eventos hasta t
    const evs = esc.eventos.filter((e) => e.t <= t);
    if (forzar || evs.length !== this.ultimoEvento) {
      const nuevos = evs.length > this.ultimoEvento && this.ultimoEvento >= 0;
      this.ultimoEvento = evs.length;
      const items = evs.slice(-30).reverse().map((e, i) => h("li", { "data-tipo": e.tipo, class: nuevos && i === 0 ? "nuevo" : null },
        h("span", { class: "h" }, hora(e.t)), h("span", { class: "m" }), h("span", {}, e.texto)));
      this.bitacora.replaceChildren(...(items.length ? items : [h("li", { class: "vacio", style: { display: "block" } }, `Nada todavía. La traza tiene ${esc.eventos.length} hechos en el día.`)]));
    }
  }
}
