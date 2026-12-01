# Modelo de máxima eficiencia · Examen final SIS-395

**Pregunta:** ¿qué configuración de las tres terminales le cuesta menos a Sucre en total (pasajeros, operadores y ciudad), con los datos que hay hoy?

**Respuesta corta:** la más eficiente es operar la **terminal departamental y la interprovincial (a 600 m una de otra) como un solo complejo**, con **andenes compartidos y despacho coordinado**. Mover pasajeros a la terminal nueva de Caza y Pesca cuesta más de lo que ahorra:

- El pasajero promedio quedaría **3 km más lejos**.
- Los buses casi no ahorran recorrido mientras no exista una vía directa al sur.
- Esa vía cuesta Bs 100 a 140 M.

| | Bs por día | Bs por año |
|---|---:|---:|
| Situación actual (A0) | 111.852 | 40,8 M |
| **Complejo noreste integrado (óptimo)** | **96.607** | **35,4 M** |
| Diseño original: interdepartamental a la nueva (B1) | 128.198 | 46,8 M |
| Ahorro del óptimo frente a A0 | 15.245 | **5,6 M** |
| Ahorro del óptimo frente a B1 | 31.591 | **11,5 M** |

Monte Carlo (3.000 corridas variando todos los supuestos): el óptimo usa la terminal nueva solo en el **2,8 %** de los escenarios. Ningún supuesto aislado cambia la decisión, ni siquiera llevado a su extremo.

> Este modelo mide **eficiencia**: es un criterio entre varios. La decisión final del examen va en la matriz multicriterio (Anexo B), donde entran equidad territorial, aceptación social y desarrollo urbano. El modelo no puede medir eso en bolivianos.

---

## 1. Dudas del caso resueltas con datos de internet

| # | Duda | Lo que se encontró | Estado |
|---|---|---|---|
| 1 | ¿La terminal "detrás del Churuquella" es Caza y Pesca? | Sí: Nueva Terminal Interdepartamental, D-5, al sur del Churuquella (OSM y prensa). La Gobernación la empezó el 17-dic-2018. Presupuesto inicial Bs 148 M; gastado Bs 174 M a abril de 2026 | Resuelta |
| 2 | ¿La provincial es la de la calle Inca Garcilaso? | Sí. Su administrador es Luis Torres (Correo del Sur, 19-12-2025) | Resuelta |
| 3 | ¿Entran las paradas informales? | Sí, existen: Parada a Tarabuco (punto de congestión en 2019), trufis a Potolo (OSM) y la "parada de la carretera a Cochabamba" (Brigada, 2026). **Se incluyen en el sistema** | Resuelta |
| 4 | ¿Se puede proponer una cuarta instalación? | Se evaluó la del D-3 propuesta por la Brigada (Bs 50 M, junto al ex aeropuerto): **no gana en ningún escenario** (0 % del Monte Carlo) | Resuelta con el modelo |
| 5 | ¿Trabajo de campo o datos secundarios? | Se usaron datos de internet marcados como verificado, estimado o supuesto (sección 3). El campo sirve después para **calibrar** los supuestos | Resuelta |
| 6 | ¿Carta para pedir datos? | Ya no es imprescindible. Sigue siendo útil para conseguir salidas reales y andenes de la terminal nueva | Opcional |
| 7 | ¿Presupuesto en Bs de 2026? | Sí: diésel Bs 17,95/L (DS 5716, sep-2026), salario mínimo Bs 3.300 (DS 5516), micro Bs 4 (oct-2026) y costos de obra de la prensa 2025–2026 | Resuelta |
| 8 | ¿Herramientas? | Python: NumPy para la optimización y SimPy para la simulación. Diagramas en BPMN 2.0 | Resuelta |
| 9–11 | Extensión, fecha de entrega, defensa | Solo las puede responder el docente | **Pendiente** |
| 12–13 | ¿Prototipo y sistema propio? | Se usan **ambos** (sección 6) | Decidida |

### Datos nuevos que entran al modelo

