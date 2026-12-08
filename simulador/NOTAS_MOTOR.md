# Motor del simulador de Sucre

Se ejecuta desde la raíz `examen_final/` con el entorno existente del proyecto.

```bash
.venv/bin/python simulador/servidor.py
.venv/bin/python -m unittest discover -s simulador/pruebas -v
.venv/bin/python -m simulador.motor.verificar --rapido
.venv/bin/python -m simulador.motor.verificar
.venv/bin/python -m simulador.motor.exportar
```

El servidor escucha en `http://127.0.0.1:8765` y sirve la interfaz desde `simulador/web/`. Usa Python estándar, NumPy 2.5.5 y SimPy 4.1.2. Node.js se usa solo para la comprobación adicional de la defensa cuando está disponible. El exportador guarda la instantánea con las 42 combinaciones de configuración y evento, más `A0|E1|bloqueo_S` y `D|E1|bloqueo_S`, todas con semilla 11 y 200 réplicas. La salida contiene el mapa, catálogo, Monte Carlo y las tres proyecciones de transición. La instantánea anterior a la vista de procesos ocupaba 4.991.239 bytes.

## Modelo de operación

- El día comienza a las 05:00. La traza termina a las 24:00 o después si quedan viajes o eventos. Conserva las 53 filas del CSV en el día normal base y consume los registros publicados de empresa en orden, una vez por coincidencia de destino y hora. Cuando no hay coincidencia se muestra «Sin empresa publicada». La Paz se reparte entre la RN5 sur y Ravelo con `s_ravelo`, porque no se conoce la ruta de cada fila. E2 y E3 aumentan los viajes de la noche, E4 representa la demanda acumulada del día siguiente, E5 cierra DEP y E6 desactiva el llamado digital.
- SimPy registra cada solicitud de andén, el embarque, la salida y el cruce vial. Asigna el primer andén libre y respeta el orden de llegada a la calle. En DEP, la fila avanza hacia los puestos al frente cuando se libera espacio. Con despacho, los turnos de los buses interdepartamentales se mueven en pasos de 5 minutos. El embarque se hace en andén. El embarque excepcional en la calle sigue pendiente de medición de campo.
- El tiempo urbano se calcula con `bus_km_real` y la velocidad supuesta. La ruta por calle usa el mismo grafo OSM no dirigido y penaliza las vías residenciales y de convivencia por 1,8 y las no clasificadas por 1,3. Dijkstra se ejecuta una vez por terminal y sus rutas se simplifican con tolerancia de 14 m antes de redondear a metros. La caché se invalida al cambiar el archivo de calles, las distancias o la versión del algoritmo. La vía directa hipotética se dibuja como una recta y su longitud se estima con `factor_via`.
- La llegada del pasajero interdepartamental es triangular, con anticipación mínima, más frecuente y máxima de 5, 25 y 45 minutos en el caso base. La carga del bus se sortea por asiento con la ocupación configurada. El perfil interprovincial es el del trabajo, con puntas de mañana y tarde, conteos Poisson y llegada de viajeros informados de 5 a 20 minutos antes de su bus. Los tres tipos de distancia del estudio se reparten entre cuatro corredores con destinos representativos. Esa asignación también es un supuesto.
- La política por llenado programa la salida cuando llega el pasajero que ocupa el último asiento o se alcanza el plazo del primero. Esperar andén, embarcar o afrontar un bloqueo pueden retrasar esa partida. En las políticas con horario, el pasajero que queda sin bus espera hasta las 05:00 del día siguiente para el cálculo de espera. La serie del día muestra esos pasajeros hasta el cierre de la terminal. Los KPI interprovinciales de la jornada reflejan viajes realizados y pasajeros recogidos. Las cifras publicadas se comprueban con el cálculo original de 400 días por política.
- El costo social y el acceso territorial usan el modelo analítico del trabajo, con sus costos de ida y vuelta y la asignación habitual de cada grupo. El total se presenta en bolivianos enteros como en el documento. El desglose conserva su precisión y puede diferir del total hasta en medio boliviano. La demanda analítica se ajusta por año y evento. El costo por pasajero de las tres políticas interprovinciales se presenta en su propio indicador. El kilometraje y CO₂ del día simulado se calculan sobre las salidas realizadas, con ralentí durante la espera en calle y la retención por bloqueo. El CAPEX usa las partidas de §8.3, incluida la contingencia del 15 % y los Bs 4.165.300 exactos de D. Los Bs 174 millones ya gastados en Caza y Pesca son costo hundido.
- En `kpis.pico_buses_anden` se mide la demanda interdepartamental simultánea con permanencia fija, tal como se calculó el pico de 17 a las 19:20. La serie `traza.serie.en_anden` mide la ocupación efectiva de todos los buses y respeta la capacidad. Los atrasos de la jornada se miden respecto a `hora_programada`. Los valores de `kpis_ic95` son intervalos normales de 95 % para las medias estocásticas, con límite inferior cero. Con una réplica, ambos límites son el valor observado. La réplica de traza usa la semilla solicitada y las siguientes usan semilla + índice. Los modelos históricos se ejecutan con sus propias semillas, datos y réplicas para reproducir las tablas de la defensa.

