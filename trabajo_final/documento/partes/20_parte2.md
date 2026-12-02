# PARTE II. Procesos de transporte actuales

Esta parte describe cómo se presta hoy el servicio. Corresponde al **entregable 2 (inventario y modelos AS-IS)**. El caso pide distinguir los procesos **observados** de los **supuestos**. Como el trabajo se hizo con fuentes secundarias, cada proceso indica qué parte tiene respaldo documental y qué parte debe confirmarse en campo con el protocolo del Anexo A.

## 4. Inventario y comparación de procesos

### 4.1 Inventario de los doce macroprocesos

Tabla: #inventario Inventario de macroprocesos del sistema actual

| Macroproceso | Cómo funciona hoy | Responsable | Apoyo de información | Punto crítico | Evidencia |
|---|---|---|---|---|---|
| 1. Planificación del servicio | Cada empresa define sus horarios dentro de la ruta autorizada; no hay coordinación entre empresas ni con la terminal | Empresas; ATT autoriza rutas | Resoluciones de la ATT; nada compartido | Salidas concentradas de 19:00 a 21:00 | Horarios en línea (verificado); coordinación (supuesto) |
| 2. Acceso y orientación del pasajero | El pasajero averigua por su cuenta; señalética básica | Pasajero; administración | Redes sociales de cada empresa | Sin horario único | Verificado parcialmente |
| 3. Comercialización y pasajes | Venta en ventanilla de cada empresa (talonario o sistema propio) y en plataformas en línea; voceadores; precio tope en temporada | Empresas | Talonarios, sistemas propios, 12Go, Tickets Bolivia | Triple registro; precios difíciles de comparar | Prensa 2018 (verificado); plataformas (verificado) |
| 4. Recepción y despacho de buses | El bus llega unos 40 min antes; el andén se asigna por orden de llegada; si no hay andén, espera en la fila de tres puestos al frente o fuera de ella si se llena | Administración; choferes | Cuaderno de control | 17 buses para 12 andenes en la punta | Horarios publicados, capacidad reportada y permanencia supuesta |
| 5. Embarque y salida | Llamado de viva voz; carga de equipaje; planilla de pasajeros en papel. En saturación con atrasos importantes se reporta embarque al frente | Empresa; chofer | Planilla y hoja de ruta (ATT) | Atrasos y embarque excepcional en la punta | ATT: "hoja de ruta y lista de pasajeros" (verificado) |
| 6. Llegada y desembarque | Llegadas de madrugada; desembarque en el andén o en la calle | Chofer; administración | Ninguno | Sin información de llegadas | Supuesto (validar en campo) |
| 7. Gestión de flota y operadores | Registro de empresas y vehículos ante la ATT; turnos internos de cada empresa | ATT; empresas | SITRANS (ATT) | Sin registro común en la terminal | Verificado parcialmente |
| 8. Gestión de información | Cada actor guarda lo suyo; no hay estadísticas de salidas ni de ocupación | Nadie en particular | Hojas de cálculo aisladas | No hay datos para decidir | Verificado (ausencia de datos públicos) |
| 9. Control y fiscalización | Revisión de hoja de ruta y planilla por muestreo; operativos en temporada; reclamos por línea gratuita y WhatsApp de la ATT | ATT; Tránsito | Formularios en papel; SITRANS para reclamos | No deja datos de proceso | Verificado |
| 10. Servicios e infraestructura | Limpieza, seguridad, baños y comercio de cada edificio | Administración de cada terminal | Contratos | Dos edificios sin coordinación | Supuesto |
| 11. Gestión administrativa y financiera | Cobro de tasa de uso, alquiler de ventanillas y espacios | Administración | Registros contables | Ingresos sin indicadores de servicio | Supuesto (monto de la tasa no publicado) |
| 12. Gestión de contingencias | Reacción caso por caso ante bloqueos, temporadas y cierres | Cada empresa; Policía | Teléfono, WhatsApp | Sin plan ni reserva | Prensa 2018 y 2026 (verificado) |

### 4.2 Interdepartamental frente a interprovincial

Tabla: #comparacion Comparación entre el servicio interdepartamental y el interprovincial

