"""Fuentes del caso y catálogo de entradas editables."""

import csv
import json
from collections import Counter, defaultdict, deque
from functools import cache
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
TERMINALES = ("DEP", "INT", "NUE")
GRUPOS = ("ID-Sur", "ID-La Paz", "ID-Norte", "IP-Este", "IP-Sur", "IP-Norte", "IP-Noroeste")
REPARTO_IP = (0.55, 0.20, 0.15, 0.10)
CATEGORIAS = ("Demanda", "Pasajeros", "Buses", "Terminales", "Costos", "Ciudad")
CATEGORIA_VENTA = "Proceso: venta y embarque"
CATEGORIA_DESPACHO = "Proceso: despacho de buses"
CATEGORIA_IP = "Proceso: interprovincial"
CATEGORIA_CONTINGENCIAS = "Proceso: contingencias"
CATEGORIAS += (CATEGORIA_VENTA, CATEGORIA_DESPACHO, CATEGORIA_IP, CATEGORIA_CONTINGENCIAS)
POLITICAS = {
    "horario_operador": "Cada operador pone su horario (hoy)",
    "rol_compartido": "Rol compartido por destino (propuesta)",
    "por_llenado": "Sale cuando se llena",
}
CRECIMIENTOS = {"bajo": -0.0208, "base": 0.0107, "alto": 0.03}
CONFIGURACIONES = {
    "A0": ("Situación actual", "Cada terminal opera por su cuenta.", ("DEP",) * 3 + ("INT",) * 4, False, False),
    "A1": ("Continuidad con despacho", "Se mantienen las rutas y se coordinan las horas de andén.", ("DEP",) * 3 + ("INT",) * 4, True, False),
    "D": ("Una terminal en tres edificios", "Complejo noreste integrado con Caza y Pesca en reserva activa.", ("DEP", "DEP", "INT", "DEP", "DEP", "INT", "DEP"), True, False),
    "B1": ("Interdepartamental a Caza y Pesca", "Los viajes interdepartamentales se trasladan a Caza y Pesca.", ("NUE",) * 3 + ("INT",) * 4, True, False),
    "B2": ("Interprovincial a Caza y Pesca", "Los viajes interprovinciales se trasladan a Caza y Pesca.", ("DEP",) * 3 + ("NUE",) * 4, True, False),
    "C1": ("Red por corredores", "Los servicios del sur, La Paz y los interprovinciales del este se concentran en Caza y Pesca.", ("NUE", "NUE", "DEP", "NUE", "NUE", "INT", "INT"), True, False),
    "C2": ("Red por corredores con vía sur", "Al reparto de C1 se añade la vía directa a la RN5 sur.", ("NUE", "NUE", "DEP", "NUE", "NUE", "INT", "INT"), True, True),
}
PROPUESTA = "D"
EVENTOS = {
    "E1": ("Día normal", "Se utilizan las 53 salidas interdepartamentales listadas.", "datos/salidas_interdepartamentales.csv"),
    "E2": ("Temporada alta", "Desde las 16:00 se duplica la oferta interdepartamental.", "Correo del Sur, 15-07-2018"),
    "E3": ("Retorno de Todos Santos", "Desde las 16:00 se multiplica por 2,5 la oferta interdepartamental.", "Correo del Sur, 05-11-2018"),
    "E4": ("Día siguiente a un bloqueo del sur", "La oferta del sur se duplica y los otros corredores agregan un 30 %.", "Modelo de estrés, sección 6.4.3"),
    "E5": ("Departamental no disponible", "Se redistribuyen los servicios de la departamental entre las terminales disponibles.", "Contingencia, sección 6.4.3"),
    "E6": ("Falla del sistema de despacho", "Se opera con el rol en papel y sin llamado coordinado.", "Contingencia, sección 6.4.3"),
}
SALIDAS_VIALES = {
    "S": ("RN5 sur (Puente Méndez)", "Potosí, Tarija, Villazón, Uyuni y Oruro vía Potosí"),
    "N": ("RN5 norte (Puente Sacramento)", "Aiquile, Cochabamba y Santa Cruz"),
    "SE": ("F6 sudeste (doble vía Yamparáez)", "Yamparáez, Tarabuco y Zudáñez"),
    "NO": ("RN6 noroeste (Ravelo)", "Ravelo, Llallagua y La Paz vía Ravelo"),
}
SALIDA_POR_GRUPO = dict(zip(GRUPOS, ("S", "S", "N", "SE", "S", "N", "NO")))
DESTINOS_IP = {
    "IP-Este": ("Tarabuco", "Zudáñez", "Padilla"),
    "IP-Sur": ("Yotala", "Icla", "Camargo"),
    "IP-Norte": ("Puente Arce", "Presto", "Aiquile"),
    "IP-Noroeste": ("Ravelo", "Ocurí", "Llallagua"),
}
CAPACIDADES = dict(zip((*TERMINALES, "D3"), ("andenes_dep", "andenes_int", "andenes_nue", "andenes_d3")))