## Bloqueo durante el día

Los intervalos se aplican solo a los vehículos que usan la salida vial indicada. El cruce admite el minuto final del intervalo y se respetan bloqueos sucesivos o superpuestos. La decisión se toma con la hora de cruce prevista y se revisa al asignar el andén si el bus tuvo que esperar.

- Sin despacho, un bus afectado termina de embarcar y retiene su andén hasta que abre la salida vial o se agota la espera máxima. Las cancelaciones liberan andén y tienen `cruza_salida_vial: null`. La espera de los buses que usan salidas viales abiertas se mide en `bus_min_calle_otros_corredores`.
- Con despacho, el aviso opera durante el día y la espera se traslada al garaje. En D, los viajes acumulados de `ID-Sur` usan Caza y Pesca desde la reapertura, si hay andén libre. Los viajeros avisados esperan cerca de la nueva hora. Para los no avisados que cambian de terminal, el modelo contabiliza su espera en el edificio original y los pasa a la reserva cuando se presentan allí los buses.
- `pasajeros_varados_max` cuenta, en simultáneo, a los viajeros de una salida afectada que están esperando después de su hora programada y durante su demora. El conteo termina con la salida o la cancelación. `salidas_reprogramadas` cuenta los servicios afectados que efectivamente parten e incluye `salidas_a_reserva`. La hora y longitud de la ola posterior al bloqueo pueden recuperarse con los eventos de la traza.

| Supuesto editable | Base | Estado |
|---|---:|---|
| Permanencia con llamada y tiempo mínimo de embarque | Modas de 25 y 18 min, respectivamente | supuesto del trabajo |
| Corrimiento máximo con despacho | ±30 min | supuesto del trabajo |
| Puestos al frente de DEP | 3 | reportado |
| Anticipación interdepartamental | Moda de 25 min | supuesto del simulador |
| Velocidad urbana de un bus | 22 km/h | supuesto del simulador |
| Retención máxima en andén por bloqueo | 120 min | supuesto del simulador |
| Pasajeros que reciben aviso con despacho | 80 % | supuesto del simulador |
| Pasajeros informados del horario interprovincial | 30 % hoy y 70 % con rol | supuesto del trabajo |
| Ocupación buscada por el rol | 50 % | supuesto del trabajo |
| Tiempo máximo para completar el bus por llenado | 60 min | supuesto del simulador |
| Emisiones del diésel y consumo al ralentí | 2,68 kg CO₂/L y 2 L/h | supuestos del trabajo |
| Consumo en carretera para el costo interprovincial | 75 % del consumo urbano, equivalente a 0,30 L/km base | supuesto compatible con el trabajo |
| Financiamiento confirmado de la vía directa | Bs 0 | supuesto del escenario |

