# Contrato entre el motor y la interfaz del simulador

Este archivo es la fuente de verdad. El motor (Python, `simulador/motor/` + `simulador/servidor.py`)
y la interfaz (`simulador/web/`) se construyen en paralelo contra él. Si el motor necesita
cambiar algo, lo agrega (nunca quita ni renombra campos) y lo anota en `simulador/NOTAS_MOTOR.md`.

## Convenciones

- **Coordenadas:** metros en la misma proyección de `mapa_datos.json` y `modelo/distancias.json`
  (origen lat −19.045, lon −65.26; **x hacia el este, y hacia el sur**). Siempre `[x, y]`.
- **Tiempo:** minutos desde la medianoche del día simulado (1140 = 19:00). Puede pasar de 1440.
- **Dinero:** bolivianos (Bs). **Distancias en KPIs:** km.
- Todos los textos que ve el usuario van en español, sin jerga de programación.
- Todo valor que no sea un dato verificado lleva `estado`: `verificado` | `reportado` | `estimado` | `supuesto`.
- Las respuestas son JSON UTF-8. Errores: HTTP 400 con `{"error": "texto para el usuario"}`.
- Servidor: `python simulador/servidor.py` en `http://127.0.0.1:8765`. Sirve `simulador/web/` en `/`
  y la API en `/api/*`. Solo biblioteca estándar + numpy + simpy (las del `.venv` del proyecto).

## GET /api/salud

```json
{"ok": true, "version": "1.0.0", "simpy": "4.1.2"}
```

## GET /api/mapa

Capas del mapa tal como están en `mapa_datos.json` (ya proyectadas y simplificadas).

```json
{
  "bbox": [xmin, ymin, xmax, ymax],
  "capas": {"tru": [[x,y,x,y,...], ...], "pri": [...], "sec": [...], "ter": [...], "loc": [...],
            "rio": [...], "que": [...], "aer": [...]},
  "atribucion": "Datos © colaboradores de OpenStreetMap (ODbL)"
}
```
Cada polilínea es un arreglo plano `[x0,y0,x1,y1,...]`.

## GET /api/catalogo

```json
{
  "terminales": [
    {"id": "DEP", "nombre": "Terminal departamental", "corto": "Departamental", "xy": [1390,-589],
     "andenes_base": 12, "puestos_frente": 3, "estado": "reportado", "fuente": "..."},
    {"id": "INT", "nombre": "Terminal interprovincial", "corto": "Interprovincial", "xy": [1790,-907], "andenes_base": 8, ...},
    {"id": "NUE", "nombre": "Terminal de Caza y Pesca (detrás del Churuquella)", "corto": "Caza y Pesca", "xy": [306,3703], "andenes_base": 12, ...}
  ],
  "salidas_viales": [
    {"id": "S", "nombre": "RN5 sur (Puente Méndez)", "lleva_a": "Potosí, Tarija, Villazón, Uyuni, Oruro vía Potosí", "xy": [-967,5588]},
    {"id": "N", ...}, {"id": "SE", ...}, {"id": "NO", ...}
  ],
  "puntos": [{"id": "plaza", "nombre": "Plaza 25 de Mayo", "xy": [47,282], "tipo": "referencia"},
             {"id": "sicasica", "nombre": "Parada informal ...", "xy": [...], "tipo": "parada_informal"}],
  "grupos": [
    {"id": "ID-Sur", "nombre": "Interdepartamental sur", "tipo": "interdepartamental",
     "salidas_viales": {"S": 1.0}, "destinos": ["Potosí", "Tarija", "..."], "salidas_dia": 33}
  ],
  "configuraciones": [
    {"id": "A0", "nombre": "Situación actual", "descripcion": "...",
     "asignacion": {"ID-Sur": "DEP", "ID-La Paz": "DEP", "...": "..."},
     "despacho": false, "via_sur": false, "es_propuesta": false,
     "costo_documento_bs_dia": 111852}
  ],
  "eventos": [{"id": "E1", "nombre": "Día normal", "descripcion": "...", "fuente": "..."}],
  "politicas_interprovincial": [
    {"id": "horario_operador", "nombre": "Cada operador pone su horario (hoy)"},
    {"id": "rol_compartido", "nombre": "Rol compartido por destino (propuesta)"},
    {"id": "por_llenado", "nombre": "Sale cuando se llena"}
  ],
  "parametros": [
    {"id": "vot", "nombre": "Valor del tiempo del pasajero", "unidad": "Bs/h",
     "base": 18.75, "bajo": 9.4, "alto": 28.1, "paso": 0.05,
     "estado": "verificado", "fuente": "Salario mínimo ...", "categoria": "Pasajeros",
     "explicacion": "Una frase sin tecnicismos: qué cambia en la ciudad si este valor sube."}
  ],
  "zonas": [{"id": 0, "xy": [-236,-1010], "peso": 2560}],
  "geometria": {
    "rutas_bus": {"DEP>S": [[x,y], ...], "DEP>N": [...], "INT>S": [...], "NUE>S": [...], "NUE>S_via": [...]},
    "rutas_terminales": {"DEP>INT": [[x,y], ...], "DEP>NUE": [...], "INT>NUE": [...]},
    "accesos_anden": {"DEP": [[x,y], ...]}
  },
  "categorias_parametros": ["Demanda", "Pasajeros", "Buses", "Terminales", "Costos", "Ciudad"]
}
```

