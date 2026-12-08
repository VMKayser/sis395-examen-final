"""Viaje completo entre dos terminales: ¿mejorar la salida de Sucre traslada la cola al destino?

Extiende el modelo más allá del despacho en Sucre. Sigue al bus y a sus pasajeros hasta el andén
de destino y hasta el siguiente servicio del mismo vehículo. Es un modelo DIDÁCTICO. Son datos: las
salidas (CSV), la duración y la llegada de ida y la hora de la vuelta (Tickets Bolivia, 02-12-2026,
datos/horarios_ticketsbolivia*.csv). Son supuestos, que el piloto debe medir: la capacidad del destino,
las llegadas de otros orígenes, la conexión, los tiempos de descarga y preparación y los atrasos.
Cada valor está en PARAM o en CORREDORES con su estado.

Tres políticas:
  HOY      Sucre con llegada libre al andén (atrasos de salida en temporada, calibrados con
           resultados/estres.json); el destino asigna por orden de llegada en K posiciones; nadie avisa.
  LOCAL    Despacho coordinado SOLO en Sucre (la propuesta del documento): sale puntual; el destino
           sigue igual (K posiciones, sin aviso).
  RED      Coordinación entre terminales: sale puntual y el registro del viaje comparte la hora
           estimada de llegada (ETA). El destino confirma un andén (puede prestar R andenes de salida,
           ociosos de madrugada), el pasajero recibe aviso y el operador revisa el siguiente servicio.

Tres corredores, elegidos por criterio y no a dedo (ver red_destinos.py):
  LA PAZ   el que más pesa: 6 de los 17 buses del pico de Sucre (19:20) y 4 llegadas en 30 min a destino.
           Nocturno: el riesgo está en el andén de destino y en la conexión de la mañana.
  POTOSÍ   el único con rotación de día: llega a las 11:00 y la vuelta publicada más próxima de la misma
           empresa sale a las 12:30. El riesgo está en el siguiente servicio del vehículo.
  ORURO    no por su peso (0 buses en el pico de Sucre), sino porque es el único corredor donde un operador
           real registra salida y recepción en los dos extremos (RutaStar). Es el piloto para medir.

El generador aleatorio es el de Park y Miller (el mismo que usa la página de la defensa), así que
este script y la página dan exactamente los mismos números.
Uso: python viaje_completo.py   →  resultados/viaje_completo.json
"""
import csv, json, math, statistics as st
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent

PARAM = {
    # nombre: (valor, estado, fuente o razón)
    "descarga": ((12, 20, 30), "supuesto", "Desembarque + entrega de equipaje + salida del andén (min, triangular)"),
    "calle_min": (10, "supuesto", "Si la espera supera 10 min, los pasajeros bajan en la calle"),
    "margen_conexion": (15, "supuesto", "Minutos para cambiar de bus con equipaje"),
    "pax_conexion": (4, "supuesto", "Pasajeros por bus que siguen viaje (≈15 % de 40 asientos al 60 %)"),
    "deteccion": (0.8, "supuesto", "Probabilidad de que el atraso se conozca al menos 1 h antes de llegar (QR de salida, control en ruta)"),
    "bus_reserva": (0.5, "supuesto", "Probabilidad de que el operador tenga otro bus para cubrir la vuelta si sabe a tiempo"),
    "atraso_salida_alta": ((0.21, (5, 10, 35)), "estimado",
                           "Temporada alta HOY: 20,8 de 99 salidas atrasadas > 5 min, atraso medio 3,46 min (resultados/estres.json, E2)"),
}

# Llegadas de OTROS orígenes al destino en un día normal (min desde medianoche). Supuesto didáctico:
# 15 llegadas repartidas en las 3 h alrededor de la llegada de Sucre (6 en Potosí, a media mañana).
OTRAS_ORURO = [240, 255, 270, 280, 290, 310, 320, 335, 345, 360, 360, 375, 390, 405, 420]