## Transición

F0–F4 y sus costos vienen de §8.3 y §8.5. Los criterios de reversión operativa de cada fase son supuestos del simulador. T1 alcanza el 135 % con crecimiento alto en 2037 y base en 2055. La confirmación de dos temporadas seguidas se refleja en 2038 y 2056, respectivamente. Las proyecciones anuales calculan espera y salidas sin turno a partir de ocho réplicas por año y crecimiento, con el patrón de temporada alta. El ensayo histórico de saturación de día normal se conserva en la verificación. Para T2, el simulador toma como recurrencia dos temporadas seguidas con un promedio de una o más salidas sin turno usando el refuerzo. La evaluación territorial favorable puede declararse con `evaluacion_sur_favorable`. T3 se activa cuando `financiamiento_via_sur` alcanza `capex_via_sur`.

## Comparar y sensibilidad

- `comparar` comparte el costo analítico de `simular`, incluido el ajuste por año, crecimiento y evento. En E5 el costo describe la asignación habitual. E6 desactiva el despacho. Gana el menor costo antes de redondear. Como en Monte Carlo, un empate exacto favorece la primera configuración solicitada o la primera en el catálogo por defecto. Los márgenes restan los totales en bolivianos enteros.
- Una selección restringe el ranking. Si excluye a D, el margen y `propuesta_gana` comparan D con la mejor seleccionada y un empate favorece a la seleccionada. Con una sola configuración, `segunda` y `margen_bs_dia` valen `null`. Si la única es D, el margen de la propuesta también vale `null`.
- La sensibilidad evalúa los supuestos en bloques de NumPy y busca quiebres también en los umbrales de andenes y de la vía sur. Refina los cambios continuos por bisección y devuelve el primer entero con la nueva ganadora para los parámetros discretos. `puntos` admite de 2 a 1.001, con 81 por defecto. El rango de un entero empieza y acaba en valores admitidos y su curva puede repetir valores al redondear la malla. Con E1 y valores base, D gana en todo el rango de `vot`. El quiebre de 7,3 del ejemplo del contrato es ilustrativo.
- `afecta` combina la variación observada del costo con los parámetros leídos por SimPy en las tres políticas y las ramas de bloqueo. `afecta: null` cubre un caso sin categoría en el contrato, cuando el supuesto deja fijo el costo de las siete configuraciones y queda fuera de la operación. `capex_d3`, `opex_d3` y `andenes_d3` se usan en la variante analítica D-3. `financiamiento_via_sur` se usa en el disparador T3. Todos los parámetros del catálogo se usan en algún modelo.
- La instantánea incluye `comparar` de E1 a E6 y `sensibilidad` de E1 con los parámetros base. Ambas secciones conservan la precisión de la API para mantener los rangos y quiebres.

## Integración con la interfaz