- `parametros` incluye todos los de `trabajo_final/gemelo/datos.json` (`P`) más los del modelo de
  eventos discretos (permanencia en andén, embarque mínimo, llegada de pasajeros, velocidad urbana
  del bus, retención máxima en bloqueo, etc.). `base/bajo/alto` son los del trabajo.
- `rutas_bus[T>S]`: camino por calles (Dijkstra sobre `datos/osm_calles.json`, como `modelo/redes.py`)
  de la terminal T a la salida vial S, simplificado (Douglas-Peucker ≤ 15 m). `NUE>S_via` es la vía
  directa al sur (recta × factor) si `via_sur` está activa.
- `accesos_anden[T]`: los últimos ~400 m de calle por donde llegan los buses a la terminal T (sirve
  para dibujar la fila de buses esperando en la calle).

## POST /api/simular

Entrada (todo opcional salvo `configuracion`; lo que falta toma el valor base):

```json
{
  "configuracion": "D",
  "asignacion": {"ID-Sur": "DEP"},
  "despacho": true,
  "via_sur": false,
  "evento": "E1",
  "parametros": {"vot": 20.0},
  "andenes": {"DEP": 12, "INT": 8, "NUE": 12},
  "bloqueos": [{"salida_vial": "S", "inicio": 1140, "duracion": 180}],
  "politica_interprovincial": "horario_operador",
  "anio": 2026,
  "crecimiento": "base",
  "semilla": 11,
  "replicas": 200
}
```

Salida:

```json
{
  "entrada": {"...": "la entrada normalizada, con todos los valores efectivos"},
  "kpis": {
    "costo_social_bs_dia": 96607,
    "desglose_costo": {"acceso_pasajeros": 0, "recorrido_buses": 0, "externalidad_urbana": 0,
                       "transbordos": 0, "terminales_fijo": 0, "sistema_despacho": 0, "falta_andenes": 0},
    "bus_min_en_calle": 0.3, "bus_min_fila_frontal": 0, "bus_min_fuera_fila_frontal": 0,
    "cola_max_calle": 0, "salidas_atrasadas_5min": 0, "atraso_medio_min": 0,
    "pico_buses_anden": {"DEP": 17, "INT": 0, "NUE": 0}, "hora_pico": 1160,
    "andenes": {"DEP": 12, "INT": 8, "NUE": 12},
    "acceso_medio_km": 5.49, "acceso_p95_km": 10.87,
    "pct_pierde_mas_1km": 0, "pct_gana_mas_1km": 0,
    "capex_pendiente_bs": 4200000, "bus_km_urbanos_dia": 0, "co2_kg_dia": 0,
    "pasajeros_dia": 0, "salidas_dia": 0,
    "bloqueo": {"buses_retenidos": 0, "bus_min_retenidos_en_anden": 0, "pasajeros_varados_max": 0,
                "salidas_reprogramadas": 0, "salidas_a_reserva": 0},
    "interprovincial": {"politica": "horario_operador", "salidas": 48, "ocupacion_pct": 30,
                        "espera_media_min": 35, "espera_p95_min": 0, "costo_por_pasajero_bs": 0}
  },
  "kpis_ic95": {"bus_min_en_calle": [lo, hi], "...": "intervalo de confianza 95 % de las réplicas"},
  "referencia": {"configuracion": "A0", "kpis": {"...": "los mismos KPIs para A0 con el mismo evento, parámetros y año"}},
  "traza": {
    "inicio": 300, "fin": 1470, "semilla": 11,
    "vehiculos": [
      {"id": "v017", "tipo": "interdepartamental", "grupo": "ID-La Paz", "destino": "La Paz", "empresa": "Trans Copacabana",
       "terminal": "DEP", "salida_vial": "S",
       "hora_programada": 1200, "hora_asignada": 1195,
       "llega_terminal": 1150, "inicio_anden": 1158, "anden": 7, "sale_anden": 1199, "cruza_salida_vial": 1222,
       "espera_calle_min": 8.0, "en_fila_frontal": true, "pasajeros": 24, "capacidad": 40,
       "estado": "normal"}
    ],
    "serie": {
      "paso": 5, "t": [300, 305, "..."],
      "en_anden": {"DEP": [], "INT": [], "NUE": []},
      "en_calle": {"DEP": [], "INT": [], "NUE": []},
      "pasajeros_en_terminal": {"DEP": [], "INT": [], "NUE": []}
    },
    "eventos": [
      {"t": 1140, "tipo": "bloqueo_inicio", "salida_vial": "S", "texto": "Bloqueo en la RN5 sur"},
      {"t": 1163, "tipo": "desborde", "terminal": "DEP", "texto": "5 buses esperan en la calle"}
    ]
  },
  "territorial": {"acceso_km_por_zona": [], "delta_km_por_zona": []},
  "avisos": ["Caza y Pesca no tiene accesos construidos: su uso supone la ruta provisional."],
  "tiempo_calculo_ms": 640
}
```

- `traza` es UNA réplica (la de `semilla`); `kpis` son el promedio de `replicas` réplicas
  (salvo los KPIs analíticos, como el costo social, que son deterministas).
- `vehiculos` incluye los interdepartamentales y también los interprovinciales (tipo
  `"interprovincial"`, con su política), para que el mapa muestre toda la operación del día.
- `estado` ∈ `normal` | `corrido` (el despacho le movió la hora) | `atrasado` (> 5 min) |
  `retenido_bloqueo` (no puede salir por un bloqueo) | `a_reserva` (salió desde Caza y Pesca por contingencia) |
  `cancelado`.
- Un vehículo `retenido_bloqueo` tiene `sale_anden` = cuando por fin libera el andén (fin del bloqueo,
  o la cancelación tras la retención máxima) y `cruza_salida_vial` = null si se canceló.
- `delta_km_por_zona[i]` = acceso de la zona i en esta configuración − acceso en A0 (negativo = gana).
- `serie.en_anden[T][k]` = vehículos ocupando andén en T en el minuto `t[k]`.

## POST /api/montecarlo

```json
{"configuraciones": ["A0","A1","D","B1","B2","C1","C2"], "n": 1000, "semilla": 7, "parametros_fijos": {}}
```
```json
{
  "n": 1000,
  "por_config": {"D": {"media": 0, "p5": 0, "p50": 0, "p95": 0,
                       "histograma": {"bordes": [], "conteos": []}}},
  "pct_mejor": {"D": 97.2, "A1": 2.8},
  "nota": "Cada supuesto se sortea con distribución triangular (bajo, base, alto)."
}
```

## POST /api/transicion

```json
{"crecimiento": "base", "parametros": {}, "desde": 2026, "hasta": 2050}
```
```json
{
  "anios": [2026, 2027],
  "factor_demanda": [1.0, 1.02],
  "escenarios_crecimiento": {"bajo": [], "base": [], "alto": []},
  "fases": [
    {"id": "F0", "nombre": "Acuerdo y datos", "plazo": "Meses 0-3", "desde_mes": 0, "hasta_mes": 3,
     "configuracion": "A0", "que_se_hace": "...", "responsable": "...", "costo_bs": 207000,
     "criterio_avance": "...", "criterio_reversion": "..."}
  ],
  "disparadores": [
    {"id": "T1", "nombre": "...", "condicion": "...", "umbral": 1.35, "anio_estimado": {"bajo": null, "base": 2055, "alto": 2037}}
  ],
  "por_anio": [
    {"anio": 2026, "factor": 1.0, "pico_temporada_vs_andenes": 0.0,
     "bus_min_en_calle_temporada": {"A0": 0, "D": 0, "D+reserva": 0},
     "disparador_cumplido": []}
  ]
}
```
Las fases y disparadores salen de la sección 8.5 del documento
(`trabajo_final/documento/partes/32_parte3c.md`) y de `modelo/demanda.py`.

