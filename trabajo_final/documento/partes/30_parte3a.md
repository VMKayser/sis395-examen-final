# PARTE III. Diseño y evaluación de la solución

Esta parte formula y compara alternativas, diseña el sistema futuro y demuestra que es viable. Corresponde a los **entregables 3 a 8**.

## 6. Alternativas, territorio y simulación

### 6.1 Cambiar la pregunta

El enunciado plantea la decisión como "qué terminal concentra qué servicios". El diagnóstico muestra que esa pregunta llega tarde, porque el sistema falla antes, en tres cosas que ningún edificio resuelve:

1. **El recurso escaso es el andén-minuto durante la punta nocturna**, no el metro cuadrado. Durante el resto del día sobran andenes.
2. **Nadie coordina**: hay cuatro autoridades sin una instancia común, y la información está dispersa.
3. **La obra nueva se juzga por lo que costó y no por lo que falta gastar.**

Por eso la pregunta de diseño que usa este trabajo es otra: **¿cómo se gobiernan el andén-minuto, la información y las decisiones de inversión del sistema?** La pregunta original, qué hace cada edificio, sale como consecuencia de la respuesta.

### 6.2 Alternativas formuladas

Se formularon las tres familias que pide el caso, con sus variantes, más una cuarta que sale del cambio de pregunta. Todas usan la misma plataforma de coordinación, para que la comparación mida la **configuración física** y no la presencia de un software.

Tabla: #alternativas Alternativas: qué servicio va a cada instalación, para quién y con qué requisitos

| Alternativa | Departamental | Interprovincial | Caza y Pesca | Requisitos |
|---|---|---|---|---|
| **A. Continuidad optimizada** | Todo el interdepartamental | Todo el interprovincial | Sin uso (vigilancia) | Plataforma, despacho, orden de la Av. Ostria Gutiérrez |
| **B1. Especialización: interdepartamental a Caza y Pesca** (diseño original de la Gobernación) | Se libera o reconvierte | Todo el interprovincial | Todo el interdepartamental | Accesos (Bs 44 M), equipamiento (Bs 3,8 M), traslado de 53 salidas |
| **B2. Especialización: interprovincial a Caza y Pesca** (propuesta de la Brigada, 2026) | Todo el interdepartamental | Se libera | Todo el interprovincial | Accesos, equipamiento, traslado de la Federación |
| **C1. Red por corredores** | Corredor norte (Cochabamba, Santa Cruz) | Interprovincial norte y noroeste | Corredor sur (Potosí, Tarija, Uyuni, Oruro, La Paz vía Potosí) e interprovincial del este y del sur | Accesos, equipamiento, información y conexión entre instalaciones |
| **C2. Red por corredores + vía directa al sur** | Igual que C1 | Igual que C1 | Igual que C1 | Lo de C1 + vía directa a la RN5 sur (Bs 100 a 140 M) |
| **Variante D-3** | Interprovincial | Interprovincial | — (terminal nueva en el D-3, junto al ex aeropuerto) | Bs 50 a 120 M de obra nueva |
| **D. Una terminal en tres edificios (propuesta)** | Hub nocturno del sur y La Paz; de día, interprovincial | Hub nocturno del norte; de día, interprovincial | **Reserva activa**: contingencias, temporada alta, piloto logístico; activación plena por disparadores | Plataforma, despacho por franjas, conexión peatonal, andenes compartidos, reserva con servicios provisionales |

La alternativa D no es "no hacer nada en Caza y Pesca": le asigna un papel que **ya** tiene valor (la reserva, que la simulación de estrés mide en la sección 6.4.3) y deja preparada su activación con reglas medibles.

### 6.3 Análisis territorial, poblacional y de movilidad