TB = "Tickets Bolivia, 02-12-2026 (datos/horarios_ticketsbolivia.csv y _regreso.csv)"
CORREDORES = {
    # salidas: del CSV; el primero es el bus que el laboratorio atrasa.
    "lapaz": {"nombre": "Sucre–La Paz", "larga": True, "semilla": 211,
              "salidas": ["20:00", "20:00", "20:00", "20:00", "19:00", "19:30", "19:30"],
              "dur": (660, "dato", "19:00 → 06:00, 19:30 → 06:30 y 20:00 → 07:00 publicados; " + TB),
              "K": (4, "supuesto", "Posiciones de desembarque en la franja de la mañana"),
              "R": (2, "supuesto", "Andenes de salida ociosos de mañana que el destino puede prestar"),
              "conexion": ("08:00", "supuesto", "Enlace de la mañana que toma parte del pasaje"),
              "regreso": ("18:45", "dato", "Vuelta La Paz–Sucre más temprana publicada (Flota Emperador); " + TB),
              "prep": ((60, 90, 150), "supuesto", "Limpieza, revisión y relevo antes de la vuelta (min)"),
              "otras": ([t + 90 for t in OTRAS_ORURO], "supuesto", "15 llegadas de otros orígenes entre 05:30 y 08:30")},
    "potosi": {"nombre": "Sucre–Potosí", "larga": False, "semilla": 101,
               "salidas": ["07:00", "07:00"],
               "dur": (240, "dato", "07:00 → 11:00 de Transtin Dil Rey y de Trans Emperador; " + TB),
               "K": (4, "supuesto", "Posiciones de desembarque a media mañana"),
               "R": (0, "supuesto", "Sin andenes prestables de día"),
               "conexion": (None, "", "No se modela"),
               "regreso": ("12:30", "supuesto", "Vuelta más temprana publicada tras llegar: Trans Emperador 12:30 (Dil Rey, 13:00). Que la cubra el mismo bus no está verificado (seguir la matrícula): Potosí es una prueba de sensibilidad; " + TB),
               "prep": ((15, 25, 40), "supuesto", "Preparación del bus antes de volver (min)"),
               "otras": ([620, 645, 670, 690, 715, 740], "supuesto", "6 llegadas de otros orígenes entre 10:20 y 12:20")},
    "oruro": {"nombre": "Sucre–Oruro", "larga": True, "semilla": 0,
              "salidas": ["21:00", "21:00", "21:30"],
              "dur": (480, "dato", "21:00 → 05:00 (Trans Azul, Flota Challapata) y 21:30 → 05:30 (Andes Bus); " + TB),
              "K": (4, "supuesto", "Posiciones de desembarque en la franja de madrugada"),
              "R": (2, "supuesto", "Andenes de salida ociosos de madrugada que el destino puede prestar"),
              "conexion": ("06:30", "supuesto", "Enlace de madrugada que toma parte del pasaje"),
              "regreso": ("21:30", "dato", "Vuelta Oruro–Sucre más temprana publicada (Flota Challapata, Andes Bus); " + TB),
              "prep": ((60, 90, 150), "supuesto", "Limpieza, revisión y relevo antes de la vuelta (min)"),
              "otras": (OTRAS_ORURO, "supuesto", "15 llegadas de otros orígenes entre 04:00 y 07:00")},
}
REPS = 2000
SEMILLA = 20261202


def hm(s):
    return int(s[:2]) * 60 + int(s[3:])


def _corredores_desde_datos():
    """Los demás corredores nocturnos salen de los datos con REGLAS COMUNES, sin ajustar ninguno a mano:
    - salidas y llegada de cada una: CSV + hora publicada de su empresa (red_destinos.SAL);
      el primer bus (el del laboratorio) es uno de la hora con más salidas;
    - vuelta: la salida más temprana publicada hacia Sucre (horarios_ticketsbolivia_regreso.csv);
    - supuestos iguales a los de La Paz y Oruro: 4 posiciones, 2 andenes prestables, 15 llegadas de
      otros orígenes con el mismo patrón, centrado en la llegada media de Sucre; enlace 1 h después de
      la última llegada programada (la misma regla da 06:30 en Oruro y 08:00 en La Paz)."""
    import red_destinos as rd
    reg = list(csv.DictReader(open(AQUI.parent / "datos/horarios_ticketsbolivia_regreso.csv", encoding="utf-8")))
    out = {}
    for sem, (clave, dest) in enumerate([("santacruz", "Santa Cruz"), ("cochabamba", "Cochabamba"), ("uyuni", "Uyuni"),
                                         ("tupiza", "Tupiza"), ("villazon", "Villazón"), ("tarija", "Tarija")]):
        ss = [x for x in rd.SAL if x["destino"] == dest]
        n = Counter(x["t"] for x in ss)
        ss.sort(key=lambda x: (-n[x["t"]], -x["t"]))
        lleg = [x["t"] + x["dur"] - 1440 for x in ss]
        corr = round((sum(lleg) / len(lleg) - 310) / 30) * 30
        vuelta = min((r["salida"] for r in reg if r["origen"] == dest), key=hm)
        out[clave] = {"nombre": "Sucre–" + dest, "larga": True, "semilla": 307 + 100 * sem,
                      "salidas": [rd.hhmm(x["t"]) for x in ss], "durs": [x["dur"] for x in ss],
                      "dur": (round(st.median(x["dur"] for x in ss)), "dato", "Llegadas publicadas por empresa; " + TB),
                      "K": (4, "supuesto", "Igual que en los demás corredores nocturnos"),
                      "R": (2, "supuesto", "Igual que en los demás corredores nocturnos"),
                      "conexion": (rd.hhmm(max(lleg) + 60), "supuesto", "Regla común: 1 h después de la última llegada programada"),
                      "regreso": (vuelta, "dato", "Vuelta más temprana publicada hacia Sucre; " + TB),
                      "prep": ((60, 90, 150), "supuesto", "Igual que en los demás corredores nocturnos"),
                      "otras": ([t + corr for t in OTRAS_ORURO], "supuesto", "Patrón de Oruro centrado en la llegada media de Sucre")}
    return out


