# SIS-395 · Examen final: reingeniería del transporte terrestre de Sucre

**Una terminal en tres edificios: de tres instalaciones sueltas a un sistema coordinado.**

Reingeniería de Sistemas (SIS-395), octavo semestre. Entrega final.

Integrantes:

- Choque Barrientos Juan Manuel
- Gutiérrez Montiel Daniel Iván
- Valencia Medina Freddy Daniel

---

## La idea en un minuto

El caso pregunta qué configuración de las tres terminales de Sucre conviene más: la departamental, la interprovincial y la nueva de Caza y Pesca. **Nuestra respuesta es que el problema no son los edificios.** Son tres instalaciones que no se coordinan. Lo que falta es **andén en la punta nocturna** e **información**, no metros cuadrados.

| Hallazgo | Dato |
|---|---|
| La terminal departamental se satura en la punta | Pico de **17 buses para 12 andenes** desde las 19:20 (53 salidas publicadas) |
| Mudar todo a Caza y Pesca aleja a la ciudad | El **86 %** de la mancha urbana queda más lejos; el acceso medio pasa de 5,5 a 7,6 km |
| La mayoría de los reclamos son de proceso | **90 %** de los reclamos ATT son de proceso e información, no de infraestructura |
| El interprovincial tiene oferta ociosa | Se llena el **30 %** de los asientos |

**Propuesta D:** un solo sistema de terminales que funciona en tres lugares. El complejo noreste (departamental + interprovincial) despacha por turnos de andén. Caza y Pesca queda como reserva activa. Las coordina una plataforma común y una Mesa de coordinación.

| | Situación actual | B1: todo a Caza y Pesca | **D: propuesta** |
|---|---:|---:|---:|
| Costo social (Bs por día) | 111.852 | 128.198 | **96.607** |
| Inversión pendiente | — | Bs 56,5 M | **Bs 4,2 M** |
| Bus-minutos fuera de andén, Todos Santos | 2.512,9 | 804 | **2,6** |
| Población que queda más de 1 km más lejos | — | 81,5 % | **0 %** |
| Multicriterio AHP (0 a 10) | — | 2,18 | **8,45** |

Ahorro social: unos **Bs 5,6 M al año**. Las cifras de simulación son estimaciones: cada supuesto tiene un rango, se probó en el Monte Carlo y el Anexo A trae el protocolo de campo para medirlo.

---

## Qué abrir y en qué orden

| # | Material | Archivo | Para qué sirve |
|---|---|---|---|
| 1 | **Documento final** (84 págs.) | [`Examen_final_SIS395_ValenciaMedinaFreddyDaniel.pdf`](trabajo_final/documento/Examen_final_SIS395_ValenciaMedinaFreddyDaniel.pdf) | El trabajo completo: diagnóstico, modelos, procesos, propuesta, transición y anexos |
| 2 | **Láminas de la defensa** (4) | [PDF](trabajo_final/laminas/laminas%20defensa%20sucre.pdf) · [HTML](trabajo_final/laminas/index.html) | Problema, datos, reingeniería y solución, una idea por lámina |
| 3 | **Simulador «Sucre en red»** | [`simulador/`](simulador/) | Muestra el caso sobre el mapa de Sucre y deja cambiar los supuestos. Es lo nuevo de esta entrega |
| 4 | **Página de la defensa** (40 pasos) | [`trabajo_final/defensa/index.html`](trabajo_final/defensa/index.html) | Recorrido paso a paso, con lo que se dice en cada paso, de dónde sale cada cifra y un repaso final de decisiones |
| 5 | **Procesos BPMN 2.0** | [`trabajo_final/procesos/`](trabajo_final/procesos/) | 3 procesos AS-IS y 4 TO-BE, validados contra el esquema oficial de la OMG, con [vista previa en PNG](trabajo_final/procesos/vista_previa/) |
| 6 | **Gemelo digital** | [`trabajo_final/gemelo/index.html`](trabajo_final/gemelo/index.html) | Consola para probar configuraciones de andenes y despacho |
| 7 | **Mapa de terminales** | [`mapa_terminales.html`](mapa_terminales.html) | Ubicación de las terminales y las zonas de la ciudad |
| — | Enunciado del caso | [`Caso_Estudio_Reingenieria_Transporte_Sucre.pdf`](Caso_Estudio_Reingenieria_Transporte_Sucre.pdf) | El caso tal como lo planteó el docente |

Los PDF se ven directamente en GitHub. Las páginas HTML hay que abrirlas en la computadora (ver abajo).

---

## Cómo abrir las páginas

**Opción rápida (sin instalar nada más que Python 3).** Descargue el repositorio (botón verde *Code → Download ZIP*, o `git clone`). Desde la carpeta del proyecto:

```bash
python3 -m http.server 8000
```

Luego abra en el navegador:

| Página | Dirección |
|---|---|
| Simulador (con los resultados ya calculados) | http://127.0.0.1:8000/simulador/web/?modo=instantanea |
| Láminas | http://127.0.0.1:8000/trabajo_final/laminas/ |
| Página de la defensa | http://127.0.0.1:8000/trabajo_final/defensa/ |
| Gemelo digital | http://127.0.0.1:8000/trabajo_final/gemelo/ |
| Mapa de terminales | http://127.0.0.1:8000/mapa_terminales.html |