# Mismo orden del catálogo del gemelo para que las comparaciones sean fáciles de revisar.
DETALLES = {
    "factor_salidas_id": ("Salidas interdepartamentales adicionales", "Demanda", "Un valor mayor agrega viajes que pueden faltar en el horario publicado."),
    "asientos": ("Asientos por bus", "Buses", "Más asientos permiten atender a más viajeros por salida."),
    "ocup_id": ("Ocupación interdepartamental", "Demanda", "Un valor mayor significa más viajeros por salida interdepartamental."),
    "salidas_ip": ("Oferta interprovincial actual", "Demanda", "Más salidas actuales representan más oferta y una mayor demanda si se mantiene la ocupación."),
    "ocup_ip": ("Ocupación interprovincial actual", "Demanda", "Un valor mayor indica que los operadores atienden a más viajeros con la misma oferta."),
    "s_ravelo": ("Viajes a La Paz por Ravelo", "Ciudad", "Un valor mayor envía más buses de La Paz por la salida noroeste."),
    "vot": ("Valor del tiempo del pasajero", "Pasajeros", "Cuanto más vale el tiempo, más pesan las esperas y los viajes largos a la terminal."),
    "pasaje_micro": ("Pasaje del micro", "Pasajeros", "Un pasaje más caro encarece llegar a la terminal y cambiar de terminal."),
    "v_micro": ("Velocidad del micro", "Ciudad", "Un micro más rápido reduce el tiempo de acceso y de traslado entre terminales."),
    "espera_acceso": ("Espera y caminata para tomar el micro", "Pasajeros", "Si el micro toma más tiempo en llegar, sube el costo de acceder a la terminal."),
    "desvio_micro": ("Desvío del micro", "Ciudad", "Un valor mayor representa recorridos de micro más largos que el camino por calle más corto."),
    "diesel": ("Precio del diésel", "Costos", "Un litro más caro aumenta el costo de mover cada bus."),
    "consumo_bus": ("Consumo urbano del bus", "Buses", "Un bus que consume más combustible cuesta más y emite más al recorrer la ciudad."),
    "otros_bus": ("Otros gastos del bus", "Costos", "Un valor mayor aumenta lo que se paga por mantenimiento, llantas y tiempo del conductor."),
    "externalidad": ("Costo del tráfico de buses", "Ciudad", "Un valor mayor da más peso a la congestión, las emisiones y el desgaste de calles."),
    "transb_ip_id": ("Conexiones desde buses interprovinciales", "Pasajeros", "Más viajeros necesitan cambiar de terminal cuando su siguiente bus sale de otro edificio."),
    "transb_id_id": ("Conexiones entre buses interdepartamentales", "Pasajeros", "Más viajeros entre departamentos necesitan trasladarse cuando sus buses usan edificios distintos."),
    "penal_transb": ("Tiempo extra de conexión sin coordinación", "Pasajeros", "Más minutos hacen más costosos los cambios de terminal cuando cada operador trabaja por separado."),
    "penal_transb_sis": ("Tiempo extra de conexión coordinada", "Pasajeros", "Más minutos hacen más costosos los cambios de terminal aun con información y horarios integrados."),
    "capex_accesos": ("Obras de acceso a Caza y Pesca", "Costos", "Un monto mayor encarece habilitar Caza y Pesca para servicios regulares."),
    "capex_equip": ("Equipamiento de Caza y Pesca", "Costos", "Un monto mayor encarece equipar el edificio para recibir pasajeros."),
    "capex_via_sur": ("Construcción de la vía sur", "Costos", "Si la vía cuesta más, hace falta más inversión para habilitarla."),
    "factor_via": ("Longitud de la vía sur", "Ciudad", "Un valor mayor alarga el recorrido estimado por la nueva vía."),
    "tasa": ("Tasa para comparar inversiones", "Costos", "Una tasa mayor eleva el costo diario asignado a las inversiones."),
    "opex_nue": ("Operación diaria de Caza y Pesca", "Costos", "Más gasto en servicios y personal encarece mantener Caza y Pesca en operación regular."),
    "ocio_nue": ("Vigilancia de Caza y Pesca sin uso regular", "Costos", "Más gasto en vigilancia y cuidado cuesta incluso cuando el edificio no tiene salidas regulares."),
    "opex_dep": ("Operación diaria de la departamental", "Costos", "Más gasto diario encarece las alternativas que usan la departamental."),
    "opex_int": ("Operación diaria de la interprovincial", "Costos", "Más gasto diario encarece las alternativas que usan la interprovincial."),
    "capex_d3": ("Construcción de la cuarta terminal D-3", "Costos", "Un costo mayor encarece la variante analítica que traslada los viajes al ex aeropuerto."),
    "opex_d3": ("Operación diaria de la cuarta terminal D-3", "Costos", "Más gasto diario encarece mantener abierta la terminal de la variante D-3."),
    "andenes_dep": ("Andenes de la departamental", "Terminales", "Más puestos permiten embarcar más buses a la vez en la departamental."),
    "andenes_int": ("Andenes de la interprovincial", "Terminales", "Más puestos dan más espacio para embarcar buses en la interprovincial."),
    "andenes_nue": ("Andenes de Caza y Pesca", "Terminales", "Más puestos dan más espacio a los servicios regulares o de contingencia en Caza y Pesca."),
    "andenes_d3": ("Andenes de la cuarta terminal D-3", "Terminales", "Más puestos reducen el riesgo de falta de espacio en la variante D-3."),
    "perm_id": ("Permanencia habitual del bus interdepartamental", "Buses", "Una permanencia mayor hace que cada bus ocupe su puesto por más tiempo."),
    "perm_ip": ("Permanencia habitual del bus interprovincial", "Buses", "Si cada bus se queda más tiempo, el siguiente puede tener que esperar un puesto."),
    "pico_ip": ("Salidas interprovinciales en la hora punta", "Demanda", "Con más servicios en la hora punta sube la presión estimada sobre los andenes."),
    "solape": ("Coincidencia de las dos horas punta", "Demanda", "Cuando coinciden más salidas de ambos servicios se necesitan más puestos al mismo tiempo."),
    "red_despacho": ("Andenes requeridos con despacho", "Terminales", "Un valor menor representa un horario más repartido y menos andenes requeridos en la punta."),
    "capex_sistema": ("Inversión para instalar el despacho", "Costos", "Un monto mayor encarece instalar software, pantallas y conexiones con los operadores."),
    "opex_sistema": ("Costo diario del despacho", "Costos", "Un costo diario mayor encarece dar soporte al despacho y al aviso de salidas."),
    "penal_anden": ("Costo de faltar un andén", "Costos", "Un valor mayor da más peso a las alternativas que no tienen espacio suficiente para embarcar."),
}

