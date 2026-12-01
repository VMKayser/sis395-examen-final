## 8. Viabilidad, riesgos, presupuesto y transición

### 8.1 Viabilidad

Tabla: #viabilidad Evaluación de viabilidad de la propuesta

| Dimensión | Evaluación | Fundamento |
|---|---|---|
| Técnica | **Alta** | El algoritmo de turnos ya está programado y validado; la plataforma usa tecnología corriente y libre; la integración por API ya funciona con un sistema real (RutaStar) |
| Operativa | **Alta** | Los procesos TO-BE cambian reglas, no oficios: los mismos choferes, ventanilleros y administradores; el rol en papel funciona si cae el sistema |
| Económica | **Alta** | CAPEX de Bs 4,2 M frente a un ahorro social de Bs 5,6 M al año; los operadores interprovinciales ahorran hasta un 42 % de su costo de operación |
| Institucional | **Media** | Requiere un convenio Gobernación–Alcaldía y un acuerdo con la Federación; es más fácil que trasladar 53 salidas, pero exige voluntad política |
| Social | **Media-alta** | Nadie queda más lejos de su terminal; la Gobernación debe aceptar un papel de reserva para su obra, que tiene un costo político |
| Legal | **Alta** | No cambia competencias (Ley 165); usa la Ley 492; la planilla digital requiere la aceptación de la ATT, que ya digitaliza otros trámites |
| Ambiental | **Media-alta** | Elimina el ralentí de buses en la calle; las emisiones urbanas quedan iguales a las de hoy, y el rol interprovincial reduce los bus-km en carretera |

### 8.2 Registro de riesgos

La exposición se calcula como probabilidad × impacto, en escalas de 1 a 5.

Tabla: #riesgos Registro de riesgos de la propuesta

| Riesgo | P | I | Exp. | Responsable | Prevención | Contingencia | Residual |
|---|---:|---:|---:|---|---|---|---|
| R1. La Gobernación rechaza el papel de reserva para Caza y Pesca | 4 | 4 | 16 | Mesa | Mostrar los disparadores: la obra no se abandona, espera su momento; darle a la Gobernación la presidencia de la Mesa | Uso logístico o institucional temporal de partes de la obra | Medio |
| R2. Las empresas no aceptan turnos de andén | 3 | 4 | 12 | Unidad técnica | Piloto con 3 empresas voluntarias; corrimiento máximo de 30 min; turnos rotativos | Volver al modo actual en la franja afectada | Bajo |
| R3. La Federación no comparte los andenes interprovinciales | 3 | 4 | 12 | Mesa | Compensación por uso nocturno; la Federación integra la Mesa | La propuesta sigue funcionando con A (departamental sola) en día normal | Medio |
| R4. Conflicto Gobernación–Alcaldía bloquea el convenio | 3 | 5 | 15 | Ambas | Convenio con alcance acotado (datos y despacho); sin compromisos de obra | Empezar el piloto solo con la administración de la terminal y las empresas | Medio |
| R5. Datos de campo distintos a los supuestos | 3 | 3 | 9 | Unidad técnica | Trabajo de campo en F0 (Anexo A); recalibrar los modelos | Ajustar los disparadores; la recomendación resiste rangos amplios | Bajo |
| R6. Falla de la plataforma en la punta | 2 | 4 | 8 | Unidad técnica | Servidor local + nube; pruebas de carga | Rol en papel (escenario E6: 6,4 bus-min fuera de andén) | Bajo |
| R7. Ciberseguridad y fuga de datos personales | 2 | 4 | 8 | Unidad técnica | Cifrado, roles, registros de acceso; datos mínimos | Revocar accesos; aviso a los afectados | Bajo |
| R8. Dependencia de un proveedor | 2 | 3 | 6 | Mesa | Software libre; código propiedad del sistema | Otro equipo local puede continuar | Bajo |
| R9. Sobrecosto o retraso del desarrollo | 3 | 2 | 6 | Unidad técnica | Alcance mínimo por fase; contingencia del 15 % | Postergar F3 | Bajo |
| R10. Conectividad deficiente en los andenes | 2 | 3 | 6 | Administración | Red local propia; tabletas con modo sin conexión | Rol en papel | Bajo |
| R11. Bloqueos prolongados que vacían el sistema | 4 | 3 | 12 | Comité de contingencias | Proceso 23 de contingencias | Reprogramar por corredor | Medio |
| R12. Oposición de los vecinos de Caza y Pesca, que esperaban desarrollo | 3 | 2 | 6 | Mesa | Comunicar los disparadores y el uso en temporada | Uso comunitario de los espacios exteriores | Bajo |

