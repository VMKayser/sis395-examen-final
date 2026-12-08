# Anexos

## Anexo A. Protocolo de validación en campo

El caso propone una matriz para el levantamiento de información (Anexo A del enunciado). Aquí se completa con lo que hay que observar para validar los procesos AS-IS y calibrar los modelos. Se recomienda hacerlo en la fase F0, en **dos visitas**: un día normal de 15:00 a 22:00 y un viernes o domingo de temporada.

Tabla: #campo Matriz de levantamiento de información aplicada al caso

| Proceso observado | Ubicación | Tipo de servicio | Qué medir o registrar | Método | Supuesto del modelo que calibra |
|---|---|---|---|---|---|
| Recepción y despacho de buses | Departamental, andenes y Av. Ostria Gutiérrez | Interdepartamental | Hora de llegada al andén y hora de salida de cada bus; buses en los tres puestos frontales y fuera de ellos cada 10 min, embarques excepcionales y motivo | Conteo con planilla y cronómetro; fotos con hora | Permanencia en el andén (25-40-60 min); demanda de la punta |
| Salidas reales | Departamental | Interdepartamental | Lista completa de salidas por empresa (no solo las que se venden en línea) | Fotografiar las pizarras de cada ventanilla | Factor de salidas (1 a 1,6) |
| Ocupación | Departamental e interprovincial | Ambos | Pasajeros a bordo en 30 salidas al azar | Conteo al cerrar la puerta | Ocupación (40-60-85 % y 20-30-50 %) |
| Andenes | Interprovincial y Caza y Pesca | Ambos | Número de andenes aptos para buses de 12 m | Observación y plano | Andenes (8 y 12, supuestos) |
| Venta y embarque | Ventanillas | Interdepartamental | Pasos, documentos, sistema que usa cada empresa, tiempo de atención | Observación de 20 ventas; entrevista a 5 ventanilleros | Proceso AS-IS 10; inventario de sistemas |
| Salida interprovincial | Interprovincial | Interprovincial | Destinos, operadores por destino, horarios y espera de los pasajeros | Entrevista a voceadores y 30 pasajeros | Simulación interprovincial |
| Transbordos | Entre ambas terminales | Transversal | Pasajeros que llegan de provincia y siguen a otro departamento | Encuesta de 50 pasajeros | Transbordo del 10 % |
| Paradas informales | Tarabuco, Potolo, carretera a Cochabamba | Interprovincial | Salidas, vehículos, ocupación de la vía | Observación de 1 hora | Alcance del sistema |
| Administración | Ambas terminales | Transversal | Quién administra, tasa de uso, personal, contratos | Entrevista y documentos | Propiedad (dato contradictorio) |

**Evidencia y ética.** Cada registro debe llevar la fecha, la hora, el tipo de actor consultado y el método. Las entrevistas son anónimas y se pide consentimiento verbal. Las fotos no deben mostrar rostros.

## Anexo B. Parámetros del modelo de eficiencia

De los 42 parámetros, 4 están verificados, 1 está reportado, 5 son estimados y 32 son supuestos. Todos los supuestos tienen rango y entran juntos al Monte Carlo.

Tabla: #parametros Parámetros del modelo de máxima eficiencia, con su estado y su fuente