NUEVOS = {
    # Base, bajo, alto, unidad, estado, fuente, nombre, categoría, explicación.
    "perm_despacho": (25, 20, 35, "min", "supuesto", "modelo/simular_andenes.py, PERM_SIS", "Permanencia con llamado a andén", "Buses", "Si el llamado reserva más minutos por bus, hay menos andenes disponibles para otros servicios."),
    "embarque_min": (18, 12, 25, "min", "supuesto", "modelo/simular_andenes.py, EMB_MIN", "Tiempo mínimo de embarque", "Buses", "Si subir pasajeros y equipaje toma más tiempo, un bus que entró tarde sale más tarde."),
    "max_corrimiento": (30, 15, 45, "min", "supuesto", "modelo/simular_andenes.py, turnos", "Cambio máximo de hora", "Buses", "Si se permite mover más minutos cada salida, el despacho tiene más opciones para evitar colas."),
    "puestos_frente_dep": (3, 2, 5, "puestos", "reportado", "modelo/simular_andenes.py, PUESTOS_ESPERA_DEP", "Puestos de espera frente a la departamental", "Terminales", "Más puestos permiten que una mayor parte de la fila espere frente al edificio."),
    "llegada_pax_id": (25, 15, 40, "min", "supuesto", "Supuesto del simulador, sin conteo de campo", "Anticipación del pasajero interdepartamental", "Pasajeros", "Si los viajeros llegan más temprano pasan más tiempo dentro de la terminal."),
    "velocidad_bus_urbana": (22, 14, 30, "km/h", "supuesto", "Supuesto del simulador para tráfico urbano", "Velocidad urbana del bus", "Buses", "Un bus más rápido tarda menos en pasar de la terminal a la carretera."),
    "retencion_max_bloqueo": (120, 60, 180, "min", "supuesto", "Supuesto del simulador para contingencia sin despacho", "Espera máxima del bus por bloqueo", "Buses", "Una espera máxima mayor mantiene ocupados los andenes por más tiempo antes de cancelar un servicio."),
    "aviso_bloqueo": (0.8, 0.5, 1, "fracción", "supuesto", "Supuesto del simulador para aviso de contingencia", "Pasajeros avisados cuando hay bloqueo", "Pasajeros", "Cuantos más pasajeros reciben el aviso, menos esperan en la terminal mientras su corredor está bloqueado."),
    "informados_ip_hoy": (0.3, 0.15, 0.5, "fracción", "supuesto", "modelo/interprovincial.py, INFORMADOS_ASIS", "Pasajeros que conocen el horario actual", "Pasajeros", "Más viajeros pueden llegar cerca de la hora de salida y pasar menos tiempo esperando."),
    "informados_ip_rol": (0.7, 0.4, 0.9, "fracción", "supuesto", "modelo/interprovincial.py, INFORMADOS_TOBE", "Pasajeros que conocen el rol compartido", "Pasajeros", "Difundir mejor el rol compartido permite que más viajeros lleguen pocos minutos antes de su bus."),
    "ocup_meta_ip": (0.5, 0.4, 0.7, "fracción", "supuesto", "modelo/interprovincial.py, rol compartido", "Ocupación buscada con el rol compartido", "Demanda", "Una meta mayor agrupa más pasajeros por bus y permite programar menos salidas."),
    "espera_max_llenado": (60, 30, 120, "min", "supuesto", "Supuesto didáctico del simulador", "Espera máxima para llenar el bus", "Pasajeros", "Ampliar la espera máxima da más tiempo para llenar el bus antes de que deba salir."),
    "co2_diesel": (2.68, 2.6, 2.75, "kg CO₂/L", "supuesto", "modelo/multicriterio.py, factor de emisiones", "Emisiones por litro de diésel", "Ciudad", "Un valor mayor aumenta las emisiones calculadas para la misma cantidad de combustible."),
    "consumo_ralenti": (2, 1, 3, "L/h", "supuesto", "modelo/multicriterio.py, consumo en espera", "Consumo del motor mientras el bus espera", "Buses", "Un valor mayor aumenta el combustible y las emisiones de los buses detenidos."),
    "financiamiento_via_sur": (0, 0, 140000000, "Bs", "supuesto", "Entrada de escenario para el disparador T3, sección 8.5", "Financiamiento confirmado para la vía sur", "Costos", "Cuando el monto comprometido alcanza el presupuesto de la vía, se cumple el disparador de financiamiento."),
}


