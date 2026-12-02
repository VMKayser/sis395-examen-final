## 7. La propuesta: una terminal en tres edificios

### 7.1 Modelo operativo y funcional

La propuesta convierte tres instalaciones sueltas en **un solo sistema de terminales que funciona en tres lugares**, con un cerebro común (la plataforma de coordinación) y una sola instancia de decisión (la Mesa de coordinación). El edificio deja de ser el sistema y pasa a ser un recurso del sistema.

![#modelo|h Modelo operativo y funcional de la propuesta: la Mesa de coordinación, la plataforma común y el papel de cada instalación, con los disparadores que activan a Caza y Pesca. Fuente: elaboración propia con los resultados de los modelos de la sección 6.4. Herramienta: diagrama SVG generado con Python.](../../figuras/modelo_operativo.png)

Tabla: #roles Qué hace cada instalación, para quién, por qué y con qué requisitos

| Instalación | Servicios | Para quién | Por qué (evidencia) | Requisitos para operar así |
|---|---|---|---|---|
| **Terminal departamental** | De 16:00 a 23:00: interdepartamental del corredor sur (Potosí, Uyuni, Tupiza, Villazón, Tarija, Yacuiba, Oruro) y La Paz. De día: Potosí e interprovincial | Pasajeros urbanos y de paso | Es la mejor ubicada (acceso medio de 5,4 km) y la mitad de la punta es del corredor sur | Despacho por franjas; bahía de espera ordenada en la Av. Ostria Gutiérrez; pantallas |
| **Terminal interprovincial** | De 16:00 a 23:00: interdepartamental al norte (Cochabamba, Santa Cruz). De día: interprovincial | Pasajeros de provincia y del norte | Está a 600 m y tiene andenes ociosos en la noche; la punta interprovincial es de día | Acuerdo con la Federación (andenes compartidos y turno rotativo); conexión peatonal; adecuación de andenes |
| **Caza y Pesca** | Reserva activa: (a) corredor sur si el complejo cae; (b) unidades extra del corredor sur en temporada; (c) piloto logístico de encomiendas si los datos lo justifican; (d) pasajeros regulares solo al cumplirse los disparadores T1 a T3 | Corredor sur en contingencias | Es la única instalación que puede absorber al complejo (E5: de 364 a 0 bus-minutos en la calle); hoy no justifica uso diario | Equipamiento básico; servicios provisionales (agua, tanques sépticos, transformador); señalización de la ruta provisional; vigilancia |
| **Paradas informales** | Puntos de embarque registrados (Tarabuco, Potolo, carretera a Cochabamba) | Pasajeros provinciales de barrio | Ya existen y la gente las usa | Registro en la plataforma; señalización; horario publicado |

**El reloj de andenes.** La regla operativa central es que **el andén se asigna por franja horaria y no por empresa**. El interprovincial usa los 20 andenes previstos del complejo (12 oficiales y 8 supuestos) durante el día, y el interdepartamental los ocupa de noche. Así se aprovecha que las dos puntas no coinciden (sección 4.2).

### 7.2 Procesos TO-BE

Se rediseñaron los tres procesos críticos y se agregó la gestión de contingencias, que hoy no existe como proceso.

![#bpmn20|h BPMN 2.0 TO-BE 20: despacho coordinado con turno de andén y aviso a la terminal de destino. Fuente: diseño del equipo; tiempos de la simulación de andenes. Herramienta: BPMN 2.0 (XML validado contra el XSD de la OMG; bpmn-js).](../procesos/vista_previa/20_to-be_despacho_coordinado_con_turno_de_anden.png)

**Despacho coordinado.** El día anterior, cada operador confirma sus salidas en el portal. La plataforma asigna los turnos de andén por franja con el algoritmo de corrimiento mínimo y publica el horario en todos los canales. Veinticinco minutos antes de cada salida, envía el llamado al chofer. El despachador confirma el embarque en una tableta, y la salida queda registrada y genera la planilla digital para la ATT. En la simulación, la espera fuera de andén es casi nula en un día normal. La plataforma reemplaza la asignación a ojo y reduce la duplicación en papel. En caso de saturación, la fila frontal queda para espera y se confirma un andén para llamar al embarque.

![#bpmn21|h BPMN 2.0 TO-BE 21: venta e información integradas entre el pasajero, la empresa (que conserva su sistema) y la plataforma. Fuente: diseño del equipo. Herramienta: BPMN 2.0 (XML validado; bpmn-js).](../procesos/vista_previa/21_to-be_venta_e_informacion_integradas.png)

**Venta e información integradas.** El pasajero consulta un horario único y compra en el canal de la empresa que elija. La empresa vende con su propio sistema y un adaptador informa la venta a la plataforma. La plataforma actualiza la ocupación y la lista digital, y le envía al pasajero su andén, su hora y el llamado a embarcar. **Nadie reemplaza su sistema de venta**; lo que cambia es que los datos se cruzan.

![#bpmn22|h BPMN 2.0 TO-BE 22: rol interprovincial compartido por destino. Fuente: diseño del equipo; resultados de la simulación interprovincial. Herramienta: BPMN 2.0 (XML validado; bpmn-js).](../procesos/vista_previa/22_to-be_rol_interprovincial_compartido.png)

**Rol interprovincial compartido.** Cada mes, la plataforma consolida la demanda por destino y hora y propone un horario con una ocupación meta del 50 %. La unidad técnica lo aprueba junto con el rol de operadores, y el horario se publica. En cada salida, el operador en turno carga pasajeros y sale lleno o a la hora publicada; el siguiente operador pasa al andén. Las salidas registradas alimentan el plan del mes siguiente: es un **bucle de mejora continua**.

![#bpmn23|h BPMN 2.0 TO-BE 23: gestión de contingencias con Caza y Pesca como reserva. Fuente: diseño del equipo; resultados de los escenarios de estrés E2 a E5. Herramienta: BPMN 2.0 (XML validado; bpmn-js).](../procesos/vista_previa/23_to-be_gestion_de_contingencias_con_caza_y_pesca_como_reserva.png)

**Gestión de contingencias.** Ante una alerta (bloqueo, cierre o pronóstico de temporada alta), el comité evalúa el escenario con el tablero y la simulación de andenes. Según el tipo de contingencia, suspende y reprograma el corredor bloqueado, abre Caza y Pesca para todo el corredor sur o le asigna las unidades extra. Luego la plataforma reasigna turnos y avisa a todos, y al cerrar la contingencia se registran las lecciones.

Tabla: #asis_tobe Qué cambia en cada proceso crítico

| Proceso | AS-IS | TO-BE | Mejora medida |
|---|---|---|---|
| Despacho | Llegada libre 40 min antes; andén por orden de llegada; cuaderno | Turno por franja; llamado 25 min antes; registro digital | Espera fuera de andén: de 74,8 a 0,0 bus-min (día normal) y de 2.512,9 a 2,6 (Todos Santos, con reserva) |
| Venta e información | Triple registro en papel; sin horario único | Venta en el sistema de cada empresa + adaptador; horario único multicanal | Registros por pasajero: de 3 a 1; espera interprovincial: −36 % solo por informar |
| Salida interprovincial | Cada operador con su horario; 30 % de ocupación | Horario consolidado por destino; rol rotativo | Salidas: de 48 a 28; ocupación: 51 %; costo: −42 % |
| Contingencias | Improvisación | Proceso con comité, simulación y reserva | Terminal caída: de 364 a 0 bus-min en la calle |

Tabla: #raci_tobe Matriz RACI del sistema futuro (cada fila tiene una sola A)

| Proceso | Mesa de coordinación | Unidad técnica | Plataforma | Operadores | Administración de terminales | ATT | Gobernación | Alcaldía |
|---|---|---|---|---|---|---|---|---|
| Planificación del servicio | A | R | R (propone) | C | C | C | C | I |
| Información al pasajero | I | A | R | C | R (pantallas) | I | I | I |
| Venta de pasajes | — | I | R (integra) | R, A | — | C | C | — |
| Asignación de andenes | I | A | R | C | R | I | I | — |
| Despacho y salida | — | A | R | R | R | I (planilla digital) | — | — |
| Control y fiscalización | I | C | R (datos) | I | C | A (interdep.) | A (interprov.) | C |
| Accesos y tránsito | C | C | I (datos) | I | I | — | — | R, A |
| Caza y Pesca (reserva y activación) | A | R | R (indicadores) | C | R | I | R | R (accesos) |
| Contingencias | A | R | R | R | R | I | C | C |
| Indicadores y disparadores | A | R | R | I | I | I | I | I |

En la RACI del sistema futuro, **cada proceso tiene una sola A**. La ATT y la Gobernación conservan su autoridad legal sobre el control, que no se delega; lo que se crea es la instancia que coordina todo lo demás. En el caso de Caza y Pesca hay dos A en la práctica (la Gobernación es dueña de la obra y la Alcaldía de los accesos), así que la responsabilidad pasa a la Mesa, donde ambas tienen asiento.

### 7.3 Arquitectura e integración

![#arquitectura|h Arquitectura de la plataforma de coordinación (nivel de contenedores del modelo C4), con la capa anticorrupción y las fases del Strangler Fig. Fuente: diseño del equipo. Herramienta: diagrama SVG generado con Python.](../../figuras/arquitectura.png)

Tabla: #componentes Componentes del sistema futuro y sus interfaces

| Tipo | Componente | Interfaz principal |
|---|---|---|
| Organizacional | Mesa de coordinación; unidad técnica; comités de operaciones, de infraestructura y de usuarios | Convenio, actas, reglas del juego |
| Operativo | Despacho por franjas; rol interprovincial; plan de contingencias; reloj de andenes | Turnos publicados, llamado a andén |
| Físico | Complejo noreste (12 + 8 andenes); conexión peatonal; bahía de espera; Caza y Pesca en reserva; puntos de embarque registrados | Señalética, ruta provisional al sur |
| Informacional | Registro maestro (operadores, rutas, horarios, buses, andenes, turnos, tarifas, incidencias); planilla digital; indicadores; feed GTFS | Modelo común de datos |
| Tecnológico | Sitio público y pantallas; consola de despacho; portal de operadores; motor de turnos; API REST + webhooks; adaptadores; mensajería; base de datos PostgreSQL | HTTP/JSON, GTFS, WhatsApp/SMS |

**Arquitectura de información.** Responde a los seis requisitos del caso:

- **Consistencia:** un solo registro maestro, y cada dato tiene un dueño (@tab:datos_maestros).
- **Trazabilidad:** bitácora de cambios con autor y hora en cada horario, turno y salida.
- **Interoperabilidad:** API pública documentada y formatos abiertos (GTFS para horarios; JSON para la planilla).
- **Seguridad:** roles por actor; las empresas ven sus propios datos y los agregados del sistema, nunca las ventas de otra empresa.
- **Privacidad:** los datos personales de la planilla se guardan cifrados, los ve solo la ATT y se borran según la norma; los tableros públicos muestran solo agregados.
- **Disponibilidad:** servidor local con respaldo en la nube y **degradación a papel**: el rol en papel funciona aunque el sistema caiga (escenario E6).

**Patrones de modernización.**

- **Strangler Fig (estrangulamiento gradual).** El modo viejo no se apaga de golpe: se reemplaza por partes. En la fase F1 se hace un piloto de despacho solo en la departamental, mientras el resto sigue igual. En F2 se suman la interprovincial y los tres operadores más grandes. En F3 entran todos, junto con los datos abiertos y la planilla digital de la ATT. Cada fase tiene criterios de aceptación (sección 8.5).
- **Capa anticorrupción (ACL).** Cada sistema externo habla con la plataforma a través de un adaptador que traduce su modelo de datos al modelo común. Así, el modelo de la plataforma no se contamina con las particularidades de cada empresa, y un operador puede cambiar de sistema sin afectar a nadie. **El primer adaptador ya tiene un caso real:** RutaStar, el sistema de encomiendas que ya opera con una empresa en la terminal departamental. Sirve como prueba de concepto de que la integración por API es factible con los sistemas que existen en Sucre.
- **App ligera de registro** para las empresas que usan talonario: es la forma más barata de que nadie quede fuera.

**Elección tecnológica.** Software libre (PostgreSQL, un servidor web estándar, una aplicación web progresiva), desarrollado por un equipo local, en un servidor local con respaldo en la nube. Así se evita depender de un proveedor, el costo recurrente es bajo (unos Bs 400 por día) y la Gobernación o la Alcaldía pueden mantenerlo con personal propio. Las tabletas y las pantallas son de gama comercial.

Tabla: #emergentes Tecnologías emergentes evaluadas según el criterio del caso (caso de uso, datos, beneficio verificable y capacidad de operación)

| Tecnología | ¿Se incluye? | Razón |
|---|---|---|
| Analítica de datos y tableros | **Sí, desde F1** | Hay caso de uso (indicadores y disparadores), datos (los genera el despacho) y un beneficio medible |
| Optimización de turnos | **Sí, desde F1** | Ya está programada y validada en simulación; corre en milisegundos |
| Datos abiertos GTFS | **Sí, en F3** | Costo casi nulo; el prototipo ya existe (Anexo D) |
| Seguimiento GPS de flota | **Después de F3, opcional** | Útil para las horas de llegada, pero requiere el acuerdo de las empresas y conectividad en ruta; primero hay que estabilizar el despacho |
| Inteligencia artificial para predecir la demanda | **No por ahora** | Faltan datos históricos; se reevalúa con 12 meses de registros del despacho |
| Sensores en andenes | **No** | La consola de despacho registra lo mismo a menor costo |

### 7.4 Gobernanza y coordinación

![#gobernanza|h Modelo de gobernanza: convenio intergubernativo, Mesa de coordinación, unidad técnica, comités y reglas del juego. Fuente: diseño del equipo con base en la Ley 165 y la Ley 492. Herramienta: diagrama SVG generado con Python.](../../figuras/gobernanza.png)

La gobernanza resuelve la causa raíz número uno del árbol de problemas. Se apoya en un **convenio intergubernativo** (Ley 492 de Acuerdos y Convenios Intergubernativos), que permite a la Gobernación y a la Alcaldía comprometer acciones conjuntas sin cambiar las competencias de la Ley 165 de Transporte. La ATT participa con voz y sin voto, porque es una autoridad nacional, y conserva intacta su potestad de fiscalización.

**Reglas de intercambio de información.**

- Toda salida se registra en la plataforma antes de operar. Si hace paradas intermedias, el operador confirma su secuencia, horarios y permiso de embarque o desembarque. Los embarques excepcionales al frente se registran como incidencias; la planilla digital reemplaza a la de papel cuando la ATT lo acepte (fase F3).
- Las empresas aportan sus salidas, buses y tarifas, y reciben a cambio el turno de andén, la ocupación agregada y la difusión gratuita de sus horarios.
- Los indicadores del sistema se publican cada mes; los datos personales nunca salen de la plataforma.
- **Ninguna obra nueva se aprueba sin un disparador cumplido y medido** (sección 8.5).

### 7.5 Innovación: el gemelo digital y los datos abiertos

El "sorpréndame" del enunciado se responde con dos piezas que funcionan y se pueden mostrar en la defensa:

1. **Gemelo digital del sistema de terminales** (Anexo D, versión local en `trabajo_final/gemelo/index.html`). Es una página interactiva que reúne el mapa de las tres terminales, el modelo de costo con los parámetros ajustables, la simulación de andenes de la punta con el despacho encendido o apagado y los escenarios de estrés. Incluye un **modo desafío**: el docente puede mover los supuestos para intentar que convenga mandar a los pasajeros a Caza y Pesca, y ver en vivo cuánto le falta. Ningún supuesto solo lo consigue. El modo permite probar cómo cambia la asignación al mover varios supuestos de forma simultánea. Es la forma más directa de mostrar que la recomendación no depende de un número elegido a conveniencia.
2. **Feed GTFS de las salidas de Sucre** (`trabajo_final/gtfs/gtfs_sucre_prototipo.zip`). Contiene las 53 salidas en el formato abierto que leen Google Maps y otras aplicaciones de transporte. Ya se generó y validó su estructura. Es el primer producto de la plataforma y cuesta casi nada.