- `catalogo` agrega `reserva` en las configuraciones y metadatos de evidencia a las capas de datos. `simular` devuelve también `entrada.despacho_configurado`, útil para E6. `kpis.andenes_disponibles` indica los puestos habilitados en esa jornada y vale cero para DEP en E5. Los tres parámetros D-3 afectan el comparador analítico `kpis.variante_d3`.
- Cada vehículo expone `ruta_bus`, `terminal_programada`, `hora_asignada_inicial`, `tramos_calle`, `tramos_garaje`, `estado_dato`, `politica` y `reprogramado_bloqueo`. `inicio_retencion_anden` se puede usar para marcar el comienzo de la retención incluso si el estado final es `cancelado`. `tramos_calle[].inicia_fila_frontal` indica cuándo avanzó a los tres puestos del frente. Los eventos adicionales son `cancelacion`, `a_reserva` y `salida_reprogramada`.
- `simular` agrega a los KPI analíticos el OPEX anual, los andenes faltantes, las medidas territoriales p80, porcentaje que pierde cualquier distancia, porcentaje a menos de 3 km, y cambio medio. A la operación de bloqueo agrega `salidas_canceladas` y `bus_min_calle_otros_corredores`.
- `transicion` agrega `anio_confirmacion` de T1 y los indicadores anuales de espera, turnos sin asignar y financiamiento. El año de cruce de T1 se devuelve aunque exceda el rango de las series. `verificar` agrega `rapido` y `node`, con el texto y código de salida de la comprobación de Node.js cuando se ejecuta.
- Los parámetros se validan en `[bajo/2, alto×2]`. Proporciones, asientos y andenes conservan sus límites físicos, y `andenes` tiene prioridad si también se indica el mismo valor en `parametros`. El Monte Carlo del endpoint compara solo las configuraciones solicitadas con distribución triangular y un reparto interprovincial variable. El 2,8 % del documento se verifica con las 8.492 configuraciones originales, incluida la distribución uniforme de Ravelo usada en el trabajo.
- La instantánea redondea los resultados a un decimal. Conserva los parámetros de entrada, el catálogo, la verificación y los factores de transición con su precisión para mantener los rangos, las tolerancias y el umbral del 135 %. El contrato se conserva y estos campos son adicionales.

## Validación en este entorno

El sandbox rechazó la creación del socket de escucha con `PermissionError: [Errno 1] Operation not permitted`. Los siete intentos con `urllib` en 127.0.0.1:8765 devolvieron el mismo error. Se compararon las funciones directamente y se ejercitaron las rutas, respuestas JSON UTF-8, CORS y errores 400 con el manejador HTTP en memoria.

La verificación completa pasa 1.064 comprobaciones, incluidas las 486 de los nueve corredores de viaje completo presentes en los archivos actuales. Node.js comparó estos 486 valores con diferencia máxima 0. La verificación rápida pasa 193 comprobaciones. Las 21 pruebas previas a la simulación de procesos cubren los nueve endpoints originales y los casos de propagación, reasignación, horarios por llenado, cierre de la departamental y quiebres de sensibilidad.

Mediciones locales de una ejecución aislada con parámetros base. Los tiempos HTTP en caché miden la recuperación del JSON serializado en memoria, sin la red.

| Operación | Tiempo observado |
|---|---:|
| Simular A0, día normal, 200 réplicas | 0,72–0,75 s |
| Simular D, día normal, 200 réplicas con referencia A0 | 1,23–1,27 s |
| Simular D, Todos Santos, 200 réplicas con referencia A0 | 2,03–2,12 s |
| Simular D, bloqueo sur, 200 réplicas con referencia A0 | 1,53–1,58 s |
| Monte Carlo, 1.000 muestras y siete configuraciones | 5,6–5,9 ms |
| Comparar E1, siete configuraciones | 2,0 ms inicial y 0,84 ms de mediana después |
| Sensibilidad E1, 57 parámetros y 81 puntos | 87,6 ms inicial y 48,5 ms de mediana después |
| Transición hasta 2050 | 0,26–0,46 s |
| Mapa y catálogo, JSON serializado en caché | < 1 ms por respuesta |
| Verificación rápida inicial | 53 ms |
| Verificación completa inicial, incluyendo Node.js | 50–59 s |
| Mayor tiempo entre las 44 simulaciones de la instantánea final, 200 réplicas | 2,28 s |

En la simulación del día completo con 200 réplicas, A0 y A1 arrojan 78,3 y 0,2 bus-min fuera de andén. Los 75,3 y 0,3 del documento se reproducen en la verificación histórica, con las 500 réplicas originales de buses interdepartamentales. Los resultados de bloqueo durante el día son proyecciones del simulador. En el ejemplo RN5 sur de 19:00 a 22:00, A0 acumula 1.444,5 bus-min retenidos en andén y 557,9 bus-min de espera en los corredores con salidas abiertas. D registra 20 salidas desde la reserva y una reducción de 335,1 a 112,5 en el máximo de pasajeros varados en simultáneo.

