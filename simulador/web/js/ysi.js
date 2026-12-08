// Vista "¿Y si…?": el usuario mueve un supuesto y ve al instante qué configuración sale más barata
// para la sociedad y por cuánto. Cada palanca pinta sobre su riel dónde gana la propuesta y dónde
// ganaría otra (el quiebre), y el tornado ordena los supuestos por cuánto mueven la ventaja de la
// propuesta. Al final, el Monte Carlo: qué pasa si todos varían a la vez.

import { h, svg, num, bs, T, ICONO, poner, debounce } from "./util.js";
import * as api from "./api.js";
import { fmtParam, unidadLegible } from "./controles.js";

const N_PALANCAS = 6;
const N_TORNADO = 12;

export class YSi {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.fijadas = [];
    this.comp = null;
    this.compBase = null;
    this.vivo = debounce((id, v) => this.compararEnVivo(id, v), 80);
  }

  cuerpo(parametros = this.app.entrada.parametros) {
    const e = this.app.entrada;
    return { parametros: { ...parametros }, evento: e.evento, anio: e.anio, crecimiento: e.crecimiento };
  }
  conf(id) { return this.app.cat.configuraciones.find((c) => c.id === id) || { id, nombre: id }; }
  ficha(id) { return this.app.cat.parametros.find((p) => p.id === id); }
  get propuesta() { return this.app.cat.configuraciones.find((c) => c.es_propuesta)?.id || "D"; }

  // ---------- Armado y carga ----------
  armar() {
    this.cajaVeredicto = h("div", { class: "tarjeta veredicto" }, h("p", { class: "vacio" }, "Comparando las siete configuraciones…"));
    this.cajaPalancas = h("div", { class: "palancas" }, h("p", { class: "vacio" }, "Midiendo cuánto pesa cada supuesto…"));
    this.cajaTornado = h("div", { class: "tornado" });
    this.cajaMC = h("div", {});
    this.raizPropia = h("div", { class: "vista-int" },
      h("h2", { class: "grande" }, "¿Y si los supuestos no son los que creemos?"),
      h("p", { class: "bajada" }, "El trabajo se apoya en supuestos que todavía no se midieron en campo. Mueva cualquiera y vea al instante qué configuración sale más barata para la sociedad. El color de cada riel muestra hasta dónde se puede mover el supuesto antes de que cambie la conclusión."),
      h("div", { class: "pila" },
        h("div", { class: "ysi-arriba" },
          this.cajaVeredicto,
          h("div", { class: "tarjeta" },
            h("h3", {}, "Las palancas que deciden"),
            h("p", { class: "sub" }, "Los supuestos que más mueven el resultado, uno a la vez. Azul: gana la propuesta. Rojo: ganaría otra configuración. Bajo cada riel está el rango que el trabajo considera plausible."),
            this.cajaPalancas)),
        h("div", { class: "tarjeta" },
          h("h3", {}, "¿Qué supuesto pesa más?"),
          h("p", { class: "sub" }, "Cuánto cambia la ventaja de la propuesta (Bs por día) si cada supuesto toma su valor bajo o su valor alto, dejando los demás como están. Clic en una fila para agregarlo a las palancas."),
          this.cajaTornado),
        this.cajaMC));
    // Los gráficos se dibujan al ancho real (sin estirar círculos ni textos): se repintan al cambiar el ancho.
    let ancho = 0;
    new ResizeObserver(() => {
      const w = this.raizPropia.clientWidth;
      if (!w || Math.abs(w - ancho) < 8) return;
      const antes = ancho; ancho = w;
      if (!antes) return;
      clearTimeout(this._rs);
      this._rs = setTimeout(() => { if (this.comp) this.pintarVeredicto(this.comp); this.pintarTornado(); }, 120);
    }).observe(this.raizPropia);
    return this.raizPropia;
  }

  async mostrar() {
    if (!this.raizPropia || !this.raiz.contains(this.raizPropia)) this.raiz.replaceChildren(this.armar());
    await this.refrescar();
    if (this.app.vista !== "ysi") return;
    const inc = this.app.incertidumbre;
    inc.raiz = this.cajaMC;
    inc.embebido = true;
    await inc.mostrar();
  }

  async refrescar() {
    if (!this.raizPropia) return;
    const marca = (this._marca = (this._marca || 0) + 1);
    this.raizPropia.querySelectorAll(".palancas, .tornado").forEach((x) => x.classList.add("cargando-suave"));
    const [comp, compBase, sens] = await Promise.all([
      api.comparar(this.cuerpo()).catch((e) => ({ error: e.message })),
      api.comparar(this.cuerpo({})).catch(() => null),
      this.app.cargarSensibilidad(),
    ]);
    if (marca !== this._marca) return;
    this.raizPropia.querySelectorAll(".cargando-suave").forEach((x) => x.classList.remove("cargando-suave"));
    this.comp = comp.error ? null : comp;
    this.compBase = compBase;
    this.sens = sens;
    if (comp.error) poner(this.cajaVeredicto, h("p", { class: "vacio" }, `No se pudo comparar: ${comp.error}`));
    else this.pintarVeredicto(comp);
    this.pintarPalancas();
    this.pintarTornado();
  }

  async compararEnVivo(id, v) {
    try {
      const r = await api.comparar(this.cuerpo({ ...this.app.entrada.parametros, [id]: v }), { cancelable: true });
      this.pintarVeredicto(r, true);
    } catch (e) {
      if (e.name !== "AbortError") console.warn(e);
    }
  }

  // ---------- Veredicto y ranking ----------
  pintarVeredicto(r, previa = false) {
    const prop = this.propuesta;
    const gana = this.conf(r.ganadora), segunda = this.conf(r.segunda);
    const cambiados = Object.keys(this.app.entrada.parametros || {}).length;
    const mantiene = r.propuesta_gana;
    const margenProp = r.margen_propuesta_bs_dia;
    poner(this.cajaVeredicto,
      h("div", { class: "sobre" }, previa ? "Mientras mueve la palanca" : cambiados ? `Con ${cambiados} supuesto${cambiados > 1 ? "s" : ""} cambiado${cambiados > 1 ? "s" : ""}` : "Con los valores base del trabajo"),
      h("div", { class: "gana" },
        h("span", { class: `id-config${r.ganadora === prop ? " prop" : ""}` }, r.ganadora),
        h("b", {}, `${gana.nombre} es la más barata para la sociedad`)),
      h("div", { class: "por" }, "Le gana a ", h("b", {}, `${segunda.id} · ${segunda.nombre}`), " por ",
        h("b", {}, `Bs ${num(r.margen_bs_dia, 0)} al día`), ` (unos ${bs(r.margen_bs_dia * 365)} al año).`),
      h("div", { class: `estado-concl ${mantiene ? "se-mantiene" : "cambia"}`, html: `${mantiene ? ICONO.ok : ICONO.alerta}<span>${mantiene
        ? `La propuesta (${prop}) sigue siendo la mejor`
        : `Con estos valores la propuesta (${prop}) pierde por Bs ${num(Math.abs(margenProp), 0)} al día`}</span>` }),
      this.ranking(r));
  }

  ranking(r) {
    const base = this.compBase;
    const ids = r.orden;
    const costo = (x, id) => x?.por_config?.[id]?.costo_social_bs_dia;
    const valores = ids.flatMap((id) => [costo(r, id), costo(base, id)]).filter((v) => typeof v === "number");
    const lo = Math.min(...valores), hi = Math.max(...valores);
    const pad = (hi - lo) * 0.06 || 1000;
    const W = Math.max(160, anchoUtil(this.cajaVeredicto) - 176 - 64 - 20);
    const x = (v) => 8 + ((v - (lo - pad)) / (hi - lo + 2 * pad)) * (W - 16);
    const prop = this.propuesta;
    const filas = ids.map((id) => {
      const v = costo(r, id), vb = costo(base, id);
      const s = svg("svg", { viewBox: `0 0 ${W} 30`, width: W, height: 30, role: "img", "aria-label": `${id}: Bs ${num(v, 0)} por día` });
      s.append(svg("line", { x1: 0, x2: W, y1: 15, y2: 15, class: "rejilla" }));
      const cambio = typeof vb === "number" && Math.abs(vb - v) > 0.5;
      if (cambio) {
        s.append(svg("line", { x1: x(vb), x2: x(v), y1: 15, y2: 15, stroke: T.tinta3, "stroke-width": 1.5 }));
        s.append(svg("circle", { cx: x(vb), cy: 15, r: 4.5, fill: "#fff", stroke: T.tinta3, "stroke-width": 1.5 }));
      }
      const esGana = id === r.ganadora;
      s.append(svg("circle", { cx: x(v), cy: 15, r: esGana ? 7 : 6, fill: esGana ? T.tinta : id === prop ? "#fff" : "#9ca3af", stroke: esGana ? "#fff" : T.tinta, "stroke-width": esGana ? 2 : id === prop ? 2 : 0 }));
      const dif = cambio ? v - vb : null;
      return h("div", { class: "fila", "data-gana": esGana ? "1" : "0", title: `${this.conf(id).nombre}: Bs ${num(v, 0)} por día${cambio ? ` (con los valores base: ${num(vb, 0)})` : ""}` },
        h("span", { class: "n" }, h("span", { class: `id-config${id === prop ? " prop" : ""}` }, id), h("span", {}, this.conf(id).nombre)),
        s,
        h("span", { class: "v" }, num(v, 0), dif !== null ? h("small", {}, `${dif > 0 ? "+" : "−"}${num(Math.abs(dif), 0)}`) : null));
    });
    const eje = svg("svg", { viewBox: `0 0 ${W} 18`, width: W, height: 18 });
    const paso = escalon((hi - lo + 2 * pad) / Math.max(2, Math.floor(W / 90)));
    for (let v = Math.ceil((lo - pad) / paso) * paso; v <= hi + pad; v += paso) {
      eje.append(Object.assign(svg("text", { x: x(v), y: 13, "text-anchor": "middle" }), { textContent: `${num(v / 1000, 0)} mil` }));
    }
    return h("div", { class: "ranking" },
      h("div", { class: "leyenda-graf", style: { margin: "0 0 4px" } },
        h("span", {}, "Costo social, Bs por día · menor a la izquierda"),
        base && Object.keys(this.app.entrada.parametros || {}).length ? h("span", {}, h("i", { style: { width: "10px", height: "10px", borderRadius: "50%", border: `1.5px solid ${T.tinta3}`, background: "#fff" } }), "con los valores base") : null),
      filas,
      h("div", { class: "eje" }, h("span"), eje, h("span")));
  }

  // ---------- Palancas ----------
  idsPalancas() {
    const s = this.sens;
    if (!s) return [];
    const porCosto = s.orden_por_impacto.filter((id) => mueveCosto(s.parametros.find((q) => q.id === id)));
    // El orden de las palancas queda fijo mientras no cambie el día, el año o el crecimiento: si se
    // reordenaran al mover una, la que el usuario acaba de tocar saltaría de lugar.
    const e = this.app.entrada;
    const clave = `${e.evento}|${e.anio}|${e.crecimiento}`;
    if (this._claveOrden !== clave || !this._orden) { this._orden = porCosto.slice(0, N_PALANCAS); this._claveOrden = clave; }
    const ids = [...this._orden];
    for (const id of [...Object.keys(this.app.entrada.parametros || {}), ...this.fijadas]) {
      if (!ids.includes(id) && porCosto.includes(id)) ids.push(id);
    }
    return ids;
  }

  pintarPalancas() {
    const s = this.sens;
    if (!s) {
      poner(this.cajaPalancas, h("p", { class: "vacio" }, this.app.modo !== "motor"
        ? "Sin motor solo está guardada la sensibilidad del día normal con los valores base. Elija «Día normal» o inicie el motor."
        : "No se pudo medir la sensibilidad. Revise que el motor esté actualizado."));
      return;
    }
    const ids = this.idsPalancas();
    const resto = s.orden_por_impacto.filter((id) => !ids.includes(id) && mueveCosto(s.parametros.find((q) => q.id === id)));
    poner(this.cajaPalancas,
      ids.map((id) => this.palanca(s.parametros.find((q) => q.id === id))),
      h("div", { class: "palancas-pie" },
        h("span", {}, "Agregar otro supuesto:"),
        h("select", {
          "aria-label": "Agregar otro supuesto a las palancas",
          onchange: (e) => { if (e.target.value) { this.fijadas.push(e.target.value); this.pintarPalancas(); this.enfocar(e.target.value); } },
        }, h("option", { value: "" }, "Elegir…"), resto.map((id) => h("option", { value: id }, s.parametros.find((q) => q.id === id)?.nombre || id))),
        this.fijadas.length ? h("button", { class: "enlace", onclick: () => { this.fijadas = []; this.pintarPalancas(); } }, "Quitar los agregados") : null));
  }

  enfocar(id) {
    const el = this.cajaPalancas.querySelector(`[data-param="${id}"]`);
    el?.scrollIntoView({ behavior: "smooth", block: "center" });
    el?.querySelector("input")?.focus({ preventScroll: true });
  }

  segmentos(q) {
    const prop = this.propuesta;
    const qs = (q.quiebres || []).filter((x) => x.valor > q.min && x.valor < q.max).sort((a, b) => a.valor - b.valor);
    const primero = qs[0]?.antes ?? q.curva?.ganadora?.[0] ?? this.sens.base?.ganadora ?? prop;
    const bordes = [q.min, ...qs.map((x) => x.valor), q.max];
    return bordes.slice(0, -1).map((a, i) => ({ a, b: bordes[i + 1], gana: i === 0 ? primero : qs[i - 1].despues }));
  }

  palanca(q) {
    const p = this.ficha(q.id) || q;
    const prop = this.propuesta;
    const entero = [p.base, p.bajo, p.alto].every(Number.isInteger) && q.max - q.min <= 1000;
    const paso = entero ? 1 : (q.max - q.min) / 400;
    const actual = this.app.entrada.parametros?.[q.id] ?? q.actual ?? p.base;
    const fmt = (x) => fmtParam(x, p);
    // Los quiebres se muestran con la precisión del supuesto (un entero no necesita dos decimales).
    const fmtQ = (x) => entero ? num(x, Math.abs(x - Math.round(x)) < 0.05 ? 0 : 1) : fmt(x);
    const pos = (v) => ((v - q.min) / (q.max - q.min || 1)) * 100;
    const segs = this.segmentos(q);
    const sinMotor = this.app.modo !== "motor";
    const valor = h("span", { class: "v" }, fmt(actual), " ", h("small", {}, unidadLegible(p)));
    const lectura = h("div", { class: "lectura" });
    const leer = (v) => {
      const seg = segs.find((g) => v >= g.a && v <= g.b) || segs[0];
      const qs = (q.quiebres || []).filter((x) => x.valor > q.min && x.valor < q.max);
      const dentro = qs.filter((x) => x.valor >= p.bajo && x.valor <= p.alto);
      lectura.className = `lectura${seg.gana !== prop || dentro.length ? " alerta" : ""}`;
      if (seg.gana !== prop) {
        lectura.innerHTML = `Con <b>${fmt(v)}</b> ganaría <b>${this.conf(seg.gana).id} · ${this.conf(seg.gana).nombre}</b> en lugar de la propuesta.`;
      } else if (!qs.length) {
        lectura.innerHTML = `La propuesta gana en todo el rango probado, de ${fmt(q.min)} a ${fmt(q.max)}.`;
      } else {
        const frases = qs.map((x) => x.despues !== prop ? `si sube de <b>${fmtQ(x.valor)}</b> gana ${x.despues}` : `si baja de <b>${fmtQ(x.valor)}</b> gana ${x.antes}`);
        const texto = frases.join("; ");
        lectura.innerHTML = dentro.length
          ? `<b>Cambia dentro del rango plausible:</b> ${texto}.`
          : `Solo cambia fuera del rango plausible: ${texto}.`;
      }
    };
    leer(actual);
    const rango = h("input", {
      type: "range", min: q.min, max: q.max, step: paso, value: actual, disabled: sinMotor || null,
      "aria-label": p.nombre, title: sinMotor ? "Inicie el motor para mover los supuestos" : null,
      oninput: (e) => { const v = +e.target.value; valor.firstChild.textContent = fmt(v); leer(v); this.vivo(q.id, v); },
      onchange: (e) => {
        const v = +e.target.value;
        const nuevos = { ...(this.app.entrada.parametros || {}) };
        if (Math.abs(v - p.base) < paso / 2) delete nuevos[q.id]; else nuevos[q.id] = v;
        this.app.cambiar({ parametros: nuevos });
      },
    });
    const pista = h("div", { class: "pista-palanca" },
      h("div", { class: "zonas" }, segs.map((g) => {
        const ancho = pos(g.b) - pos(g.a);
        return h("span", { class: g.gana === prop ? "prop" : "otra", style: { width: `${ancho}%` }, title: `De ${fmt(g.a)} a ${fmt(g.b)}: gana ${g.gana}` }, ancho > 16 ? `gana ${g.gana}` : "");
      })),
      h("div", { class: "plausible", style: { left: `calc(9px + (100% - 18px) * ${pos(p.bajo) / 100})`, width: `calc((100% - 18px) * ${(pos(p.alto) - pos(p.bajo)) / 100})` }, title: `Rango plausible del trabajo: ${fmt(p.bajo)} a ${fmt(p.alto)}` }),
      h("div", { class: "plausible-rot", style: { left: `calc(9px + (100% - 18px) * ${(pos(p.bajo) + pos(p.alto)) / 200})` } }, `plausible ${fmt(p.bajo)}–${fmt(p.alto)}`),
      h("div", { class: "tick", style: { left: `calc(9px + (100% - 18px) * ${pos(p.base) / 100})` }, title: `Valor base del trabajo: ${fmt(p.base)}` }),
      (q.quiebres || []).filter((x) => x.valor > q.min && x.valor < q.max).flatMap((x) => [
        h("div", { class: "tick quiebre", style: { left: `calc(9px + (100% - 18px) * ${pos(x.valor) / 100})` } }),
        h("div", { class: "tick-rot", style: { left: `calc(9px + (100% - 18px) * ${pos(x.valor) / 100})` } }, fmtQ(x.valor)),
      ]),
      rango);
    return h("div", { class: "palanca", "data-param": q.id, "data-cambiado": this.app.entrada.parametros?.[q.id] !== undefined ? "1" : "0" },
      h("div", { class: "cab" },
        h("span", { class: "n", title: p.explicacion || "" }, p.nombre),
        h("span", { class: "estado", "data-e": p.estado }, { verificado: "Verificado", reportado: "Reportado", estimado: "Estimado", supuesto: "Supuesto" }[p.estado] || p.estado),
        valor),
      pista, lectura);
  }

  // ---------- Tornado ----------
  pintarTornado() {
    const s = this.sens;
    if (!s) { poner(this.cajaTornado, h("p", { class: "vacio" }, "Sin datos de sensibilidad.")); return; }
    const filas = s.orden_por_impacto
      .map((id) => s.parametros.find((q) => q.id === id))
      .filter((q) => mueveCosto(q) && Math.max(Math.abs(q.efecto_margen_bs_dia.bajo), Math.abs(q.efecto_margen_bs_dia.alto)) > 0.5)
      .slice(0, N_TORNADO);
    const margen = s.base?.margen_propuesta_bs_dia ?? 0;
    const umbral = -margen; // cambio de ventaja que deja a la propuesta empatada
    const efectos = filas.flatMap((q) => [q.efecto_margen_bs_dia.bajo, q.efecto_margen_bs_dia.alto]);
    let lo = Math.min(0, ...efectos), hi = Math.max(0, ...efectos);
    const verUmbral = umbral >= lo - (hi - lo) * 0.6 && umbral <= hi + (hi - lo) * 0.6;
    if (verUmbral) { lo = Math.min(lo, umbral); hi = Math.max(hi, umbral); }
    const pad = (hi - lo) * 0.14 || 100;
    lo -= pad; hi += pad;
    const col = matchMedia("(max-width: 1400px)").matches ? 200 : 250;
    const W = Math.max(240, (this.cajaTornado.clientWidth || 900) - col - 12);
    const x = (v) => ((v - lo) / (hi - lo)) * W;
    const filasDom = filas.map((q) => {
      const p = this.ficha(q.id) || q;
      const s2 = svg("svg", { viewBox: `0 0 ${W} 32`, width: W, height: 32, role: "img",
        "aria-label": `${p.nombre}: con el valor bajo la ventaja cambia ${num(q.efecto_margen_bs_dia.bajo, 0)}, con el alto ${num(q.efecto_margen_bs_dia.alto, 0)} Bs por día` });
      if (verUmbral) s2.append(svg("line", { x1: x(umbral), x2: x(umbral), y1: 0, y2: 32, stroke: T.criticoTexto, "stroke-width": 1.5, "stroke-dasharray": "4 3" }));
      s2.append(svg("line", { x1: x(0), x2: x(0), y1: 0, y2: 32, class: "base" }));
      [["bajo", 7], ["alto", 17]].forEach(([k, y]) => {
        const e = q.efecto_margen_bs_dia[k];
        if (Math.abs(e) < 0.5) return;
        const xa = Math.min(x(0), x(e)), w = Math.abs(x(e) - x(0));
        s2.append(svg("rect", { x: xa, y, width: Math.max(1, w), height: 8, rx: 2, fill: e > 0 ? T.gana : T.pierde }));
        const t = svg("text", { x: e > 0 ? x(e) + 4 : x(e) - 4, y: y + 7.5, "text-anchor": e > 0 ? "start" : "end", class: "tenue", style: "font-size:10.5px" });
        t.textContent = `${k} ${fmtParam(k === "bajo" ? p.bajo : p.alto, p)}`;
        s2.append(t);
      });
      return h("div", { class: "fila", title: `${p.nombre}\nValor bajo (${fmtParam(p.bajo, p)}): ventaja ${signo(q.efecto_margen_bs_dia.bajo)} Bs/día\nValor alto (${fmtParam(p.alto, p)}): ventaja ${signo(q.efecto_margen_bs_dia.alto)} Bs/día${q.cambia_en_rango ? "\nDentro de su rango plausible cambia la conclusión." : ""}`,
        onclick: () => { if (!this.idsPalancas().includes(q.id)) { this.fijadas.push(q.id); this.pintarPalancas(); } this.enfocar(q.id); } },
        h("span", { class: "n" },
          q.cambia_en_rango ? h("span", { class: "flip", html: ICONO.alerta, title: "Cambia la conclusión dentro de su rango plausible" }) : null,
          h("span", { class: "t" }, p.nombre)),
        s2);
    });
    const eje = svg("svg", { viewBox: `0 0 ${W} 20`, width: W, height: 20 });
    const paso = escalon((hi - lo) / 6);
    for (let v = Math.ceil(lo / paso) * paso; v <= hi; v += paso) {
      eje.append(Object.assign(svg("text", { x: x(v), y: 14, "text-anchor": "middle" }), { textContent: v === 0 ? "0" : signo(v) }));
    }
    const nOperacion = s.parametros.filter((q) => q.afecta === "operacion");
    const cambian = filas.filter((q) => q.cambia_en_rango);
    poner(this.cajaTornado,
      h("div", { class: "leyenda-graf" },
        h("span", {}, h("i", { style: { background: T.gana } }), "la ventaja de la propuesta crece"),
        h("span", {}, h("i", { style: { background: T.pierde } }), "la ventaja se achica"),
        verUmbral ? h("span", {}, h("i", { class: "linea-guion" }), `aquí la propuesta deja de ser la mejor (${signo(umbral)} Bs/día)`) : null),
      filasDom,
      h("div", { class: "eje" }, h("span", { class: "vacio", style: { textAlign: "right", paddingRight: "4px" } }, "Bs por día"), eje),
      h("p", { class: "ayuda", style: { marginTop: "12px" } },
        cambian.length
          ? `${cambian.length === 1 ? "Un supuesto puede" : `${cambian.length} supuestos pueden`} cambiar la conclusión sin salir de su rango plausible: ${cambian.map((q) => this.ficha(q.id)?.nombre || q.id).join(", ")}. Son los que más conviene medir en campo.`
          : verUmbral ? "Ninguno de estos supuestos, por sí solo y dentro de su rango plausible, alcanza para que otra configuración gane." : `La ventaja de la propuesta (Bs ${num(margen, 0)} al día) es mayor que lo que mueve cualquier supuesto por sí solo dentro de su rango.`),
      nOperacion.length ? h("div", { class: "solo-operacion" },
        h("b", {}, "No cambian el costo social, sí la operación del día: "),
        nOperacion.map((q) => this.ficha(q.id)?.nombre || q.id).join(", "),
        ". Su efecto se ve en «Operación del día» (colas, atrasos y bloqueos).") : null,
      s.parametros.some((q) => q.afecta === "procesos") ? h("div", { class: "solo-operacion" },
        h("b", {}, `${s.parametros.filter((q) => q.afecta === "procesos").length} supuestos de los procesos `),
        "(duraciones de cada tarea) tampoco cambian el costo social: su efecto se ve en «Procesos».") : null);
  }
}

function mueveCosto(q) { return !!q && (q.afecta === "costo" || q.afecta === "ambos" || q.afecta === undefined); }

function anchoUtil(el) {
  const cs = getComputedStyle(el);
  return el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
}

function signo(v) { return `${v > 0 ? "+" : v < 0 ? "−" : ""}${num(Math.abs(v), 0)}`; }

function escalon(x) {
  const p = 10 ** Math.floor(Math.log10(Math.max(x, 1e-9)));
  const m = x / p;
  return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
}
