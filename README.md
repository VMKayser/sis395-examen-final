# SIS-395 · Examen final: reingeniería del transporte terrestre de Sucre

**Una terminal en tres edificios: de tres instalaciones sueltas a un sistema coordinado.**

Integrantes:

- Choque Barrientos Juan Manuel
- Gutiérrez Montiel Daniel
- Valencia Medina Freddy Daniel

## Contenido

| Carpeta | Qué hay |
|---|---|
| `datos/` | Salidas del CSV y horarios por empresa de Tickets Bolivia, de ida y de vuelta (consulta del 02-12-2026) |
| `modelo/` | Scripts de simulación y optimización |
| `resultados/` | Resultados en JSON que generan los scripts |
| `trabajo_final/documento/` | Documento final (PDF) y sus fuentes en Markdown |
| `trabajo_final/procesos/` | Procesos AS-IS y TO-BE en BPMN 2.0, con vista previa en PNG |
| `trabajo_final/defensa/` | Página de la defensa, paso a paso |
| `trabajo_final/gemelo/` | Gemelo digital |

## Lo que se agregó para la defensa

| Script | Qué responde |
|---|---|
| `modelo/red_destinos.py` | Las diez rutas: cuál pesa en la punta de Sucre, a qué hora llega cada una y cómo afecta el despacho a cada destino |
| `modelo/viaje_completo.py` | El viaje completo en los nueve corredores con horario publicado, con tres políticas y 2.000 noches por política |
| `modelo/sensibilidad_csv.py` | Cuatro formas de leer las salidas repetidas del CSV; con una salida por empresa quedan 49 salidas y un pico de 15 |
| `modelo/caza_y_pesca.py` | Si Caza y Pesca fuera mucho más grande (de 12 andenes a ilimitados), ¿cambiaría la conclusión? |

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
```

Para generar las vistas previas de los BPMN y el PDF hace falta Chromium o Brave.