## Procesos

`GET /api/procesos` lee los siete BPMN 2.0 publicados. Conserva los identificadores, coordenadas, tamaños, carriles, textos, etiquetas, aristas y puntos de paso del XML. Algunos elementos tienen coordenadas negativas. El campo adicional `diagrama.origen` indica el mínimo del dibujo para que se pueda encuadrar sin desplazar sus coordenadas. Un pool sin carriles en el XML se entrega con `carriles: []` y sus nodos llevan `carril: null`.

`POST /api/procesos/simular` corre la jornada completa en SimPy. Cada réplica usa la semilla indicada más el índice, con secuencias de sorteos separadas por tarea y decisión. Hoy y propuesta comparten la demanda de cada réplica y el mismo cuantil para las duraciones que representan la misma actividad. Saltar un nodo deja intactos los sorteos de las otras actividades. Una duración triangular de moda `valor` usa los límites `valor × bajo/base` y `valor × alto/base`. Si ambos coinciden se usa el tiempo fijo. Los relojes y las compuertas aparecen como instantes en la traza. Sus intervalos previos cuentan como espera en los indicadores cuando pertenecen al ciclo. Las trazas de venta y despacho seleccionan los mismos identificadores de caso en ambos lados a partir de su llegada en el proceso de hoy, entre las 18:00 y las 23:00. Si esa ventana queda vacía se usa la jornada disponible. La muestra conserva los pasos completos y puede terminar después de la ventana.

Los indicadores usan el día completo. Los percentiles de ciclo promedian el percentil de cada jornada y los intervalos de 95 % estiman la media entre réplicas. `casos_dia` por tarea cuenta ejecuciones, incluidas las vueltas al mismo nodo. La utilización divide los minutos ocupados por los puestos-minuto disponibles en la jornada simulada y el pico usa la hora de reloj más ocupada. Para grupos de ventanillas o personal por bus, la utilización agrega todos los puestos y la cola máxima corresponde al puesto o cola compartida más cargada. Cada espera de recurso se suma al tiempo de espera. El porcentaje de valor divide sus minutos medios por el ciclo medio.

### Venta y embarque · P10 y P21