- **Salidas interdepartamentales:** 53 salidas diarias listadas en línea (12Go y Tickets Bolivia, 29-11-2026), en `datos/salidas_interdepartamentales.csv`. Hay 3 duplicados (Samaipata = buses a Santa Cruz) que se quitaron. Potosí sale durante todo el día; los demás destinos salen entre las 16:00 y las 22:00.
- **Salida de carretera de cada destino:** verificada en OSM.
  - RN5 norte (Puente Sacramento, Puente Arce, Aiquile): Cochabamba y Santa Cruz.
  - RN5 sur (Yotala, Puente Méndez): Potosí, Uyuni, Tupiza, Villazón, Tarija y Oruro (Oruro vía Potosí según Tickets Bolivia).
  - RN6 noroeste (Ravelo, Ocurí): ruta directa a Oruro y La Paz desde 2018. La Paz sale por Potosí o por Ravelo; esa división es un parámetro del modelo.
  - F6 sureste (Yamparáez, Tarabuco, Zudáñez): provincias del este.
- **Tarifas (dic-2025):** subieron entre 80 % y 250 % por el diésel. Ejemplos: La Paz de Bs 100–150 a 250–350; Potosí de Bs 20–30 a 50–60; Monteagudo de Bs 100 a 200; Padilla de Bs 30 a 60. En octubre de 2026 hubo banda nacional (+35 % máximo) y el DD 098/2026 de la Gobernación (+35 %, 90 días).
- **Terminal nueva:**
  - Prueba de circulación de buses programada para el 23-07-2026, con rutas provisionales por vías existentes. No se encontró el resultado.
  - Accesos internos: Bs 44 M. Alcantarillado y servicios: Bs 50 M. Avenida a La Florida (La Calancha): Bs 100 M. Total adicional de unos Bs 200 M, según una diputada.
- **Tráfico (2019):** el parque automotor pasó de 53.200 vehículos (2013) a más de 70.000 (2018). La congestión se concentra de 7:00 a 8:30, de 11:45 a 14:30 y de 17:45 a 20:00. La zona de la terminal de Ostria Gutiérrez es uno de los puntos críticos. Circulan unos 1.500 micros en 26 líneas.
- **Censo 2024 final (INE 2025):** municipio de Sucre con **296.746** habitantes; tasa de ocupación del 64,4 %. **No hay población por distrito publicada.** Por eso el modelo reparte a los pasajeros según los metros de calle de cada zona, como indicador aproximado.

---

## 2. Formulación

**Conjuntos**
- Terminales T = {DEP, INT, NUE}. En la variante "rompan el esquema" se agrega D3.
- Grupos de servicio G, separados por salida de carretera:
  - Interdepartamentales (ID): ID-Sur (33 salidas), ID-La Paz (7), ID-Norte (13).
  - Interprovinciales (IP): IP-Este, IP-Sur, IP-Norte, IP-Noroeste.

**Variables de decisión**
- x_g ∈ T: terminal de cada grupo. Hay 3⁷ o 4⁷ asignaciones.
- y ∈ {0,1}: sistema de despacho coordinado (turnos de andén e información integrada).
- v ∈ {0,1}: vía directa de NUE a la RN5 sur (solo tiene sentido si NUE se usa).

**Objetivo:** minimizar el costo social diario (Bs/día)

```
Z = Σ_g pax_g · c_acc(x_g)                                   acceso de pasajeros
  + Σ_g 2·s_g · km_bus(x_g, salida_g, v) · (c_op + c_ext)    buses en la ciudad
  + Σ_(i,j) flujo_ij · c_transb(x_i, x_j, y)                  transbordos entre terminales
  + Σ_t abierta_t · F_t  +  [NUE sin uso] · ocio              costos fijos (CAPEX pendiente anualizado + OPEX)
  + y · C_sistema  +  v · CAPEX_vía · FRC
  + penal · Σ_t max(0, pico_t(x, y) − andenes_t)              andenes faltantes en hora punta

c_acc(t) = VOT · (espera + desvío · d̄_t / v_micro) + pasaje   (d̄_t = distancia media por calle desde la mancha urbana)
pico_t   = máximo de buses ID simultáneos en andén con los HORARIOS REALES (+ fracción de la punta IP)
```