CORREDORES.update(_corredores_desde_datos())


class Rng:
    """Park y Miller (1988): s ← 16807·s mod (2³¹−1). Igual en Python y en JavaScript."""
    def __init__(self, s):
        self.s = s % 2147483647 or 1

    def u(self):
        self.s = self.s * 16807 % 2147483647
        return (self.s - 1) / 2147483646

    def tri(self, a, m, b):
        u = self.u()
        f = (m - a) / (b - a)
        return a + math.sqrt(u * (b - a) * (m - a)) if u < f else b - math.sqrt((1 - u) * (b - a) * (b - m))


def atraso_ruta(r, largo):
    """Mezcla de atrasos en carretera (supuesto): casi siempre poco, a veces obras o controles,
    rara vez una falla o un bloqueo parcial. El tramo corto tiene colas más cortas."""
    u = r.u()
    if largo:
        return r.tri(-10, 0, 15) if u < 0.80 else r.tri(15, 35, 90) if u < 0.95 else r.tri(90, 150, 300)
    return r.tri(-5, 0, 10) if u < 0.85 else r.tri(10, 25, 60) if u < 0.97 else r.tri(60, 120, 240)


def cola(llegadas, k, r_extra):
    """Asignación de posiciones en el destino por orden de llegada.
    llegadas: lista de dicts con t (llegada), d (descarga), red (ETA conocida y andén confirmado).
    Un bus con andén confirmado puede usar K + R posiciones; los demás solo K."""
    libres = [0.0] * (k + r_extra)
    for b in sorted(llegadas, key=lambda x: x["t"]):
        rango = range(k + r_extra) if b["red"] else range(k)
        j = min(rango, key=lambda i: libres[i])
        ini = max(b["t"], libres[j])
        b["espera"] = ini - b["t"]
        b["fin"] = ini + b["d"]
        libres[j] = b["fin"]
    return llegadas


def noche(r, politica, alta, corredor):
    """Una réplica. Devuelve métricas del día para la política dada."""
    C = CORREDORES[corredor]
    larga, dur = C["larga"], C["dur"][0]
    salidas_sucre = [hm(h) for h in C["salidas"]]
    durs = list(C.get("durs") or [dur] * len(salidas_sucre))
    otras = list(C["otras"][0])
    k, rx = C["K"][0], C["R"][0]
    if alta:  # temporada alta: segunda unidad en cada salida y el doble de llegadas de otros orígenes
        salidas_sucre = salidas_sucre * 2
        durs = durs * 2
        otras = sorted(otras + [t + 7 for t in otras])
    p_atr, tri_atr = PARAM["atraso_salida_alta"][0]
    llegadas = []
    for s, dur in zip(salidas_sucre, durs):
        atr_sal = r.tri(*tri_atr) if (alta and politica == "HOY" and r.u() < p_atr) else 0.0
        atr_ruta = atraso_ruta(r, larga)
        detect = r.u() < PARAM["deteccion"][0]
        prog = s + dur - (1440 if larga else 0)  # el servicio nocturno llega al día siguiente
        llegadas.append({"sucre": True, "prog": prog, "t": prog + atr_sal + atr_ruta,
                         "d": r.tri(*PARAM["descarga"][0]), "red": politica == "RED", "detect": detect,
                         "atr_sal": atr_sal})
    for t in otras:  # los otros orígenes no cambian de política: no avisan
        llegadas.append({"sucre": False, "prog": t, "t": t + atraso_ruta(r, True),
                         "d": r.tri(*PARAM["descarga"][0]), "red": False, "detect": False})
    cola(llegadas, k, rx if politica == "RED" else 0)
    m = {"espera_destino": 0.0, "espera_destino_sucre": 0.0, "calle": 0, "conex_sin_aviso": 0,
         "conex_con_aviso": 0, "siguiente_atrasada": 0, "siguiente_atraso_min": 0.0, "avisados_siguiente": 0}
    for b in llegadas:
        m["espera_destino"] += b["espera"]
        m["calle"] += b["espera"] > PARAM["calle_min"][0]
        if not b["sucre"]:
            continue
        m["espera_destino_sucre"] += b["espera"]
        if C["conexion"][0]:
            if b["fin"] > hm(C["conexion"][0]) - PARAM["margen_conexion"][0]:
                if politica == "RED" and b["detect"]:
                    m["conex_con_aviso"] += PARAM["pax_conexion"][0]
                else:
                    m["conex_sin_aviso"] += PARAM["pax_conexion"][0]
        disponible = b["fin"] + r.tri(*C["prep"][0])
        sig = hm(C["regreso"][0])
        atraso_sig = max(0.0, disponible - sig)
        if atraso_sig > 15 and politica == "RED" and b["detect"] and r.u() < PARAM["bus_reserva"][0]:
            atraso_sig = 0.0  # el operador supo a tiempo y cubrió la vuelta con otro bus
        if atraso_sig > 15:
            m["siguiente_atrasada"] += 1
            m["siguiente_atraso_min"] += atraso_sig
            if politica == "RED" and b["detect"]:
                m["avisados_siguiente"] += 1
    m["buses_sucre"] = len(salidas_sucre)
    return m