| Parámetro | Base | Bajo | Alto | Unidad | Estado | Fuente o razón |
|---|---:|---:|---:|---|---|---|
| Factor sobre las 53 salidas listadas | 1,0 | 1,0 | 1,6 | x | supuesto | Las 53 salidas listadas en línea son cota inferior (no todas las empresas venden en línea) |
| Asientos por bus | 40 | 36 | 46 | asientos/bus | estimado | Buses cama/semicama 36-44; normales hasta 51 (Correo del Sur 2023) |
| Ocupación interdepartamental | 0,6 | 0,4 | 0,85 | fracción | supuesto | Sin dato publicado; demanda baja en 2026 (Correo del Sur 21-06-2026) |
| Salidas interprovinciales | 48 | 30 | 80 | salidas/día | supuesto | 24 operadores en la terminal interprovincial (Correo del Sur 2019) x ~2 salidas |
| Ocupación interprovincial | 0,3 | 0,2 | 0,5 | fracción | estimado | 'Apenas el 30 % de la oferta' (Correo del Sur 25-08-2023) |
| Parte de La Paz que sale por Ravelo | 0,5 | 0,0 | 1,0 | fracción | supuesto | La Paz: vía Potosí (12 h) o vía Ravelo (10 h) según Tickets Bolivia |
| Valor del tiempo | 18,75 | 9,4 | 28,1 | Bs/h | verificado | Salario mínimo Bs 3.300/mes (DS 5516, 2026) / 176 h |
| Pasaje de micro | 4,0 | 4,0 | 4,5 | Bs | verificado | Tarifa municipal adulto Bs 4; sindicatos cobran Bs 4,50 (Correo del Sur oct-2026) |
| Velocidad del micro | 14 | 10 | 18 | km/h | supuesto | Velocidad comercial de micro en Sucre |
| Caminata + espera del micro | 10 | 6 | 15 | min | supuesto | Caminata + espera del micro |
| Desvío de las líneas de micro | 1,2 | 1,1 | 1,4 | x | supuesto | Las líneas de micro no siguen la ruta más corta |
| Precio del diésel | 17,95 | 17,95 | 19,5 | Bs/L | verificado | DS 5716 (18-09-2026); puede ajustarse con el mercado |
| Consumo urbano del bus | 0,4 | 0,3 | 0,5 | L/km | supuesto | Bus interdepartamental en tráfico urbano |
| Otros costos del bus | 1,5 | 1,3 | 1,8 | x combustible | supuesto | Mantenimiento, llantas y tiempo de chofer sobre el costo de combustible |
| Externalidad urbana | 6,0 | 2,0 | 15,0 | Bs/bus-km | supuesto | Congestión, emisiones y desgaste vial urbano por bus-km |
| Transbordo interprov. → interdep. | 0,1 | 0,03 | 0,2 | fracción | supuesto | Pasajeros interprovinciales que siguen viaje interdepartamental |
| Transbordo interdep. → interdep. | 0,03 | 0,01 | 0,06 | fracción | supuesto | Pasajeros interdepartamentales que cambian de bus en Sucre |
| Penalidad de transbordo sin sistema | 20 | 10 | 30 | min | supuesto | Molestia de cambiar de terminal con equipaje (sin sistema integrado) |
| Penalidad de transbordo con sistema | 10 | 5 | 15 | min | supuesto | Idem con información y conexión integradas |
| Accesos de Caza y Pesca | 44,0 M | 30,0 M | 56,0 M | Bs | estimado | Accesos internos Bs 33-56 M (Alcaldía 2023-2026; diputada Calderón: Bs 44 M) |
| Equipamiento de Caza y Pesca | 3,8 M | 3,5 M | 4,5 M | Bs | verificado | Módulo de equipamiento sin licitar (Gobernación, abr-2026) |
| Vía directa al sur | 100,0 M | 80,0 M | 140,0 M | Bs | estimado | Avenida La Calancha ~Bs 100 M (diputada); vía hacia Potosí Bs 140 M (alcaldesa) |
| Factor de la vía directa | 1,3 | 1,2 | 1,5 | x recta | supuesto | Recorrido por la vía directa = recta x factor |
| Tasa social de descuento | 0,06 | 0,04 | 0,1 | anual | supuesto | Tasa social de descuento |
| Operación de Caza y Pesca | 6.000 | 3.000 | 12.000 | Bs/día | supuesto | ~1,3 % anual de Bs 174 M (mantenimiento, servicios, personal) |
| Caza y Pesca sin uso | 1.500 | 500 | 3.000 | Bs/día | supuesto | Vigilancia y deterioro si la obra queda sin uso |
| Operación de la departamental | 3.000 | 1.500 | 6.000 | Bs/día | supuesto | Operación de la terminal actual |
| Operación de la interprovincial | 1.000 | 500 | 2.000 | Bs/día | supuesto | Operación de la terminal interprovincial |
| Terminal en el D-3 | 50,0 M | 50,0 M | 120,0 M | Bs | estimado | Propuesta Zambrana Bs 50 M, sin estudio (Correo del Sur 15-04-2026) |
| Operación de la terminal D-3 | 4.000 | 2.500 | 8.000 | Bs/día | supuesto | Terminal nueva mediana |
| Andenes de la departamental | 12 | 12 | 12 | andenes | reportado | Dato de operación aportado para el caso |
| Andenes de la interprovincial | 8 | 5 | 12 | andenes | supuesto | Lote de 0,33 ha (OSM) |
| Andenes de Caza y Pesca | 12 | 10 | 20 | andenes | supuesto | Sin dato oficial; un estudio universitario plantea 12 |
| Andenes del D-3 | 12 | 10 | 16 | andenes | supuesto | Igual a la nueva |
| Permanencia en andén (interdep.) | 40 | 25 | 60 | min | supuesto | Bus en andén antes de salir (embarque y equipaje) |
| Permanencia en andén (interprov.) | 60 | 30 | 90 | min | supuesto | Bus interprovincial espera llenar |
| Salidas interprov. en la punta | 0,15 | 0,1 | 0,25 | fracción | supuesto | Salidas interprovinciales en la hora punta |
| Coincidencia de puntas | 0,5 | 0,2 | 1,0 | fracción | supuesto | Coincidencia de la punta interprovincial con la nocturna |
| Reducción de la punta por despacho | 0,75 | 0,6 | 0,9 | x | supuesto | Turnos de andén aplanan la punta (validado con simular_andenes.py) |
| Plataforma (5 años) | 1,2 M | 0,6 M | 2,5 M | Bs | supuesto | Software de despacho + pantallas + integración (5 años) |
| Operación de la plataforma | 400 | 200 | 800 | Bs/día | supuesto | Operación y soporte del sistema |
| Penalidad por andén faltante | 3.000 | 1.000 | 8.000 | Bs/día por andén faltante | supuesto | Costo equivalente por falta de capacidad oficial de embarque en la punta |