Las láminas, la página de la defensa y el gemelo también abren con doble clic. El simulador y el mapa necesitan el servidor, porque leen sus datos desde archivos.

**Simulador con el motor encendido (para cambiar cualquier valor).** Con el motor se pueden mover todos los supuestos, los andenes, los bloqueos y el año. Sin él, la página usa los resultados guardados y algunos controles quedan desactivados.

```bash
python3 -m venv .venv
.venv/bin/pip install numpy simpy
.venv/bin/python simulador/servidor.py
```

Abra **http://127.0.0.1:8765**. En Windows, use `.venv\Scripts\python` en lugar de `.venv/bin/python`.

---

## Guion sugerido para mostrarlo

Unos 15 minutos de exposición, más la demostración.

1. **El problema** (lámina I). Tres terminales que no se coordinan. Cuatro autoridades y ninguna coordina; el andén es «de cada empresa»; la información está en papel; las obras se hicieron sin modelo de demanda.
2. **Los datos** (lámina II). Solo fuentes públicas: 53 salidas publicadas, calles de OpenStreetMap, Censo 2024, reclamos ATT y prensa. Hallazgos: 17 buses para 12 andenes; el 86 % de la ciudad queda más lejos de Caza y Pesca.
3. **Dónde se aplicó la reingeniería** (lámina III). En tres niveles: optimizar procesos (horario único, planilla digital), rediseñarlos (turno de andén, rol interprovincial, contingencias) y rediseñar el sistema (andén por franja, Mesa de coordinación, obras con disparador). Aquí conviene mostrar el BPMN 11 (AS-IS) junto al 20 (TO-BE). La página de la defensa tiene una tabla para leer los símbolos BPMN.
4. **La solución** (lámina IV). Una terminal en tres edificios: Bs 4,2 M de inversión frente a Bs 56,5 M, Bs 5,6 M de ahorro social al año y nadie queda más lejos.
5. **Demostración en el simulador.** El botón de arriba a la derecha hace un recorrido guiado de 9 pasos. A mano, este orden funciona bien:
   - **Operación del día:** elegir la situación actual (A0) y reproducir la noche. Se ven las colas en la calle desde las 19:20. Cambiar a la propuesta D y comparar.
   - **Bloqueo:** programar un bloqueo de la salida sur (RN5) de 19:00 a 22:00 y ver cómo D lo absorbe con el despacho y la reserva de Caza y Pesca.
   - **Procesos:** los casos recorren los BPMN de hoy y los propuestos; se ve el cuello de botella y el ahorro por proceso.
   - **¿Y si…?:** mover un supuesto y ver si cambia la configuración ganadora. Cada riel marca dónde se da vuelta el resultado.
   - **Verificación:** el simulador recalcula las cifras del documento y las compara una por una.
6. **Preguntas.** Al final de la página de la defensa está la tabla «Repaso: cada decisión, qué descartamos y por qué», con el dato que sostiene cada decisión y el paso donde se ve.

---

## El simulador «Sucre en red»

Se hizo solo para este caso, para que alguien que no lee código vea el problema y la propuesta sobre el mapa y pruebe qué pasa si cambian los supuestos. Usa las salidas publicadas, las calles de OpenStreetMap, los supuestos del documento y las configuraciones A0 a D.

| Vista | Pregunta que responde |
|---|---|
| **Operación del día** | ¿Qué pasa hoy en las terminales hora a hora? Buses por las calles reales, colas, pasajeros y costo social |
| **Procesos** | ¿Cuánto tiempo y dinero se ahorra en cada proceso? Simula los BPMN AS-IS y TO-BE caso por caso |
| **Quién gana y quién pierde** | ¿Qué barrios quedan más cerca o más lejos con cada configuración? (233 zonas de 400 m) |
| **Futuro y transición** | ¿Cuándo conviene activar Caza y Pesca? Fases F0 a F4 y disparadores T1 a T3 |
| **¿Y si…?** | ¿Cambia la conclusión si un supuesto no es el que creemos? Quiebres, tornado y Monte Carlo |
| **Verificación** | ¿El simulador da las mismas cifras que el documento? |

En la última verificación registrada coincidieron **1.064 de 1.064 cifras** con el documento y con `trabajo_final/defensa/comprobar.js`. El motor está en Python con SimPy (`simulador/motor/`) y la interfaz es HTML, CSS y JavaScript sin dependencias (`simulador/web/`). Detalles en [`simulador/README.md`](simulador/README.md), decisiones de modelado en [`simulador/NOTAS_MOTOR.md`](simulador/NOTAS_MOTOR.md) y contrato entre motor e interfaz en [`simulador/CONTRATO_API.md`](simulador/CONTRATO_API.md).

---

## Datos, supuestos y límites