- Se reutiliza el horario interdepartamental, sus salidas adicionales y los factores por evento y año. Hoy y propuesta comparten los sorteos de carga por asiento, compra anticipada, anticipación triangular (`llegada_pax_id`) y cuantil de consulta. En ambos procesos t1 empieza antes de entrar a la terminal y termina al llegar. El ciclo va desde el inicio de t1 hasta que el pasajero embarca. El traslado urbano queda fuera del ciclo.
- La hora de llegada es `hora de salida − anticipación sorteada − margen`. El margen es cero con compra anticipada. En P10, quien compra en la terminal añade `pr_margen_compra_hoy` (20 min de base) para recorrer, conseguir asiento y pagar la tasa. En P21, quien aún debe pagar o confirmar añade `pr_margen_compra_prop` (5 min de base). Con la salida, el asiento y el andén conocidos, se modela un margen menor. Ambos márgenes son supuestos pendientes de medir con la matriz del Anexo A.
- Una ventanilla por empresa atiende a un pasajero a la vez, como en el estudio de Popayán de Narváez-Gómez, Ordoñez-Luna y Paz-Ruiz (2018). Las salidas sin empresa publicada comparten una ventanilla provisional por destino. La venta usa una moda de 1,5 min con el registro del pasajero incluido. El cobro en efectivo con comprobante usa 0,25 min, a partir de la referencia de Putranto (2010). El ayudante atiende a un pasajero a la vez por bus.
- En P10, el factor de demanda del evento `f` eleva la probabilidad original `p` de encontrar agotada la salida a `1 − (1 − p)^f`. Se modela una vuelta de búsqueda con un segundo sorteo de recorrido. El asiento ya asignado en la demanda común representa la alternativa encontrada. En P21 se consulta esa oferta directamente y la probabilidad residual es cero.
- Las compras anticipadas completan los hitos de venta y planilla sin atenderse de nuevo. El XML de P10 exige esos pasos para llegar a la tasa. En P21, el mensaje de la empresa confirma el registro previo o la nueva venta. La plataforma actualiza los datos y emite el llamado con la hora anunciada, o al recibir una venta posterior al llamado. La propuesta omite el cobro separado de la tasa en el recorrido BPMN. Los costos de caso miden el trabajo y el tiempo, sin contabilizar cobros tarifarios.
- El llamado se ubica a la hora programada menos `embarque_min`. Ante una cola que sobrepasa la hora programada, se completa el embarque del pasajero en su cohorte y se registra `embarques_despues_de_hora`. Esta vista deja fija la programación usada para comparar los dos procesos y mide la demora del pasajero. El modelo de despacho calcula la salida del bus por separado.
- En E1 base con semilla 11 y 10 réplicas, P10 registra 308,2 embarques tardíos por día (24,2 %) y 5,23 min de espera media en sala. La prueba del umbral del 10 % queda como fallo esperado. Al llamado, 18 min antes de la salida, todos los que embarcan tarde aún tienen pendiente terminar el pago de la tasa. De esos casos, 214,1 por día hacen cola en la ventanilla de venta. Tras la tasa todavía deben ubicar el bus y embarcar con su equipaje. P21 registra 45,6 embarques tardíos por día (3,6 %).
- **P10.** Valor en vender, buscar y embarcar según el nodo combinado, y cargar equipaje. Control en planilla, tasa y llamado de viva voz. Espera en averiguar, recorrer ventanillas, elegir otra salida y permanecer en sala.
- **P21.** Valor en consultar información útil, elegir y comprar, vender con el sistema propio, avisar y caminar al andén y embarcar. Control en el registro digital. Espera en recibir el llamado. La caminata se cuenta como valor y solo el embarque utiliza al ayudante. Los pools de la empresa y la plataforma se animan mediante los mensajes del XML.

### Recepción y despacho · P11 y P20

- Se usan los buses interdepartamentales de la programación de `operacion.py`, con la permanencia triangular de llegada y el mismo sorteo de carga y embarque en ambos lados. P11 solicita un andén al llegar. Los buses que esperan avanzan a los puestos frontales según disponibilidad. Solo los que logran entrar a un puesto frontal en la punta pueden embarcar allí con `pr_p_excepcional`. El control de andén atiende en una misma cola la asignación y la autorización. Otro puesto realiza la revisión por muestreo. El XML de P11 pasa siempre por el nodo de revisión. En las salidas fuera de la muestra ese paso se cruza en el acto. La probabilidad de documentos incorrectos es condicional a la revisión.
- P20 usa los turnos de A1 y su llamado coordinado. El andén alterno se elige entre los puestos libres ante una incidencia simulada. Si queda un solo puesto, ese es el que puede tomar el chofer. El despacho cronometra desde el llamado. Confirmar las salidas, armar turnos y publicarlos son hitos administrativos previos que aparecen instantáneos al inicio de la traza. El terminal de destino recibe la hora estimada y devuelve una confirmación inmediata. Al carecer de una jornada simulada en destino, se usa la rama con posición libre. El reloj del despacho termina al salir y los mensajes posteriores conservan ese mismo minuto.
- **P11.** Valor en llegar, estacionar, embarcar y salir. El nodo combinado de embarque y llenado de papeles se atribuye al embarque porque el BPMN agrupa las dos actividades. Control en asignar andén, revisar, corregir y autorizar y anotar. Espera en el frente o fuera de la fila y hasta la franja de salida.
- **P20.** Valor en publicar, ingresar al andén, embarcar, salir y avisar el andén de destino. Control en confirmar, asignar turnos, llamar, reasignar, autorizar, registrar y cotejar o confirmar la posición en destino. Espera en el reloj de llamado y en la cola al entrar.
- Coherencia en E1 con semilla 11. P11 da **84,0 bus-min** y P20 **0,19 bus-min** fuera de andén con 50 réplicas. El modelo del día da **78,3 bus-min** en A0 y **0,2** en A1 con 200. La prueba acepta 15 y 1 bus-min de diferencia, respectivamente. P11 incorpora control, maniobra y corrección dentro del turno y admite embarque al frente. El modelo de operación con el que se compara incluye todo el día y los buses interprovinciales. P11 registra 23,16 salidas con más de 5 min de atraso y 5,49 min de atraso medio, frente a 0,10 y 0,91 min en P20. El atraso se mide respecto a la publicación original y su media incluye las salidas puntuales.