## Anexo C. Reproducibilidad

Todo el análisis se puede volver a correr. Los comandos se ejecutan desde la carpeta `examen_final/`, con el entorno de Python del proyecto (`.venv`: NumPy, SimPy, Matplotlib, lxml, websockets, markdown-it-py):

```
cd modelo
../.venv/bin/python redes.py ../datos/osm_calles.json distancias.json   # distancias en la red de calles (OSM)
../.venv/bin/python optimizar.py        # búsqueda exhaustiva + Monte Carlo (unos 2 min)
../.venv/bin/python simular_andenes.py  # andenes en la punta (SimPy)
../.venv/bin/python umbrales.py         # qué haría falta para que convenga Caza y Pesca
../.venv/bin/python calibracion.py      # óptimo con la demanda de la ATT
../.venv/bin/python estres.py           # escenarios de estrés E1 a E6
../.venv/bin/python interprovincial.py  # rol interprovincial compartido
../.venv/bin/python demanda.py          # demanda futura y saturación
../.venv/bin/python territorial.py      # ganadores y perdedores por zona
../.venv/bin/python capex_opex.py       # presupuesto
../.venv/bin/python multicriterio.py    # AHP y sensibilidad
../.venv/bin/python graficos.py && ../.venv/bin/python graficos2.py && ../.venv/bin/python mapa_sistema.py
cd ../trabajo_final
../.venv/bin/python procesos/generar_procesos.py     # BPMN 2.0 (valida contra el XSD de la OMG)
../.venv/bin/python diagramas/hacer_diagramas.py     # diagramas del documento
../.venv/bin/python gtfs/generar_gtfs.py             # feed GTFS
../.venv/bin/python documento/generar_documento.py   # este PDF
```

Tabla: #archivos Archivos entregados

| Carpeta | Contenido |
|---|---|
| `datos/` | Salidas interdepartamentales (CSV) y red de calles de OSM |
| `modelo/` | Modelos en Python; `resultados/` guarda sus salidas en JSON |
| `figuras/` | Todas las figuras del documento |
| `trabajo_final/procesos/` | 7 diagramas BPMN 2.0 (`.bpmn`) y sus vistas previas |
| `trabajo_final/gtfs/` | Feed GTFS prototipo |
| `trabajo_final/gemelo/` | Gemelo digital (página interactiva) |
| `trabajo_final/documento/` | Fuente de este documento (Markdown) y el generador del PDF |

## Anexo D. Gemelo digital y datos abiertos

**Gemelo digital.** El archivo `trabajo_final/gemelo/index.html` funciona sin conexión. Compara 12 andenes en la departamental con los 20 previstos del complejo. Distingue los tres puestos de espera, muestra el acceso por zona y permite ajustar los supuestos en las 8.492 configuraciones. Con los parámetros base, la propuesta cuesta Bs 96.607 por día.

**Feed GTFS.** El prototipo incluye 53 viajes, 10 rutas y 11 paradas. Por viaje registra origen y destino, con coordenadas y duraciones aproximadas. Las paradas intermedias se incorporan cuando el operador confirma su orden, horarios y permisos de embarque o desembarque.

## Anexo E. Red de destinos, viaje completo y capacidad de Caza y Pesca

Este anexo se agregó para la defensa. Responde tres preguntas que el cuerpo del trabajo dejaba abiertas: por qué estudiar unos corredores y no otros, si la mejora de Sucre se sostiene en la ciudad de destino y si una terminal de Caza y Pesca más grande cambiaría la conclusión. Los números salen de `modelo/red_destinos.py`, `modelo/viaje_completo.py`, `modelo/sensibilidad_csv.py` y `modelo/caza_y_pesca.py`, con los horarios por empresa publicados por Tickets Bolivia (consulta del 02-12-2026).

