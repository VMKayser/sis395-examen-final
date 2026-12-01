# PARTE I. Análisis de la problemática

Esta parte responde qué es el sistema y qué le pasa, sin adelantar soluciones. Corresponde al **entregable 1 (documento de diagnóstico)**.

## 1. Delimitación y caracterización del sistema

### 1.1 Propósito, límites, entorno y resultados esperados

**Propósito del sistema.** Mover personas (y encomiendas) entre Sucre, las provincias de Chuquisaca y otros departamentos de forma accesible, segura, puntual, informada y a un costo razonable para pasajeros, operadores y ciudad.

**Límite.** El sistema incluye la prestación y gestión del transporte terrestre de pasajeros desde y hacia Sucre en sus dos ámbitos: el interdepartamental y el interprovincial. Abarca las tres terminales, las paradas informales de transporte provincial y los procesos, la información y los acuerdos que las hacen funcionar. **Queda fuera**, como entorno, el transporte urbano (micros y taxis), la red vial nacional, el mercado de combustibles y la regulación nacional. El sistema recibe influencias de esos elementos e influye en ellos, pero no los controla.

**Resultados esperados.** Salidas puntuales y sin buses en la calle; información única y confiable; acceso corto y barato desde los barrios; operadores con menos costo por pasajero; capacidad de respuesta ante bloqueos, temporadas altas y cierres; y decisiones de infraestructura basadas en datos.

