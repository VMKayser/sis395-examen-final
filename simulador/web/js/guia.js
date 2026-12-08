// Recorrido guiado: nueve pasos que cuentan el trabajo con el simulador en vivo. Los números del
// texto salen del resultado que el motor acaba de calcular, nunca están escritos a mano.

import { h, num, pct, hora, poner } from "./util.js";

const BLOQUEO_SUR = [{ salida_vial: "S", inicio: 1140, duracion: 180 }];
const BASE = { asignacion: null, despacho: null, via_sur: null, politica_interprovincial: null, parametros: {}, anio: 2026, crecimiento: "base" };

export const PASOS = [
  {
    titulo: "La hora punta de hoy",
    vista: "operacion", entrada: { ...BASE, configuracion: "A0", evento: "E1", bloqueos: [] }, encuadre: "terminales", velocidad: 1,
    tiempo: (r) => (r.kpis.hora_pico ?? 1160) - 12,
    texto: (r) => {
      const k = r.kpis;
      return `A las <b>${hora(k.hora_pico)}</b> el horario publicado pide <b>${num(k.pico_buses_anden?.DEP, 0)} andenes a la vez</b> en la departamental, que tiene <b>${num(k.andenes?.DEP, 0)}</b>. Los buses que no caben esperan en la calle, frente a la terminal: <b>${num(k.bus_min_en_calle, 1)} bus-minutos</b> en un día normal.`;
    },
  },
  {
    titulo: "El mismo edificio, con turnos de andén",
    vista: "operacion", entrada: { ...BASE, configuracion: "A1", evento: "E1", bloqueos: [] }, encuadre: "terminales", velocidad: 1,
    tiempo: (r) => (r.kpis.hora_pico ?? 1160) - 12,
    texto: (r) => `Con el despacho coordinado cada bus llega cuando su andén está libre. La espera en la calle pasa de <b>${num(r.referencia?.kpis?.bus_min_en_calle, 1)}</b> a <b>${num(r.kpis.bus_min_en_calle, 1)} bus-minutos</b> sin construir nada: el recurso escaso es el andén-minuto, no el edificio.`,
  },
  {
    titulo: "El despacho, paso a paso",
    vista: "procesos", entrada: { ...BASE, configuracion: "A1", evento: "E1", bloqueos: [] },
    antes: (app) => { app.procesos.par = "despacho"; app.procesos.lado = "as_is"; app.procesos.t = null; app.procesos.alPico = true; },
    texto: (r, app) => {
      const x = app.procesos.res;
      if (!x) return "El mismo despacho, como proceso BPMN 2.0: cada punto es un bus que recorre el diagrama.";
      const a = x.as_is.kpis, b = x.to_be.kpis;
      return `El mismo despacho, ahora como proceso BPMN 2.0: cada punto es un bus. Hoy (BPMN 11) un bus pasa <b>${num(a.tiempo_ciclo_min.media, 0)} min</b> en el proceso, <b>${num(a.tiempo_espera_min, 0)}</b> de ellos esperando o buscando. Con el turno de andén (BPMN 20), <b>${num(b.tiempo_ciclo_min.media, 0)} min</b>. El recuadro punteado es el cuello de botella; cambie a «Propuesta» para comparar.`;
    },
  },
  {
    titulo: "Un bloqueo en la RN5 sur, hoy",
    vista: "operacion", entrada: { ...BASE, configuracion: "A0", evento: "E1", bloqueos: BLOQUEO_SUR }, encuadre: "terminales", velocidad: 4,
    tiempo: () => 1150,
    texto: (r) => {
      const b = r.kpis.bloqueo || {};
      return `De 19:00 a 22:00 nadie cruza la salida sur. Los buses de ese corredor se quedan en su andén con los pasajeros a bordo (<b>${num(b.buses_retenidos, 0)} retenidos</b>), y los demás corredores, aunque su carretera esté libre, terminan esperando en la calle. Así se propaga un bloqueo.`;
    },
  },
  {
    titulo: "La propuesta frente al mismo bloqueo",
    vista: "operacion", entrada: { ...BASE, configuracion: "D", evento: "E1", bloqueos: BLOQUEO_SUR }, encuadre: "ciudad", velocidad: 4,
    tiempo: () => 1150,
    texto: (r) => {
      const b = r.kpis.bloqueo || {}, br = r.referencia?.kpis?.bloqueo || {};
      return `Con el despacho, los buses del sur esperan en su garaje y los pasajeros reciben aviso: los andenes quedan libres para los demás. Pasajeros varados a la vez: <b>${num(b.pasajeros_varados_max, 0)}</b> (hoy ${num(br.pasajeros_varados_max, 0)}). Al levantarse, <b>${num(b.salidas_a_reserva, 0)} salidas</b> usan Caza y Pesca como reserva.`;
    },
  },
  {
    titulo: "¿Y si todo se muda a Caza y Pesca?",
    vista: "territorio", entrada: { ...BASE, configuracion: "B1", evento: "E1", bloqueos: [] }, encuadre: "ciudad",
    texto: (r) => `Es el diseño original. La terminal nueva quedó del lado sur: el <b>${pct(r.kpis.pct_pierde_mas_1km, 1)}</b> de la ciudad queda más de 1 km más lejos de su terminal y la distancia media pasa de <b>${num(r.referencia?.kpis?.acceso_medio_km, 1)}</b> a <b>${num(r.kpis.acceso_medio_km, 1)} km</b>. Los cuadros rojos son los barrios que pierden.`,
  },
  {
    titulo: "¿Cuándo conviene activar Caza y Pesca?",
    vista: "futuro", entrada: { ...BASE, configuracion: "D", evento: "E1", bloqueos: [] },
    texto: () => "La obra no se abandona: espera su momento. Cada fase avanza solo si cumple su criterio, y Caza y Pesca se activa para el corredor sur cuando la demanda de temporada supera el umbral del disparador T1. Mueva el año y el crecimiento para verlo.",
  },
  {
    titulo: "¿Y si los supuestos no son los que creemos?",
    vista: "ysi", entrada: { ...BASE, configuracion: "D", evento: "E1", bloqueos: [] },
    texto: (r, app) => {
      const c = app.ysi?.comp, s = app.ysi?.sens;
      if (!c) return "Mueva cualquier supuesto y vea al instante qué configuración sale más barata para la sociedad.";
      const cambian = (s?.parametros || []).filter((q) => q.afecta !== "operacion" && q.cambia_en_rango);
      const nombre = (id) => app.cat.parametros.find((p) => p.id === id)?.nombre || id;
      return `Con los valores base, la propuesta le gana a la segunda por <b>Bs ${num(c.margen_propuesta_bs_dia, 0)} al día</b>. Cada palanca muestra hasta dónde puede moverse un supuesto antes de que gane otra configuración. ${cambian.length
        ? `Solo ${cambian.length > 1 ? `estos ${cambian.length} supuestos pueden` : "este supuesto puede"} cambiar la conclusión sin salir de su rango plausible: <b>${lista(cambian.map((q) => nombre(q.id).toLowerCase()))}</b>. Es lo primero que hay que medir en campo.`
        : "Ningún supuesto, por sí solo y dentro de su rango plausible, alcanza para que otra configuración gane."}`;
    },
  },
  {
    titulo: "Cada cifra está verificada",
    vista: "verificacion", entrada: { ...BASE, configuracion: "D", evento: "E1", bloqueos: [] },
    texto: () => "El simulador usa los mismos datos y reglas que el documento. Esta tabla recalcula cada cifra publicada y la compara con su valor escrito, incluida la comprobación del viaje completo que hacía comprobar.js.",
  },
];

