# Examen final SIS-395 · Análisis inicial del caso

**Caso:** Reingeniería del sistema de transporte terrestre de Sucre (interdepartamental e interprovincial)
**Enunciado:** `Caso_Estudio_Reingenieria_Transporte_Sucre.pdf` (13 páginas, en esta carpeta)
**Investigación hecha:** 29 de noviembre de 2026
**Mapa interactivo:** `mapa_terminales.html` (abre con `mapa_datos.json` al lado)

> Regla del propio caso (sección 7): separar **datos verificados**, **estimaciones** y **supuestos**. Este archivo marca cada dato con su fuente y su fecha. Las cifras de prensa son lo que dicen las notas, no documentos oficiales.

---

## 1. Qué pide el examen, en corto

- **Quién:** individual o en equipo de hasta 3. Cualquier integrante puede ser preguntado sobre cualquier artefacto.
- **Qué:** una propuesta integral de reingeniería del sistema de transporte terrestre de Sucre (no solo un edificio, ni solo un software).
- **Cómo:** en tres partes encadenadas. No se acepta una solución que no salga del diagnóstico y del modelado AS-IS.

| Parte | Qué se hace | Entregables (sección 8) |
|---|---|---|
| I. Análisis de la problemática | Delimitar el sistema, caracterizar las 3 terminales, mapa de actores, árbol de problemas, Pareto, diagrama de contexto, indicadores de línea base, matriz de problemas | 1. Documento de diagnóstico |
| II. Procesos actuales | Inventario de 12 macroprocesos, comparar interdepartamental vs interprovincial, BPMN AS-IS, RACI, tiempos y capacidad, inventario de sistemas de información (conservar/adaptar/integrar/reemplazar/retirar) | 2. Inventario y modelos AS-IS |
| III. Solución | Al menos 3 escenarios (A continuidad optimizada, B especialización y desconcentración, C red integrada/multimodal), análisis territorial, TO-BE, simulación, arquitectura (Strangler Fig, ACL), riesgos, CAPEX/OPEX, multicriterio, plan de transición, indicadores | 3 a 8. Alternativas, TO-BE y simulación, propuesta, viabilidad, transición, evaluación |

**Ponderación:** análisis sistémico 15 %, procesos AS-IS 15 %, alternativas 15 %, modelado y simulación 15 %, diseño TO-BE 15 %, viabilidad, riesgos y presupuesto 10 %, indicadores 5 %, documento y defensa 10 %.

**Formato:** documento impreso con portada, índice, introducción, las 3 partes, conclusiones, recomendaciones, bibliografía y anexos. Cada diagrama debe llevar título, leyenda, fuente, explicación y la herramienta usada. En la defensa se puede usar la computadora (modelos, tableros, simulaciones) y diapositivas.

**Nota final del docente (p. 13):** el texto lo redactó una IA como ideal de análisis. Lo que pide es *"rompan el esquema mental… sorpréndame"*. Va a valorar ideas propias que no estén ya en el enunciado.

---

## 2. Las tres terminales, identificadas

| | Terminal departamental (actual) | Terminal provincial (actual) | Terminal "detrás del Churuquella" |
|---|---|---|---|
| Nombre real | Terminal de Ómnibus / de Buses de Sucre | Terminal Interprovincial | Nueva Terminal Interdepartamental de Buses |
| Dónde | Av. Ostria Gutiérrez (Ruta 5), barrio La Madona | Calle Inca Garcilaso, junto a la PIL, unos 500 m al noreste de la departamental | Zona Caza y Pesca, Distrito 5, al pie sur del cerro Churuquella |
| Coordenadas (OSM) | −19.0397, −65.2468 | −19.0368, −65.2430 | −19.0785, −65.2571 |
| Desde cuándo | Inaugurada el 23-oct-1976 | Habilitada en 2019 por los propios transportistas | En obra desde hace "casi 10 años" (dato de marzo de 2026) |
| Quién | Wikipedia: administración por "inversionistas privados" desde 1996 (DS 24362). OSM dice operator = GAMS. **Las fuentes se contradicen: verificar.** | Terreno de la Federación de Choferes de Chuquisaca. No consta quién la administra formalmente | Obra de la **Gobernación**. Los accesos le tocan a la **Alcaldía**, según convenio |
| Capacidad | 12 andenes oficiales y 3 puestos improvisados de espera en fila al frente (dato reportado para el caso) | 24 ambientes de venta, todos ocupados (2019) | Ninguna nota da andenes, buses ni pasajeros |
| Estado | Opera. Tras los bloqueos de junio de 2026 repuso todas las rutas, pero con pocos pasajeros | Opera. En 2023 la demanda llenaba "apenas el 30 %" de los asientos ofrecidos | 96–97 % de avance físico. Sin accesos, sin alcantarillado definitivo y con el transformador por llegar. Sin fecha de entrega |