- Cada cifra lleva su estado: **verificado**, **reportado**, **estimado** o **supuesto**, con su fuente. Los 32 supuestos del documento tienen rango y se probaron en el Monte Carlo.
- La propuesta D gana por **Bs 3.315 al día** con los valores base. Cuatro supuestos podrían darle la victoria a A1 dentro de su rango plausible. Los cuatro describen la carga de la terminal interprovincial en la hora punta, así que esa es la primera medición de campo que conviene hacer.
- El horario interprovincial es **didáctico**: no hay un horario publicado. El modelo interdepartamental sí usa las 53 salidas listadas.
- No hay población por distrito del Censo 2024. El peso de cada zona son los metros de calle local que tiene.
- La capacidad de las terminales de destino es un supuesto: la prensa no publica cuántos andenes tienen.
- El Anexo A del documento trae la matriz de mediciones de campo para calibrar los supuestos.

---

## Estructura del repositorio

```
examen_final/
├── Caso_Estudio_Reingenieria_Transporte_Sucre.pdf   enunciado
├── analisis_inicial.md          primer análisis del caso y consultas al docente
├── modelo_eficiencia.md         modelo de costo social (máxima eficiencia)
├── Glosario_diagramas_Sucre.md  glosario y lectura de los diagramas
├── mapa_terminales.html         mapa interactivo (+ mapa_datos.json, modelo_resumen.json)
├── datos/                       53 salidas (CSV), horarios por empresa de ida y vuelta, calles OSM
├── modelo/                      scripts de simulación y optimización (SimPy, NumPy)
├── resultados/                  resultados en JSON que generan los scripts
├── figuras/                     figuras del documento
├── simulador/                   simulador «Sucre en red»
│   ├── servidor.py              servidor local (puerto 8765)
│   ├── motor/                   motor en Python + SimPy
│   ├── pruebas/                 pruebas del contrato
│   └── web/                     interfaz; web/datos/instantanea.json = resultados guardados
└── trabajo_final/
    ├── documento/               PDF final y sus fuentes en Markdown (partes/)
    ├── laminas/                 láminas de la defensa (HTML y PDF)
    ├── defensa/                 página de la defensa paso a paso y comprobar.js
    ├── procesos/                BPMN 2.0 AS-IS (10–12) y TO-BE (20–23), con vista previa
    ├── diagramas/               diagramas de sistema (contexto, causal, actores, DSM, gobernanza…)
    ├── gemelo/                  gemelo digital
    ├── gtfs/                    archivo GTFS de prototipo para Google Maps
    └── herramientas/            visor BPMN y esquemas XSD de la OMG
```

### Scripts de la defensa

| Script | Qué responde |
|---|---|
| `modelo/red_destinos.py` | Las diez rutas: cuál pesa en la punta de Sucre, a qué hora llega cada una y cómo afecta el despacho a cada destino |
| `modelo/viaje_completo.py` | El viaje completo en los nueve corredores con horario publicado, con tres políticas y 2.000 noches por política |
| `modelo/sensibilidad_csv.py` | Cuatro formas de leer las salidas repetidas del CSV; con una salida por empresa quedan 49 salidas y un pico de 15 |
| `modelo/caza_y_pesca.py` | Si Caza y Pesca fuera mucho más grande (de 12 andenes a ilimitados), ¿cambiaría la conclusión? |

---

## Cómo reproducir

```bash
python -m venv .venv && .venv/bin/pip install numpy simpy matplotlib lxml markdown-it-py
.venv/bin/python modelo/red_destinos.py
.venv/bin/python modelo/viaje_completo.py
.venv/bin/python modelo/sensibilidad_csv.py
.venv/bin/python modelo/caza_y_pesca.py
python3 trabajo_final/defensa/generar_datos_red.py         # copia los resultados a la página
node trabajo_final/defensa/comprobar.js                     # la página y Python dan los mismos números
.venv/bin/python trabajo_final/procesos/generar_procesos.py # BPMN validados contra el XSD de la OMG
.venv/bin/python trabajo_final/documento/generar_documento.py

# Simulador
.venv/bin/python -m unittest discover -s simulador/pruebas  # pruebas del motor
.venv/bin/python -m simulador.motor.verificar               # verificación completa (unos 50 s)
.venv/bin/python -m simulador.motor.exportar                # regenera la instantánea
```

Para generar las vistas previas de los BPMN y el PDF hace falta Chromium o Brave.

---

## Qué cambió en la entrega final

- **Simulador «Sucre en red»** (`simulador/`): motor en Python + SimPy y una interfaz sobre el mapa con seis vistas, recorrido guiado y modo sin motor.
- **Láminas de la defensa** (`trabajo_final/laminas/`): cuatro láminas en HTML y PDF.
- **Página de la defensa:** una tabla para leer los símbolos BPMN y una tabla final de repaso de decisiones.
- **BPMN 20 (TO-BE despacho):** agrega la coordinación con la terminal de destino: aviso de la hora estimada y andén confirmado o prestado.
- **Potosí** pasa a ser una prueba de sensibilidad: que el mismo bus haga la vuelta de las 12:30 no está verificado.
- **Anexo de la defensa:** con 49 salidas cambia la asignación exacta, no la recomendación. La mejora en destino viene de habilitar capacidad allí.
- **Documento final** regenerado con esos cambios (84 páginas).