**Método**
- **Búsqueda exhaustiva** de todas las configuraciones: 8.492 con 3 terminales y 61.162 con D3. Como se prueban todas, el óptimo es global, sin depender de una heurística.
- **Monte Carlo:** 3.000 corridas, cada supuesto con distribución triangular (bajo, base, alto) y el reparto interprovincial con distribución Dirichlet.
- **Análisis de sensibilidad (tornado)** y **disparadores** (sección 4.4).
- **Simulación de eventos discretos** (SimPy) de los andenes con los horarios reales: 500 réplicas por escenario.

**El costo hundido no cuenta.** Los Bs 174 M ya gastados en la terminal nueva no entran en la comparación, porque se gastaron decida lo que se decida. Solo cuenta lo que **falta** gastar (accesos, equipamiento, operación) y el costo de dejarla sin uso (vigilancia y deterioro).

---

## 3. Datos y supuestos

### 3.1 Distancias medidas en la red de calles (OSM, `modelo/redes.py`)

| Terminal | Acceso medio del pasajero | Bus a salida N | S | SE | NO |
|---|---:|---:|---:|---:|---:|
| DEP (departamental) | **5,4 km** | 8,5 | 9,3 | 8,3 | 11,6 |
| INT (interprovincial) | 5,7 km | 8,2 | 9,9 | 8,4 | 12,1 |
| NUE (Caza y Pesca) | **8,4 km** | 14,5 | 8,4 | 6,6 | 14,8 |
| D3 (propuesta) | 5,2 km | 11,8 | 11,4 | 13,1 | 5,0 |

*Las distancias de bus están en km equivalentes: las calles residenciales pesan ×1,8. El acceso medio está ponderado por los metros de calle de las 233 zonas de 400 m de la mancha urbana consolidada.*

**Dato clave:** sin la vía directa, la terminal nueva queda a **8,4 km** de la salida sur por calles existentes, frente a 9,3 km desde la departamental. El bus ahorra menos de 1 km mientras al pasajero le agrega 3 km.

### 3.2 Parámetros

Hay 4 parámetros verificados, 1 reportado, 5 estimados y 32 supuestos. Todos los supuestos tienen rango y entran al Monte Carlo.