## GET /api/verificar

```json
{
  "total": 40, "ok": 40, "duracion_ms": 5200,
  "checks": [
    {"id": "andenes_asis", "grupo": "Andenes (SimPy)", "nombre": "Espera fuera de andén AS-IS, día normal",
     "fuente": "resultados/simulacion_andenes.json · Documento, sección 6.4.2",
     "esperado": 75.3, "obtenido": 75.3, "tolerancia": 0.5, "unidad": "bus-min", "ok": true, "nota": ""}
  ]
}
```
Agrupa: lo mismo que hace `trabajo_final/defensa/comprobar.js` (viaje completo), andenes, estrés,
costo social de cada configuración, territorial, interprovincial, demanda/disparadores y las cifras
del resumen ejecutivo. `GET /api/verificar?rapido=1` corre solo las comprobaciones de menos de 1 s.

## POST /api/comparar

Costo social de las configuraciones con los valores que el usuario puso. Usa el mismo modelo
analítico que `kpis.costo_social_bs_dia` de `/api/simular`, sin correr SimPy, así que responde en
milisegundos y sirve para mover un control y ver al instante quién gana.

Petición (todo opcional):
```json
{"parametros": {"vot": 12.0}, "evento": "E1", "anio": 2026, "crecimiento": "base",
 "configuraciones": ["A0", "A1", "B1", "B2", "C1", "C2", "D"]}
```
Misma validación que `/api/simular` (400 con mensaje en español).

Respuesta:
```json
{
  "entrada": {"parametros": {"vot": 12.0}, "evento": "E1", "anio": 2026, "crecimiento": "base"},
  "por_config": {
    "A0": {"costo_social_bs_dia": 111852.0, "desglose_costo": {"acceso_pasajeros": 0, "recorrido_buses": 0,
            "externalidad_urbana": 0, "transbordos": 0, "terminales_fijo": 0, "sistema_despacho": 0,
            "falta_andenes": 0}, "andenes_faltantes": 0.0}
  },
  "orden": ["D", "A1", "A0", "B2", "C1", "B1", "C2"],
  "ganadora": "D", "segunda": "A1", "margen_bs_dia": 3315.0,
  "propuesta": "D", "propuesta_gana": true,
  "margen_propuesta_bs_dia": 3315.0,
  "tiempo_calculo_ms": 4
}
```
- `margen_bs_dia` = costo de la segunda − costo de la ganadora (≥ 0).
- `margen_propuesta_bs_dia` = costo de la mejor alternativa que no es la propuesta − costo de la
  propuesta. Positivo: la propuesta gana por ese monto. Negativo: pierde por ese monto.
- Con parámetros base y E1 reproduce los costos del documento (A0 111.852, A1 99.922, D 96.607,
  B1 128.198, B2 120.751, C1 124.260, C2 139.634).

## POST /api/sensibilidad

Mueve **un supuesto a la vez** sobre todo su rango válido, dejando los demás en los valores
actuales, y dice cuánto pesa cada uno y en qué valor cambia la conclusión.

Petición (todo opcional): `{"parametros": {...}, "evento": "E1", "anio": 2026, "crecimiento": "base", "puntos": 81}`

