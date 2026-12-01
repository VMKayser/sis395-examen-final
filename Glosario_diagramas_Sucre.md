# Glosario de diagramas del transporte terrestre de Sucre

Guía de estudio y defensa del examen final de SIS395. Incluye las **22 figuras y los 7 diagramas BPMN** del caso de Sucre. Cada ficha indica qué mirar, cómo interpretar un ejemplo y qué decir al exponerlo. Abre la imagen junto a su explicación y señala en ella los elementos que mencionas.

## Índice

- [Diagnóstico del sistema](#diagnóstico-del-sistema). Contexto, mapa del sistema, actores, dependencias, Pareto, árbol de problemas, diagrama causal y recorrido del pasajero.
- [Procesos actuales y capacidad de andenes](#procesos-actuales-y-capacidad-de-andenes). Símbolos BPMN, procesos 10, 11 y 12, y ocupación de andenes.
- [Comparación de alternativas](#comparación-de-alternativas). Acceso territorial, costos diarios, Monte Carlo, estrés, rol interprovincial y demanda.
- [Diseño de la propuesta](#diseño-de-la-propuesta). Modelo operativo, procesos 20 a 23, arquitectura y gobernanza.
- [Evaluación y transición](#evaluación-y-transición). Presupuesto, multicriterio, cronograma y ruta adaptativa.
- [Términos para la defensa](#términos-para-la-defensa). Definiciones breves y preguntas para practicar.

## Cómo abrir una explicación

1. **Di qué representa la figura.** «Este gráfico muestra cuántos buses necesitan andén a la misma hora».
2. **Señala cómo se lee.** «Abajo está la hora, a la izquierda el número de buses y la línea punteada marca los 12 andenes».
3. **Interpreta un elemento concreto.** «La curva roja llega a 17. En ese instante se piden cinco espacios más de los disponibles».
4. **Di de dónde sale la afirmación.** «Es una simulación con 53 salidas publicadas». Usa «el diagnóstico registra» para la evidencia del caso, «el modelo estima» para un resultado calculado y «el trabajo propone» para el diseño futuro.

## Diagnóstico del sistema

### Diagrama de contexto

**Qué ubicar.** El recuadro grande delimita el servicio desde y hacia Sucre. Incluye los viajes interdepartamentales, que conectan con otros departamentos, y los interprovinciales, que conectan con provincias de Chuquisaca. Dentro aparecen las terminales departamental e interprovincial, separadas por unos 600 m por calle, y las paradas informales. Caza y Pesca figura con 96–97 % de avance físico en el diagnóstico y accesos pendientes. También aparecen los procesos y datos del servicio. Los cuadros externos representan actores o elementos del entorno con los que el sistema se relaciona. [Abrir figura](figuras/contexto.png)

**Cómo leer una flecha.** La punta indica quién recibe. La etiqueta puede representar un movimiento físico, un dato, un pago, un servicio o un efecto. Las flechas rojas punteadas resaltan la congestión que genera el sistema y los bloqueos que lo afectan desde afuera.

**Operadores → sistema**

| Etiqueta | Qué significa en el caso |
| --- | --- |
| Salidas | Las empresas y los sindicatos ofrecen servicios con destino y hora. «Sucre–La Paz a las 20:00» es una salida programada. Ese horario sirve para organizar el despacho. |
| Buses | El operador aporta el vehículo con el que hará el viaje. El bus llega al área de embarque y ocupa un andén durante parte del proceso. |
| Ventas | El operador vende pasajes y lleva el registro de sus asientos. El trabajo describe sistemas de venta separados en el diagnóstico. El envío de cada venta a una plataforma común se diseña en el BPMN 21. |

**Sistema → operadores**

| Etiqueta | Qué significa en el caso |
| --- | --- |
| Andenes | La administración asigna un espacio de embarque. «Su bus usa el andén 4» es un ejemplo de asignación. En la propuesta, también se fija el intervalo en que puede usarlo. |
| Tasas | En la flecha que va al operador, léase como el aviso del importe o de la regla de cobro. Si se está representando el pago de un operador a la terminal, ese dinero circularía hacia la administración. La figura usa esta etiqueta en la relación con los operadores interdepartamentales. |
| Información | Avisos operativos, como un cambio de andén o una instrucción de ingreso. El sistema utiliza las salidas que programan los operadores y les devuelve información para operar en la terminal. |

**Pasajeros y sistema**

| Sentido | Etiqueta | Qué significa |
| --- | --- | --- |
| Pasajero → sistema | Viaje deseado | Comunica adónde y cuándo quiere viajar. |
| Pasajero → sistema | Pasaje | En esta flecha representa el pago del boleto a la empresa. |
| Pasajero → sistema | Tasa | Cargo por el uso de la terminal cuando corresponde. El BPMN 10 muestra un cobro de la administración en el recorrido que modela. |
| Sistema → pasajero | Información | Recibe opciones de ruta, horario, tarifas, andén o avisos. |
| Sistema → pasajero | Viaje | Recibe el traslado. El viaje deseado era su solicitud y el viaje es el servicio que termina usando. |
| Sistema → pasajero | Encomienda | En ese sentido puede leerse como la entrega del paquete a quien lo retira. Cuando un usuario lo deja para enviarlo, el movimiento del paquete empieza en el sentido inverso. |

**ATT y sistema.** La Autoridad de Regulación y Fiscalización de Telecomunicaciones y Transportes autoriza y fiscaliza el servicio interdepartamental en el caso. La dirección correcta es **ATT → sistema** para rutas autorizadas, tarifas tope y fiscalización, y **sistema → ATT** para planillas de pasajeros, hojas de ruta y reclamos que se elevan al regulador. La planilla identifica a quienes viajan y la hoja de ruta documenta el servicio del bus. Los pasajeros también pueden presentar reclamos directamente ante la ATT. Las dos flechas de la imagen están invertidas respecto a la tabla de actores. [Tabla de actores](trabajo_final/documento/partes/10_parte1.md)

**Otros intercambios**

- **Gobernación → sistema.** Tarifas del interprovincial y la obra de Caza y Pesca, según el caso. Esto relaciona decisiones de regulación e infraestructura con el servicio.
- **Alcaldía → sistema.** Accesos y vialidad. En el otro sentido, la operación de la terminal genera congestión sobre Ostria Gutiérrez que afecta a la ciudad.
- **Policía, Tránsito y Defensoría → sistema.** Controles y verificaciones, incluidos los documentos de viaje de menores que correspondan.
- **Sistema ↔ red vial y destinos.** Por la carretera circulan los buses entre terminales y destinos. Un bloqueo o cierre reduce o interrumpe esa conexión.
- **Transporte urbano → sistema.** Los micros facilitan que el pasajero llegue a la terminal. Los Bs 4 de la flecha corresponden al pasaje urbano de referencia del caso. **Proveedores → sistema.** Aportan diésel, agua y energía. Los Bs 17,95/L que muestra la figura son el precio del diésel que usa el caso para representar ese costo de operación. **Sistema → vecinos y comercios.** Su actividad afecta el entorno con ruido y congestión.

**Para exponer.** «El pasajero solicita un viaje, la empresa ofrece una salida con un bus y la terminal aporta espacio y condiciones para el embarque. El diagrama también muestra de quién dependen los accesos y la regulación. En la flecha de la ATT hay que leer los documentos hacia el regulador y las autorizaciones hacia los operadores».

### Mapa del sistema

**Qué ubicar.** Los cuadrados azules marcan las dos terminales en operación en el diagnóstico y el rojo identifica Caza y Pesca. Los círculos grises señalan puntos de embarque informal, la estrella ubica la plaza 25 de Mayo y los triángulos verdes marcan conexiones con las principales carreteras. La barra de 1 km sirve de escala. Las abreviaturas RN5 y RN6 corresponden a rutas nacionales. [Abrir figura](figuras/mapa_sistema.png)

**Cómo leerlo.** Sigue el trayecto coloreado completo y consulta su origen y destino en la leyenda. Desde la plaza son 1,8 km por calle a la departamental y 4,6 km a Caza y Pesca. Los 6,2 km de la línea ocre punteada parten de la **terminal departamental** y terminan en **Caza y Pesca**. Son distancias calculadas sobre la red de calles del caso. El estudio aproxima el recorrido y su grafo no incorpora los sentidos viales ni la aptitud de cada calle para buses. [Distancias y método](analisis_inicial.md)

**Para exponer.** «La departamental y la interprovincial forman un par cercano en el noreste. Caza y Pesca queda hacia el sur, lo que cambia los recorridos de pasajeros y buses según el punto de partida».

### Mapa de actores

**Qué ubicar.** Hacia la derecha aumenta el **interés** directo en la decisión. Hacia arriba aumenta el **poder** para influir en ella. Las líneas rojas punteadas marcan conflictos documentados y las grises punteadas, relaciones de regulación según la leyenda. Las posiciones son una valoración del caso. [Abrir figura](figuras/mapa_actores.png)

| Cuadrante | Qué significa | Ejemplo de la imagen |
| --- | --- | --- |
| Arriba a la derecha | Gestionar de cerca porque la decisión depende mucho de estos actores y les afecta directamente. | Gobernación, Alcaldía, ATT y Federación de Choferes. |
| Arriba a la izquierda | Mantener satisfechos a actores con influencia en decisiones específicas. | Concejo Municipal cuando interviene en créditos y accesos. |
| Abajo a la derecha | Informar y hacer participar a los grupos directamente afectados. | Pasajeros, choferes, comerciantes y vecinos. |
| Abajo a la izquierda | Monitorear actores de menor poder e interés relativo en esta decisión. | Universidad y proveedores, según la valoración del caso. |

**Para exponer.** «Un pasajero tiene alto interés porque usa el servicio. La Alcaldía tiene además capacidad de actuar sobre los accesos. La línea roja entre Alcaldía y Gobernación ayuda a ubicar el conflicto que debe resolverse para habilitar la obra».

### Matriz DSM de subsistemas

**Qué ubicar.** DSM significa matriz de estructura de dependencias. Enumera nueve subsistemas. Se lee **fila → columna**: el elemento de la fila necesita información, decisiones o recursos del elemento de la columna. Un círculo lleno indica dependencia fuerte y uno vacío indica débil. La celda roja señala falta de un canal formal. Una celda en blanco quedó sin relación marcada en el modelo. [Abrir figura](figuras/dsm_subsistemas.png)

**Ejemplo.** Fila 2, columna 6 dice que **operación depende de información**. Para despachar, necesita horarios, disponibilidad de andenes e incidencias. Fila 6, columna 2 dice que **información depende de operación** para registrar salidas y cambios reales. Ambas celdas se pueden leer por separado. El diagnóstico identifica 12 dependencias sin canal formal de las 26 marcadas, a partir del juicio del equipo. [Diagnóstico de dependencias](trabajo_final/documento/partes/10_parte1.md)

**Para exponer.** «Para coordinar los turnos, operación necesita datos. Para mantener esos datos actualizados, información necesita saber qué ocurrió en operación. Las dos celdas rojas muestran dónde falta un canal compartido».

### Pareto de reclamos y costo social

**Qué ubicar.** La altura de cada barra es el porcentaje de una categoría. La línea naranja suma el porcentaje acumulado al avanzar de izquierda a derecha. La línea punteada del 80 % permite localizar las primeras categorías que concentran la mayor parte del total. Cada panel tiene su propio total. [Abrir figura](figuras/pareto.png)

- **Panel a.** Reclamos de transporte terrestre de Bolivia reportados para 2021. Viaje (26 %), boletos (24 %) y atención (23 %) suman aproximadamente 73 %. Al agregar encomiendas, la suma llega a aproximadamente 90 %.
- **Panel b.** Componentes del costo social diario estimado para el caso de Sucre. El acceso de pasajeros pesa cerca de 53 %, el recorrido de buses cerca de 18 % y la capacidad de embarque faltante cerca de 13 %. Juntos concentran alrededor de 84 %.

**Para exponer.** «Los reclamos orientan la revisión de la atención al pasajero. El modelo de costos destaca el acceso a las terminales y la operación de buses en la ciudad. Uno trabaja con reclamos nacionales registrados y el otro con un resultado calculado para Sucre».

### Árbol de problemas

**Qué ubicar.** Lee de abajo hacia arriba. Una **causa raíz** es una condición de fondo, una **causa directa** es el mecanismo por el que aparece el problema y un **efecto** es su consecuencia visible. El recuadro rojo central resume la falta de coordinación entre instalaciones. En la parte de abajo figuran reglas e instituciones fragmentadas, andenes tratados por empresa, sistemas de información aislados, criterios de inversión y un aumento de costos. Arriba aparecen las consecuencias operativas. [Abrir figura](figuras/arbol_problemas.png)

**Ejemplo.** Si cada empresa trata el andén como un espacio propio, programa con independencia de las demás. Varias llegadas pueden coincidir en la punta. Cuando los 12 andenes ya están ocupados, una parte de los buses espera en la calle. Esta cadena conecta una regla, una forma de operar y un efecto vial.

**Para exponer.** «Los buses en la avenida son el efecto visible. La causa que aborda la propuesta es la falta de turnos compartidos para un recurso que varias empresas usan al mismo tiempo».

### Diagrama causal de los cuatro bucles

**Qué ubicar.** Una flecha **+** indica que, al subir la variable de origen, la de destino tiende a subir si las demás condiciones se mantienen. Una flecha **−** indica que la de destino tiende a bajar. Los signos describen el sentido de la relación. **‖** indica un retardo. **R** es un bucle que refuerza un cambio y **B** uno que lo contrarresta. En verde aparecen medidas propuestas. [Abrir figura](figuras/diagrama_causal.png)

| Bucle | Cómo seguirlo |
| --- | --- |
| R1, tarifa | Menos pasajeros → menor ocupación → mayor costo por pasajero → mayor tarifa → se desincentivan más viajes. El diésel presiona el costo y el rol compartido puede elevar la ocupación. |
| B1, calle | Más pasajeros → más salidas en la punta → más buses esperando → mayor congestión → se desincentivan viajes. El sistema se ajusta perdiendo demanda. |
| B2, despacho | Una cola lleva a reforzar la coordinación → los turnos reducen los buses esperando. Es un mecanismo propuesto. |
| R2, terminal y entorno | Más uso de la terminal → más comercio y servicios → con retardo, más densidad cerca → más potencial de uso. Una mayor distancia al centro de población reduce el uso en el esquema. |

**Para exponer.** «El signo menos de tarifa a pasajeros significa que una tarifa más alta tiende a reducir viajes. La doble marca en el bucle de comercio y población indica que esa consecuencia del uso de una terminal puede tardar años o décadas. Los bucles son hipótesis de cómo se comporta el sistema».

### Recorrido del pasajero

**Qué ubicar.** Las seis columnas siguen el viaje: averiguar, llegar, comprar, esperar, embarcar y finalmente llegar, transbordar o recoger una encomienda. Cada columna se lee de arriba abajo para ver qué hace la persona, qué dificultad encuentra, qué cambia con la propuesta y cómo se mediría. La curva inferior compara la experiencia actual en rojo con la esperada en verde. Es una valoración cualitativa del equipo. [Abrir figura](figuras/recorrido_pasajero.png)

**Ejemplo.** En «esperar», la persona desconoce el andén y la hora real. La propuesta anuncia esos datos por pantalla y mensaje. Sus indicadores son el tiempo de espera y la exactitud del andén anunciado. La etapa de «llegar a la terminal» también permite explicar el transbordo de aproximadamente 600 m entre las dos terminales del noreste.

**Para exponer.** «Este mapa sigue al pasajero de principio a fin. En cada paso puedo señalar un problema, el cambio que se propone para resolverlo y un indicador para comprobar si mejoró».

## Procesos actuales y capacidad de andenes

### Símbolos BPMN

BPMN es una notación para dibujar procesos. **AS-IS** describe el proceso actual reconstruido en el diagnóstico. **TO-BE** muestra el proceso que el trabajo propone. Empieza por el círculo de inicio, sigue las flechas sólidas y cambia de carril cuando cambia el responsable. En un rombo, lee la pregunta y prueba cada respuesta por separado.

| Símbolo | Cómo leerlo |
| --- | --- |
| Círculo de borde fino / grueso | Inicio / fin del proceso. |
| Círculo con reloj | El inicio o el siguiente paso depende de una hora o espera. |
| Círculo con sobre / triángulo | El sobre marca un evento de mensaje. El triángulo del BPMN 23 indica que una señal de alerta inicia el proceso. |
| Rectángulo redondeado | Tarea. El icono de persona indica una tarea de usuario, los engranajes un paso automatizado y el sobre un envío o recepción. |
| Rombo | Decisión exclusiva cuando divide el flujo en condiciones alternativas. Cuando reúne líneas, permite que los caminos alternativos vuelvan a un paso común. |
| Pool o piscina | Marco de un participante o del proceso representado. Dos piscinas separadas se comunican con mensajes. |
| Carril | Franja dentro de una piscina que identifica a quien realiza la tarea: pasajero, empresa, chofer, plataforma o autoridad, según el diagrama. |
| Flecha sólida | Secuencia de actividades dentro de la misma piscina. Puede cruzar de un carril a otro. |
| Flecha discontinua entre piscinas | Mensaje, como un pedido, un boleto o una venta informada. |
| Caja de texto con corchete y línea de puntos | Anotación que aclara un problema o un supuesto. |

### BPMN 10 Venta de pasaje y embarque interdepartamental

**Quién actúa.** Pasajero, ventanilla de la empresa, administración de la terminal y chofer o ayudante. [Abrir diagrama](trabajo_final/procesos/vista_previa/10_as-is_venta_de_pasaje_y_embarque_interdepartamental.png)

**Cómo seguirlo.** El pasajero averigua por su cuenta y recorre ventanillas. El rombo pregunta «¿Hay asiento en la salida deseada?». Si la respuesta es no, el pasajero cambia de salida, de empresa o de día y vuelve a buscar. Si es sí, la ventanilla vende y registra al pasajero. La administración cobra la tasa de terminal. El pasajero espera, el ayudante llama de viva voz y luego se realizan el embarque, la carga de equipaje y la entrega de la planilla.

**Para exponer.** «La compra y el embarque son pasos distintos. La empresa vende y registra, la administración cobra la tasa y el ayudante llama a embarcar. Los puntos críticos son comparar horarios dispersos, registrar en papel y encontrar el bus tras un aviso verbal». [Reconstrucción del proceso actual](trabajo_final/documento/partes/20_parte2.md)

### BPMN 11 Recepción y despacho en la punta nocturna

**Quién actúa.** Chofer, control de andén, oficina de la empresa y personal de control. [Abrir diagrama](trabajo_final/procesos/vista_previa/11_as-is_recepcion_y_despacho_de_buses_en_la_punta_nocturna.png)

**Cómo seguirlo.** El reloj inicial sitúa la llegada del bus unos 40 minutos antes de su salida. Si hay andén libre, se asigna por orden de llegada. Si no hay, el chofer espera en la avenida y el flujo vuelve a la comprobación. En el andén se embarca y se llenan la hoja de ruta y la planilla. El diagrama muestra controles por muestreo. Si la documentación requiere corrección, la empresa la corrige antes de que control de andén autorice y anote la salida.

**Para exponer.** «Hay dos puntos de decisión: la disponibilidad de espacio y los documentos. El retorno desde “esperar en la avenida” muestra cómo la avenida termina funcionando como cola cuando varios buses llegan juntos».

### BPMN 12 Salida interprovincial

**Quién actúa.** El pasajero y el operador están en piscinas separadas. Dentro de la piscina del operador se distinguen el voceador o la boletería y el chofer. [Abrir diagrama](trabajo_final/procesos/vista_previa/12_as-is_salida_interprovincial.png)

**Cómo seguirlo.** El pasajero pregunta por su destino, pide y paga el pasaje y recibe el boleto. «Pedido y pago» y «boleto» son los intercambios marcados con líneas discontinuas. El operador vocea el destino y vende. Si el bus se llena o llega la hora prevista, parte. De lo contrario, el reloj indica una espera de 10 minutos y el flujo vuelve a la captación de pasajeros. Las notas muestran competencia de varios operadores por destino y espera sin hora fija para el usuario.

**Para exponer.** «El pasajero ya compró, pero todavía depende de cuándo el operador complete la carga o cumpla su hora. El reloj de 10 minutos es una espera que el proceso dibuja dentro de ese ciclo».

### Ocupación de andenes

**Qué ubicar.** Abajo está la hora entre las 14:00 y las 23:00. A la izquierda se muestra cuántos buses requieren simultáneamente un andén. La línea horizontal de puntos marca la capacidad física de **12 andenes**. La curva de llegada libre supone 40 minutos y la azul, el llamado coordinado unos 25 minutos antes. El sombreado amarillo representa los tres puestos de espera y el rojo oscuro, el desborde. [Abrir figura](figuras/ocupacion_andenes.png)

**Cómo leerlo.** A las 19:20, la curva de demanda actual alcanza una demanda simultánea de 17 espacios. Con 12 andenes, cinco buses esperan. La fila frontal admite tres y deja dos fuera en ese punto. La curva azul baja hasta 11. En las réplicas, el despacho reduce la espera fuera de andén de 75,3 a 0,3 bus-minutos diarios. El complejo integrado con despacho llega a 0 en esa comparación. Las 53 salidas utilizadas son las listadas en línea por algunas empresas. [Resultados de la simulación de andenes](trabajo_final/documento/partes/20_parte2.md)

**Para exponer.** «Si señalo el pico de 17, estoy señalando la demanda simultánea de espacios. Reducir el tiempo que cada bus ocupa el andén antes de salir permite que más buses usen el mismo espacio por turnos».

## Comparación de alternativas

Las letras identifican configuraciones del caso. **A0** es la situación actual, **A o A1** mantiene las instalaciones actuales con despacho coordinado, **B1** traslada el interdepartamental a Caza y Pesca y **B2** traslada el interprovincial. **C1** reparte servicios por corredores y **C2** añade una vía directa al sur. **D** integra las dos terminales del noreste y prepara a Caza y Pesca como reserva. **D-3** identifica la variante de una terminal nueva cerca del ex aeropuerto. [Tabla de alternativas](trabajo_final/documento/partes/30_parte3a.md)

### Accesibilidad territorial y mapa de ganadores

**Qué ubicar.** Cada cuadrado es una zona de 400 m de lado. El panel a muestra la distancia por calle a la departamental. Su azul más oscuro indica mayor distancia. El panel b compara cómo cambiaría esa distancia si el interdepartamental se mudara a Caza y Pesca. Aquí el azul significa que se acorta y el rojo, que aumenta. Cada panel tiene su propia escala de color. [Abrir figura](figuras/mapa_ganadores.png)

**Ejemplo.** Una zona con valor +3 en el panel b quedaría a 3 km adicionales de su terminal. Una con −2 quedaría 2 km más cerca. El resultado aproximado de 14 % que gana y 86 % que pierde resume una aproximación de mancha urbana ponderada por metros de calle local. El 81,5 % de la tabla corresponde a un corte más específico: quedar **más de 1 km** más lejos. [Análisis territorial y tabla](trabajo_final/documento/partes/30_parte3a.md)

**Para exponer.** «Algunas zonas cercanas a Caza y Pesca ganan acceso, pero muchas zonas del noreste y del norte recorren más calle. Los porcentajes se aproximan con la red de calles de las zonas estudiadas».

### Costo social diario por escenario

**Qué ubicar.** Cada barra horizontal suma costos en miles de bolivianos por día. Los colores separan siete componentes: acceso de pasajeros, recorrido urbano de buses, efectos urbanos, transbordos, costos fijos e inversión pendiente, sistema de despacho y penalización por andenes faltantes. La suma de los tramos da el valor indicado al final de la barra. [Abrir figura](figuras/costos_escenarios.png)

**Ejemplo.** Con los parámetros base, la situación actual está cerca de **Bs 112 mil diarios**, la continuidad optimizada cerca de **Bs 100 mil** y el complejo integrado cerca de **Bs 97 mil**. El acceso suma, entre otras cosas, el valor del tiempo de los pasajeros y su pasaje urbano. Los efectos urbanos y el tiempo se expresan en bolivianos para comparar alternativas en una unidad común. [Formulación del costo y tabla](trabajo_final/documento/partes/30_parte3a.md)

**Para exponer.** «El costo social incluye lo que cuesta llegar, esperar y mover los buses, además de la operación y las inversiones contempladas. La barra de la propuesta es la menor con los parámetros base».

### Incertidumbre Monte Carlo

**Qué ubicar.** El punto es el **costo medio** de cada escenario que aparece en el gráfico. La línea horizontal va de **P10 a P90**, el intervalo que concentra aproximadamente el 80 % central de sus resultados simulados. El eje usa miles de bolivianos por día. Las 3.000 corridas varían simultáneamente los supuestos del modelo. [Abrir figura](figuras/montecarlo.png)

**Cómo leer el 2,8 %.** El título resume otra salida del análisis. En el 2,8 % de las corridas, la configuración de menor costo encontrada por el modelo usó Caza y Pesca. La cifra mide cuántas veces ocurre dentro de las condiciones ensayadas. El solapamiento de rangos dibujados indica que distintas alternativas pueden tener costos parecidos bajo ciertos supuestos.

**Para exponer.** «El gráfico muestra cómo se mueve el costo al cambiar los supuestos. La línea va de un costo bajo a uno alto dentro del intervalo central. El 2,8 % indica con qué frecuencia aparece Caza y Pesca en la configuración óptima simulada».

### Escenarios de estrés

**Qué ubicar.** Cada fila es una prueba: E1 día normal, E2 temporada alta, E3 pico de Todos Santos, E4 retorno tras bloqueo del sur, E5 terminal departamental no disponible y E6 falla del sistema de despacho. Los símbolos comparan situación actual, despacho con 12 andenes, complejo noreste integrado y complejo con reserva según la fila. Más a la izquierda significa menos espera de buses en la calle. [Abrir figura](figuras/estres.png)

**Cómo leer el eje.** Un **bus-minuto** equivale a un bus esperando un minuto. Tres buses esperando diez minutos cada uno suman 30 bus-minutos. El eje es logarítmico: intervalos como 10 a 100 y 100 a 1.000 ocupan el mismo ancho. El trazado coloca los valores entre 0 y 0,5 en 0,5 para mostrarlos. La cifra exacta se consulta en la tabla. En E3, por ejemplo, la espera diaria acumulada pasa de 2.512,9 con la operación actual a 61,6 con el complejo y a 2,6 con reserva. [Tabla de escenarios de estrés](trabajo_final/documento/partes/30_parte3a.md)

**Para exponer.** «La reserva se entiende mejor cuando se pierde una terminal. En E5 el plan deriva el corredor sur a Caza y Pesca y la simulación pasa de 364 a 0 bus-minutos frente a la improvisación del caso actual».

### Rol interprovincial compartido

**Qué ubicar.** A la derecha hay más salidas diarias y hacia arriba hay más minutos de espera del pasajero. Gris es la situación actual, naranja es publicar los horarios existentes y azul son políticas con distintas metas de ocupación. La etiqueta de cada punto también indica su costo diario de operación aproximado. [Abrir figura](figuras/interprovincial.png)

**Ejemplo.** El modelo pasa de **48 salidas y 34,8 minutos** a **28 salidas y 31,3 minutos** con la meta de 50 % de ocupación. Publicar el horario sin cambiar las 48 salidas lleva la espera a 22,3 minutos en el modelo. En el extremo del 70 % de ocupación meta, quedan 20 salidas y la espera sube a 40 minutos. **Rol compartido** significa que varias empresas se turnan para cubrir un solo calendario por destino. La simulación sirve para comparar ese mecanismo con sus datos supuestos. [Tabla del rol compartido](trabajo_final/documento/partes/30_parte3a.md)

**Para exponer.** «Publicar ayuda a que el pasajero llegue cerca de la salida. Coordinar permite reducir algunas salidas duplicadas. Si se reduce demasiado la frecuencia, la espera vuelve a subir».

### Demanda histórica y saturación futura

**Qué ubicar.** El panel a muestra pasajeros en terminales de **Bolivia** en millones, de 2014 a 2021. Los años 2020 y 2021 están identificados por el contexto de pandemia y el dato de 2021 llega a noviembre. El panel b es una proyección por escenarios con **índice 2026 = 100**. Las curvas son crecimientos bajo, base y alto. Las líneas horizontales indican umbrales de capacidad en temporada alta. [Abrir figura](figuras/demanda.png)

**Ejemplo.** Un índice de 135 equivale a una demanda 35 % mayor que la de referencia. El complejo noreste alcanza su umbral de temporada en torno a ese índice. En el escenario alto la curva llega al entorno de ese nivel hacia 2037, y en el base, hacia 2055 según la tabla. En el modelo, la saturación aparece cuando el despacho ya no puede ubicar alguna salida en una ventana de ±30 minutos. [Escenarios y tabla de saturación](trabajo_final/documento/partes/30_parte3a.md)

**Para exponer.** «A la izquierda están los datos históricos nacionales y a la derecha, proyecciones para planificar capacidad. Donde una curva toca un umbral se estima cuándo esa configuración empieza a quedar corta en temporada».

## Diseño de la propuesta

### Modelo operativo de las terminales

**Qué ubicar.** Se lee de arriba abajo. La **Mesa de coordinación** acuerda reglas. La **plataforma** concentra el registro maestro, los turnos de andén, la publicación de horarios, el rol interprovincial y los indicadores. Las flechas azules bajan con turnos e información. Las grises suben con las salidas reales y la ocupación para saber cómo funcionó el plan. [Abrir figura](figuras/modelo_operativo.png)

| Bloque | Función en la propuesta |
| --- | --- |
| Complejo noreste | Integra la departamental y la interprovincial con una conexión peatonal de unos 600 m. En la franja diurna se usan andenes para el interprovincial y Potosí. En la franja de 16:00 a 23:00, el sur y La Paz usan la departamental, y el norte usa la interprovincial. La cifra de 8 andenes interprovinciales es un supuesto por validar. |
| Caza y Pesca | Se prepara como reserva para contingencias y unidades adicionales del sur en temporada alta. El piloto de encomiendas y la activación regular dependen de condiciones previstas en el plan. |
| Paradas | Los puntos informales indicados en la figura pasarían a ser puntos de embarque registrados en el horario único. |
| Indicadores y disparadores | Se mide el funcionamiento y se revisan las condiciones para extender el uso de Caza y Pesca o hacer inversiones mayores. |

**Para exponer.** «Un bus recibe hora y andén de la plataforma. Después se informa cuándo salió y con qué ocupación. Así las terminales pueden compartir capacidad por franja y ajustar el siguiente plan».

### BPMN 20 Despacho coordinado con turno de andén

**Quién actúa.** Operador, plataforma, despachador y chofer. [Abrir diagrama](trabajo_final/procesos/vista_previa/20_to-be_despacho_coordinado_con_turno_de_anden.png)

**Cómo seguirlo.** El día anterior, a las 18:00, el operador confirma los buses y las salidas. La plataforma asigna turnos y publica el horario y el andén. Veinticinco minutos antes de la salida, llama al chofer. El despachador verifica si el andén está libre. Si está ocupado, el flujo pasa por la reasignación del andén libre más cercano. Tras el embarque, el despachador autoriza la salida en la tableta y la plataforma registra la salida y envía la planilla digital a la ATT.

**Para exponer.** «El chofer ingresa cuando corresponde a su turno y el sistema tiene una ruta de reasignación si surge un conflicto. El registro final sirve para fiscalizar y para planificar las salidas siguientes». La nota del dibujo resume la reducción de cola. Para citar valores, especifica si se trata del despacho con 12 andenes o del complejo integrado. [Simulación de capacidad](trabajo_final/documento/partes/30_parte3a.md)

### BPMN 21 Venta e información integradas

**Quién actúa.** Hay tres piscinas: pasajero, empresa y plataforma. Los mensajes entre piscinas conectan el pedido, el dato de venta y el aviso de embarque. [Abrir diagrama](trabajo_final/procesos/vista_previa/21_to-be_venta_e_informacion_integradas.png)

**Cómo seguirlo.** El pasajero consulta el horario único y elige una salida. Envía el pedido a la empresa, que hace la venta con su sistema. La empresa informa el resultado a la plataforma por una API o una app ligera. La plataforma actualiza ocupación, lista digital y andén. Después avisa al pasajero la hora, el andén y el llamado de embarque.

**Para exponer.** «La empresa cobra y emite el pasaje. El dato de esa venta pasa a la plataforma para actualizar la lista y avisarle al viajero dónde y cuándo debe subir».

### BPMN 22 Rol interprovincial compartido

**Quién actúa.** Unidad técnica, plataforma y operador en turno. [Abrir diagrama](trabajo_final/procesos/vista_previa/22_to-be_rol_interprovincial_compartido.png)

**Cómo seguirlo.** Cada mes se revisa cuántas personas viajan por destino y hora. La plataforma propone un horario consolidado con meta de ocupación de 50 %, la unidad técnica lo aprueba y se publica qué operador cubre cada turno. En cada salida, el operador carga pasajeros en el andén del destino. El dibujo prevé una rama directa si el bus se llena antes y una espera hasta la hora publicada si quedan asientos. Luego el siguiente operador toma el andén y se registra la ocupación para el siguiente plan.

**Para exponer.** «Con el rol, Tarabuco tiene un horario común y los operadores se turnan para cumplirlo. La ocupación de hoy sirve para ajustar la frecuencia del mes siguiente». Si te preguntan por la salida anticipada, señala la rama «sí» del rombo. El servicio tendría que precisar cómo se respeta la hora publicada a quienes planificaron llegar para ella.

### BPMN 23 Contingencias con Caza y Pesca

**Quién actúa.** Comité de operaciones y contingencias, plataforma, administración de Caza y Pesca y operadores o choferes. [Abrir diagrama](trabajo_final/procesos/vista_previa/23_to-be_gestion_de_contingencias_con_caza_y_pesca_como_reserva.png)

**Cómo seguirlo.** Una alerta inicia el flujo y el comité clasifica el incidente. El primer rombo se abre en tres caminos. El segundo los vuelve a reunir para reasignar turnos y avisar a choferes y pasajeros.

| Rama | Respuesta prevista |
| --- | --- |
| Bloqueo de ruta | Suspender y reprogramar las salidas del corredor afectado. |
| Complejo no disponible | Abrir la reserva para el corredor sur. |
| Temporada alta | Abrir andenes de reserva para unidades adicionales del sur. |

Una vez aplicada la respuesta se opera desde la instalación asignada, se cierra la contingencia y se documenta lo aprendido. El resultado de 0 bus-minutos que menciona la nota corresponde a la simulación E5 con la **departamental no disponible**.

**Para exponer.** «La medida depende de la falla. Un bloqueo afecta la ruta y obliga a reprogramar. Si la falla es perder la capacidad de la terminal, la reserva ofrece otro lugar desde el cual despachar».

### Arquitectura de la plataforma

**Qué ubicar.** El diagrama C4 muestra a las personas y sistemas externos alrededor del recuadro, y dentro los servicios, interfaces y depósitos de datos de la plataforma. El pasajero consulta el sitio o pantallas, el despachador usa la consola, la empresa usa el portal y el regulador usa el tablero. Las flechas conectan componentes que consultan, envían o reciben información. Las marcas F1, F2 y F3 indican fases de incorporación. [Abrir figura](figuras/arquitectura.png)

- **Motor de turnos.** Calcula qué andén le toca a cada bus y comunica el turno al servicio de información. La ventana de ±30 min es una condición del diseño para limitar ajustes del horario.
- **Base maestra.** PostgreSQL almacena los registros comunes de operadores, rutas, buses, horarios, andenes, tarifas, incidencias y cambios.
- **API y webhooks.** La API establece cómo intercambian datos los sistemas. Un webhook avisa automáticamente a otro sistema cuando ocurre algo, como una venta o un cambio.
- **Capa anticorrupción.** En arquitectura de software es una capa de traducción entre formatos. Un adaptador convierte datos del sistema de una empresa al formato común. La app ligera permite registrar información de operadores que usan talonarios.
- **Mensajería y GTFS.** Mensajería envía el llamado a andén por WhatsApp o SMS. GTFS es un formato de datos de transporte que puede publicar recorridos, paradas y horarios para aplicaciones y mapas.
- **Strangler Fig.** Patrón de migración gradual. El piloto incorpora el núcleo de turnos e información en F1, F2 integra el complejo y operadores, y F3 amplía la conexión, los datos abiertos y la integración prevista con la ATT.

**Para exponer.** «La empresa puede seguir usando su sistema de ventas. Un adaptador traduce el dato, la plataforma actualiza sus registros y el servicio de información publica el andén. Los componentes se incorporan por fases».

### Gobernanza y coordinación

**Qué ubicar.** El convenio intergubernativo sustenta la Mesa. El directorio acuerda reglas y revisa resultados. Debajo aparece una unidad técnica de 3 a 4 personas que opera el despacho y administra la información y los indicadores. Los tres comités se ocupan de operaciones y contingencias, infraestructura y accesos, y usuarios y reclamos. A la derecha aparecen las reglas que deben seguir. [Abrir figura](figuras/gobernanza.png)

**Quién interviene.** La Gobernación aporta su papel en el interprovincial y Caza y Pesca. La Alcaldía interviene en accesos, vías y transporte urbano. La Federación y las empresas representan a operadores. Las administraciones conocen la operación diaria de sus instalaciones. La ATT y el control social aparecen con voz sin voto en el directorio propuesto. La regla de controversias prevé acudir primero a la Mesa y luego a la autoridad competente cuando corresponda.

**Para exponer.** «La Mesa puede acordar que los andenes se compartan por turnos. La unidad técnica carga y controla el horario. Los comités atienden temas específicos y llevan a la Mesa lo que exige coordinación entre instituciones».

## Evaluación y transición

### Presupuesto CAPEX y OPEX

**Qué ubicar.** Cada alternativa tiene dos barras. La azul representa **CAPEX**, inversión inicial en obras, tecnología y equipamiento. La naranja representa el CAPEX más **OPEX**, el costo de operar durante diez años expresado en valor presente. Los importes están en millones de bolivianos de 2026 y el cálculo aplica una tasa de descuento del 6 %. El eje es logarítmico, así que compara las cifras escritas al final de las barras. [Abrir figura](figuras/presupuesto.png)

**Ejemplo.** D requiere **Bs 4,17 millones** de inversión y tiene un costo de **Bs 23,1 millones** a diez años en valor presente. B1 requiere **Bs 56,46 millones** de inversión y suma **Bs 76,3 millones** a diez años. La barra de inversión de la situación actual es cero para la comparación y su operación igualmente tiene costo. Los Bs 174 millones ya gastados en Caza y Pesca son costo hundido y quedaron fuera de esa comparación de desembolsos futuros. [Tabla de presupuesto](trabajo_final/documento/partes/32_parte3c.md)

**Para exponer.** «La barra azul responde cuánto hay que invertir para empezar. La naranja agrega cuánto cuesta mantener la alternativa operando durante diez años, con los gastos futuros expresados en valor de hoy».

### Evaluación multicriterio

**Qué ubicar.** Cada barra suma los aportes de ocho criterios: accesibilidad, equidad territorial, eficiencia operativa, viabilidad económica, viabilidad institucional, impacto urbano, resiliencia y sostenibilidad. El aporte de cada color es **peso del criterio × nota de la alternativa**. El total al final está en una escala de 0 a 10. [Abrir figura](figuras/multicriterio.png)

**Ejemplo.** La accesibilidad tiene un peso de 0,222. Con una nota de 10 aporta aproximadamente 2,22 puntos. D suma **8,45** y A suma **7,14** con los pesos elegidos. El **AHP** obtiene pesos comparando criterios de dos en dos. La razón de consistencia **RC = 0,005** indica la coherencia interna de esas comparaciones y está por debajo del umbral 0,10 usado en el trabajo. [Pesos y calificaciones](trabajo_final/documento/partes/32_parte3c.md)

**Para exponer.** «Una alternativa puede rendir mejor en un criterio específico y quedar más abajo en la suma. D obtiene el mayor puntaje con estos pesos, especialmente por acceso, equidad y resiliencia».

### Cronograma de implementación

**Qué ubicar.** En el eje horizontal están los meses desde el inicio. Los extremos de una barra indican el inicio y el final de una tarea. Si dos barras se superponen, las tareas pueden transcurrir en paralelo. Las líneas verticales con rombo representan hitos, como «piloto aceptado». [Abrir figura](figuras/cronograma.png)

| Fase | Qué prepara el plan |
| --- | --- |
| F0 | Convenio, Mesa de coordinación y levantamiento de datos. |
| F1 | Plataforma mínima, orden vial y piloto en la departamental. |
| F2 | Conexión peatonal, andenes compartidos, adaptadores y piloto del rol provincial. |
| F3 | Reserva activa en Caza y Pesca, datos abiertos y planilla digital con la ATT. |
| F4 | Activación plena según disparadores verificados. Su calendario depende de las condiciones del plan. |

**Para exponer.** «Al mes 9 se espera haber aceptado el piloto. Al 18 se espera integrar el complejo y al 24 tener la reserva lista. F2 y F3 se solapan porque hay trabajos de la reserva y de datos que pueden avanzar durante la integración». [Plan y criterios de aceptación](trabajo_final/documento/partes/32_parte3c.md)

### Ruta adaptativa y disparadores

**Qué ubicar.** El eje usa años y cada fila representa una línea de acción. Un tramo continuo representa una acción en marcha bajo la trayectoria dibujada. Un tramo punteado es una opción pendiente. Un círculo marca un hito inicial o un punto de decisión. Lee el rótulo de cada círculo para saber qué condición o fase representa. Las conexiones verticales señalan cuándo se pasa a otra línea de acción. [Abrir figura](figuras/ruta_adaptativa.png)

| Disparador | Qué se mide o verifica | Qué habilita |
| --- | --- | --- |
| T1 | La demanda en la punta de temporada alta supera el 135 % de la referencia de 2026 durante dos años seguidos. | Uso de Caza y Pesca para parte del corredor sur en temporada. |
| T2 | Con la reserva activa se repiten las salidas sin turno, o el crecimiento y el acceso del sur justifican la operación regular. | Activación plena de Caza y Pesca para el corredor sur, con los accesos previstos. |
| T3 | Aparece financiamiento para la vía directa al sur. | Posibilidad de completar el corredor sur con esa conexión. |

**Para exponer.** «El plan arranca integrando el noreste y preparando la reserva. Más adelante la Mesa comprueba si se cumplieron las condiciones para ampliar el uso. El año 2037 ilustra el escenario de demanda alta para T1. La decisión efectiva depende de observar el umbral durante los dos años previstos». [Reglas de activación](trabajo_final/documento/partes/32_parte3c.md)

## Términos para la defensa

| Término | Explicación en una frase |
| --- | --- |
| Andén | Espacio donde se detiene un bus para embarque, desembarque y tareas de salida. |
| Andén-minuto | Uso o disponibilidad de un andén durante un minuto. Diez andenes durante diez minutos ofrecen 100 andén-minutos. |
| Bus-minuto en la calle | Un minuto de espera de un bus fuera de la terminal. Sirve para sumar la espera de todos. |
| Punta nocturna | Intervalo de la noche en el que se concentran más llegadas y salidas. |
| Franja y turno | La franja es el bloque de horario en que se reparte capacidad. El turno asigna a un bus un andén y una ventana de uso. |
| Frecuencia y ocupación | Frecuencia es cuántas veces sale el servicio. Ocupación es qué proporción de asientos se usa. |
| Tarifa, boleto y tasa | Tarifa es el precio del servicio, boleto es el comprobante de compra y tasa de terminal es el cargo por su uso cuando corresponde. |
| Transbordo | Cambio de vehículo o servicio para seguir el viaje. En el caso puede implicar caminar entre terminales. |
| Corredor | Grupo de rutas que comparte una dirección o salida vial. |
| Saturación | Punto en que la demanda de salidas supera la capacidad de acomodarlas en la ventana definida por el modelo. |
| Resiliencia | Capacidad de mantener o recuperar el servicio ante una falla, un cierre o una punta extraordinaria. |
| Costo hundido | Dinero ya gastado. Para decidir sobre una inversión se comparan los costos y beneficios futuros de las alternativas. |
| Línea base | Condición de referencia con la que se compara un cambio posterior, como la demanda de 2026 que toma el modelo. |
| Supuesto | Valor provisional adoptado para poder modelar una situación. Los ocho andenes interprovinciales son un ejemplo que se debe verificar en campo. |

### Preguntas para ensayar

- **¿Quién vende el pasaje y quién anuncia el andén en la propuesta?** La empresa vende. La plataforma recibe el dato de venta y comunica el andén y la hora de embarque.
- **¿Por qué el gráfico llega a 17 si solo hay 12 andenes?** La curva roja expresa cuántos buses necesitan espacio a la vez. Cinco exceden la capacidad de embarque. Tres esperan en la fila frontal y dos quedarían fuera de ella.
- **¿Para qué se prepara Caza y Pesca?** Como reserva para contingencias y refuerzo del corredor sur en temporada, con un uso mayor sujeto a disparadores y condiciones de habilitación.
- **¿Qué figura apoya cada parte de esa decisión?** El mapa territorial muestra cómo cambiaría el acceso, el gráfico de estrés mide el valor de tener una reserva y la ruta adaptativa explica cuándo ampliar el uso.