### Salida interprovincial · P12 y P22

- `interprovincial.planificar` usa `horario_operador` y `rol_compartido` con los mismos viajeros originales, incluidos los pendientes hasta el servicio del día siguiente. Quien conoce el horario puede cambiar su llegada efectiva: es el efecto del horario publicado. La consulta y el pago se simulan sobre esa planificación. Hoy se pregunta y se paga al voceador del bus en su turno de carga. El bus vuelve a vocear después del reloj triangular `pr_espera_voceo` hasta su hora o hasta llenarse. Con el rol, cada tipo de servicio carga en su andén, el bus puede salir lleno y el siguiente espera que se libere el puesto.
- `espera_pasajero_min` compara el horario con las llegadas del plan para reproducir la métrica del documento. La duración del ciclo, en cambio, incluye la cola, los pagos o la consulta y cualquier demora efectiva al completar la carga. A parámetros base y 50 réplicas, el plan da **34,85 → 31,36 min** y **48 → 28 salidas**. La ocupación observada es **29,5 → 50,8 %**, con 30 % como supuesto de partida y 50 % como meta. El documento publica 34,8 → 31,3 min, con 51,4 % en su ensayo histórico de rol.
- **P12.** Valor en llegar, pagar y salir. Control en el voceo, que anuncia y ordena la demanda. Espera en preguntar, aguardar en el bus y esperar antes del siguiente voceo.
- **P22.** Valor en publicar el horario, cargar y salir. Control en consolidar, proponer, aprobar y registrar. Espera en los relojes de turno y de la hora publicada. P22 tiene un único pool de coordinación y operador. La consulta del viajero se simula y cuenta como valor en sus KPI, mientras la traza de ese lado dibuja solo los buses sobre los nodos de ese pool.

### Contingencias · Sin protocolo y P23

- E1 con bloqueo RN5 sur de 19:00 a 22:00, E5 con el complejo indisponible durante la jornada de 05:00 a 24:00, o E2 desde las 16:00 hasta las 24:00. Se infiere el evento al omitirlo. Un evento explícito incompatible devuelve 400. El proceso de hoy reúne las respuestas en paralelo de las empresas identificadas que cubren las salidas afectadas. La media de sus tiempos de reacción se muestra como `tiempo_respuesta_min`. En P23 se mide el tiempo hasta reasignar y avisar. El ciclo del caso incluye la operación hasta que termina el escenario y el cierre formal en P23.
- **Hoy.** La reacción es espera para el sistema y tiempo ocupado para cada empresa. La continuidad del servicio hasta el final del escenario cuenta como valor. Este lado tiene `diagrama: null` y una traza vacía.
- **P23.** Valor en operar desde la instalación asignada durante la contingencia. Control en evaluar, reprogramar, abrir Caza y Pesca o los andenes adicionales, avisar y cerrar. El aviso se automatiza. La compuerta usa el escenario elegido en el pedido.
- `impacto_operacion` reutiliza la simulación de 200 réplicas de D y su referencia A0, con caché por escenario, semilla, año, crecimiento y supuestos de operación. El exportador reutiliza las mismas jornadas de la instantánea. El efecto de cambiar los tiempos de respuesta se refleja en el proceso y en el costo de personal. El impacto urbano depende de los supuestos de la jornada operativa.