**Elección de corredores por mecanismo.** Se revisaron las diez rutas del CSV y se eligió, para cada mecanismo, la ruta donde es más fuerte.

| Mecanismo | Corredor | Dato |
|---|---|---|
| Peso en la punta de Sucre | La Paz | 6 de los 17 buses del pico de las 19:20 |
| Llegadas juntas en destino | La Paz | 4 buses de Sucre en 30 min, entre las 06:00 y las 07:00 |
| Rotación del vehículo (prueba de sensibilidad) | Potosí | Llega a las 11:00; las vueltas publicadas de las mismas empresas salen a las 12:30 y a las 13:00. Que sea el mismo bus no está verificado: hay que seguir la matrícula |
| Llegada de madrugada | Tupiza | 3 de 4 buses llegan antes de las 05:00 |
| Medición en las dos puntas | Rutas con RutaStar | Registra despacho y recepción en varias rutas del país |

Oruro no tiene ningún bus en el pico de Sucre, porque sus salidas son a las 21:00 y 21:30. Por eso deja de ser un caso de estudio.

**La punta de Sucre se decide en el destino.** En los 34 servicios nocturnos, cada hora más de viaje adelanta la salida unos 32 minutos (pendiente −0,53; R² = 0,59). 31 de los 34 llegan entre las 04:00 y las 07:00. Mover una salida en Sucre mueve una llegada en otra ciudad.

**El despacho visto desde el destino.** El algoritmo de turnos prueba primero adelantar la salida ante un empate (`simular_andenes.py`, línea 40). Se sospechaba que eso hacía llegar buses de madrugada, y resultó falso. En el escenario E3, con la propuesta, corre unas 28 salidas por noche, casi todas hacia más tarde y con un promedio de unos 21 minutos. Esos minutos caen sobre todo en La Paz, Villazón y Oruro, de modo que el acuerdo de turnos debe incluir a la terminal de destino. El proceso 20 TO-BE ya lo incluye.

**Las salidas repetidas del CSV.** Contrastadas con los horarios por empresa, la mayoría de las horas repetidas corresponden a empresas distintas; solo Tupiza 19:30 parece un duplicado. Contando una salida por empresa quedan 49 salidas y un pico de 15 buses para 12 andenes. El ahorro anual baja de Bs 5,6 M a Bs 3,5 M. La recomendación general se mantiene (complejo noreste con despacho y Caza y Pesca como reserva), pero cambia la asignación exacta: con 49 salidas, el óptimo lleva La Paz a la interprovincial, donde el escenario base llevaba el corredor norte.

**El viaje completo en nueve corredores.** Se simularon 2.000 noches por política en los nueve corredores con horario publicado, con las mismas reglas para todos. En temporada alta, la coordinación entre terminales baja la espera fuera de andén en destino entre 65 y 81 % en los ocho corredores nocturnos; en Sucre–La Paz, de 964 a 244 bus-minutos por noche. Esa mejora la produce habilitar capacidad en destino: con cero andenes prestables, la coordinación da lo mismo que el despacho solo en Sucre (978 bus-minutos en La Paz). El aviso es lo que permite habilitarla a tiempo. En Potosí, donde no se supusieron andenes prestables, la espera sube un 23 %. La capacidad de las terminales de destino es un supuesto: la prensa no publica el número de andenes de La Paz, Santa Cruz, Oruro, Potosí ni Tarija, y en Uyuni los buses llegan a la calle, hasta 300 por día (Mendoza Silva, 2023).

**¿Y si Caza y Pesca fuera mucho más grande?** No hay cifra oficial de sus andenes; la prensa informa un lote de 7 ha, cinco módulos, una inversión de Bs 150 M y la falta de accesos externos, agua, alcantarillado y electricidad. Por eso se le dieron 12, 20, 30, 40, 60 y andenes ilimitados.

| Andenes de Caza y Pesca | Todo el interdepartamental allá (B1), Bs/día | Continuidad con despacho (A1), Bs/día | Diferencia |
|---|---:|---:|---:|
| 12 | 128.198 | 99.922 | +28.276 |
| 20 a ilimitados | 125.948 | 99.922 | +26.026 |

Con andenes ilimitados, la diferencia se explica por el viaje extra de los pasajeros (Bs 12.278 por día) y por los accesos y la operación de la terminal (Bs 12.918 por día). En Monte Carlo, la configuración óptima usa Caza y Pesca en el 3,9 % de 1.000 corridas. Su tamaño empieza a pagar como sede permanente cuando las salidas nocturnas sean 2,2 veces las actuales: hacia 2053 si la demanda crece un 3 % al año y hacia 2100 si crece como la población. Hasta entonces, su lugar es la reserva para temporada alta y contingencias (proceso 23 TO-BE).