**Fuentes:** Wikipedia "Terminal de Ómnibus de Sucre"; Correo del Sur 11-04-2019, 25-08-2023, 21-06-2026 y las notas de marzo a octubre de 2026 de la sección 8; OpenStreetMap (ways 146587887, 848256711 y 848250211).

### 2.1 Lo que dice la prensa de la terminal nueva (2026)

- **Costo acumulado:** Bs 174 millones, según Cristian Pari, secretario de Obras Públicas de la Gobernación (16-04-2026). La alcaldesa Tardío habla de "Bs 200 millones ya ejecutados" (07-04). Las cifras no coinciden.
- **Seis módulos:** movimiento de tierras 100 %, edificio central 95,1 %, encomiendas 100 %, áreas exteriores 97,5 %, electricidad y telecomunicaciones 84,8 %. El de **equipamiento y mobiliario (Bs 3,8 M) no está licitado** porque "no había una visión clara a futuro" (Pari, 08-04).
- **Accesos:** a cargo de la Alcaldía y sin empezar a abril de 2026. El proyecto incluye una vía perimetral, un muro de contención de unos 14 m y 200 m de vía. El costo subió de Bs 33–34 M a **más de Bs 50 M** (Bs 54–56 M según la nota). Las razones que dan: fin del subsidio al diésel, que se triplicó, cemento +40 % y mano de obra +30 %. Tardío dijo que la vía de acceso hacia Potosí sola cuesta Bs 140 M. En octubre de 2026 la Alcaldía anunció una modificación presupuestaria, sin monto.
- **Servicios básicos:** necesita 86 m³ de agua al día (Elapas). El alcantarillado tendrá tanques sépticos provisionales. El transformador eléctrico viene de Brasil.
- **Conflictos:** un particular reclama parte del terreno (ex Fundo La Florida). La Gobernación acusa a la Alcaldía de incumplir el convenio. Codeinca pide auditorías. La Brigada Parlamentaria dice que se construyó en un terreno que no está a nombre de la Gobernación.
- **Fue diseñada como interdepartamental.** Ninguna nota la plantea como interprovincial ni mixta.
- **Propuesta en debate (Zambrana, asesor de la Brigada Parlamentaria, 15-04-2026):** construir otra terminal interdepartamental en el **Distrito 3**, junto al ex aeropuerto Juana Azurduy y la salida a Ravelo, por unos Bs 50 M, y **convertir Caza y Pesca en terminal interprovincial**. El exalcalde Gutiérrez lo llamó "despropósito". El alcalde Leaño dijo que "ya no se puede hacer nada" con la ubicación.

> Esto le da peso real al escenario B del examen: la especialización de funciones ya se está discutiendo en Sucre.

### 2.2 Espera frontal y paradas fuera de las terminales

En hora punta, los buses esperan en los tres puestos frontales hasta que se libera un andén. Se reporta embarque allí en ocasiones con muchos buses acumulados y demoras importantes. La frecuencia y duración de esa excepción quedan por medir. Para los servicios con paradas intermedias, levantar por salida el orden, la hora y si se permite embarcar o desembarcar.

OpenStreetMap registra paradas de transporte provincial fuera de ambas terminales: "Parada a Tarabuco" (cerca de la Av. Germán Mendoza) y dos puntos de colectivos y trufis a Potolo, al noroeste. Si se confirma en campo, el sistema real es más grande que las tres terminales. Esas paradas informales serían parte del AS-IS (fragmentación, información dispersa, ocupación de vía pública).

---

## 3. Medidas del mapa (calculadas, no oficiales)

Se calcularon sobre la red de calles de OpenStreetMap (descargada el 29-11-2026), con Dijkstra sobre el grafo de calles. **Limitaciones:** no considera el sentido de las vías ni si un bus puede pasar por cada calle. La ruta hacia la terminal nueva usa calles existentes porque **los accesos no están construidos**.

