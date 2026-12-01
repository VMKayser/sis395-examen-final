# Introducción

Sucre articula a la capital de Chuquisaca con sus provincias y con el resto del país mediante dos servicios de transporte terrestre: el **interdepartamental** y el **interprovincial**. Hoy los sirven dos terminales vecinas en el noreste de la ciudad. Al sur del cerro Churuquella espera una tercera, la Nueva Terminal de Caza y Pesca: lleva casi diez años en obra, tiene un avance del 96 al 97 % y ya costó Bs 174 M, pero no tiene accesos ni una función definida. El caso pide formular una propuesta integral de reingeniería de ese sistema: un diagnóstico, el modelado de los procesos actuales y el diseño y la evaluación de un sistema futuro.

## Objetivo

Proponer una configuración del sistema de transporte terrestre de Sucre que mejore su desempeño global para pasajeros, operadores y ciudad. La propuesta debe salir del diagnóstico y del modelado del estado actual. Debe ser viable, gradual y medible, y debe considerar las tres terminales como partes de una red.

## Método

El trabajo sigue el enfoque de ingeniería de sistemas que pide el caso: pensamiento sistémico, ingeniería de requisitos y arquitectura (INCOSE, ISO/IEC/IEEE 15288), gestión por procesos (BPMN 2.0), investigación de operaciones y simulación, análisis multicriterio y gestión de riesgos. Cada parte produce evidencia que alimenta la siguiente.

Tabla: #metodo Cómo se resolvió cada parte del caso y con qué herramientas

| Parte | Pregunta | Técnicas | Herramientas |
|---|---|---|---|
| I. Problemática | ¿Qué es el sistema y qué le pasa? | Diagrama de contexto, mapa de actores, matriz de estructura de dependencias (DSM), árbol de problemas, Pareto, diagrama causal (dinámica de sistemas), indicadores de línea base | Python (Matplotlib), SVG propio, datos de OpenStreetMap |
| II. Procesos actuales | ¿Cómo funciona hoy? | Inventario de 12 macroprocesos, BPMN 2.0 AS-IS, RACI, simulación de eventos discretos, inventario de sistemas | BPMN 2.0 (XML validado contra el esquema oficial de la OMG, dibujado con bpmn-js), Python + SimPy |
| III. Solución | ¿Qué configuración conviene y cómo se llega? | Optimización exhaustiva y Monte Carlo, simulación de estrés, análisis territorial por zonas, AHP con sensibilidad, BPMN TO-BE, arquitectura C4, Strangler Fig, capa anticorrupción, CAPEX/OPEX, registro de riesgos, planificación adaptativa por disparadores | Python (NumPy, SimPy), bpmn-js, GTFS |

Todos los modelos son reproducibles: el código está en las carpetas `modelo/`, `trabajo_final/procesos/` y `trabajo_final/diagramas/`, y el Anexo C explica cómo correrlos. Los diagramas BPMN se escribieron en XML estándar y se pueden abrir en Bizagi Modeler, Camunda Modeler o cualquier otra herramienta BPMN 2.0.

## Calidad de los datos

El caso exige separar datos verificados, estimaciones y supuestos, y no presentar supuestos como información oficial. En todo el documento se usa esta convención:

- **Verificado:** dato de una fuente pública identificable (norma, estadística oficial, nota de prensa con fecha, OpenStreetMap).
- **Estimado:** dato calculado a partir de fuentes verificadas, o rango que dan las fuentes.
- **Supuesto:** valor didáctico razonado. Cada supuesto tiene rango y entra al análisis de sensibilidad.

El trabajo se hizo con fuentes secundarias consultadas hasta el 30 de noviembre de 2026. Los procesos AS-IS se reconstruyeron a partir de esas fuentes y deben **validarse en campo** antes de la defensa, con el protocolo del Anexo A. Esa validación no cambia el método. Solo calibra los parámetros, y el análisis de sensibilidad muestra que la recomendación resiste rangos amplios.

## Lo que este trabajo propone pensar distinto

El enunciado invita a "romper el esquema mental". Este trabajo lo hace en cinco puntos que se sostienen con números:

1. **El recurso escaso no es el edificio, es el andén-minuto en la punta nocturna.** Por eso la primera solución es un horario y no una obra (sección 6.4.2).
2. **El costo hundido no decide.** Lo que ya se gastó en Caza y Pesca no entra en la comparación. Solo entra lo que falta gastar (sección 6.4.1).
3. **La ciudad no sigue a la terminal, o tarda décadas en hacerlo.** Mudar una terminal no desconcentra la población; primero alarga los viajes (secciones 3.2 y 6.3).
4. **La transición se gobierna por disparadores, no por fechas de inauguración.** Es planificación adaptativa: cada obra grande espera a que un indicador medido la justifique (sección 8.5).
5. **La integración no reemplaza los sistemas de nadie.** Cada operador conserva su sistema de venta y se conecta por un adaptador, empezando por uno que ya funciona en la terminal (sección 7.3).