| Factor | Interdepartamental | Interprovincial | ¿Común o diferenciado? |
|---|---|---|---|
| Distancia y duración | 160 a 900 km; de 3 a 14 horas | 50 a 400 km; de 1 a 8 horas | Diferenciado |
| Frecuencia y patrón horario | Concentrado de 16:00 a 22:00 (viajes nocturnos); Potosí sale todo el día | Repartido durante el día, con puntas de mañana y tarde (supuesto) | **Complementario:** las puntas no coinciden |
| Vehículo | Bus de 36 a 46 asientos, cama o semicama | Bus, minibús o trufi | Diferenciado |
| Demanda y estacionalidad | De 30 a 40 salidas en un día normal y de 80 a 90 en vacaciones (2018); pico de ~100 buses en 2,5 horas el día después de Todos Santos | Ocupación del 30 %; ferias y festividades locales | Diferenciado |
| Venta | Ventanilla, plataformas en línea, precio tope de la ATT | Ventanilla y voceadores; tarifa fijada por la Gobernación | Proceso común con reglas distintas |
| Regulación | ATT (nivel central, Ley 165) | Gobernación (DD 098/2026 de tarifas) | Diferenciado |
| Infraestructura | Andén con sala de espera y bodega | Andén de carga rápida | Andén **compartible** por franja |
| Usuarios | Urbanos de Sucre, estudiantes, turistas | Población rural, comerciantes, encomiendas | Diferenciado; un 10 % hace transbordo (supuesto) |

**Conclusión de la comparación.** Planificación, información, despacho, embarque y control pueden ser **procesos comunes** con parámetros distintos. Regulación, tarifas y tipo de vehículo siguen diferenciados. Además, las puntas horarias de los dos servicios no coinciden. Esto convierte la separación física de hoy en una oportunidad: **los mismos andenes pueden atender al interprovincial de día y al interdepartamental de noche.**

## 5. Modelado de los procesos actuales (AS-IS)

### 5.1 Procesos críticos elegidos

Se modelaron en BPMN 2.0 los tres procesos que explican la mayor parte de los problemas del Pareto:

1. **Venta de pasaje y embarque interdepartamental**: concentra los reclamos por boletos, atención e información.
2. **Recepción y despacho de buses en la punta nocturna**: es el cuello de botella físico.
3. **Salida interprovincial**: explica la oferta ociosa.

Cada diagrama tiene un pool con un carril por actor, un evento de inicio y otro de fin, decisiones con sus ramas nombradas y **notas numeradas en los puntos críticos**. Los archivos `.bpmn` están en `trabajo_final/procesos/`, son XML estándar validado contra el esquema oficial BPMN 2.0 de la OMG y se pueden abrir en Bizagi Modeler o en Camunda Modeler.

### 5.2 Venta de pasaje y embarque interdepartamental