# Valores de partida para comparar los procesos. La matriz del Anexo A permite medirlos en campo.
CAMPO = "Supuesto del simulador, pendiente de medición con la matriz del Anexo A"
SUPUESTOS_PROCESOS = (
    ("pr_t_info_hoy", "Averiguar horarios y precios por su cuenta", 20, 10, 45, "min", "supuesto", CATEGORIA_VENTA,
     "BPMN 10, nota ①; medir con la matriz del Anexo A", "En línea figuran 53 salidas de algunas empresas y falta un horario único."),
    ("pr_t_recorrer", "Recorrer ventanillas comparando salidas", 8, 4, 15, "min", "supuesto", CATEGORIA_VENTA,
     CAMPO, "El pasajero recorre las ventanillas de la terminal departamental para comparar precios y horarios."),
    ("pr_p_sin_asiento", "Pasajeros que no encuentran asiento en la salida que querían", 0.15, 0.05, 0.35, "fracción", "supuesto", CATEGORIA_VENTA,
     CAMPO, "Cuando aumenta la demanda, más pasajeros tienen que buscar otra salida."),
    ("pr_t_otra_salida", "Elegir otra salida u otra empresa", 6, 3, 12, "min", "supuesto", CATEGORIA_VENTA,
     CAMPO, "Si se agotan los asientos, el pasajero dedica más tiempo a buscar otra opción."),
    ("pr_compra_anticipada", "Pasajeros que compraron el pasaje otro día", 0.4, 0.2, 0.6, "fracción", "supuesto", CATEGORIA_VENTA,
     CAMPO, "Esos pasajeros evitan la fila de la ventanilla el día del viaje."),
    ("pr_margen_compra_hoy", "Minutos de más con que llega hoy quien aún debe comprar", 20, 10, 40, "min", "supuesto", CATEGORIA_VENTA,
     CAMPO + ". Hoy el pasajero no sabe cuánto tardará en recorrer, conseguir asiento y pagar la tasa.",
     "Quien aún debe comprar suma este margen a su anticipación de llegada."),
    ("pr_margen_compra_prop", "Minutos de más con que llega con la propuesta quien aún debe pagar", 5, 3, 15, "min", "supuesto", CATEGORIA_VENTA,
     CAMPO + ". Con la salida y el asiento elegidos en el sistema, solo paga y confirma.",
     "Quien aún debe pagar o confirmar suma este margen a su anticipación de llegada."),
    ("pr_t_venta", "Vender el pasaje en ventanilla (nombre, CI y asiento)", 1.5, 0.9, 3, "min", "estimado", CATEGORIA_VENTA,
     "Narváez-Gómez, Ordoñez-Luna y Paz-Ruiz (2018), Publicaciones e Investigación 12(2): 35-43. En la terminal de Popayán, "
     "cada empresa vende con un vendedor (M/M/1) en 0,86 a 1,20 min por persona. Se suma medio minuto por anotar nombre, CI y asiento.",
     "La duración estimada incluye la venta y el registro de los datos del pasajero."),
    ("pr_t_planilla", "Anotar al pasajero en la planilla de papel", 1, 0.5, 2, "min", "supuesto", CATEGORIA_VENTA,
     "BPMN 10, nota ②; duración supuesta", "La empresa vuelve a anotar los datos del pasajero después de vender el boleto."),
    ("pr_t_tasa", "Cobrar la tasa de uso de la terminal", 0.25, 0.1, 0.5, "min", "estimado", CATEGORIA_VENTA,
     "Putranto (2010): 5,4 s por pasajero en una boletería de tarifa única. En Sucre se paga en efectivo y se entrega comprobante, por eso 15 s.",
     "Un cobro más lento prolonga la fila de la tasa de uso."),
    ("pr_puestos_tasa", "Puestos de cobro de la tasa de uso", 2, 1, 4, "puestos", "supuesto", CATEGORIA_VENTA,
     CAMPO, "Cada puesto adicional puede atender a otro pasajero al mismo tiempo."),
    ("pr_t_buscar_bus", "Buscar el bus sin saber el andén", 5, 2, 10, "min", "supuesto", CATEGORIA_VENTA,
     "BPMN 10, nota ③; duración supuesta", "El pasajero debe ubicar el bus cuando el andén no se anuncia."),
    ("pr_t_embarque_pax", "Embarcar un pasajero con su equipaje", 0.4, 0.2, 0.8, "min", "estimado", CATEGORIA_VENTA,
     "TCRP; Springer, BRT; ajuste supuesto por equipaje", "Subir a un bus toma entre 2,7 y 5,9 segundos; el equipaje de un viaje largo prolonga ese tiempo."),
    ("pr_t_info_sistema", "Consultar el horario único", 2, 1, 5, "min", "supuesto", CATEGORIA_VENTA,
     "BPMN 21; duración supuesta", "Consultar por web, WhatsApp o mapas ayuda a ubicar la salida desde un solo horario."),
    ("pr_t_ir_anden", "Ir al andén indicado", 2, 1, 4, "min", "supuesto", CATEGORIA_VENTA,
     CAMPO, "El pasajero camina al andén que indica el aviso."),
    ("pr_t_asignar", "Asignar andén a ojo", 1, 0.5, 3, "min", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "El encargado busca un andén libre al llegar el bus."),
    ("pr_t_estacionar", "Maniobrar y estacionar en el andén", 2, 1, 4, "min", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "La maniobra ocupa el andén antes de que suban los pasajeros."),
    ("pr_p_excepcional", "Buses que embarcan al frente en la punta", 0.2, 0, 0.5, "fracción", "supuesto", CATEGORIA_DESPACHO,
     "BPMN 11, nota ⑤; proporción supuesta", "En picos se ha reportado embarque excepcional al frente."),
    ("pr_p_revision", "Salidas que el control revisa (muestreo)", 0.3, 0.1, 0.6, "fracción", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "Si se revisan más salidas, aumenta el trabajo del control."),
    ("pr_t_revision", "Revisar hoja de ruta y planilla", 3, 2, 6, "min", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "El inspector compara los documentos antes de la salida."),
    ("pr_p_docs_mal", "Salidas con documentos a corregir", 0.1, 0.03, 0.2, "fracción", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "Entre las salidas revisadas, algunas requieren corregir los datos."),
    ("pr_t_corregir", "Corregir los documentos", 8, 4, 15, "min", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "El bus puede salir tarde mientras la empresa corrige los documentos."),
    ("pr_t_autorizar", "Autorizar y anotar en el cuaderno", 1.5, 1, 3, "min", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "El control deja constancia de la hora de salida en el cuaderno."),
    ("pr_t_autorizar_tableta", "Autorizar la salida en la tableta", 0.3, 0.2, 0.5, "min", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "El despachador confirma la salida con la lista ya cargada."),
    ("pr_p_reasignar", "Turnos que necesitan otro andén", 0.05, 0, 0.15, "fracción", "supuesto", CATEGORIA_DESPACHO,
     CAMPO, "Si el andén previsto sigue ocupado, se elige otro disponible."),
    ("pr_t_preguntar", "Preguntar qué bus sale a su destino", 3, 1, 8, "min", "supuesto", CATEGORIA_IP,
     CAMPO, "El pasajero dedica tiempo a averiguar quién cubre su destino."),
    ("pr_t_pago_ip", "Pagar el pasaje al voceador", 1, 0.5, 2, "min", "supuesto", CATEGORIA_IP,
     CAMPO, "El voceador cobra a un pasajero a la vez."),
    ("pr_espera_voceo", "Espera del bus antes de volver a vocear", 10, 5, 20, "min", "reportado", CATEGORIA_IP,
     "BPMN 12, «Esperar 10 min más»", "El voceador vuelve a anunciar la salida al pasar ese intervalo."),
    ("pr_t_reaccion_hoy", "Tiempo hasta que cada empresa decide qué hacer (sin protocolo)", 45, 20, 90, "min", "supuesto", CATEGORIA_CONTINGENCIAS,
     CAMPO, "Cada empresa decide por su cuenta y los pasajeros se enteran en la terminal."),
    ("pr_t_evaluar", "Evaluar el escenario con el tablero", 15, 5, 30, "min", "supuesto", CATEGORIA_CONTINGENCIAS,
     CAMPO, "El comité revisa qué rutas y terminales pueden seguir operando."),
    ("pr_t_reprogramar", "Suspender y reprogramar las salidas del corredor", 20, 10, 40, "min", "supuesto", CATEGORIA_CONTINGENCIAS,
     CAMPO, "Se buscan nuevas horas para las salidas afectadas por el bloqueo."),
    ("pr_t_abrir_cyp", "Abrir Caza y Pesca para el corredor sur", 90, 45, 180, "min", "supuesto", CATEGORIA_CONTINGENCIAS,
     CAMPO, "Preparar el edificio demora el traslado de las salidas."),
    ("pr_t_abrir_andenes", "Abrir andenes para unidades extra", 30, 15, 60, "min", "supuesto", CATEGORIA_CONTINGENCIAS,
     CAMPO, "Abrir más puestos permite atender las salidas adicionales."),
    ("pr_t_avisar", "Reasignar turnos y avisar a choferes y pasajeros", 5, 2, 10, "min", "supuesto", CATEGORIA_CONTINGENCIAS,
     CAMPO, "Un aviso temprano permite que se conozcan antes los nuevos turnos."),
    ("pr_t_cerrar", "Cerrar la contingencia y registrar lecciones", 30, 15, 60, "min", "supuesto", CATEGORIA_CONTINGENCIAS,
     CAMPO, "El comité confirma el retorno al servicio habitual y anota lo que aprendió."),
    ("pr_costo_hora_personal", "Costo de una hora de personal", 22, 17, 30, "Bs/h", "estimado", "Costos",
     "Swissinfo y Bloomberg Línea, diciembre de 2025; cálculo del simulador", "Se toma el salario mínimo de 2026 de Bs 3.300, más 30 % de cargas, repartido en 192 horas al mes."),
)
PARAMETROS_PROCESOS = frozenset(fila[0] for fila in SUPUESTOS_PROCESOS)
NUEVOS.update({id_: (base, bajo, alto, unidad, estado, fuente, nombre, categoria, explicacion)
               for id_, nombre, base, bajo, alto, unidad, estado, categoria, fuente, explicacion in SUPUESTOS_PROCESOS})