| Recorrido | Por calle | En línea recta |
|---|---:|---:|
| Plaza 25 de Mayo → terminal departamental | 1,8 km | 1,6 km |
| Plaza 25 de Mayo → terminal interprovincial | 2,4 km | 2,1 km |
| Plaza 25 de Mayo → terminal nueva | 4,6 km | 3,4 km |
| Terminal departamental → interprovincial | 0,6 km | 0,5 km |
| **Terminal departamental → terminal nueva** | **6,2 km** | 4,4 km |
| Lajastambo (norte) → terminal departamental | 9,0 km | 7,2 km |
| Lajastambo (norte) → terminal nueva | 12,0 km | 9,1 km |
| Azari (sureste) → terminal nueva | 3,9 km | 2,2 km |

**Indicador aproximado de cobertura** (no es población): qué porcentaje de las calles locales de la zona estudiada queda a menos de cierta distancia de cada terminal. Sirve para comparar, no como dato absoluto.

| Radio | Departamental | Interprovincial | Nueva (Caza y Pesca) |
|---|---:|---:|---:|
| 2 km | 15,2 % | 14,1 % | 5,6 % |
| 3 km | 27,9 % | 26,4 % | 13,9 % |

El centro de gravedad de la red de calles locales cae a unos **2,0 km** de la terminal departamental y a **4,6 km** de la nueva.

**Lectura:** la terminal nueva queda a un costado de la mancha urbana, en el lado de las salidas al sur (RN5 hacia Puente Méndez y la doble vía F6 a Yamparáez). Las salidas al norte (RN6 hacia Ravelo y Oruro, y RN5 hacia Puente Sacramento) quedan al otro lado de la ciudad. **Hay que verificar qué salida usa realmente cada ruta interdepartamental**: lo pueden decir la ATT, las empresas o los choferes.

> Para el documento final conviene reemplazar este indicador por población por distrito (INE, Censo 2024) cuando se consiga el dato.

---

## 4. Contexto que influye en el diagnóstico

- **Población (Censo 2024, conteo preliminar, ago-2024):** municipio de Sucre 296.125 habitantes y Chuquisaca 600.132. El informe final de 2025 da 606.027 para Chuquisaca. El departamento creció solo un 3,2 % desde 2012, el menor crecimiento del país, y 17 municipios perdieron habitantes. Esto apunta a una **demanda interprovincial estancada o en baja**, lo que encaja con el 30 % de ocupación de 2023.
- **Crecimiento urbano:** según la prensa (2017), la ciudad crece hacia **Lajastambo** (norte) y **Azari** (sureste). El Tejar y Lechuguillas están limitados por la pendiente. El municipio tiene 8 distritos, 5 urbanos y 3 rurales.
- **Normativa (por confirmar con el texto oficial):** la Ley 165 General de Transporte (2011) da a las gobernaciones la planificación y fiscalización del **transporte interprovincial** (art. 21, según la cita de un decreto de Santa Cruz). El **interdepartamental** y sus terminales los regula el nivel central, a través de la **ATT**. Así, cada terminal tiene un regulador distinto, y eso es parte del problema de gobernanza.
- **Shock de 2026:** bloqueos (junio de 2026), fin del subsidio al diésel y alza de costos de construcción. Sirve para los escenarios de estrés y el análisis de sensibilidad que pide la sección 3.3.

---

## 5. Hipótesis de trabajo (a verificar, no son conclusiones)

1. **El problema principal no es de infraestructura sino de coordinación.** El interprovincial tiene más oferta que demanda (30 %), con salidas por operador en lugar de un despacho coordinado. Si se confirma, una nueva terminal no lo resuelve; un sistema de programación y venta compartida sí.
2. **La gobernanza está fragmentada.** Hay cuatro actores públicos sin un responsable único del sistema: la Gobernación construye e interviene en el interprovincial, la Alcaldía hace los accesos y la vialidad, la ATT regula el interdepartamental y la administración actual es privada. El conflicto entre Gobernación y Alcaldía está documentado en la prensa.
3. **La terminal nueva quedó lejos del centro de la ciudad.** Tiene la mitad de cobertura a 3 km que la actual y le falta inversión en accesos. Para usarla bien hacen falta líneas de micro, información y conexión con la terminal actual.
4. **Hay paradas informales que el enunciado no menciona.** Tarabuco, Potolo y probablemente otras.
5. **Faltan datos compartidos.** No hay un registro público de salidas, frecuencias ni ocupación. Cada empresa vende por su cuenta. Verificarlo en campo con la matriz del Anexo A.