**Distribución y tendencias.** El municipio crece un 1,07 % al año (Censo 2024). La expansión va hacia Lajastambo (norte) y Azari (sureste); El Tejar y Lechuguillas están limitados por la pendiente. El centro y los distritos del noreste concentran el empleo, el comercio y los servicios. Esa información no se encuentra por distrito en datos abiertos, así que se usaron los metros de calle de cada zona como indicador de dónde vive y se mueve la gente.

![#ganadores Análisis territorial por zonas de 400 m. a) Distancia por calle desde cada zona hasta la terminal departamental. b) Cambio de esa distancia si el interdepartamental se muda a Caza y Pesca. Fuente: elaboración propia con la red de calles de © OpenStreetMap (ODbL); 233 zonas ponderadas por metros de calle local. Herramienta: Python (Dijkstra sobre el grafo de calles y Matplotlib).](../../figuras/mapa_ganadores.png)

Tabla: #territorial Accesibilidad por alternativa (zonas ponderadas por metros de calle local; acceso del pasajero a la terminal donde sale su servicio)

| Alternativa | Acceso medio | 80 % de la población a menos de | 95 % a menos de | A menos de 3 km | Queda más de 1 km más lejos | Queda más de 1 km más cerca |
|---|---:|---:|---:|---:|---:|---:|
| Situación actual | 5,49 km | 8,80 km | 10,87 km | 25,3 % | — | — |
| **D. Propuesta** | **5,46 km** | **8,77 km** | **10,84 km** | **25,7 %** | **0 %** | 0 % |
| B1. Interdepartamental a Caza y Pesca | 7,55 km | 10,61 km | 13,06 km | 1,4 % | 81,5 % | 10,5 % |
| B2. Interprovincial a Caza y Pesca | 6,35 km | 9,38 km | 11,69 km | 10,9 % | 44,5 % | 1,0 % |
| C1. Red por corredores | 7,69 km | 10,73 km | 13,17 km | 1,8 % | 81,5 % | 10,5 % |
| Variante D-3 | 5,35 km | 6,88 km | 9,33 km | 10,1 % | 45,1 % | 40,2 % |

**Lectura.**

- Solo el **13,9 %** de la mancha urbana queda más cerca de Caza y Pesca que del complejo noreste. Mudar ahí el interdepartamental beneficia a ese 14 % y perjudica al **86 %** (@fig:ganadores, panel b).
- La variante D-3 es la **mejor ubicada** para el acceso: baja la distancia que recorre el 80 % de la población de 8,8 a 6,9 km. Sin embargo, cuesta una obra nueva de Bs 50 a 120 M, duplica instalaciones y no gana en ningún escenario del modelo de eficiencia. Es honesto decirlo: si Sucre construyera hoy desde cero, el noroeste sería un buen lugar. Pero no construye desde cero.
- **Efectos en los barrios.** Con la propuesta, La Madona deja de tener buses en fila sobre la Av. Ostria Gutiérrez, aunque mantiene el movimiento de pasajeros, que sostiene su comercio. Caza y Pesca no recibe congestión diaria: recibe actividad solo en temporadas y contingencias, y queda preparada para crecer si su entorno se densifica.
- **Concentrar o desconcentrar.** Mover una terminal no mueve la población: el bucle R2 del diagrama causal (@fig:causal) actúa en décadas, mientras que el costo de acceso aparece desde el primer día. La desconcentración que sí funciona es la **funcional**: usar las instalaciones según la hora y el corredor, y llevar la información a donde está la gente (en el teléfono y no en la ventanilla).

### 6.4 Modelado y simulación

Se construyeron cinco modelos complementarios. Cada uno responde una pregunta distinta, y todos usan los mismos datos de entrada.

Tabla: #modelos Modelos de la Parte III

| Modelo | Pregunta | Técnica | Código |
|---|---|---|---|
| Máxima eficiencia | ¿Qué servicio conviene operar desde qué terminal? | Búsqueda exhaustiva (8.492 configuraciones) + Monte Carlo (3.000 corridas) + umbrales | `modelo/optimizar.py`, `umbrales.py`, `calibracion.py` |
| Andenes en la punta | ¿Cuántos andenes se piden y qué hace el despacho? | Eventos discretos (SimPy), 500 réplicas | `modelo/simular_andenes.py` |
| Estrés | ¿Qué pasa en temporada alta, tras un bloqueo, con una terminal caída o sin sistema? | Eventos discretos, 300 réplicas por escenario | `modelo/estres.py` |
| Rol interprovincial | ¿Cuánto mejora un horario consolidado? | Eventos discretos, 400 días simulados | `modelo/interprovincial.py` |
| Demanda futura | ¿Cuándo se llena cada configuración? | Proyección por escenarios + factor de saturación | `modelo/demanda.py` |

#### 6.4.1 Modelo de máxima eficiencia

**Formulación.** Las decisiones son la terminal de cada uno de los 7 grupos de servicio (interdepartamental sur, La Paz y norte; interprovincial este, sur, norte y noroeste), si existe despacho coordinado y si se construye la vía directa al sur. El objetivo es minimizar el **costo social diario**: acceso de los pasajeros (tiempo valorado al salario mínimo + pasaje de micro), recorrido urbano de los buses hasta su salida de carretera, externalidad urbana por bus-km, transbordos entre terminales, costos fijos y de inversión pendiente anualizados, sistema de despacho y una penalización por cada andén que falte en la punta. **El costo hundido no cuenta:** los Bs 174 M ya gastados no entran, porque se gastaron decida lo que se decida. El Anexo B lista los 42 parámetros, con su estado, su rango y su fuente.

![#costos Costo social diario de cada escenario, por componente (parámetros base). Fuente: modelo de máxima eficiencia del equipo. Herramienta: Python (NumPy y Matplotlib).](../../figuras/costos_escenarios.png)

Tabla: #eficiencia Resultados del modelo de eficiencia con los parámetros base

| Escenario | Bs por día | Bs por año | Andenes faltantes en la punta | Puesto entre 8.492 |
|---|---:|---:|---:|---:|
| **Óptimo = propuesta D (complejo noreste integrado + despacho)** | **96.607** | **35,3 M** | 0 | 1 |
| A. Continuidad optimizada | 99.922 | 36,5 M | 0,8 | 47 |
| Situación actual | 111.852 | 40,8 M | 5,0 | 162 |
| B2. Interprovincial a Caza y Pesca | 120.751 | 44,1 M | 0,8 | 979 |
| C1. Red por corredores | 124.260 | 45,4 M | 0,0 | 2.093 |
| B1. Interdepartamental a Caza y Pesca | 128.198 | 46,8 M | 0,8 | 2.917 |
| C2. Corredores + vía directa | 139.634 | 51,0 M | 0,0 | 4.640 |

La configuración de menor costo asigna el corredor sur y La Paz a la departamental, y las salidas al norte a la interprovincial. Durante el día, la mayor parte de las salidas interprovinciales usa los andenes libres de la departamental. El ahorro social estimado es de **Bs 5,6 M al año frente a hoy** y **Bs 11,5 M frente al diseño original (B1)**.

![#montecarlo Distribución del costo diario de cada escenario en 3.000 corridas de Monte Carlo, con todos los supuestos variando a la vez. Fuente: modelo de eficiencia del equipo. Herramienta: Python (NumPy y Matplotlib).](../../figuras/montecarlo.png)

**Robustez.** En 3.000 corridas que varían a la vez los 32 supuestos (distribuciones triangulares entre su valor bajo y su valor alto), la configuración óptima usa Caza y Pesca solo en el **2,8 %** de los casos. Con la variante D-3 incluida (61.162 configuraciones), la sede del D-3 no aparece entre las ganadoras más frecuentes. Además, la calibración con el dato oficial de la ATT (de 1.537 a 1.881 pasajeros por día, entre 1,2 y 1,5 veces lo que supone el modelo) **no cambia el óptimo**: este tampoco usa Caza y Pesca con 2 o 2,5 veces la demanda base (`resultados/calibracion.json`).

Tabla: #umbrales ¿Qué haría falta para que convenga mandar pasajeros a Caza y Pesca? Cada supuesto llevado a su extremo más favorable para la terminal nueva

| Supuesto llevado al extremo | ¿Pasa a ser óptima? | Le faltan (Bs por día) |
|---|---|---:|
| Accesos gratis (Bs 0 en lugar de 44 M) | No | 6.404 |
| Externalidad urbana de Bs 60 por bus-km | No | 5.475 |
| Cuatro veces más salidas que las listadas | No | 13.608 |
| Operación de Caza y Pesca gratis | No | 10.914 |
| Valor del tiempo de Bs 1 por hora | No | 11.329 |
| Solo 2 andenes en la interprovincial | No | 16.756 |

La causa de fondo es la **ubicación**: el acceso de los pasajeros es el mayor costo del sistema (53 % del total) y Caza y Pesca lo sube un 20 %. Ningún supuesto aislado compensa eso.

#### 6.4.2 Andenes en la punta: un problema de horario

Tabla: #andenes Simulación de andenes con los horarios reales (500 réplicas)

| Escenario | Demanda máxima simultánea | Bus-min fuera de andén | Bus-min en fila frontal | Bus-min fuera de la fila | Cola máxima media |
|---|---:|---:|---:|---:|---:|
| Actual: 12 andenes, llegada libre unos 40 min antes | 17 | 75,3 | 65,9 | 9,3 | 4,5 |
| Despacho coordinado con 12 andenes | 11 | 0,3 | 0,3 | 0,0 | 0,3 |
| Complejo noreste (12 + 8) con despacho | — | 0,0 | 0,0 | 0,0 | 0,0 |

La curva calcula la demanda simultánea con permanencias fijas de 40 y 25 minutos. En el punto de 17 buses, cinco requieren esperar, tres caben en la fila frontal y dos desbordan. Los bus-minutos provienen de 500 réplicas con tiempos variables. El modelo supone embarque en los andenes oficiales. El embarque excepcional al frente se documenta como parte del AS-IS y queda por medir. Ninguna de las 53 salidas base requiere cambiar de hora en la asignación de turnos con 12 andenes.

#### 6.4.3 Escenarios de estrés

El caso pide comparar condiciones normales y de estrés: hora punta, temporada alta, bloqueos, indisponibilidad de una terminal y fallas de sistemas. Los multiplicadores salen de la prensa: en 2018 salían de 30 a 40 buses en un día normal y de 80 a 90 en vacaciones de invierno, y el día después de Todos Santos salieron unos 100 buses entre las 18:30 y las 21:00, con "una segunda unidad" habilitada por las empresas.

![#estres Bus-minutos de espera fuera de andén por día en seis escenarios de estrés y cuatro configuraciones (escala logarítmica). Fuente: simulación de eventos discretos del equipo, 300 réplicas por escenario; multiplicadores de Correo del Sur (15-07-2018 y 05-11-2018). Herramienta: Python (SimPy y Matplotlib).](../../figuras/estres.png)

Tabla: #estres Resultados de los escenarios de estrés (promedio de 300 réplicas)

| Escenario | Configuración | Salidas | Bus-min fuera de andén | Cola máxima | Salidas atrasadas > 5 min |
|---|---|---:|---:|---:|---:|
| E1. Día normal | Actual | 53,0 | 74,8 | 4,6 | 0,0 |
|  | A: despacho con 12 andenes | 53,0 | 0,3 | 0,3 | 0,0 |
|  | Propuesta | 53,0 | 0,0 | 0,0 | 0,0 |
| E2. Temporada alta (noche ×2) | Actual | 99,0 | 1.354,4 | 21,0 | 20,8 |
|  | A: despacho con 12 andenes | 99,0 | 133,5 | 8,1 | 2,7 |
|  | Propuesta | 99,0 | 10,7 | 3,3 | 0,0 |
|  | Propuesta + reserva Caza y Pesca | 99,0 | 1,4 | 0,9 | 0,0 |
| E3. Pico de Todos Santos (noche ×2,5) | Actual | 121,6 | 2.512,9 | 29,5 | 48,2 |
|  | A: despacho con 12 andenes | 121,9 | 833,5 | 16,8 | 34,3 |
|  | Propuesta | 121,8 | 61,6 | 6,4 | 0,1 |
|  | Propuesta + reserva Caza y Pesca | 121,8 | 2,6 | 1,3 | 0,0 |
| E4. Día siguiente a un bloqueo de la ruta sur | Actual | 91,9 | 810,3 | 15,0 | 9,9 |
|  | A: despacho con 12 andenes | 92,0 | 25,4 | 3,9 | 0,0 |
|  | Propuesta | 92,1 | 3,7 | 2,0 | 0,0 |
|  | Propuesta + reserva Caza y Pesca | 91,9 | 0,0 | 0,0 | 0,0 |
| E5. Departamental no disponible | Actual (traslado improvisado a la interprovincial) | 53,0 | 363,6 | 8,6 | 4,0 |
|  | Propuesta (sur a Caza y Pesca) | 53,0 | 0,0 | 0,0 | 0,0 |
| E6. Falla del sistema de despacho | Actual / A sin sistema | 53,0 | 74,8 | 4,6 | 0,0 |
|  | Propuesta sin sistema (20 andenes, rol en papel) | 53,0 | 6,4 | 0,9 | 0,0 |

**Lectura.**

- **Temporada alta y Todos Santos.** El complejo reduce la espera frente al despacho con la departamental sola. En el pico de Todos Santos, la simulación estima 833,5 bus-minutos con la departamental sola y 61,6 con el complejo.
- **Reserva de Caza y Pesca.** En el pico de Todos Santos, la espera simulada baja de 61,6 a 2,6 bus-minutos al mover unidades adicionales del sur. Si cierra la departamental, el plan lleva el corredor sur a Caza y Pesca y atiende La Paz y el norte en la interprovincial. La espera baja de 363,6 a 0,0 en el escenario simulado.
- **Falla del despacho digital.** Con un rol en papel, el complejo de 20 andenes registra 6,4 bus-minutos fuera de andén en un día normal simulado.

#### 6.4.4 Rol interprovincial compartido

Es una simulación didáctica, porque no hay horarios interprovinciales publicados. Agrupa los destinos en tres tipos (corto, medio y largo) con 576 pasajeros diarios, que dan el 30 % de ocupación actual. Compara la situación de hoy, en la que cada operador fija sus horarios y solo el 30 % de los pasajeros los conoce, con un **horario consolidado por destino**: los operadores se turnan para cubrirlo, se publica y el 70 % de los pasajeros llega informado.

![#interprovincial Frontera entre número de salidas y espera del pasajero para distintas ocupaciones meta del rol compartido. Fuente: simulación didáctica del equipo (400 días por política); ocupación inicial del 30 % según Correo del Sur (2023). Herramienta: Python (Matplotlib).](../../figuras/interprovincial.png)

Tabla: #rol Resultados del rol interprovincial compartido (todas las rutas; simulación didáctica)

| Política | Salidas por día | Ocupación | Espera media del pasajero | Costo de operación (Bs por día) | Ahorro para los operadores |
|---|---:|---:|---:|---:|---:|
| Hoy | 48 | 30 % | 34,8 min | 97.577 | — |
| Solo publicar los horarios actuales | 48 | 30 % | 22,3 min | 97.577 | 0 |
| Rol compartido, meta del 40 % | 36 | 40 % | 26,7 min | 72.535 | 25.042 |
| **Rol compartido, meta del 50 %** | **28** | **51 %** | **31,3 min** | **56.704** | **40.873** |
| Rol compartido, meta del 60 % | 24 | 60 % | 34,4 min | 50.081 | 47.496 |
| Rol compartido, meta del 70 % | 20 | 72 % | 40,0 min | 40.873 | 56.704 |

Hay dos hallazgos. Primero, **publicar los horarios, sin cambiar nada más, baja la espera un tercio**: la información tiene valor por sí sola. Segundo, con una meta del 50 % las salidas bajan de 48 a 28 y la espera **también** baja. **Los operadores ahorran el 42 % de su costo de operación**, un argumento clave para que acepten el cambio. Los montos absolutos dependen de supuestos que el campo debe calibrar (distancias, demanda por destino), pero el mecanismo es robusto: con una sola regla por destino se gana en los dos ejes a la vez.

#### 6.4.5 Demanda futura y saturación

![#demanda a) Serie nacional de pasajeros en terminales terrestres (ATT, 2014-2021). b) Proyección de la demanda por escenario y umbrales de saturación de cada configuración en temporada alta. Fuente: ATT, Estadística Sectorial 2021, tabla 1.1; INE, Censos 2012 y 2024; modelo de saturación del equipo. Herramienta: Python (Matplotlib).](../../figuras/demanda.png)

**Escenarios.** *Bajo*: −2,1 % al año, la tendencia nacional de 2014 a 2019 según la ATT. *Base*: +1,07 % al año, igual que la población de Sucre entre 2012 y 2024. *Alto*: +3 % al año, con recuperación económica y turismo.

**Factor de saturación.** Es cuántas veces la demanda de hoy aguanta cada configuración antes de que el despacho ya no pueda ubicar alguna salida dentro de ±30 minutos.

Tabla: #saturacion Factor de saturación y año en que cada configuración se llena

| Configuración | Margen en día normal | Margen en temporada alta | Se llena en temporada: escenario alto | Escenario base | Escenario bajo |
|---|---:|---:|---|---|---|
| A: departamental sola con despacho | 2,00 | 1,00 | Al umbral en 2026 | Al umbral en 2026 | Al umbral en 2026 |
| Propuesta: complejo noreste (12 + 8) | 2,70 | 1,35 | 2037 | 2055 | Sin cruce si baja la demanda |
| Propuesta + Caza y Pesca activa (12 + 8 + 12) | >4,00 | >2,00 | Fuera del rango ensayado | Fuera del rango ensayado | Fuera del rango ensayado |

**Este cuadro define el disparador T1 de la transición.** El modelo sitúa el umbral de temporada del complejo en 135 % de la demanda de referencia. El escenario alto llega a ese nivel hacia 2037 y el base hacia 2055. Con Caza y Pesca activa no se alcanzó el umbral en el rango probado. El cálculo divide el factor para día normal entre dos como aproximación para la temporada alta.

#### 6.4.6 Incertidumbre y límites de los modelos

- 32 de los 42 parámetros del modelo de eficiencia son supuestos. Todos tienen rango y se probaron juntos en el Monte Carlo y uno por uno en los umbrales.
- La población se aproxima con los metros de calle, porque no hay población por distrito del Censo 2024.
- El grafo de calles no respeta los sentidos de circulación y no sabe qué calles admiten buses (se penalizan las residenciales).
- La simulación interprovincial es didáctica: muestra el mecanismo, no el monto exacto.
- La penalización por andén faltante es lineal, así que subestima la congestión cuando la demanda es muy alta.
- Los efectos de largo plazo sobre el uso del suelo se tratan de forma cualitativa (diagrama causal) y en la evaluación multicriterio.

Decir estos límites no debilita la recomendación. **La recomendación no depende de ningún supuesto aislado**, y el plan de transición está diseñado para corregirse si los datos de campo la contradicen.