### Costos y alcance

- **Personal.** Minutos de trabajo ocupado × `pr_costo_hora_personal / 60`. En venta se contabilizan ventanilla, planilla, tasa y ayudante, según el proceso. En despacho se contabilizan embarque, documentos, control y autorización. En interprovincial se contabiliza el cobro individual. En contingencias se suma la reacción de las empresas o el trabajo de evaluación, habilitación o reprogramación y cierre en la propuesta. Los tiempos automáticos tienen costo de personal cero.
- **Personas.** Minutos del ciclo del pasajero × `vot / 60`. En el despacho se cuenta desde que termina el embarque hasta que el bus sale, multiplicando por la carga del bus. En contingencias se aproxima el total de minutos-pasajero varados como `pasajeros_varados_max × duración del escenario / 2`, suponiendo que se acumulan y se dispersan durante el evento. E5 y E2 pueden tener calle y buses afectados sin registrar varados en este indicador, que proviene del bloqueo vial.
- **Vehículo.** Minutos al ralentí × `consumo_ralenti × diesel / 60`. En despacho se atribuye a la espera para poder iniciar el servicio de andén o del puesto de embarque excepcional. En interprovincial se supone ralentí desde el comienzo del turno de carga hasta la partida y se reparte entre los viajeros. Para contingencias se suman los bus-minutos en calle y los retenidos en andén del motor. Cancelaciones y buses retenidos se muestran como indicadores físicos. Su efecto monetario entra por las horas de espera y combustible, sin penalidad adicional por conteo.
- El costo diario suma los casos del día y el anual repite la jornada 365 veces en venta, despacho e interprovincial. Para contingencias el anual supone una ocurrencia al año. Estos costos pertenecen al proceso y dejan intacto el cálculo de costo social. En sensibilidad los supuestos de procesos aparecen con `afecta: "procesos"`, curva nula y efectos cero, al final del orden de impacto.
- Se ejecutan por defecto 10 réplicas en venta y 50 en los demás pares. El número se puede editar en el pedido. La carga individual y las colas por empresa hacen que 50 réplicas de venta superen el objetivo de 3 s en este entorno. La instantánea guarda el catálogo BPMN y las seis simulaciones base con semilla 11, a la precisión de la API.

Medición aislada con E1, valores base y semilla 11. El GET se midió con el manejador HTTP en memoria. Para contingencias se midió el primer cálculo de la jornada urbana y también las peticiones que recuperan sus indicadores desde caché.

| Operación | Tiempo |
|---|---:|
| GET de procesos en caché, mediana de 15 peticiones | 0,73 ms |
| Venta, 10 réplicas | 1,21–1,61 s por API directa, 1,26–1,95 s por HTTP en memoria |
| Venta, 50 réplicas | 5,57 s |
| Despacho, 50 réplicas | 0,36 s |
| Interprovincial, 50 réplicas | 1,71 s |
| Contingencias, 50 réplicas, cálculo inicial | 1,09–1,47 s |
| Contingencias, 50 réplicas, impacto urbano en caché | 43–57 ms |

La instantánea regenerada ocupa 6.489.029 bytes. El exportador actualizó la simulación de venta, las cuatro fichas de venta en el catálogo y sensibilidad, los parámetros base de las seis entradas de procesos y los metadatos de ejecución. La suite ejecutó 33 pruebas con un fallo esperado y la verificación completa dio 1.064 de 1.064 comprobaciones.