---

## 6. Plan de trabajo sugerido

| Paso | Qué | Herramienta |
|---|---|---|
| 1 | Visita de campo a las dos terminales en hora punta y en hora valle: contar salidas por hora, ocupación de andenes, colas en ventanilla y fotos; entrevistar a la administración, ventanilleros, choferes y pasajeros | Matriz del Anexo A, hoja de cálculo |
| 2 | Visita a la obra de Caza y Pesca (al menos desde afuera) y a las paradas informales | Fotos con fecha, OSM |
| 3 | Diagrama de contexto, mapa de actores, árbol de problemas, Pareto | Mermaid o draw.io |
| 4 | BPMN AS-IS de 3 a 4 procesos críticos: venta de pasaje, recepción y despacho de bus, embarque y salida, encomiendas | BPMN 2.0 (archivos `.bpmn`, como en los casos 1 y 2) |
| 5 | Simulación de eventos discretos: colas en ventanilla y ocupación de andenes, AS-IS frente a los escenarios A, B y C, en condiciones normales y de estrés (feriado, bloqueo, terminal cerrada) | Python + SimPy, igual que en el caso 2 |
| 6 | Análisis territorial: el mapa de este análisis más la población por distrito | OSM, QGIS si se quiere más |
| 7 | Comparación multicriterio de los escenarios con los pesos del Anexo B, más análisis de sensibilidad | Hoja de cálculo (AHP o suma ponderada) |
| 8 | Arquitectura TO-BE: datos maestros compartidos (operadores, rutas, horarios, andenes, tarifas) e integración de los sistemas de venta de cada empresa mediante API y una capa anticorrupción, sin reemplazarlos de golpe (Strangler Fig) | C4 o UML de componentes |
| 9 | CAPEX/OPEX por escenario y fase, registro de riesgos, hoja de ruta | Hoja de cálculo |

**Para el "sorpréndame":** un tablero o prototipo navegable del sistema TO-BE (salidas de las tres terminales en una sola vista y despacho coordinado del interprovincial) mostrado en la defensa. Ojo: el caso dice que la tecnología es un **habilitador**, no el objetivo.

**Sobre RutaStar:** tu sistema de encomiendas ya opera con Bianco (Sucre⇄Oruro) desde la Terminal de Sucre. Es un ejemplo real de "sistema de información de un operador" para el inventario de la sección 2.4 y para la arquitectura de la 3.4. Usar sus datos requiere **permiso de Bianco** y presentarlos de forma agregada y anónima. Conviene también avisarle al docente que el sistema es tuyo.

---

## 7. Consultas al docente

> **Actualización 29-11-2026:** las dudas 1 a 8 se resolvieron con datos de internet (ver `modelo_eficiencia.md`, sección 1). Solo quedan para el docente la 9, la 10 y la 11 (formato, fecha y defensa). Para las preguntas 12 y 13 se decidió usar ambas cosas: el prototipo y RutaStar.

**Alcance y casos reales**
1. ¿La "terminal construida detrás del cerro Churuquella" es la **Nueva Terminal Interdepartamental de Caza y Pesca (Distrito 5)** que ejecuta la Gobernación?
2. ¿La "terminal provincial actualmente en funcionamiento" es la **Terminal Interprovincial de la calle Inca Garcilaso** (terreno de la Federación de Choferes)?
3. ¿Entran en el sistema las **paradas informales** de transporte provincial (Tarabuco, Potolo, trufis)?
4. ¿Se puede proponer una **cuarta instalación** o una reubicación, como la propuesta del D-3 junto al ex aeropuerto, o hay que trabajar solo con las tres terminales?

**Datos y trabajo de campo**
5. ¿Cuánto trabajo de campo es obligatorio (entrevistas, conteos, observación)? ¿Se aceptan datos de prensa y supuestos didácticos, siempre que estén marcados?
6. ¿La universidad o la carrera puede dar una **carta de presentación** para pedir datos a la Gobernación, la Alcaldía, la ATT y la administración de la terminal?
7. ¿El presupuesto CAPEX/OPEX debe ir en bolivianos con precios de 2026? ¿Se pueden usar como referencia las cifras de prensa (Bs 174 M de obra, más de Bs 50 M de accesos)?