function lista(xs) { return xs.length < 2 ? xs.join("") : `${xs.slice(0, -1).join(", ")} y ${xs[xs.length - 1]}`; }

export class Guia {
  constructor(app) {
    this.app = app;
    this.i = -1;
    this.el = h("div", { class: "guia", hidden: true, role: "dialog", "aria-label": "Recorrido guiado" });
    document.body.append(this.el);
  }

  async ir(i) {
    if (i < 0 || i >= PASOS.length) return this.cerrar();
    this.i = i;
    const p = PASOS[i];
    document.getElementById("app").dataset.guia = "1";
    this.el.hidden = false;
    this.pintar(p, null);
    const r = await this.app.aplicarPaso(p);
    if (this.i !== i) return;
    this.pintar(p, r);
  }

  pintar(p, r) {
    let texto = "Calculando…";
    if (r) { try { texto = p.texto(r, this.app); } catch (e) { console.warn(e); texto = ""; } }
    poner(this.el, 
      h("div", { class: "paso" }, `Paso ${this.i + 1} de ${PASOS.length}`),
      h("h3", {}, p.titulo),
      h("p", { html: texto }),
      h("div", { class: "acciones" },
        h("div", { class: "puntos" }, PASOS.map((_, j) => h("i", { class: j === this.i ? "si" : null }))),
        h("button", { class: "boton chico", onclick: () => this.cerrar() }, "Salir"),
        this.i > 0 ? h("button", { class: "boton chico", onclick: () => this.ir(this.i - 1) }, "Anterior") : null,
        h("button", { class: "boton chico primario", onclick: () => this.ir(this.i + 1) }, this.i === PASOS.length - 1 ? "Terminar" : "Siguiente")),
    );
  }

  cerrar() {
    this.i = -1;
    this.el.hidden = true;
    delete document.getElementById("app").dataset.guia;
  }
}