![#contexto|h Diagrama de contexto del sistema de transporte terrestre de pasajeros de Sucre. Los actores externos aparecen alrededor del límite del sistema; las flechas rojas punteadas son flujos no deseados (congestión, bloqueos). Fuente: elaboración propia con base en el enunciado del caso, la Ley 165 y la prensa local 2018-2026. Herramienta: diagrama SVG generado con Python.](../../figuras/contexto.png)

El diagrama de contexto (@fig:contexto) muestra tres cosas. Primera: **cuatro autoridades distintas** tocan el sistema (ATT, Gobernación, Alcaldía y la administración de cada terminal) y ninguna responde por el conjunto. Segunda: todos los flujos de información hacia los reguladores están **en papel** (planillas de pasajeros, hojas de ruta). Tercera: el sistema **exporta problemas** a su entorno, como la congestión en la Av. Ostria Gutiérrez, e importa otros, como los bloqueos de carreteras y el precio del diésel.

### 1.2 Las tres terminales y las paradas informales

![#mapa Mapa del sistema: las tres terminales, las paradas informales de transporte provincial, las cuatro salidas de carretera y los recorridos por calle. Fuente: elaboración propia con datos de © colaboradores de OpenStreetMap (ODbL), consulta del 29-11-2026; distancias calculadas con el algoritmo de Dijkstra sobre la red de calles. Herramienta: Python (Matplotlib).](../../figuras/mapa_sistema.png)

Tabla: #terminales Caracterización de las tres terminales (verificado, salvo donde se indica)

| | Terminal departamental | Terminal interprovincial | Terminal de Caza y Pesca |
|---|---|---|---|
| Ubicación | Av. Ostria Gutiérrez (Ruta 5), barrio La Madona, noreste | Calle Inca Garcilaso, junto a la PIL, a 600 m de la departamental | Zona Caza y Pesca, Distrito 5, al pie sur del cerro Churuquella |
| Función actual | Todo el interdepartamental: 53 salidas diarias listadas en línea (cota inferior) | Interprovincial: 24 ambientes de venta, todos ocupados (2019) | Ninguna: diseñada como interdepartamental |
| Desde | 23-oct-1976 | 2019, habilitada por los transportistas | Obra iniciada el 17-dic-2018; 96-97 % de avance (abr-2026) |
| Propiedad y gestión | Wikipedia: inversionistas privados desde 1996; OSM: GAMS. **Contradictorio: verificar** | Terreno de la Federación de Choferes de Chuquisaca; administrador: Luis Torres (dic-2025) | Gobernación (obra); accesos a cargo de la Alcaldía por convenio |
| Capacidad | 12 andenes oficiales y 3 puestos frontales de espera (dato reportado) | Andenes no publicados: **supuesto de 8** (lote de 0,33 ha) | Sin dato oficial: **supuesto de 12** |
| Accesibilidad | 1,8 km por calle a la plaza; acceso medio desde la mancha urbana de 5,4 km | 2,4 km a la plaza; acceso medio de 5,7 km | 4,6 km a la plaza; acceso medio de 8,4 km; **sin accesos construidos** |
| Conexión vial | Directa a la RN5 norte (Cochabamba, Santa Cruz); al sur cruza la ciudad (9,3 km hasta la salida) | Igual que la departamental | Cerca de la salida sur (8,4 km por calles actuales); lejos del norte (14,5 km) |
| Estado | Opera; repuso todas sus rutas tras los bloqueos de junio de 2026, con pocos pasajeros | Opera; en 2023 la demanda llenaba el 30 % de los asientos ofrecidos | Falta: accesos (Bs 44 a 56 M), módulo de equipamiento (Bs 3,8 M, sin licitar), alcantarillado definitivo y transformador |
| Conflictos | Punto crítico de congestión vial (2019) | — | Reclamo de terreno de un particular; acusaciones cruzadas entre Gobernación y Alcaldía; la Brigada Parlamentaria pide auditorías |

Fuentes: Wikipedia (edición del 9-jul-2026); Correo del Sur (11-04-2019, 29-04-2019, 25-08-2023, 17-12-2025, 19-12-2025, y notas de marzo a octubre de 2026); OpenStreetMap; Gobernación de Chuquisaca (2021). Detalle en la bibliografía.

**Fila frontal de la departamental.** Los tres puestos improvisados están en fila frente a la terminal. En hora punta sirven para esperar a que se libere un andén. Se reporta embarque ocasional allí cuando coinciden retrasos importantes y muchos buses. La frecuencia de la excepción queda por medir.

**Paradas informales.** OpenStreetMap y la prensa registran puntos de embarque de transporte provincial fuera de las terminales: la parada a Tarabuco (punto de congestión en 2019), los trufis a Potolo y la parada de la carretera a Cochabamba (Brigada Parlamentaria, 2026). Forman parte del sistema real aunque el enunciado no las menciona: dispersan la información y ocupan la vía pública.

### 1.3 Subsistemas e interdependencias

El caso pide identificar nueve subsistemas. Para ver cómo dependen unos de otros se usó una **matriz de estructura de dependencias** (DSM, por sus siglas en inglés). Es una herramienta de ingeniería de sistemas: cada celda indica si el subsistema de la fila necesita algo del subsistema de la columna. Las celdas rojas marcan las dependencias que **hoy no tienen un canal formal** y funcionan por costumbre, por teléfono o no funcionan.

![#dsm Matriz de estructura de dependencias (DSM) entre los nueve subsistemas. Fuente: elaboración propia (juicio experto del equipo a partir del diagnóstico; validar con entrevistas). Herramienta: diagrama SVG generado con Python.](../../figuras/dsm_subsistemas.png)

**12 de las 26 dependencias no tienen un canal formal.** Se concentran en la columna 6 (información) y en la fila 2 (operación). Es decir, el sistema no tiene un lugar donde se crucen los datos de salidas, andenes, ventas e incidencias. Ese lugar es justamente lo que falta, y lo que no reemplaza ningún edificio nuevo.

### 1.4 Actores, responsabilidades y relaciones

![#actores|h Mapa de actores según su poder sobre la decisión y su interés en el sistema, con las relaciones de conflicto documentadas en la prensa. Fuente: elaboración propia con base en Correo del Sur (2022-2026) y la Ley 165. Herramienta: diagrama SVG generado con Python.](../../figuras/mapa_actores.png)

Tabla: #actores Actores, responsabilidades, entradas, salidas, recursos y restricciones

| Actor | Responsabilidad | Entradas que recibe | Salidas que entrega | Recursos | Restricciones e intereses |
|---|---|---|---|---|---|
| Pasajeros | Viajar | Información, servicio, tarifas | Demanda, pagos, reclamos | Tiempo, dinero | Quieren acceso corto, información confiable y seguridad; los de provincia llegan a la interprovincial |
| Empresas interdepartamentales | Programar, vender y operar rutas autorizadas | Rutas (ATT), andenes, pasajeros | Salidas, planillas, hojas de ruta | Buses, ventanillas, sistemas propios | Andén cercano y previsible; costos (diésel ×3); temen perder clientes con un traslado |
| Operadores interprovinciales y Federación | Operar rutas provinciales | Tarifas (Gobernación), pasajeros | Salidas, encomiendas | Buses, terreno de la terminal | La Federación es dueña del terreno; hay sobreoferta (30 % de ocupación) |
| Administración de cada terminal | Operar el edificio y asignar andenes | Tasas de uso | Andenes, limpieza, seguridad, información | Personal, edificio | Hoy asigna andenes sin plan ni datos |
| ATT | Regular y fiscalizar el interdepartamental y sus terminales | Planillas, hojas de ruta, reclamos | Autorizaciones, tarifas tope, sanciones | Base de datos SITRANS, inspectores | Control en papel y por muestreo |
| Gobernación de Chuquisaca | Planificar y fiscalizar el interprovincial; dueña de la obra de Caza y Pesca | Presupuesto | Tarifas interprovinciales (DD 098/2026), obra | Bs 174 M invertidos | Quiere que la obra se use; conflicto con la Alcaldía |
| Alcaldía de Sucre (GAMS) | Vialidad, accesos, tránsito y transporte urbano | Presupuesto, créditos | Accesos, señalización, líneas de micro | Bs 33 a 56 M estimados para accesos | No tiene recursos para los accesos; su Concejo aprueba créditos |
| Policía, Tránsito y Defensoría de la Niñez | Seguridad, controles, permisos de viaje de menores | Denuncias | Controles | Personal | Se concentran en temporada alta |
| Vecinos y comercio | Convivir con las terminales | Ruido, congestión, clientes | Presión social | Organización vecinal | Los de La Madona sufren la congestión; los de Caza y Pesca esperan el desarrollo |
| Control social (Codeinca, Brigada Parlamentaria) | Vigilar el uso de recursos públicos | Información | Auditorías, propuestas (D-3) | Opinión pública | Sin poder de decisión, pero con capacidad de veto social |

**Hallazgo.** Los cuatro actores con poder y con interés (Gobernación, Alcaldía, ATT y Federación) tienen competencias que se tocan y ninguna instancia común. El conflicto Gobernación–Alcaldía por los accesos está documentado. Por lo tanto, cualquier solución tendrá que crear primero **un espacio de coordinación** con reglas, antes que una obra.

## 2. Identificación y análisis de problemas

### 2.1 Problemas por tipo

Tabla: #problemas_tipo Problemas identificados por tipo, con su evidencia

| Tipo | Problema | Evidencia (estado) |
|---|---|---|
| Operativo | En la punta nocturna se estima que 17 buses requieren espacio para 12 andenes. La fila frontal absorbe hasta tres de los cinco en espera | Simulación con los 53 horarios reales listados en línea (estimado) |
| Operativo | Oferta interprovincial ociosa: la demanda llena el 30 % de los asientos | Correo del Sur, 25-08-2023 (verificado) |
| Organizacional | Cuatro autoridades sin instancia común; convenio Gobernación–Alcaldía incumplido | Correo del Sur, abril de 2026 (verificado) |
| Territorial | Caza y Pesca queda a 3 km más del pasajero promedio que el complejo noreste | Red de calles de OSM (calculado) |
| Económico | Bs 174 M inmovilizados; los accesos subieron de Bs 33 M a más de Bs 50 M | Gobernación y Alcaldía, 2026 (verificado) |
| Económico | Tarifas +80 a 250 % por el fin del subsidio al diésel; en octubre de 2026, otro +35 % interprovincial | Correo del Sur, 19-12-2025 y 16-10-2026 (verificado) |
| Social | Pasajeros con información dispersa; 73 % de los reclamos al transporte terrestre son por viaje, boletos y atención | ATT, Estadística Sectorial 2021 (verificado, nivel nacional) |
| Ambiental | Buses en ralentí en la calle; recorrido urbano de buses hasta las salidas | Simulación y modelo (estimado) |
| Informacional | No hay registro público de salidas, frecuencias ni ocupación; las planillas son de papel | ATT: control por "hoja de ruta y lista de pasajeros" (El País, 2020); sanciones por planillas (2024) |
| Tecnológico | Cada empresa vende con su sistema o con talonario; no hay datos maestros comunes | Observación de plataformas en línea (verificado parcialmente) |

### 2.2 Concentración en el noreste frente a redistribución hacia Caza y Pesca

El caso pide analizar los efectos de concentrar las operaciones en el noreste y de redistribuirlas hacia Caza y Pesca. Los dos tienen costos:

- **Concentrar en el noreste** aprovecha la cercanía al centro y a la mayor parte de la población (el centro de gravedad de la red de calles queda a 2,0 km de la departamental y a 4,6 km de Caza y Pesca). Pero carga sobre la Av. Ostria Gutiérrez toda la punta nocturna y obliga a los buses del corredor sur (Potosí, Tarija, Uyuni, Oruro) a cruzar la ciudad: 9,3 km de recorrido urbano.
- **Redistribuir a Caza y Pesca** acerca los buses a la salida sur, pero solo ahorra unos 0,9 km de recorrido mientras no exista una vía directa (Bs 100 a 140 M). A cambio, aleja a la mayoría de los pasajeros y separa en dos lugares los transbordos que hoy se hacen a pie.

La Parte III mide este equilibrio con modelos. El diagnóstico adelanta que **no es un dilema entre dos lugares**: la congestión del noreste se debe a cómo se usan los andenes, no a cuántos hay.

### 2.3 Accesibilidad desde barrios y zonas de expansión

La ciudad crece hacia Lajastambo (norte) y Azari (sureste), según la prensa (2017). Desde Lajastambo hay 9,0 km por calle a la departamental y 12,0 km a Caza y Pesca. Desde Azari hay 3,9 km a Caza y Pesca. El acceso se hace sobre todo en micro (Bs 4, tarifa municipal 2026) o en taxi. Con la red de calles se calculó la distancia desde cada una de las **233 zonas de 400 m** de la mancha urbana a cada terminal (@fig:ganadores, en la Parte III). Hoy, el 25 % de la mancha urbana queda a menos de 3 km de una terminal.

**Limitación:** no hay población por distrito del Censo 2024. Por eso se usaron los metros de calle local de cada zona como indicador aproximado de población.

### 2.4 Concentración y desconcentración de la población

Los datos del Censo 2024 son claros: el municipio de Sucre tiene 296.746 habitantes y creció un **1,07 % al año** desde 2012 (261.201). Chuquisaca creció solo un 3,2 % en doce años, el menor crecimiento del país, y 17 de sus municipios perdieron habitantes. Además, el número nacional de pasajeros en terminales **bajó un 2,1 % al año entre 2014 y 2019** (ATT), antes de la pandemia.

**Consecuencia para el diagnóstico.** El debate sobre la terminal nueva supone que la demanda crece y que la ciudad se va a desplazar hacia la obra. Los datos no apoyan ninguna de las dos cosas a corto plazo. El diagrama causal de la sección 3.2 explica por qué una terminal tarda décadas, si es que lo logra, en atraer población.

### 2.5 Causas raíz: Pareto y árbol de problemas

Para el Pareto se usaron dos fuentes medibles en lugar de opiniones: los **reclamos registrados por la ATT** (base de datos SITRANS, 2021) y la **descomposición del costo social diario** del modelo de eficiencia.

![#pareto Análisis de Pareto. a) Reclamos al transporte terrestre por tipo, Bolivia 2021. b) Componentes del costo social diario del sistema actual. Fuente: a) ATT, Estadística Sectorial de Transportes 2021, tabla 1.3; b) modelo de eficiencia de este trabajo, parámetros base. Herramienta: Python (Matplotlib).](../../figuras/pareto.png)

- **Reclamos (a):** viaje, boletos, atención y encomiendas suman el 90 %. Son problemas de **proceso e información**, no de infraestructura; el estado del vehículo y el servicio de terminal juntos no llegan al 3 %.
- **Costo social (b):** el acceso de los pasajeros (53 %), el recorrido urbano de buses (18 %) y la falta de capacidad de embarque en la punta (13 %) reúnen cerca del 84 %. **La ubicación pesa por el acceso y la punta pesa por la cola**: son las dos palancas que hay que mover.

![#arbol|h Árbol de problemas: efectos, problema central, causas y causas raíz. Fuente: elaboración propia con base en el diagnóstico, el Pareto y la DSM. Herramienta: diagrama SVG generado con Python.](../../figuras/arbol_problemas.png)

El árbol (@fig:arbol) separa síntomas de causas. **Síntomas:** buses en la calle, oferta ociosa, pasajeros desinformados, obra sin uso. **Causas raíz:** competencias divididas sin un convenio que funcione, la idea de que el andén es de la empresa y no un recurso común por franja horaria, sistemas aislados sin datos maestros, una planificación por obras sin modelo de demanda (con el sesgo del costo hundido) y el shock de costos de 2026. De las cinco causas, solo una toca la infraestructura, y su raíz es de método.

### 2.6 Incertidumbres, conflictos y restricciones

- **Incertidumbres:** el número real de salidas (las 53 listadas en línea son una cota inferior), la ocupación interdepartamental, los andenes de la interprovincial y de Caza y Pesca, quién administra legalmente la terminal departamental, y la evolución de la demanda tras el shock del diésel.
- **Conflictos de interés:** la Gobernación quiere usar su obra; la Alcaldía no tiene fondos para los accesos; las empresas temen perder pasajeros con un traslado; la Federación de Choferes es dueña del terreno interprovincial; un particular reclama parte del terreno de Caza y Pesca.
- **Restricciones:** presupuesto público escaso ("no hay plata", alcalde Leaño, abril de 2026), competencias fijadas por la Ley 165, continuidad obligatoria del servicio y aceptación social.
- **Impactos no deseados posibles:** desplazar la congestión de un barrio a otro, aumentar el costo del pasaje urbano para llegar a la terminal o dejar sin servicio a quienes hoy llegan caminando.

## 3. Modelado y diagnóstico sistémico

### 3.1 Relaciones del sistema

El diagrama de contexto (@fig:contexto) y la DSM (@fig:dsm) muestran la estructura. Para entender el comportamiento a lo largo del tiempo, se usa dinámica de sistemas.

### 3.2 Diagrama causal

![#causal|h Diagrama causal (dinámica de sistemas) con los cuatro bucles que explican el comportamiento del sistema. Fuente: elaboración propia. Herramienta: diagrama SVG generado con Python.](../../figuras/diagrama_causal.png)

- **R1, círculo vicioso de la tarifa (refuerzo).** Menos pasajeros por bus suben el costo por pasajero; eso sube la tarifa, y la tarifa más alta baja los pasajeros. El diésel, que se triplicó con el DS 5716, empuja este bucle. **Palanca:** el rol compartido sube la ocupación sin bajar la frecuencia útil.
- **B1, la calle absorbe la punta (balance).** Más salidas en la punta generan más buses esperando en la calle; eso aumenta la congestión y empeora el acceso, lo que a la larga frena a los pasajeros. Es un equilibrio malo: el sistema "se regula" perdiendo usuarios.
- **B2, el despacho corrige la cola (balance).** Cuando hay buses en la calle, los turnos de andén los sacan de ella. Es el bucle que falta hoy y el que la propuesta instala.
- **R2, lo construido atrae, pero en décadas (refuerzo con retardo).** El uso de una terminal atrae comercio, el comercio atrae población, y la población genera viajes desde cerca. El retardo entre comercio y densidad es largo (‖), y la distancia al centro de población frena el bucle desde el inicio. **Por eso mudar una terminal no desconcentra la población a corto plazo:** primero alarga los viajes de todos, y solo después, si el bucle llega a arrancar, atrae vivienda.

### 3.3 Recorrido del pasajero

![#recorrido|h Mapa del recorrido del pasajero interdepartamental: qué hace hoy, qué le duele, qué cambia con la propuesta y cómo se mide. Fuente: elaboración propia con base en los reclamos de la ATT, la prensa y los modelos. Herramienta: tabla HTML y SVG generados con Python.](../../figuras/recorrido_pasajero.png)

Los puntos de dolor se concentran en **averiguar**, **comprar** y **esperar**: son tres momentos de información, no de infraestructura. El único dolor físico, el transbordo a pie entre las dos terminales del noreste, se resuelve con una conexión peatonal de 600 m, no con una terminal nueva.

### 3.4 Indicadores de línea base

Tabla: #linea_base Indicadores de línea base (situación a noviembre de 2026)

| Indicador | Fórmula | Unidad | Valor base | Fuente | Frecuencia | Limitación |
|---|---|---|---:|---|---|---|
| Salidas interdepartamentales | Conteo de salidas programadas | salidas/día | 53 | 12Go y Tickets Bolivia (29-11-2026) | Mensual | Cota inferior: no todas las empresas venden en línea |
| Pasajeros en la terminal | Pasajeros registrados / días | pax/día | 1.537 a 1.881 | ATT, 2021 (513.500 en el año) | Anual | Año con restricciones por la pandemia |
| Demanda de andenes en la punta | Máx. de buses que requieren andén a la vez | buses | 17 (para 12 andenes) | Simulación con horarios reales | Mensual | Supone 40 min de permanencia |
| Buses esperando en la calle | Σ minutos de espera fuera de andén | bus-min/día | 75,3 | Simulación SimPy, 500 réplicas | Mensual | Permanencia supuesta |
| Ocupación interprovincial | Pasajeros / asientos ofrecidos | % | 30 | Correo del Sur (2023) | Trimestral | Dato de prensa de 2023 |
| Espera del pasajero interprovincial | Media de (salida − llegada a la terminal) | min | 35 | Simulación didáctica | Trimestral | Supuestos de demanda |
| Acceso medio a la terminal | Σ (peso de la zona × km) / Σ pesos | km | 5,49 | Red OSM, 233 zonas | Anual | Peso de zona aproximado |
| Cobertura a 3 km | Peso de las zonas a menos de 3 km / total | % | 25,3 | Red OSM | Anual | Ídem |
| Costo social del sistema | Acceso + operación + externalidad + transbordos + fijos + cola | Bs/día | 111.852 | Modelo de eficiencia | Anual | 32 supuestos con rango |
| Reclamos por tipo | Reclamos de cada tipo / total | % | Viaje 26, boletos 24, atención 23 | ATT (SITRANS) | Anual | Nivel nacional |
| Salidas publicadas en un horario único | Salidas en el horario único / salidas reales | % | 0 | No existe horario único | Mensual | — |
| Planillas de pasajeros digitales | Planillas digitales / total | % | 0 | ATT: control en papel | Mensual | — |

### 3.5 Matriz de problemas

Tabla: #matriz_problemas Matriz de problemas: evidencia, causa probable, efecto, actor afectado, criticidad y necesidad

| N.º | Problema | Evidencia | Causa probable | Efecto | Afectado | Criticidad | Necesidad |
|---|---|---|---|---|---|---|---|
| P1 | Buses en la calle en la punta | 17 buses para 12 andenes y 3 puestos de espera | Llegada libre 40 min antes; andén por orden de llegada | Congestión, atrasos, riesgo vial | Vecinos, pasajeros, choferes | Alta | Turnos de andén por franja |
| P2 | Oferta interprovincial ociosa | 30 % de ocupación | Cada operador con su horario | Costo por pasajero alto, presión tarifaria | Operadores, pasajeros | Alta | Horario consolidado por destino |
| P3 | Información dispersa | Sin horario único; 73 % de reclamos por viaje, boletos y atención | Sistemas aislados | Esperas, desconfianza | Pasajeros | Alta | Información única multicanal |
| P4 | Obra sin función | Bs 174 M; 96-97 % de avance | Decisión por obra, sin modelo de demanda | Deterioro, costo de vigilancia | Gobernación, ciudad | Alta | Rol definido por datos |
| P5 | Gobernanza fragmentada | 4 autoridades; convenio incumplido | Competencias divididas | Decisiones bloqueadas | Todos | Crítica | Instancia común con reglas |
| P6 | Sin datos para decidir | Planillas en papel; sin registro de salidas | Sin datos maestros | Planificación a ciegas | Reguladores | Alta | Registro maestro y planilla digital |
| P7 | Respuesta improvisada a contingencias | Bloqueos de 2026; 100 buses en 2,5 h en Todos Santos (2018) | Sin plan ni instalación de reserva | Caos en temporada y cierres | Pasajeros, operadores | Media | Plan de contingencia y reserva |
| P8 | Paradas informales | OSM y prensa | Falta de integración del transporte provincial menor | Ocupación de vía pública | Vecinos, pasajeros | Media | Registro e inclusión en el horario |
| P9 | Transbordo a pie entre terminales | 600 m sin conexión segura | Terminales separadas | Molestia con equipaje | Pasajeros de provincia | Media | Conexión peatonal |
| P10 | Accesos a Caza y Pesca sin financiar | Bs 44 a 56 M; "no hay plata" | Costo de obra en alza | Obra inaccesible | Gobernación, Alcaldía | Media | Decidir con disparadores |
