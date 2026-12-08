// Vista "Verificación": el motor vuelve a calcular cada cifra publicada en el documento y la compara
// con el valor escrito. Reúne y amplía lo que hacía trabajo_final/defensa/comprobar.js.

import { h, num, hora, ICONO, poner } from "./util.js";
import * as api from "./api.js";

export class Verificacion {
  constructor(raiz, app) {
    this.raiz = raiz;
    this.app = app;
    this.datos = null;
    this.soloFallas = false;
    this.corriendo = false;
  }

  async mostrar() {
    if (!this.datos && !this.corriendo) await this.correr(this.app.modo === "motor");
    else this.render();
  }

  async correr(rapido) {
    this.corriendo = rapido ? "rapida" : "completa";
    this.render();
    const t0 = performance.now();
    clearInterval(this.reloj);
    if (!rapido) this.reloj = setInterval(() => {
      const b = this.raiz.querySelector("[data-completa]");
      if (b) b.textContent = `Verificando… ${Math.round((performance.now() - t0) / 1000)} s`;
    }, 500);
    try {
      this.datos = await api.verificar(rapido);
      this.ms = performance.now() - t0;
      this.error = null;
    } catch (e) {
      this.error = e.message;
    }
    clearInterval(this.reloj);
    this.rapida = !!rapido;
    this.corriendo = false;
    this.render();
  }