def resumen(corredor, alta):
    out = {}
    for pol in ("HOY", "LOCAL", "RED"):
        r = Rng(SEMILLA + (17 if alta else 0) + CORREDORES[corredor]["semilla"])  # mismas semillas por política
        acc = None
        for _ in range(REPS):
            m = noche(r, pol, alta, corredor)
            acc = {k: acc[k] + v for k, v in m.items()} if acc else dict(m)
        out[pol] = {k: round(v / REPS, 2) for k, v in acc.items()}
    return out


def sensibilidad_csv():
    """¿Cuánto depende el pico de Sucre de cómo se lean las salidas repetidas del CSV?"""
    filas = list(csv.DictReader(open(AQUI.parent / "datos/salidas_interdepartamentales.csv", encoding="utf-8")))
    par = Counter((f["destino"], f["hora"]) for f in filas)

    def pico(horas, perm=40):
        t = [hm(h) for h in horas]
        return max(sum(1 for a in t if a - perm <= x < a) for x in (s - perm for s in t))

    vistos, mixta = set(), []
    for f in filas:  # solo se fusionan las repetidas cuya fuente son dos plataformas a la vez
        clave = (f["destino"], f["hora"])
        if "Tickets Bolivia" in f["fuente"] and clave in vistos:
            continue
        vistos.add(clave)
        mixta.append(f["hora"])
    unicas = [h for (_, h) in par]
    return {
        "filas": len(filas),
        "filas_que_comparten_destino_y_hora": sum(v for v in par.values() if v > 1),
        "pares_destino_hora": len(par),
        "lecturas": [
            {"lectura": "Cada fila es un servicio distinto (documento)", "salidas": len(filas), "pico_40min": pico([f["hora"] for f in filas])},
            {"lectura": "Se fusionan las repetidas listadas en las dos plataformas", "salidas": len(mixta), "pico_40min": pico(mixta)},
            {"lectura": "Se fusiona todo lo que comparte destino y hora", "salidas": len(unicas), "pico_40min": pico(unicas)},
        ],
    }


if __name__ == "__main__":
    res = {"param": {k: {"valor": v[0], "estado": v[1], "fuente": v[2]} for k, v in PARAM.items()},
           "corredores": {c: {k: ({"valor": v[0], "estado": v[1], "fuente": v[2]} if isinstance(v, tuple) else v)
                              for k, v in C.items()} for c, C in CORREDORES.items()},
           "reps": REPS, "semilla": SEMILLA,
           "csv": sensibilidad_csv(), "resultados": {}}
    for corr in CORREDORES:
        for alta in (False, True):
            clave = f"{corr}_{'alta' if alta else 'normal'}"
            res["resultados"][clave] = resumen(corr, alta)
    (AQUI.parent / "resultados/viaje_completo.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res["csv"], ensure_ascii=False, indent=1))
    for k, v in res["resultados"].items():
        print(k)
        for pol, m in v.items():
            print(f"  {pol:5s}", {kk: m[kk] for kk in ("espera_destino", "espera_destino_sucre", "calle", "conex_sin_aviso",
                                                    "conex_con_aviso", "siguiente_atrasada", "siguiente_atraso_min")})