![#bpmn10|h BPMN 2.0 AS-IS 10: venta de pasaje y embarque interdepartamental en la terminal departamental. Las notas ① a ④ marcan los puntos críticos. Fuente: reconstrucción del equipo con base en la prensa (2018-2026), la ATT y las plataformas de venta en línea; validar en campo. Herramienta: BPMN 2.0 (XML generado con Python y validado contra el XSD de la OMG; dibujado con bpmn-js).](../procesos/vista_previa/10_as-is_venta_de_pasaje_y_embarque_interdepartamental.png)

**Inicio:** el pasajero necesita viajar. **Fin:** el pasajero está embarcado. El proceso cruza cuatro carriles y tiene un bucle de búsqueda: si no hay asiento en la salida deseada, el pasajero vuelve a recorrer ventanillas.

**Puntos críticos.** ① El pasajero averigua por su cuenta, porque no hay horario único: es una **espera** y un costo que paga él. ② El mismo pasajero queda registrado tres veces en papel (boleto, planilla, hoja de ruta): **duplicidad de registros**. ③ La espera ocurre sin saber el andén: **información que no llega**. ④ El llamado es de viva voz y, en la punta, el bus puede no estar en el andén: **actividad sin valor** y riesgo de error.

### 5.3 Recepción y despacho de buses en la punta nocturna

![#bpmn11|h BPMN 2.0 AS-IS 11: recepción y despacho de buses interdepartamentales en la punta nocturna. Las notas ⑤ a ⑦ marcan los puntos críticos. Fuente: reconstrucción del equipo con los horarios reales y la simulación de andenes; validar en campo. Herramienta: BPMN 2.0 (XML validado contra el XSD de la OMG; dibujado con bpmn-js).](../procesos/vista_previa/11_as-is_recepcion_y_despacho_de_buses_en_la_punta_nocturna.png)

**Inicio:** temporizador, 40 minutos antes de la salida. **Fin:** bus despachado. Cuando se ocupan los 12 andenes oficiales, el bus espera en uno de los tres puestos frontales o fuera de esa fila si está llena. El flujo habitual vuelve al control de andén. Con mucha acumulación y retrasos, puede embarcarse de forma excepcional en la fila.

**Puntos críticos.** ⑤ La curva estima 17 buses simultáneos para 12 andenes. De los cinco en espera en ese momento, tres caben en la fila frontal y dos quedarían fuera. ⑥ El andén se asigna por orden de llegada, y la hora de llegada la decide cada chofer: **no hay planificación**. ⑦ El control de documentos se hace en papel y por muestreo: es un **control redundante** que no deja datos. Si los documentos fallan, aparece un **reproceso** que atrasa la salida.

### 5.4 Salida interprovincial

![#bpmn12|h BPMN 2.0 AS-IS 12: salida interprovincial, con el pasajero y el operador como pools separados unidos por flujos de mensaje. Las notas ⑧ y ⑨ marcan los puntos críticos. Fuente: reconstrucción del equipo con Correo del Sur (2019, 2023) y la simulación interprovincial; validar en campo. Herramienta: BPMN 2.0 (XML validado; bpmn-js).](../procesos/vista_previa/12_as-is_salida_interprovincial.png)

**Inicio:** el bus entra a cargar (para el operador) o el pasajero necesita viajar. **Fin:** bus en ruta / pasajero viajando. El operador repite "vocear y vender" hasta que el bus se llena o llega su hora.

**Puntos críticos.** ⑧ De 3 a 6 operadores vocean el mismo destino a la vez: es **duplicidad de oferta**, y explica el 30 % de ocupación. ⑨ El pasajero espera sin hora fija: unos 35 minutos en promedio según la simulación.

### 5.5 Flujos entre las terminales

Hoy la interacción real entre las instalaciones es mínima y se da de tres formas:

- **Transbordo a pie entre la interprovincial y la departamental (600 m).** Lo hacen los pasajeros de provincia que siguen viaje a otro departamento: un 10 % según el supuesto del modelo. No hay una conexión peatonal señalizada.
- **Caza y Pesca no interactúa con el sistema.** Solo se programó una prueba de circulación de buses el 23-07-2026, por rutas provisionales, cuyo resultado no se publicó.
- **Paradas informales.** Captan pasajeros provinciales fuera de las terminales y no informan sus salidas a nadie.

### 5.6 Responsabilidades: matriz RACI actual

Tabla: #raci_asis Matriz RACI del sistema actual (R: ejecuta; A: responde por el resultado; C: es consultado; I: es informado)

| Macroproceso | Pasajero | Empresa interdep. | Operador interprov. | Administración terminal | ATT | Gobernación | Alcaldía | Policía y Tránsito |
|---|---|---|---|---|---|---|---|---|
| Planificación del servicio | — | R, A | R, A | I | A (rutas) | A (interprov.) | — | — |
| Información al pasajero | R | R | R | R | — | — | — | — |
| Venta de pasajes | R | R, A | R, A | I | C (tarifa tope) | C (tarifa) | — | — |
| Asignación de andenes | — | C | C | R | — | — | — | — |
| Despacho y salida | — | R | R | R | A | — | — | C |
| Control y fiscalización | — | I | I | C | R, A | R, A | — | R |
| Accesos y tránsito del entorno | — | — | — | I | — | — | R, A | R |
| Infraestructura de Caza y Pesca | — | — | — | — | — | R, A | R (accesos) | — |
| Contingencias | I | R | R | R | C | C | C | R |
| Estadísticas e indicadores | — | — | — | — | R (SITRANS) | — | — | — |

**Vacíos de coordinación que muestra la RACI:**

- **Nadie responde (sin A)** por la información al pasajero, la asignación de andenes, las contingencias ni los indicadores del sistema. Son justo los puntos del Pareto.
- **Hay A múltiples** en la planificación (cada empresa, la ATT y la Gobernación) y en la obra de Caza y Pesca, donde la Gobernación construye pero la Alcaldía hace los accesos. Esto explica el bloqueo de 2026.
- **La información la produce todo el mundo y no la integra nadie.**

### 5.7 Tiempos, capacidad y nivel de servicio

**Método.** Se usó simulación de eventos discretos en Python con SimPy, 500 réplicas por escenario. Las entradas son las 53 salidas interdepartamentales reales listadas en línea el 29-11-2026 y supuestos de permanencia en el andén: una distribución triangular de 25, 40 y 60 minutos antes de la salida. **Calidad de los datos:** los horarios son verificados; la permanencia y los andenes de la interprovincial son supuestos que el trabajo de campo debe medir.

![#ocupacion Demanda simultánea de andenes, fila frontal y desborde estimados con los horarios publicados: situación actual (llegada libre unos 40 min antes) y con despacho coordinado (llamado 25 min antes). Fuente: simulación del equipo con las 53 salidas listadas en 12Go y Tickets Bolivia (29-11-2026). Herramienta: Python (SimPy y Matplotlib).](../../figuras/ocupacion_andenes.png)

Tabla: #capacidad Tiempos, capacidad y nivel de servicio del sistema actual

| Medida | Valor actual | Método | Calidad del dato |
|---|---:|---|---|
| Andenes oficiales de la departamental | 12 | Dato aportado sobre la operación | Reportado |
| Puestos frontales de espera | 3 | Dato aportado sobre la operación | Reportado |
| Demanda máxima de andenes (19:20) | 17 buses a la vez | Horarios reales + permanencia | Estimado |
| Demanda sobre capacidad de embarque en la punta | 142 % | 17 / 12 × 100 | Estimado |
| Espera fuera de andén por día | 75,3 bus-min | SimPy, 500 réplicas | Estimado |
| Espera en fila frontal y fuera de ella | 65,9 y 9,3 bus-min | SimPy, 500 réplicas | Estimado |
| Cola máxima fuera de andén | 4,5 buses en promedio (p95: 5) | SimPy | Estimado |
| Salidas atrasadas más de 5 min (día normal) | 0,0 de 53 | SimPy | Estimado |
| Salidas atrasadas en el pico de Todos Santos | 48 de 122 | SimPy, escenario E3 | Estimado |
| Espera del pasajero interprovincial | 35 min | Simulación didáctica | Supuesto |
| Ocupación interprovincial | 30 % | Prensa (2023) | Estimado |

### 5.8 Sistemas de información y sistemas heredados

Tabla: #sistemas Inventario de sistemas de información y clasificación para el sistema futuro

| Componente | Quién lo usa | Para qué | Problema | Decisión | Por qué |
|---|---|---|---|---|---|
| Talonarios de pasajes | Empresas pequeñas | Vender | Sin datos; doble registro | **Reemplazar** por una app ligera de registro | Es la fuente del triple registro |
| Sistemas de venta propios | Empresas medianas y grandes | Vender, controlar caja | Aislados; formatos distintos | **Integrar** por API con un adaptador | Funcionan y son de cada empresa |
| Plataformas en línea (12Go, Tickets Bolivia) | Empresas y pasajeros | Vender a distancia | Cubren solo parte de la oferta | **Integrar** (lectura de oferta) | Ya tienen usuarios |
| RutaStar (encomiendas) | Empresas interdepartamentales en varias rutas del país (en crecimiento) | Registrar y rastrear encomiendas en origen y destino | Aún no vende pasajes (módulo previsto) | **Conservar e integrar** como primer adaptador; con el módulo de pasajes, primer operador con venta integrada | Ya opera en la terminal; es software propio de un integrante del equipo* |
| Planillas de pasajeros y hojas de ruta en papel | Empresas, ATT | Control | Papel; muestreo; sin datos | **Reemplazar** por planilla digital | Es exigencia de la ATT y se puede digitalizar sin cambiar la norma |
| Cuaderno de control de andenes | Administración | Registrar salidas | Sin datos útiles | **Retirar** | El despacho registra solo |
| SITRANS (ATT) | ATT | Estadísticas y reclamos | Nivel nacional, no operativo | **Conservar** y alimentar | Es del regulador |
| WhatsApp y redes de cada empresa | Empresas | Informar horarios | Información dispersa | **Adaptar** como canal de salida del horario único | Es el canal que la gente ya usa |
| Línea gratuita y WhatsApp de la ATT | Pasajeros | Reclamos | Fuera del sistema local | **Conservar** y enlazar | Canal oficial |
| Pantallas o pizarras de salidas | Administración | Informar | Manuales o inexistentes | **Reemplazar** por pantallas conectadas | Bajo costo |

\* RutaStar es el sistema de encomiendas que desarrolló un integrante del equipo. Lo usan empresas que operan en la terminal departamental y en otras ciudades del país, y registra el despacho y la recepción en las dos puntas. Hoy cubre encomiendas; su expansión prevista a la venta de pasajes lo convertiría en el primer operador conectado a la plataforma de coordinación (proceso 21 TO-BE). Aquí se usa solo como ejemplo de arquitectura. Usar sus datos requiere el permiso de la empresa y presentarlos agregados y anónimos.

Tabla: #datos_maestros Datos maestros y compartidos que el sistema necesita

| Dato maestro | Contenido mínimo | Dueño | Quién lo usa |
|---|---|---|---|
| Operadores | Razón social, autorización (ATT o Gobernación), contacto | Regulador | Todos |
| Rutas y destinos | Origen, destino, salida vial y paradas intermedias por servicio, si se confirman, con orden y permiso de embarque o desembarque | Regulador | Despacho, información |
| Horarios | Salida programada, días, temporada y hora por parada intermedia confirmada | Operador | Despacho, información, GTFS |
| Vehículos y choferes | Placa, capacidad, tipo, chofer asignado | Operador | Despacho, control |
| Andenes | Terminal, número, tipo, estado | Administración | Despacho |
| Turnos de andén | Andén, franja, salida asignada | Plataforma | Choferes, pantallas |
| Tarifas | Ruta, clase de servicio, precio vigente, tope | Regulador / operador | Información, control |
| Incidencias | Tipo, hora, salida afectada, causa | Plataforma | Contingencias, indicadores |