| Parámetro | Base | Rango | Unidad | Estado | Fuente o razón |
|---|---:|---:|---|---|---|
| factor_salidas_id | 1 | 1–1,6 | x | supuesto | Las 53 salidas listadas en línea son cota inferior (no todas las empresas venden en línea) |
| asientos | 40 | 36–46 | asientos/bus | estimado | Buses cama/semicama 36-44; normales hasta 51 (Correo del Sur 2023) |
| ocup_id | 0,6 | 0,4–0,85 | fracción | supuesto | Sin dato publicado; demanda baja en 2026 (Correo del Sur 21-06-2026) |
| salidas_ip | 48 | 30–80 | salidas/día | supuesto | 24 operadores en la terminal interprovincial (Correo del Sur 2019) x ~2 salidas |
| ocup_ip | 0,3 | 0,2–0,5 | fracción | estimado | 'Apenas el 30 % de la oferta' (Correo del Sur 25-08-2023) |
| s_ravelo | 0,5 | 0–1 | fracción | supuesto | La Paz: vía Potosí (12 h) o vía Ravelo (10 h) según Tickets Bolivia |
| vot | 18,75 | 9,4–28,1 | Bs/h | verificado | Salario mínimo Bs 3.300/mes (DS 5516, 2026) / 176 h |
| pasaje_micro | 4 | 4–4,5 | Bs | verificado | Tarifa municipal adulto Bs 4; sindicatos cobran Bs 4,50 (Correo del Sur oct-2026) |
| v_micro | 14 | 10–18 | km/h | supuesto | Velocidad comercial de micro en Sucre |
| espera_acceso | 10 | 6–15 | min | supuesto | Caminata + espera del micro |
| desvio_micro | 1,2 | 1,1–1,4 | x | supuesto | Las líneas de micro no siguen la ruta más corta |
| diesel | 17,95 | 17,95–19,5 | Bs/L | verificado | DS 5716 (18-09-2026); puede ajustarse con el mercado |
| consumo_bus | 0,4 | 0,3–0,5 | L/km | supuesto | Bus interdepartamental en tráfico urbano |
| otros_bus | 1,5 | 1,3–1,8 | x combustible | supuesto | Mantenimiento, llantas y tiempo de chofer sobre el costo de combustible |
| externalidad | 6 | 2–15 | Bs/bus-km | supuesto | Congestión, emisiones y desgaste vial urbano por bus-km |
| transb_ip_id | 0,1 | 0,03–0,2 | fracción | supuesto | Pasajeros interprovinciales que siguen viaje interdepartamental |
| transb_id_id | 0,03 | 0,01–0,06 | fracción | supuesto | Pasajeros interdepartamentales que cambian de bus en Sucre |
| penal_transb | 20 | 10–30 | min | supuesto | Molestia de cambiar de terminal con equipaje (sin sistema integrado) |
| penal_transb_sis | 10 | 5–15 | min | supuesto | Idem con información y conexión integradas |
| capex_accesos | 44 M | 30 M–56 M | Bs | estimado | Accesos internos Bs 33-56 M (Alcaldía 2023-2026; diputada Calderón: Bs 44 M) |
| capex_equip | 3,8 M | 3,5 M–4,5 M | Bs | verificado | Módulo de equipamiento sin licitar (Gobernación, abr-2026) |
| capex_via_sur | 100 M | 80 M–140 M | Bs | estimado | Avenida La Calancha ~Bs 100 M (diputada); vía hacia Potosí Bs 140 M (alcaldesa) |
| factor_via | 1,3 | 1,2–1,5 | x recta | supuesto | Recorrido por la vía directa = recta x factor |
| tasa | 0,06 | 0,04–0,1 | anual | supuesto | Tasa social de descuento |
| opex_nue | 6000 | 3000–12000 | Bs/día | supuesto | ~1,3 % anual de Bs 174 M (mantenimiento, servicios, personal) |
| ocio_nue | 1500 | 500–3000 | Bs/día | supuesto | Vigilancia y deterioro si la obra queda sin uso |
| opex_dep | 3000 | 1500–6000 | Bs/día | supuesto | Operación de la terminal actual |
| opex_int | 1000 | 500–2000 | Bs/día | supuesto | Operación de la terminal interprovincial |
| capex_d3 | 50 M | 50 M–120 M | Bs | estimado | Propuesta Zambrana Bs 50 M, sin estudio (Correo del Sur 15-04-2026) |
| opex_d3 | 4000 | 2500–8000 | Bs/día | supuesto | Terminal nueva mediana |
| andenes_dep | 12 | fijo | andenes | reportado | Dato de operación aportado para el caso |
| andenes_int | 8 | 5–12 | andenes | supuesto | Lote de 0,33 ha (OSM) |
| andenes_nue | 12 | 10–20 | andenes | supuesto | Sin dato oficial; un estudio universitario plantea 12 |
| andenes_d3 | 12 | 10–16 | andenes | supuesto | Igual a la nueva |
| perm_id | 40 | 25–60 | min | supuesto | Bus en andén antes de salir (embarque y equipaje) |
| perm_ip | 60 | 30–90 | min | supuesto | Bus interprovincial espera llenar |
| pico_ip | 0,15 | 0,1–0,25 | fracción | supuesto | Salidas interprovinciales en la hora punta |
| solape | 0,5 | 0,2–1 | fracción | supuesto | Coincidencia de la punta interprovincial con la nocturna |
| red_despacho | 0,75 | 0,6–0,9 | x | supuesto | Turnos de andén aplanan la punta (validado con simular_andenes.py) |
| capex_sistema | 1,2 M | 0,6 M–2,5 M | Bs | supuesto | Software de despacho + pantallas + integración (5 años) |
| opex_sistema | 400 | 200–800 | Bs/día | supuesto | Operación y soporte del sistema |
| penal_anden | 3000 | 1000–8000 | Bs/día por andén faltante | supuesto | Buses esperando en la calle en hora punta |