Respuesta:
```json
{
  "base": {"ganadora": "D", "margen_propuesta_bs_dia": 3315.0, "costos": {"A0": 111852.0}},
  "parametros": [
    {"id": "vot", "nombre": "Valor del tiempo del pasajero", "unidad": "Bs/h", "estado": "verificado",
     "categoria": "Pasajeros", "afecta": "costo",
     "actual": 18.75, "bajo": 9.4, "base": 18.75, "alto": 28.1, "min": 4.7, "max": 56.2,
     "costo_bajo": {"A0": 0}, "costo_alto": {"A0": 0},
     "ganadora_bajo": "D", "ganadora_alto": "D",
     "efecto_margen_bs_dia": {"bajo": -1200.0, "alto": 900.0},
     "curva": {"valores": [4.7], "margen_propuesta_bs_dia": [-800.0], "ganadora": ["A1"]},
     "quiebres": [{"valor": 7.3, "antes": "A1", "despues": "D"}],
     "cambia_en_rango": false}
  ],
  "orden_por_impacto": ["externalidad", "vot"],
  "tiempo_calculo_ms": 300,
  "nota": "Un supuesto a la vez; los demás quedan en los valores actuales."
}
```
- `min`/`max`: el rango que acepta la validación (`[bajo/2, alto×2]`, con los límites físicos).
- `afecta`: `costo` si cambia el costo social analítico; `operacion` si solo cambia la simulación
  del día (velocidad urbana, retención por bloqueo, aviso, etc.: entonces `curva` es `null`,
  `quiebres` vacío y efectos cero); `ambos` si cambia los dos; `procesos` si solo lo usa la
  simulación de procesos (`/api/procesos/simular`), con `curva` `null` como `operacion`.
- `efecto_margen_bs_dia`: cambio de `margen_propuesta_bs_dia` al llevar el supuesto a `bajo` y a
  `alto`, respecto del margen con el valor `actual`.
- `curva`: `puntos` valores equiespaciados en `[min, max]` (enteros si el parámetro es entero).
- `quiebres`: valores donde cambia la configuración ganadora, refinados por bisección.
- `cambia_en_rango`: hay algún quiebre dentro de `[bajo, alto]`.
- `orden_por_impacto`: ids ordenados por el mayor `|efecto_margen_bs_dia|`, de mayor a menor; los
  de `afecta: "operacion"` y `"procesos"` al final.

## Procesos AS-IS y TO-BE (simulación de procesos)

Simula los procesos BPMN 2.0 del documento (`trabajo_final/procesos/*.bpmn`) caso por caso, como el
análisis de tiempos, recursos y costos de una herramienta BPMN, y compara el proceso de hoy con el
propuesto. Responde «¿cuánto tiempo y cuánto dinero se ahorra en cada proceso?». No cambia el costo
social ni ninguna cifra del documento: es una vista aparte.

Pares:

| id | Hoy (AS-IS) | Propuesta (TO-BE) | Caso principal |
|---|---|---|---|
| `venta` | P10 Venta de pasaje y embarque interdepartamental | P21 Venta e información integradas | pasajero |
| `despacho` | P11 Recepción y despacho de buses en la punta nocturna | P20 Despacho coordinado con turno de andén | bus |
| `interprovincial` | P12 Salida interprovincial | P22 Rol interprovincial compartido | pasajero (y bus) |
| `contingencias` | Sin proceso formal (`diagrama: null`) | P23 Gestión de contingencias con Caza y Pesca | contingencia |

### GET /api/procesos

```json
{
  "pares": [
    {"id": "venta", "nombre": "Venta de pasaje y embarque", "pregunta": "¿Cuánto tarda un pasajero desde que decide viajar hasta subir al bus?",
     "caso": "pasajero", "unidad_caso": "pasajero", "categoria_parametros": "Proceso: venta y embarque",
     "contingencias": null,
     "as_is": {"id": "P10", "nombre": "Venta de pasaje y embarque interdepartamental (hoy)", "diagrama": {"...": "ver abajo"}},
     "to_be": {"id": "P21", "nombre": "Venta e información integradas (propuesta)", "diagrama": {}}},
    {"id": "contingencias", "...": "...",
     "contingencias": [{"id": "bloqueo", "nombre": "Bloqueo de ruta (RN5 sur, 19:00 a 22:00)"},
                       {"id": "complejo", "nombre": "Complejo no disponible (E5)"},
                       {"id": "temporada", "nombre": "Temporada alta (E2)"}],
     "as_is": {"id": null, "nombre": "Hoy: sin protocolo; cada empresa decide", "diagrama": null,
               "descripcion": "Dos o tres frases: qué pasa hoy cuando hay un bloqueo."}}
  ],
  "clases": {"valor": "Agrega valor al pasajero o al viaje", "control": "Registro o control",
             "espera": "Espera o búsqueda (no agrega valor)"}
}
```