### 8.3 Presupuesto: CAPEX y OPEX

**Supuestos.** Bolivianos de 2026; contingencia del 15 % sobre el CAPEX; VAN a 10 años con una tasa social del 6 %. Las obras de Caza y Pesca usan las cifras de la prensa de 2025-2026, y la plataforma usa costos locales razonados. **El costo hundido (Bs 174 M) no se suma.**

![#presupuesto Inversión (CAPEX) y costo total a 10 años (CAPEX + OPEX en valor presente) de cada alternativa. Fuente: `modelo/capex_opex.py`, con cifras de prensa 2025-2026 y costos estimados por el equipo. Herramienta: Python (Matplotlib).](../../figuras/presupuesto.png)

Tabla: #capex_alt CAPEX, OPEX y VAN a 10 años por alternativa (millones de Bs de 2026)

| Alternativa | CAPEX | OPEX por año | VAN 10 años | Partidas principales |
|---|---:|---:|---:|---|
| Situación actual | 0 | 2,01 | 14,8 | Operación de las dos terminales; vigilancia de la obra |
| A. Continuidad optimizada | 1,31 | 2,15 | 17,2 | Plataforma + orden de la Av. Ostria Gutiérrez |
| **D. Propuesta** | **4,17** | **2,58** | **23,1** | Plataforma, conexión peatonal, andenes compartidos, reserva activa |
| B1. Interdepartamental a Caza y Pesca | 56,46 | 2,70 | 76,3 | Accesos Bs 44 M, equipamiento Bs 3,8 M, traslado |
| B2. Interprovincial a Caza y Pesca | 56,46 | 3,43 | 81,7 | Ídem, con tres terminales operando |
| C1. Red por corredores | 56,46 | 3,80 | 84,4 | Ídem |
| C2. Corredores + vía directa | 171,46 | 3,80 | 199,4 | Lo de C1 + vía directa Bs 100 M |

Tabla: #capex_fases Presupuesto de la propuesta por fase y por partida (Bs de 2026, con 15 % de contingencia en el CAPEX)

| Fase | Meses | Partidas | CAPEX |
|---|---|---|---:|
| F0. Acuerdo y datos | 0-3 | Trabajo de campo: conteos, encuesta origen-destino, censo de operadores | 207.000 |
| F1. Piloto en la departamental | 3-9 | Software (equipo local), pantallas y tabletas, capacitación, orden de la Av. Ostria Gutiérrez | 933.800 |
| F2. Complejo noreste integrado | 9-18 | Adaptadores de los operadores, conexión peatonal de 600 m, andenes compartidos | 1.069.500 |
| F3. Caza y Pesca en reserva activa | 12-24 | Equipamiento básico, servicios provisionales, señalización de la ruta provisional | 1.955.000 |
| **Total de la propuesta** | | | **4.165.300** |
| F4. Activación plena de Caza y Pesca | Solo por disparadores | Accesos Bs 44 M y equipamiento Bs 3,8 M | 54.970.000 |

Tabla: #opex OPEX anual de la propuesta, separado en directo, indirecto y recurrente

| Partida | Tipo | Bs por año |
|---|---|---:|
| Operación de la terminal departamental | Directo | 1.095.000 |
| Operación de la terminal interprovincial | Directo | 365.000 |
| Caza y Pesca en reserva (vigilancia, mantenimiento, 20 días de activación) | Directo | 972.500 |
| Plataforma: alojamiento, soporte y mensajería | Recurrente | 146.000 |
| **Total** | | **2.578.500** |

**Costo-efectividad.** La propuesta cuesta Bs 6 M más que la continuidad (A) a 10 años. A cambio, aguanta la temporada alta (A ya está saturada), tiene una reserva ante la caída de una terminal y ahorra unos Bs 9.000 más por día en costo social, unos Bs 3,3 M al año. **Cada boliviano adicional se recupera en menos de dos años.** Frente a B1, la propuesta ahorra Bs 53 M a 10 años y deja a todos los pasajeros donde están.

### 8.4 Evaluación multicriterio

**Pesos con AHP.** El equipo comparó los ocho criterios del Anexo B del caso de a pares, en la escala de Saaty. El criterio que se repite en la matriz es que **lo que sufre el usuario y la equidad pesan más que la eficiencia y el costo**.

Tabla: #ahp Pesos de los criterios (AHP; λmax = 8,049; índice de consistencia = 0,007; razón de consistencia = 0,005 < 0,10)

| Criterio | Pregunta del caso | Peso | Cómo se puntúa (1 a 10) |
|---|---|---:|---|
| Accesibilidad | ¿Qué tan fácil y económico es llegar? | 0,222 | Costo de acceso de los pasajeros (modelo de eficiencia) |
| Equidad territorial | ¿Qué grupos y zonas se benefician o se perjudican? | 0,222 | % de la población que queda más de 1 km más lejos; distancia que no supera el 95 % |
| Eficiencia operativa | ¿Mejora tiempos, capacidad y coordinación? | 0,125 | Bus-min en la calle (simulación) y costo de operación urbana |
| Viabilidad económica | ¿Es financiable? | 0,125 | VAN a 10 años de CAPEX + OPEX |
| Viabilidad institucional | ¿Se puede implementar con las competencias actuales? | 0,125 | Rúbrica del equipo (única calificación cualitativa) |
| Impacto urbano | ¿Cómo afecta la congestión y la circulación? | 0,070 | Externalidad urbana y cola de buses en la calle |
| Resiliencia | ¿Mantiene el servicio ante interrupciones y picos? | 0,070 | Bus-min en la calle en el pico de Todos Santos y con la terminal principal caída |
| Sostenibilidad | ¿Qué impactos ambientales genera? | 0,043 | CO₂ de los buses en la ciudad (recorrido + ralentí) |

![#mca Puntaje ponderado de cada alternativa, desagregado por criterio. Fuente: `modelo/multicriterio.py`; siete de los ocho criterios se puntúan con los resultados de los modelos. Herramienta: Python (NumPy y Matplotlib).](../../figuras/multicriterio.png)

Tabla: #mca Matriz de evaluación (puntajes de 1 a 10) y resultado ponderado

| Criterio | Peso | A | B1 | B2 | C1 | C2 | **D** |
|---|---:|---:|---:|---:|---:|---:|---:|
| Accesibilidad | 0,222 | 9,9 | 1,6 | 6,4 | 1,0 | 1,0 | **10,0** |
| Equidad territorial | 0,222 | 9,9 | 1,2 | 5,9 | 1,0 | 1,0 | **10,0** |
| Eficiencia operativa | 0,125 | 1,7 | 1,0 | 1,8 | 7,1 | 10,0 | **6,4** |
| Viabilidad económica | 0,125 | 10,0 | 7,1 | 6,8 | 6,7 | 1,0 | **9,7** |
| Viabilidad institucional | 0,125 | 8,0 | 3,0 | 3,0 | 2,0 | 1,0 | **6,0** |
| Impacto urbano | 0,070 | 1,7 | 1,0 | 1,8 | 7,1 | 10,0 | **6,4** |
| Resiliencia | 0,070 | 1,0 | 1,0 | 5,2 | 9,4 | 9,4 | **10,0** |
| Sostenibilidad | 0,043 | 2,4 | 1,0 | 2,5 | 4,2 | 10,0 | **2,8** |
| **Total ponderado** | | 7,14 | 2,18 | 4,77 | 3,75 | 3,73 | **8,45** |

**Justificación de la rúbrica institucional** (la única calificación que no sale de un modelo): A = 8, porque solo pide un convenio de datos y despacho y nadie se muda. D = 6, porque además pide andenes compartidos con la Federación y que la Gobernación acepte el papel de reserva. B1 y B2 = 3, porque chocan con el conflicto de los accesos y con la resistencia a mudarse. C1 = 2, porque suma los conflictos de B1 y B2. C2 = 1, porque además necesita Bs 100 M sin financiador.

**Análisis de sensibilidad.**

- **Pesos perturbados alrededor de los del equipo** (20.000 combinaciones): D gana en el **100 %**.
- **Pesos totalmente al azar** (20.000 combinaciones): D gana en el **83,9 %**, C2 en el 14,5 % y A en el 1,6 %.
- **¿Cuánto tendría que pesar un criterio para que cambie la ganadora?** La eficiencia operativa, alrededor del 63 % del peso total (gana C2). El impacto urbano, más del 60 % (C2). La sostenibilidad, más del 43 % (C2). La viabilidad institucional, alrededor del 48 % (gana A). Ningún peso de accesibilidad, equidad, economía o resiliencia cambia el resultado.
- **Rúbrica institucional ±2 puntos** para cada alternativa: D sigue ganando en todos los casos.

**Limitación.** Los pesos reflejan un juicio del equipo. Por eso se mostró el análisis con pesos al azar: la recomendación no depende de ese juicio.

### 8.5 Plan de transición e implementación

**Principio:** no se traslada ninguna operación sin capacidad, accesos, personal, información y seguridad suficientes. Cada fase empieza con un piloto y termina con criterios de aceptación medidos.

![#cronograma Cronograma de las fases F0 a F3 de la propuesta. Fuente: plan del equipo. Herramienta: Python (Matplotlib).](../../figuras/cronograma.png)

Tabla: #fases Hoja de ruta por fases: hitos, responsables, recursos y criterios de aceptación

| Fase | Plazo | Qué se hace | Responsable | Recursos | Criterio de aceptación para pasar a la siguiente |
|---|---|---|---|---|---|
| F0. Acuerdo y datos | Meses 0-3 | Convenio; Mesa y unidad técnica; trabajo de campo (Anexo A); recalibrar los modelos | Gobernación y Alcaldía | Bs 207.000; 4 encuestadores | Convenio firmado; salidas reales y permanencia en el andén medidas |
| F1. Piloto en la departamental | Meses 3-9 | Plataforma mínima (registro, turnos, pantallas); despacho con 3 empresas voluntarias; bahía de espera | Unidad técnica y administración | Bs 0,93 M; equipo de 3 personas | 4 semanas seguidas con menos de 10 bus-min en la calle; ≥ 90 % de salidas a ±5 min; ≥ 70 % de satisfacción de choferes |
| F2. Complejo noreste integrado | Meses 9-18 | Andenes compartidos por franja; conexión peatonal; adaptadores (RutaStar y 2 operadores más); rol interprovincial piloto en 2 destinos | Mesa y Federación | Bs 1,07 M | Temporada alta sin buses en la calle; ocupación interprovincial ≥ 45 % en los destinos piloto |
| F3. Reserva activa y datos abiertos | Meses 12-24 | Caza y Pesca con servicios provisionales; simulacro de cierre de la departamental; feed GTFS; planilla digital con la ATT | Gobernación (reserva) y unidad técnica | Bs 1,96 M | Simulacro superado (el corredor sur opera desde Caza y Pesca en menos de 2 horas); GTFS publicado |
| F4. Activación plena | Por disparadores | Accesos y equipamiento; Caza y Pesca para el corredor sur | Gobernación y Alcaldía | Bs 55 M | Disparador T1, T2 o T3 cumplido y verificado por la Mesa |

![#ruta|h Ruta adaptativa (planificación por disparadores): cada estación es una decisión que se toma solo si su disparador se cumple; las líneas punteadas son opciones que esperan. Fuente: elaboración propia con el método de rutas adaptativas (Haasnoot et al., 2013) y los resultados de saturación de la sección 6.4.5. Herramienta: diagrama SVG generado con Python.](../../figuras/ruta_adaptativa.png)

**Disparadores para activar Caza y Pesca** (se revisan después de cada temporada alta):

- **T1:** la demanda de la punta en temporada alta supera el 135 % de la de 2026 durante dos años seguidos. Esto activa Caza y Pesca para el corredor sur en temporada. Con crecimiento alto, el modelo alcanza ese nivel hacia 2037.
- **T2:** el complejo con Caza y Pesca operando como refuerzo presenta salidas sin turno de forma recurrente, o el crecimiento del sur y una nueva evaluación de accesibilidad justifican la operación regular. La prueba de capacidad no alcanzó ese umbral hasta 4 veces la demanda de referencia en un día normal. Esto abre la evaluación para activar Caza y Pesca de forma plena, con los accesos previstos.
- **T3:** aparece un financiamiento para la vía directa al sur (Bs 100 a 140 M). Esto completa el corredor sur en Caza y Pesca.

**Capacitación.** Despachadores y administradores (40 horas: consola, turnos, contingencias); ventanilleros (8 horas: registro y adaptadores); choferes (4 horas: llamado a andén y reglas del reloj de andenes); personal de la ATT (4 horas: planilla digital).

**Comunicación con usuarios y operadores.** Antes de F1: reuniones con cada empresa y con la Federación. Durante el piloto: carteles, WhatsApp y radio local con el mensaje "su bus tiene andén y hora". Después de cada fase: informe público de indicadores.

**Gestión de la resistencia al cambio.**

- **Empresas:** el piloto es voluntario, se muestran los datos de puntualidad y el corrimiento nunca supera los 30 minutos.
- **Federación:** recibe una compensación por el uso nocturno de sus andenes y tiene un lugar en la Mesa.
- **Gobernación:** preside la Mesa, ve que su obra ya tiene un papel (la reserva) y conoce las reglas que la activarán.
- **Vecinos de Caza y Pesca:** se les informa del uso en temporada y del uso comunitario de los espacios exteriores mientras tanto.

**Reversión y contingencia durante la migración.** Cada fase puede volver al modo anterior en menos de un día. El rol en papel queda impreso y ensayado. Ninguna fase apaga un proceso viejo antes de que el nuevo cumpla su criterio de aceptación: es el Strangler Fig aplicado a la operación.

Tabla: #condiciones Condiciones para habilitar, especializar, integrar o modificar cada terminal

| Terminal | Acción | Condición necesaria |
|---|---|---|
| Departamental | Integrar al despacho por franjas | Convenio firmado; plataforma F1 operativa; bahía de espera habilitada |
| Interprovincial | Integrar (andenes compartidos de noche) | Acuerdo con la Federación; conexión peatonal; 8 andenes medidos y aptos para buses interdepartamentales |
| Caza y Pesca | Habilitar como reserva | Servicios provisionales (agua, tanques sépticos, transformador); ruta provisional señalizada; simulacro superado |
| Caza y Pesca | Especializar para el corredor sur | Disparador T1 o T2 cumplido; accesos construidos; litigio del terreno resuelto |
| Paradas informales | Registrar | Cada operador inscrito en la plataforma; señalización; seguridad vial verificada por Tránsito |

## 9. Evaluación del desempeño y mejora

Tabla: #indicadores Indicadores para comparar la situación actual con la propuesta (definición, fórmula, unidad, fuente, periodicidad, responsable y meta)

| Dimensión | Indicador | Fórmula | Unidad | Fuente | Periodicidad | Responsable | Base | Meta (F3) |
|---|---|---|---|---|---|---|---:|---:|
| Pasajero | Puntualidad | Salidas a ±5 min de su hora / salidas | % | Plataforma | Diaria | Unidad técnica | ~100 % (día normal) y ~60 % (pico) | ≥ 95 % todo el año |
| Pasajero | Espera media interprovincial | Σ (salida − llegada del pasajero) / pasajeros | min | Encuesta + plataforma | Trimestral | Unidad técnica | 35 | ≤ 30 |
| Pasajero | Exactitud de la información | Salidas con andén y hora correctos / salidas | % | Plataforma | Mensual | Unidad técnica | sin dato | ≥ 98 % |
| Pasajero | Reclamos por boletos e información | Reclamos / 10.000 pasajeros | tasa | ATT + Mesa | Trimestral | Comité de usuarios | por medir | −30 % |
| Operación | Bus-minutos en la calle | Σ minutos de espera fuera de andén | bus-min/día | Consola de despacho | Diaria | Administración | 75,3 | < 10 |
| Operación | Demanda sobre capacidad en punta | Buses que requieren andén / andenes disponibles | % | Plataforma | Mensual | Unidad técnica | 142 % | ≤ 95 % |
| Operación | Ocupación interprovincial | Pasajeros / asientos ofrecidos | % | Plataforma | Mensual | Unidad técnica | 30 % | ≥ 50 % |
| Movilidad urbana | Acceso medio a la terminal | Σ (peso de la zona × km) / Σ pesos | km | Modelo + encuesta OD | Anual | Unidad técnica | 5,49 | ≤ 5,49 |
| Movilidad urbana | Cola máxima en la Av. Ostria Gutiérrez | Máximo de buses en la calle | buses | Consola | Diaria | Administración | 4,5 | 0 |
| Gestión | Costo social del sistema | Modelo de eficiencia con datos reales | Bs/día | Modelo | Anual | Unidad técnica | 111.852 | ≤ 97.000 |
| Gestión | Salidas registradas en la plataforma | Salidas registradas / salidas reales | % | Plataforma + conteo | Mensual | Unidad técnica | 0 % | 100 % |
| Gestión | Disponibilidad de la plataforma | Horas en servicio / horas | % | Monitoreo | Mensual | Unidad técnica | — | ≥ 99,5 % |
| Territorial y social | Población a menos de 3 km de una terminal con servicio | Peso de las zonas a < 3 km / total | % | Modelo | Anual | Mesa | 25,3 % | ≥ 25,3 % |
| Territorial y social | Accesibilidad universal | Andenes y recorridos accesibles / total | % | Auditoría | Anual | Administración | por medir | 100 % en el complejo |
| Ambiental | Ralentí en la calle | Bus-min en la calle × 2 L/h | L de diésel/día | Consola | Mensual | Administración | ~2,5 | ~0 |
| Ambiental | Bus-km interprovinciales en carretera | Σ salidas × distancia | bus-km/día | Plataforma | Mensual | Unidad técnica | por medir | −40 % |
| Resiliencia | Tiempo de activación de la reserva | Desde la alerta hasta la primera salida desde Caza y Pesca | horas | Simulacros | Semestral | Comité de contingencias | sin plan | ≤ 2 h |

**Método de seguimiento.** La línea base se mide en F0. Luego la plataforma calcula los indicadores operativos en forma automática, la unidad técnica publica un tablero mensual y la Mesa revisa los disparadores después de cada temporada alta. La comparación AS-IS frente a TO-BE se hace con los mismos indicadores, medidos de la misma forma, antes y después de cada fase. Así cada fase se evalúa con datos y no con opiniones.