  render() {
    if (this.app.vista !== "verificacion") return;
    const d = this.datos;
    const cab = h("div", { class: "tarjeta" });
    if (this.corriendo && !d) {
      cab.append(h("p", { class: "vacio" }, "El motor está recalculando cada cifra del documento…"));
    } else if (this.error && !d) {
      cab.append(h("p", { class: "vacio" }, `No se pudo verificar: ${this.error}`));
    }
    let tabla = null;
    if (d) {
      const ok = d.ok ?? d.checks.filter((c) => c.ok).length, total = d.total ?? d.checks.length;
      const todo = ok === total;
      cab.append(
        h("div", { class: "resumen-verif" },
          h("div", { class: "grande num" }, String(ok), h("small", {}, ` de ${total}`)),
          h("div", { class: "txt" },
            h("div", { style: { display: "flex", alignItems: "center", gap: "8px", fontWeight: 650, color: todo ? "var(--bueno-texto)" : "var(--critico-texto)", fontSize: "15px", marginBottom: "3px" },
              html: `${todo ? ICONO.ok : ICONO.no}<span>${todo ? "Todas las cifras coinciden" : `${total - ok} cifra${total - ok > 1 ? "s" : ""} no coincide${total - ok > 1 ? "n" : ""}`}</span>` }),
            "cifras del documento recalculadas por el motor y comparadas con su valor publicado, dentro de la tolerancia indicada en cada fila."),
          h("div", { class: "acciones" },
            h("label", { class: "interruptor", style: { gap: "8px" } }, h("span", {}, "Solo las que no coinciden"),
              h("input", { type: "checkbox", checked: this.soloFallas, onchange: (e) => { this.soloFallas = e.target.checked; this.render(); } })),
            h("button", { class: "boton", disabled: this.corriendo || this.app.modo !== "motor" || null, onclick: () => this.correr(true) }, "Verificación rápida"),
            h("button", { class: "boton primario", "data-completa": "1", disabled: this.corriendo || this.app.modo !== "motor" || null, onclick: () => this.correr(false) },
              this.corriendo === "completa" ? "Verificando…" : this.rapida ? "Verificación completa (≈1 min)" : "Verificar todo de nuevo"))),
        h("div", { class: "barra-progreso", role: "img", "aria-label": `${ok} de ${total} coinciden` },
          h("i", { style: { flex: ok, background: "var(--bueno)" } }), total - ok ? h("i", { style: { flex: total - ok, background: "var(--critico)" } }) : null),
        this.rapida ? h("p", { class: "ayuda", style: { marginTop: "10px", color: "var(--tinta-2)" } },
          "Esta es la verificación rápida. La completa vuelve a correr además las simulaciones históricas y los 486 valores de viaje completo que comprobaba comprobar.js; tarda cerca de un minuto.") : null,
        h("p", { class: "ayuda", style: { marginTop: "10px" } },
          `Duración en el motor: ${(d.duracion_ms ?? 0) < 1000 ? "menos de 1 s" : `${num((d.duracion_ms ?? 0) / 1000, 1)} s`}.`,
          d.node ? ` Comprobación con Node.js: ${d.node.disponible === false ? "Node.js no está instalado en este equipo" : d.node.codigo === 0 ? "sin diferencias" : "con diferencias"}.` : "",
          this.app.modo !== "motor" ? ` Resultado guardado en la instantánea (${api.generadoInstantanea() || "sin fecha"}).` : ""),
      );
      const grupos = new Map();
      for (const c of d.checks) {
        if (this.soloFallas && c.ok) continue;
        if (!grupos.has(c.grupo)) grupos.set(c.grupo, []);
        grupos.get(c.grupo).push(c);
      }
      const totales = new Map();
      for (const c of d.checks) { const t = totales.get(c.grupo) || [0, 0]; t[0] += c.ok ? 1 : 0; t[1]++; totales.set(c.grupo, t); }
      tabla = h("div", { class: "tarjeta", style: { padding: 0, overflow: "hidden" } },
        h("table", { class: "tabla-verif" },
          h("thead", {}, h("tr", {}, h("th", {}, ""), h("th", {}, "Qué se comprueba"), h("th", { class: "num" }, "En el documento"), h("th", { class: "num" }, "Calculado ahora"), h("th", { class: "num" }, "Diferencia"), h("th", { class: "num" }, "Tolerancia"))),
          h("tbody", {}, [...grupos.entries()].flatMap(([g, cs]) => [
            h("tr", { class: "grupo" }, h("td", { colspan: 6 }, g, h("span", { class: "c" }, `${totales.get(g)[0]} de ${totales.get(g)[1]}`))),
            ...cs.map((c) => {
              const dif = typeof c.esperado === "number" && typeof c.obtenido === "number" && !(c.id || "").includes("hora") ? c.obtenido - c.esperado : null;
              const largo = typeof c.esperado === "string" && c.esperado.length > 24;
              return h("tr", { "data-ok": c.ok ? "1" : "0" },
                h("td", {}, h("span", { class: c.ok ? "ok-si" : "ok-no", html: c.ok ? ICONO.ok : ICONO.no })),
                h("td", {}, h("div", {}, c.nombre), h("div", { class: "fuente" }, c.fuente || ""), c.nota ? (c.nota.length > 160
                  ? h("details", { class: "fuente" }, h("summary", {}, "Ver la salida completa"), h("pre", { class: "salida-node" }, c.nota))
                  : h("div", { class: "fuente", style: { color: c.ok ? "var(--tinta-3)" : "var(--critico-texto)" } }, c.nota)) : null),
                h("td", { class: largo ? "texto" : "num" }, valor(c.esperado, c.unidad, c.id)),
                h("td", { class: largo ? "texto" : "num" }, valor(c.obtenido, c.unidad, c.id)),
                h("td", { class: "num" }, dif === null ? "—" : `${dif > 0 ? "+" : dif < 0 ? "−" : ""}${num(Math.abs(dif), 3)}`),
                h("td", { class: "num" }, c.tolerancia !== undefined && c.tolerancia !== null ? `± ${num(c.tolerancia, 3)}` : "—"));
            }),
          ])),
        ));
      if (![...grupos.values()].flat().length) tabla = h("div", { class: "tarjeta" }, h("p", { class: "vacio" }, "Todas coinciden: no hay nada que mostrar con este filtro."));
    }
    poner(this.raiz, h("div", { class: "vista-int" },
      h("h2", { class: "grande" }, "Cada cifra del trabajo, recalculada"),
      h("p", { class: "bajada" }, "El simulador no es otro modelo: usa los mismos datos y las mismas reglas que el documento. Aquí lo demuestra cifra por cifra, incluida la comprobación de viaje completo que antes hacía comprobar.js."),
      h("div", { class: "pila" }, cab, tabla)));
  }
}

// Cada valor en el lenguaje de la fila: horas como 19:20, años sin punto de miles, rangos y sí/no.
function valor(v, unidad, id = "") {
  if (v === null || v === undefined) return id.includes("_t") || unidad === "año" ? "no llega" : "—";
  if (typeof v === "boolean") return v ? "Sí" : "No";
  if (Array.isArray(v)) return v.map((x) => valor(x, "", id)).join(" – ") + (unidad ? ` ${unidad}` : "");
  if (typeof v === "number") {
    if (unidad === "min" && id.includes("hora")) return hora(v);
    if (unidad === "año") return String(Math.round(v));
    return `${num(v, Math.abs(v) >= 1000 ? 0 : 2)}${unidad ? ` ${unidad}` : ""}`;
  }
  return String(v);
}