`diagrama` sale de leer el `.bpmn` (sus `BPMNShape` y `BPMNEdge`), en las mismas coordenadas:

```json
{
  "ancho": 1535, "alto": 650,
  "pools": [{"id": "P10_pool0", "nombre": "...", "x": 0, "y": 0, "w": 1535, "h": 650,
             "carriles": [{"id": "P10_pool0_L0", "nombre": "Pasajero", "x": 30, "y": 0, "w": 1505, "h": 220}]}],
  "nodos": [{"id": "t1", "tipo": "tarea", "nombre": "Averiguar horarios y precios por su cuenta",
             "x": 200, "y": 101, "w": 140, "h": 88, "pool": "P10_pool0", "carril": "P10_pool0_L0",
             "etiqueta": {"x": 40, "y": 167, "w": 130, "h": 34},
             "clase": "espera", "recurso": null, "parametro": "pr_t_info_hoy"}],
  "flujos": [{"id": "f_t1_t2", "de": "t1", "a": "t2", "nombre": null, "puntos": [[340,145],[365,145]],
              "etiqueta": {"x": 0, "y": 0, "w": 0, "h": 0}}],
  "mensajes": [{"id": "m_t3_t5", "de": "t3", "a": "t5", "nombre": "pedido y pago", "puntos": [[...]], "etiqueta": {}}],
  "notas": [{"id": "n1", "texto": "① No hay horario único…", "x": 0, "y": 0, "w": 200, "h": 60, "a": "t1", "puntos": [[...]]}]
}
```
- `tipo`: el del generador (`inicio`, `inicio_tiempo`, `inicio_mensaje`, `inicio_senal`, `fin`,
  `fin_mensaje`, `tarea`, `usuario`, `servicio`, `envio`, `recepcion`, `xor`, `tiempo`).
- `clase` (solo tareas y esperas temporizadas): `valor`, `control` o `espera`.
- `recurso`: id del recurso que ocupa la tarea (`ventanilla`, `anden`, `control`, …) o `null`.
- `parametro`: id del supuesto que fija su duración, o `null` si es instantánea.
- Los parámetros nuevos de cada proceso van en `/api/catalogo` → `parametros`, con su `categoria`
  (`Proceso: venta y embarque`, `Proceso: despacho de buses`, `Proceso: interprovincial`,
  `Proceso: contingencias`) agregada a `categorias_parametros`.

### POST /api/procesos/simular

Pedido:
```json
{"par": "venta", "parametros": {"pr_t_venta": 4}, "evento": "E1", "anio": 2026, "crecimiento": "base",
 "contingencia": null, "semilla": 11, "replicas": 50}
```
Respuesta:
```json
{
  "entrada": {"...": "normalizada"},
  "as_is": {
    "kpis": {
      "casos_dia": 1680,
      "tiempo_ciclo_min": {"media": 74.2, "p50": 70.0, "p90": 110.5},
      "tiempo_valor_min": 6.1, "tiempo_control_min": 3.0, "tiempo_espera_min": 65.1,
      "pct_valor": 8.2,
      "espera_en_cola_min": 12.4,
      "costo_caso_bs": {"total": 25.1, "personal": 1.2, "tiempo_personas": 23.0, "vehiculo": 0.9},
      "costo_dia_bs": 42168, "costo_anio_bs": 15391320,
      "extra": {"bus_min_fuera_de_anden": 78.3, "salidas_atrasadas": 0.0, "ocupacion_media": 0.3, "salidas_dia": 48}
    },
    "kpis_ic95": {"tiempo_ciclo_min": [72.0, 76.4], "costo_caso_bs": [24.2, 26.0]},
    "por_tarea": [{"nodo": "t4", "nombre": "...", "clase": "valor", "recurso": "ventanilla",
                   "casos_dia": 1100, "espera_media_min": 6.2, "duracion_media_min": 3.0, "cola_max": 14}],
    "recursos": [{"id": "ventanilla", "nombre": "Ventanillas de las empresas", "cantidad": 18,
                  "utilizacion": 0.71, "utilizacion_pico": 0.98, "cola_max": 14, "espera_media_min": 6.2,
                  "costo_hora_bs": 22.3}],
    "traza": {
      "inicio": 1080, "fin": 1380,
      "casos": [{"id": "c17", "tipo": "pasajero", "pool": "P10_pool0", "etiqueta": "Pasajero a Potosí, 19:30",
                 "pasos": [{"nodo": "s", "llega": 1092.0, "inicia": 1092.0, "termina": 1092.0, "flujo": "f_s_t1"},
                           {"nodo": "t4", "llega": 1110.2, "inicia": 1116.4, "termina": 1119.1, "flujo": "f_t4_t5"}]}],
      "mensajes": [{"flujo": "m_t3_t5", "t": 1101.5}]
    },
    "impacto_operacion": null
  },
  "to_be": {"...": "igual que as_is"},
  "mejora": {
    "tiempo_ciclo_pct": -61.0, "espera_pct": -80.0, "costo_caso_pct": -58.0,
    "ahorro_bs_dia": 24400, "ahorro_bs_anio": 8906000, "pct_valor_pp": 20.1,
    "resumen": "Una frase con la mejora principal, en español claro."
  },
  "supuestos_usados": ["pr_t_info_hoy", "pr_t_venta", "llegada_pax_id", "vot"],
  "nota": "Qué se simula y qué no, en dos frases.",
  "tiempo_calculo_ms": 900
}
```
- Hoy y propuesta usan **los mismos casos** (mismas llegadas y números aleatorios comunes): la
  diferencia sale solo del proceso.
