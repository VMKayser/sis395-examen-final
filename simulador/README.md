# Sucre en red — simulador del sistema de terminales

Simulador hecho solo para el caso de estudio. Recibe las salidas publicadas, las calles de OpenStreetMap, los supuestos del documento y las configuraciones A0 a D. Con eso dibuja la ciudad y muestra cada bus y cada pasajero durante un día completo. Sirve para que alguien que no lee código vea el problema y la propuesta, y pruebe qué pasa si cambian los supuestos.

## Cómo abrirlo

Desde la carpeta `examen_final/`:

```bash
.venv/bin/python simulador/servidor.py
```

Después abra **http://127.0.0.1:8765** en el navegador. Con el motor encendido se puede mover todo: supuestos, andenes, asignación, bloqueos (cualquier salida, hora y duración), política interprovincial, año y crecimiento.

### Sin motor (respaldo para la defensa)

Si Python no está disponible, la interfaz carga `web/datos/instantanea.json`. Ese archivo guarda los resultados ya calculados de:

- las 7 configuraciones con los 6 eventos;
- el bloqueo de la RN5 sur de 19:00 a 22:00 para A0 y D;
- el Monte Carlo;
- la comparación de las siete configuraciones en los seis eventos y la sensibilidad del día normal (vista «¿Y si…?», con las palancas fijas en los valores base);
- la transición en los tres ritmos de crecimiento;
- la verificación completa.

Para servir la carpeta basta cualquier servidor estático:

```bash
python3 -m http.server -d simulador/web 8000
```

Abra **http://127.0.0.1:8000**. Si no encuentra el motor, la interfaz pasa sola al modo sin motor. Para forzarlo, agregue `?modo=instantanea` a la dirección. En este modo los controles que necesitan el motor quedan desactivados.

Para regenerar la instantánea después de cambiar datos o supuestos (tarda unos minutos):

```bash
.venv/bin/python -m simulador.motor.exportar
```

## Qué muestra cada vista

| Vista | Pregunta que responde |
|---|---|
| **Operación del día** | ¿Qué pasa hoy en las terminales hora a hora? El mapa anima los buses por las calles reales, las colas en la calle y los pasajeros que llegan desde sus barrios. El panel derecho da el costo social y los indicadores frente a la situación actual. Abajo están la línea del día y el detalle de andenes minuto a minuto. |
| **Procesos** | ¿Cuánto tiempo y dinero se ahorra en cada proceso? Simula caso por caso los BPMN 2.0 del trabajo, el de hoy y el propuesto: venta y embarque (10 → 21), despacho de buses (11 → 20), salida interprovincial (12 → 22) y contingencias (sin protocolo → 23). Los casos se mueven sobre el diagrama, cada tarea muestra su cola y se marca el cuello de botella. Debajo: tiempo por caso, tiempo que no agrega valor, costo por caso, ahorro al año y uso de cada recurso. |
| **Quién gana y quién pierde** | ¿Qué barrios quedan más lejos o más cerca de su terminal con cada configuración? La ciudad se divide en 233 zonas de 400 m. |
| **Futuro y transición** | ¿Cuándo conviene activar Caza y Pesca? Muestra las fases F0 a F4 y los disparadores T1, T2 y T3, con el año en que se cumplen según el crecimiento (T1: 2037 con crecimiento alto, 2055 con el base). |
| **¿Y si…?** | ¿Cambia la conclusión si un supuesto no es el que creemos? Muestra al instante qué configuración sale más barata y por cuánto. Las palancas son los seis supuestos que más pesan, y cada riel marca en qué valor gana otra configuración (el quiebre) y cuál es el rango plausible. El tornado ordena los supuestos por cuánto mueven la ventaja de la propuesta. Al final, el Monte Carlo sortea todos a la vez. |
| **Verificación** | ¿El simulador da las mismas cifras que el documento? Recalcula cada cifra publicada y la compara con su valor. |

**Recorrido guiado.** El botón de arriba a la derecha recorre el caso en 9 pasos con las cifras en vivo. Para abrir la página directo en el recorrido, agregue `?guia=1` a la dirección. Para saltar la pantalla de bienvenida, agregue `?portada=0`.

