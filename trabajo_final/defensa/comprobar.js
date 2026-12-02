// Comprueba que modelo_viaje.js da los mismos números que modelo/viaje_completo.py
global.window = global; require("./datos_red.js");
const M = require("./modelo_viaje.js");
const py = require("../../resultados/viaje_completo.json").resultados;
let peor = 0, n = 0;
for (const c of Object.keys(M.COR)) for (const alta of [false, true]) {
  const js = M.resumen(c, alta), ref = py[`${c}_${alta ? "alta" : "normal"}`];
  for (const pol in ref) for (const k in ref[pol]) {
    const d = Math.abs(Math.round(js[pol][k] * 100) / 100 - ref[pol][k]); peor = Math.max(peor, d); n++;
  }
}
console.log(`${n} valores comparados; mayor diferencia = ${peor}`);
process.exit(peor < 0.011 ? 0 : 1);