- `kpis` se refieren al **día completo** (todos los casos del día, promedio de las réplicas);
  `traza` es la réplica 0 en una ventana representativa (`inicio`/`fin`, minutos desde medianoche;
  la punta nocturna en `venta` y `despacho`), con a lo sumo ~600 casos.
- En cada paso de la traza: `llega` (entra al nodo y espera su recurso), `inicia` (empieza la
  tarea), `termina`; `flujo` es el flujo de secuencia por el que sale (o `null` al terminar).
  Compuertas y eventos tienen `llega == inicia == termina`. `tipo` puede ser `pasajero`, `bus`,
  `empresa`, `plataforma`, `contingencia`, según el pool que recorre el caso.
- `tiempo_*_min` suman `tiempo_ciclo_min.media` (por clase de tarea; la espera en cola de un
  recurso cuenta como `espera`).
- `costo_caso_bs`: `personal` = minutos de personal ocupado × costo por hora; `tiempo_personas` =
  minutos de los pasajeros × `vot` (en `despacho`, los pasajeros a bordo mientras el bus espera);
  `vehiculo` = minutos de bus detenido con motor encendido × consumo en ralentí × diésel.
- `impacto_operacion` (solo `contingencias`): indicadores de `/api/simular` del mismo evento, A0
  para hoy y D para la propuesta: `{"configuracion": "A0", "bus_min_en_calle": 1773.1,
  "pasajeros_varados_max": 335.1, "salidas_canceladas": 6.6, "buses_retenidos": 13.9}`.
- `mejora.*_pct`: (propuesta − hoy) / hoy × 100 (negativo = mejora). `ahorro_*`: hoy − propuesta.

## Instantánea sin servidor

`python -m simulador.motor.exportar` (o el comando equivalente que documente el motor) escribe
`simulador/web/datos/instantanea.json`:

```json
{
  "generado": "2026-12-07T12:00:00",
  "mapa": {"...": "igual que /api/mapa"},
  "catalogo": {"...": "igual que /api/catalogo"},
  "simulaciones": {"A0|E1": {"...": "respuesta de /api/simular"}, "D|E5": {}},
  "montecarlo": {"...": "respuesta de /api/montecarlo con las 7 configuraciones"},
  "transicion": {"base": {}, "bajo": {}, "alto": {}},
  "verificacion": {"...": "respuesta de /api/verificar"},
  "comparar": {"E1": {"...": "respuesta de /api/comparar con parámetros base"}, "E2": {}},
  "sensibilidad": {"E1": {"...": "respuesta de /api/sensibilidad con parámetros base"}},
  "procesos": {"...": "respuesta de GET /api/procesos"},
  "procesos_simulados": {"venta|E1": {"...": "respuesta de /api/procesos/simular con parámetros base"},
                         "contingencias|E1|bloqueo": {}}
}
```
Con parámetros base, semilla 11, todas las configuraciones × todos los eventos. La interfaz la usa
si no encuentra el servidor.