**Panel izquierdo.** El escenario se arma en seis pasos numerados: organización de las terminales, día, bloqueo, salidas interprovinciales, año y supuestos. Cada paso se pliega y muestra en su cabecera lo elegido. Un paso con el número oscuro tiene algo distinto de la situación base. En «Supuestos», los cambiados aparecen como fichas que se quitan con un clic. Cada supuesto muestra su peso sobre el resultado (de una a tres barras) y, si lo tiene, el valor en que cambia la configuración más barata.

**Teclado:**

- **Espacio:** reproducir o pausar.
- **← →:** avanzar o retroceder 5 minutos (con Mayús, 30).
- **Esc:** cerrar ventanas.

**Ratón:**

- Clic en un bus: la cámara lo sigue.
- Clic en una salida de carretera: programar un bloqueo.
- Clic en una terminal: abrir sus andenes.

## Verificación

- **Rápida** (al abrir la vista, menos de 1 s): 193 cifras de costo social, territorio, presupuesto, demanda, capacidad de Caza y Pesca, sensibilidad del horario y andenes.
- **Completa** (unos 50 s): 1.064 cifras. Repite además las simulaciones históricas de andenes, los escenarios de estrés, el modelo interprovincial, el multicriterio y los 486 valores de viaje completo. También ejecuta `trabajo_final/defensa/comprobar.js` con Node.js si está instalado.

Estado al cierre de esta versión: **1.064 de 1.064 coinciden**, y la comprobación con Node.js no encontró diferencias.

## Límites que conviene decir en voz alta

- El horario interprovincial es **didáctico**: los destinos y las horas son de ejemplo, porque no hay un horario publicado. El modelo interdepartamental sí usa las 53 salidas listadas.
- Cada supuesto lleva su estado en la interfaz: *reportado*, *supuesto del trabajo* o *supuesto del simulador*. Los de simulador (velocidad urbana, retención máxima por bloqueo, porcentaje de pasajeros avisados, etc.) esperan medición de campo.
- No hay población por distrito del Censo 2024. El peso de cada zona son los metros de calle local que tiene.
- Las distancias son por calle sobre OpenStreetMap. El grafo no respeta el sentido de las vías.
- El costo social es el de un día tipo, según el modelo de eficiencia del documento. Los efectos de un bloqueo se miden aparte, en los indicadores de operación.
- La mayoría de las duraciones de los procesos (averiguar horarios, buscar el bus, revisar documentos, con cuánta anticipación llega el pasajero…) no tienen un promedio publicado para Sucre. Van marcadas como *supuesto* y se mueven en la misma vista. Cuatro valores se apoyan en cifras publicadas:
  - vender un pasaje: 1,5 min, a partir de los 0,86 a 1,20 min por persona medidos en la terminal de Popayán, con un vendedor por empresa (Narváez-Gómez y otros, 2018);
  - pagar la tasa: 15 s, a partir de los 5,4 s de una boletería de tarifa única (Putranto, 2010);
  - el embarque por pasajero: 2,7 a 5,9 s según estudios de transporte;
  - el costo del personal: salario mínimo 2026, Bs 3.300.
- En la venta, más de la mitad del ahorro sale del tiempo que hoy toma averiguar horarios (supuesto: 20 min, entre 10 y 45). Con 10 min el ahorro baja a Bs 10.700 por día; con 45 sube a Bs 28.200. Es la primera medición que conviene hacer en campo.
- La propuesta D gana por **Bs 3.315 al día** con los valores base. La vista «¿Y si…?» muestra que cuatro supuestos pueden darle la victoria a A1 sin salir de su rango plausible: coincidencia de las dos horas punta (quiebre en 74 %), salidas interprovinciales en la hora punta (22 %), oferta interprovincial actual (77,8 salidas/día) y permanencia del bus interprovincial (88,9 min). Los cuatro describen la carga de la terminal interprovincial en la hora punta, así que esa medición es la que decide entre D y A1. Las cifras son las de E1 con los valores base.

## Archivos

```
simulador/
  servidor.py          servidor local (biblioteca estándar) en el puerto 8765
  CONTRATO_API.md      contrato entre el motor y la interfaz
  NOTAS_MOTOR.md       decisiones de modelado del motor
  motor/               motor en Python + SimPy (operación, costo, territorio, transición, verificación)
  pruebas/             pruebas del contrato: .venv/bin/python -m unittest discover -s simulador/pruebas
  web/                 interfaz (HTML, CSS y JavaScript sin dependencias ni compilación)
    datos/instantanea.json   resultados guardados para el modo sin motor
```
