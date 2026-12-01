# Resumen ejecutivo

**La pregunta del caso** es qué configuración de las tres terminales da el mejor desempeño global al transporte terrestre de Sucre. Esas terminales son la departamental, la interprovincial y la construida detrás del cerro Churuquella. **La respuesta de este trabajo es que la pregunta está mal planteada.** Sucre no tiene un problema de edificios: tiene **tres instalaciones que no se coordinan**, y el recurso que escasea no es el metro cuadrado, sino el **andén-minuto durante la punta nocturna** y la **información**.

**Lo que muestran los datos y los modelos**

- **El pico estimado comienza a las 19:20.** Con los horarios disponibles, el modelo estima un pico de **17 buses para 12 andenes oficiales**. La terminal dispone además de **tres puestos improvisados al frente para esperar**. Se reporta embarque excepcional allí cuando se acumulan muchos buses y hay retrasos importantes. Con 12 andenes, el llamado coordinado reduce la espera simulada fuera de andén de **75,3 a 0,3 bus-minutos diarios** en un día normal.
- **La terminal nueva quedó del lado equivocado de la ciudad.** Si el transporte interdepartamental se muda a Caza y Pesca, el **86 %** de la mancha urbana queda más lejos de su terminal y el acceso medio pasa de 5,5 a 7,6 km. El modelo de máxima eficiencia probó las 8.492 configuraciones posibles: la mejor no usa Caza y Pesca para pasajeros y la usa solo en el **2,8 %** de 3.000 escenarios de Monte Carlo. La propuesta de una cuarta terminal en el D-3 queda fuera de las configuraciones ganadoras más frecuentes.
- **Los Bs 174 M ya gastados son costo hundido.** No justifican gastar Bs 44 a 56 M más en accesos para trasladar pasajeros. Sí justifican darle a la obra un **papel útil**: hoy, como **reserva activa** del sistema; mañana, cuando se cumplan los disparadores, como terminal del corredor sur.
- **El interprovincial tiene oferta ociosa.** La demanda llenaba el 30 % de los asientos. Un **rol compartido por destino**, con un horario consolidado y publicado, baja las salidas de 48 a 28 por día y la espera media del pasajero de 35 a 31 minutos (simulación didáctica).

**La propuesta: una terminal en tres edificios.** Sucre pasa a tener **un solo sistema de terminales** que funciona en tres lugares, con un cerebro común:

1. **Complejo noreste** (departamental + interprovincial, a 600 m): hub de todas las salidas regulares, con **andenes compartidos por franja horaria** en lugar de andenes por empresa.
2. **Caza y Pesca en reserva activa:** contingencias, temporada alta y piloto logístico. Su activación plena depende de **disparadores medidos**, no de inauguraciones.
3. **Paradas informales registradas** en el horario único.
4. **Plataforma de coordinación** de software libre: registro maestro, despacho por franjas, información única (pantallas, web, WhatsApp y Google Maps, con un archivo GTFS que ya se generó) e indicadores públicos. Los operadores **conservan sus sistemas** y se conectan por una capa anticorrupción. RutaStar, el sistema de encomiendas que ya opera con una empresa en la terminal, es el primer adaptador.
5. **Mesa de coordinación** por convenio intergubernativo (Ley 492), con reglas de juego escritas.

Tabla: #resumen Comparación de la propuesta con las alternativas del caso (parámetros base)

| | Situación actual | B1: interdepartamental a Caza y Pesca | **D: propuesta** |
|---|---:|---:|---:|
| Costo social (Bs por día) | 111.852 | 128.198 | **96.607** |
| Inversión pendiente (CAPEX) | — | Bs 56,5 M | **Bs 4,2 M** |
| Bus-minutos fuera de andén, pico de Todos Santos (simulación) | 2.512,9 | 804 | **2,6** |
| Población (aprox.) que queda más de 1 km más lejos | — | 81,5 % | **0 %** |
| Puntaje multicriterio AHP (0 a 10) | — | 2,18 | **8,45** |

El ahorro social frente a hoy es de unos **Bs 5,6 M al año**. En la evaluación multicriterio, la propuesta gana en el **100 %** de las combinaciones de pesos cercanas a las del equipo y en el **83,9 %** de combinaciones totalmente al azar. El trabajo separa en cada tabla los **datos verificados, las estimaciones y los supuestos**. Sus 32 supuestos tienen rango y se probaron en el Monte Carlo. El Anexo A trae el protocolo de campo que debe calibrarlos.