@cache
def leer_json(ruta):
    with (RAIZ / ruta).open(encoding="utf-8") as archivo:
        return json.load(archivo)


@cache
def leer_csv(nombre):
    with (RAIZ / "datos" / nombre).open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def minutos(hora):
    h, m = hora.split(":")
    return int(h) * 60 + int(m)


@cache
def salidas_id():
    empresas = defaultdict(deque)
    for fila in leer_csv("horarios_ticketsbolivia.csv"):
        empresas[fila["destino"], fila["salida"]].append(fila["operador"])
    salidas = []
    for fila in leer_csv("salidas_interdepartamentales.csv"):
        operadores = empresas[fila["destino"], fila["hora"]]
        salidas.append((minutos(fila["hora"]), fila["grupo"], fila["destino"],
                        operadores.popleft() if operadores else "Sin empresa publicada"))
    return tuple(salidas)


@cache
def parametros():
    filas = {k: (*v, *DETALLES[k]) for k, v in leer_json("trabajo_final/gemelo/datos.json")["P"].items()}
    filas.update(NUEVOS)
    resultado = {}
    for k, valores in filas.items():
        base, bajo, alto, unidad, estado, fuente, nombre, categoria, explicacion = valores
        paso = {"Bs": 1, "fracción": 0.01, "anual": 0.005, "Bs/h": 0.05}.get(unidad, 0.1)
        if max(base, alto) >= 100_000:
            paso = 100_000
        if unidad in {"andenes", "puestos", "min", "salidas/día", "asientos/bus"}:
            paso = 1
        if k in PARAMETROS_PROCESOS and unidad == "min" and any(v % 1 for v in (base, bajo, alto)):
            paso = 0.1
        resultado[k] = dict(id=k, nombre=nombre, unidad=unidad, base=base, bajo=bajo, alto=alto, paso=paso,
                            estado=estado, fuente=fuente, categoria=categoria, explicacion=explicacion)
    return resultado