Reparto de las salidas interprovinciales (supuesto, según los destinos listados en la prensa): Este 55 %, Sur 20 %, Norte 15 %, Noroeste 10 %.

---

## 4. Resultados

### 4.1 Escenarios con los parámetros base (`figuras/costos_escenarios.png`)

| Escenario | Bs/día | Andenes faltantes en la punta | Puesto entre 8.492 |
|---|---:|---:|---:|
| **Óptimo: complejo noreste integrado + despacho** | **96.607** | 0 | 1 |
| A. Continuidad optimizada | 99.922 | 0,8 | 47 |
| Situación actual | 111.852 | 5,0 | 162 |
| B2. Interprovincial a Caza y Pesca | 120.751 | 0,8 | 979 |
| C1. Red por corredores | 124.260 | 0,0 | 2.093 |
| B1. Interdepartamental a Caza y Pesca | 128.198 | 0,8 | 2.917 |
| C2. Corredores + vía directa | 139.634 | 0,0 | 4.640 |

El óptimo deja el sur y La Paz en la departamental y lleva el norte a la interprovincial. La mayor parte del servicio interprovincial se atiende de día en los andenes disponibles de la departamental. El despacho asigna el recurso por franja.

### 4.2 Simulación de andenes (`figuras/ocupacion_andenes.png`, `resultados/simulacion_andenes.json`)

| Escenario | Demanda máxima simultánea | Bus-min fuera de andén | Bus-min en fila frontal | Bus-min fuera de la fila | Cola máxima media |
|---|---:|---:|---:|---:|---:|
| Actual: 12 andenes, llegada libre unos 40 min antes | 17 | 75,3 | 65,9 | 9,3 | 4,5 |
| Despacho coordinado con 12 andenes | 11 | 0,3 | 0,3 | 0,0 | 0,3 |
| Complejo noreste (12 + 8) con despacho | — | 0,0 | 0,0 | 0,0 | 0,0 |

La curva calcula la demanda simultánea con permanencias fijas de 40 y 25 minutos. En el punto de 17 buses, cinco requieren esperar, tres caben en la fila frontal y dos desbordan. Los bus-minutos provienen de 500 réplicas con tiempos variables. El modelo supone embarque en los andenes oficiales. El embarque excepcional al frente se documenta como parte del AS-IS y queda por medir. Ninguna de las 53 salidas base requiere cambiar de hora en la asignación de turnos con 12 andenes.

### 4.3 Robustez (Monte Carlo, `figuras/montecarlo.png`)

| Escenario | Costo medio | P10 – P90 | Gana a A1 en |
|---|---:|---:|---:|
| A1 Continuidad optimizada | 139.337 | 106.422 – 174.114 | — |
| B1 Interdepartamental a la nueva | 168.237 | 130.947 – 208.032 | 0,2 % |
| B2 Interprovincial a la nueva | 163.166 | 127.522 – 200.292 | 0,0 % |
| C1 Red por corredores | 163.680 | 127.662 – 201.902 | 1,6 % |
| C2 Corredores + vía directa | 179.460 | 143.810 – 216.879 | 0,1 % |

- La configuración que más veces gana (19,9 % de las corridas) usa **DEP para ID-Sur e ID-La Paz, e INT para ID-Norte y todo el interprovincial**. Todas las ganadoras frecuentes tienen la misma lógica: complejo noreste, andenes compartidos y despacho.
- La terminal nueva aparece en el óptimo en el **2,8 %** de las corridas. La sede D-3 queda fuera de las ganadoras más frecuentes.

### 4.4 ¿Qué tendría que cambiar para que convenga la terminal nueva? (`resultados/umbrales.json`)

Se movió cada supuesto hasta su valor **más favorable** para la terminal nueva. En ningún caso pasa a ser la opción óptima. Esto es lo que le sigue faltando en ese extremo:

| Supuesto llevado al extremo | Le faltan (Bs/día) |
|---|---:|
| Accesos gratis (Bs 0) | 6.404 |
| Externalidad de 60 Bs por bus-km (10 veces la base) | 5.475 |
| Salidas reales 4 veces las listadas | 13.608 |
| Operación de la nueva gratis | 10.914 |
| Valor del tiempo de Bs 1/h | 11.329 |

La causa de fondo es la **ubicación**. El costo dominante es el acceso de los pasajeros (unos 59 mil Bs/día) y la terminal nueva lo sube en un 20 %.

---

## 5. Qué significa para la propuesta de reingeniería

1. **El TO-BE eficiente es una reingeniería de procesos, no una obra.** Se trata de un complejo noreste integrado con una sola administración funcional, andenes asignados por turnos, venta e información compartidas y conexión peatonal entre los dos edificios.
2. **El llamado a andén reduce la espera.** La demanda simultánea estimada cae de 17 a 11 buses con 12 andenes oficiales en un día normal. La fila frontal puede absorber hasta tres buses en espera.
3. **La terminal nueva no debe recibir pasajeros por ahora.** No se trata de abandonarla:
   - **Reserva de contingencia:** el caso pide simular la "indisponibilidad de una terminal", y es la única instalación que puede absorber al complejo noreste si este falla.
   - **Uso logístico:** el módulo de encomiendas está al 100 %. Conviene evaluar un centro de encomiendas con datos reales (sección 6).
   - **Disparadores para volver a evaluarla:** que la población crezca hacia el sur o el este, que otro actor financie la vía directa o que la demanda supere lo que el despacho puede absorber. Son indicadores del plan de transición.
4. **El dinero gastado no justifica seguir gastando.** Los Bs 174 M son costo hundido. Este es un punto fuerte para la defensa, porque es exactamente el sesgo que está frenando la decisión en Sucre.

---

## 6. El "sorpréndame": prototipo + RutaStar

**Prototipo: sistema de despacho coordinado**
- El corazón ya está programado: `turnos()` en `modelo/simular_andenes.py` asigna los andenes moviendo lo mínimo posible las salidas.
- El prototipo para la defensa sería un tablero web con tres partes: las salidas de las dos terminales en una sola vista, la asignación de andenes en vivo y el "llamado a andén" para cada bus.

**RutaStar como sistema real de un operador**
- Bianco (Sucre⇄Oruro) ya registra sus encomiendas en la Terminal de Sucre con RutaStar.
- En la arquitectura TO-BE, RutaStar sería el **primer sistema de operador integrado** al sistema común:
  - **API** para publicar salidas y encomiendas.
  - **Capa anticorrupción** para traducir su modelo de datos al modelo común.
  - **Strangler Fig** para incorporar a los demás operadores de a uno.
- Además, sus datos (agregados y anónimos, **con el visto bueno de Bianco**) dan la llegada real de encomiendas por hora. Con eso se puede modelar el proceso de encomiendas AS-IS y dimensionar el uso logístico de la terminal nueva.

---

## 7. Límites del modelo (decirlos en la defensa suma, no resta)

- 32 de los 42 parámetros son supuestos. Están acotados con rangos y probados en el Monte Carlo, pero el campo debería calibrar al menos estos: salidas reales por día, ocupación, andenes de la interprovincial y tiempo de permanencia en andén.
- La población se aproxima con los metros de calle, porque no hay población por distrito del Censo 2024 publicada.
- El grafo de calles no respeta los sentidos de circulación.
- La penalización por andenes faltantes es lineal: con demandas muy altas subestima la congestión.
- El modelo no captura los efectos de largo plazo sobre el uso del suelo ni la desconcentración urbana. Eso va en la matriz multicriterio.
- No hay datos de horarios interprovinciales; su hora punta es un supuesto.

---

## 8. Cómo correrlo