**Herramientas y formato**
8. ¿Hay herramientas obligatorias para BPMN y simulación (Bizagi, AnyLogic, Arena), o se acepta **simulación en Python (SimPy)** con el código en anexo?
9. ¿Hay extensión máxima del documento, norma de citas (APA, IEEE) y se entrega también en digital?
10. ¿Cuál es la **fecha de entrega**? ¿Hay avances parciales o revisión previa?
11. Defensa: ¿cuánto dura, expone todo el equipo y las preguntas son individuales?

**Sobre el "sorpréndame"**
12. ¿Suma un **prototipo funcional** o tablero (por ejemplo, un sistema de información integrado de salidas), o prefiere que el esfuerzo vaya al análisis y la simulación?
13. ¿Se puede usar como caso de apoyo un sistema propio que ya opera con una empresa de transporte de la terminal, con datos anónimos y con permiso de la empresa?

---

## 8. Fuentes

- Enunciado: `Caso_Estudio_Reingenieria_Transporte_Sucre.pdf`.
- Wikipedia, "Terminal de Ómnibus de Sucre" (edición del 9-jul-2026): https://es.wikipedia.org/wiki/Terminal_de_%C3%93mnibus_de_Sucre
- Correo del Sur, "Terminal interprovincial avanza en su ampliación", 11-04-2019: https://correodelsur.com/local/20190411/terminal-interprovincial-avanza-en-su-ampliacion.html
- Correo del Sur, "Terminal Interprovincial: demanda de pasajes copa apenas el 30 % de la oferta", 25-08-2023: https://correodelsur.com/economia/20230825/terminal-interprovincial-demanda-de-pasajes-copa-apenas-el-30-de-la-oferta.html
- Correo del Sur, "Repuestos todos los viajes por tierra desde Sucre, pero hay pocos pasajeros", 21-06-2026: https://correodelsur.com/local/20260621/repuestos-todos-los-viajes-por-tierra-desde-sucre-pero-hay-pocos-pasajeros.html
- Correo del Sur, notas de 2026 sobre la terminal nueva:
  - 31-03: https://correodelsur.com/local/20260331/anuncian-inspeccion-ciudadana-en-la-nueva-terminal-de-sucre.html
  - 07-04: https://correodelsur.com/local/20260407/confirman-reunion-clave-por-la-terminal-de-buses.html
  - 08-04: https://correodelsur.com/local/20260408/terminal-revelan-que-falta-licitar-un-modulo.html
  - 14-04: https://correodelsur.com/local/20260414/leano-sobre-la-terminal-no-hay-plata-la-siguiente-gestion-tambien-se-tiene-que-prestar.html
  - 14-04: https://correodelsur.com/local/20260414/chunka-sobre-propuesta-de-una-nueva-terminal-estamos-entrando-en-la-locura-total.html
  - 15-04: https://correodelsur.com/local/20260415/otra-terminal-en-sucre.html
  - 16-04: https://correodelsur.com/local/20260416/terminal-comision-tiene-hasta-el-30-de-abril-para-informar.html
  - 17-04: https://correodelsur.com/local/20260417/particular-reclama-terrenos-en-nueva-terminal-de-buses-de-sucre.html
  - 06-10: https://correodelsur.com/local/20261006/alcaldia-anuncia-insercion-de-recursos-para-terminal.html
- Correo del Sur, "Chuquisaca cuenta con 600.132 habitantes, 296.125 están en el municipio de Sucre", 29-08-2024: https://correodelsur.com/local/20240829/chuquisaca-cuenta-con-600-132-habitantes-296-125-estan-en-el-municipio-de-sucre.html
- Correo del Sur, "Mayor crecimiento urbano…", 07-11-2017: https://correodelsur.com/capitales/20171107/mayor-crecimiento-urbano.html
- Ley N.º 165 General de Transporte (ATT): https://att.gob.bo/static/Ley_165.pdf
- Datos del mapa: © colaboradores de OpenStreetMap (licencia ODbL), consulta Overpass del 29-11-2026.