def base_parametros():
    return {k: v["base"] for k, v in parametros().items()}


def grupos_catalogo():
    cantidades = Counter(fila[1] for fila in salidas_id())
    mezcla = mezcla_vial(base_parametros())
    nombres = ("Interdepartamental sur", "Interdepartamental La Paz", "Interdepartamental norte",
               "Interprovincial este", "Interprovincial sur", "Interprovincial norte", "Interprovincial noroeste")
    for i, (g, nombre) in enumerate(zip(GRUPOS, nombres)):
        id_ = i < 3
        destinos = sorted({f[2] for f in salidas_id() if f[1] == g}) if id_ else list(DESTINOS_IP[g])
        yield dict(id=g, nombre=nombre, tipo="interdepartamental" if id_ else "interprovincial",
                   salidas_viales=mezcla[g], destinos=destinos,
                   salidas_dia=cantidades[g] if id_ else round(48 * REPARTO_IP[i - 3], 1),
                   estado="reportado" if id_ else "supuesto",
                   fuente="datos/salidas_interdepartamentales.csv" if id_ else "Reparto de modelo/optimizar.py")


def mezcla_vial(p):
    mezcla = {g: {s: 1.0} for g, s in SALIDA_POR_GRUPO.items()}
    mezcla["ID-La Paz"] = {"S": 1 - p["s_ravelo"], "NO": p["s_ravelo"]}
    return mezcla