```bash
cd examen_final/modelo
../.venv/bin/python redes.py ../datos/osm_calles.json distancias.json   # distancias en la red OSM
../.venv/bin/python optimizar.py      # búsqueda exhaustiva + Monte Carlo (~2 min)
../.venv/bin/python simular_andenes.py
../.venv/bin/python umbrales.py
../.venv/bin/python graficos.py       # figuras/*.png
```

Resultados en `resultados/` (JSON) y figuras en `figuras/`. Datos de calles © colaboradores de OpenStreetMap (ODbL).

## Fuentes nuevas

- Correo del Sur:
  - Pasajes en terminales suben entre 80 y 250 %, 19-12-2025: https://correodelsur.com/local/20251219/pasajes-en-terminales-suben-entre-80-y-250.html
  - Preparan pruebas de circulación…, 21-07-2026: https://correodelsur.com/local/20260721/sucre-preparan-pruebas-de-circulacion-de-buses-desde-y-hacia-la-nueva-terminal.html
  - Terminal precisa Bs 200 millones más, 14-04-2026: https://correodelsur.com/local/20260414/terminal-precisa-bs-200-millones-mas.html
  - Sucre cierra otro año sin nueva Terminal, 17-12-2025: https://correodelsur.com/local/20251217/sucre-cierra-otro-ano-sin-nueva-terminal-de-buses.html
  - El tráfico vehicular en Sucre se queda sin puntos de fuga, 29-04-2019: https://correodelsur.com/local/20190429/el-trafico-vehicular-en-sucre-se-queda-sin-puntos-de-fuga.html
  - Proponen construir una nueva terminal en el D-3, 14-04-2026: https://correodelsur.com/local/20260414/sucre-proponen-construir-una-nueva-terminal-en-el-d-3.html
  - El nuevo precio del diésel es Bs 17,95, 19-09-2026: https://correodelsur.com/economia/20260919/el-nuevo-precio-del-diesel-en-bolivia-es-de-bs-17-95-el-litro.html
  - Micreros mantienen tarifa de Bs 4,50…, 05-10-2026: https://correodelsur.com/local/20261005/micreros-mantienen-tarifa-de-bs-4-50-y-la-alcaldia-endurece-controles.html
  - Gobernación decreta incremento del 35 % interprovincial, 16-10-2026: https://correodelsur.com/local/20261016/chuquisaca-gobernacion-decreta-incremento-del-35-en-tarifas-del-transporte-interprovincial.html
  - Sucre cuenta con ruta directa a Oruro y La Paz, 22-12-2018: https://correodelsur.com/local/20181222/sucre-cuenta-con-ruta-directa-a-las-ciudades-de-oruro-y-la-paz.html
  - Proponen creación de nuevas líneas de micros, 18-11-2018: https://correodelsur.com/local/20181118/proponen-creacion--de-nuevas-lineas-de-micros-en-la-ciudad.html
- Gobernación de Chuquisaca, inspección de la nueva terminal, 08-06-2021: https://chuquisaca.gob.bo/portal/2021/06/08/gobernacion-realiza-inspeccion-de-la-nueva-terminal-de-buses/
- GAMS, accesos a la nueva terminal, 24-07-2023: https://sucre.bo/construccion-de-accesos-a-la-nueva-terminal-de-buses-tiene-un-ano-de-retraso-por-obstruccion-de-algunos-concejales/
- Ficha municipal Sucre, Censo 2024 (UNFPA/INE): https://bolivia.unfpa.org/sites/default/files/pub-pdf/2025-12/WEB%202%20-%20SUCRE%20MUNICIPAL.pdf
- Horarios:
  - Tickets Bolivia (Sucre–La Paz, Cochabamba, Santa Cruz, Oruro, Potosí, Tarija, Uyuni): https://www.ticketsbolivia.com/travel-by-bus/sucre-la_paz.php (y demás rutas)
  - 12Go, estación de Sucre: https://12go.asia/es/station/70559-sucre-bus-station
- Salario mínimo 2026 (DS 5516): https://www.bloomberglinea.com/latinoamerica/bolivia/rodrigo-paz-aumenta-un-20-el-salario-minimo-en-bolivia/
