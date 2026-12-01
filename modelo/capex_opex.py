"""Presupuesto por alternativa y por fase: CAPEX (inversión) y OPEX (operación), en Bs de 2026.

Cada partida lleva estado (verificado / estimado / supuesto) y su fuente o razón. Las cifras de
obra salen de la prensa 2025-2026; las de la plataforma, de costos locales razonados. El costo
hundido (Bs 174 M ya gastados en Caza y Pesca) NO se suma: se gastó decida lo que se decida.

Uso: python capex_opex.py   → ../resultados/capex_opex.json
"""
import json, sys

AQUI = sys.path[0]
TASA, ANIOS = 0.06, 10

# id: (descripción, categoría, CAPEX Bs, OPEX Bs/año, estado, fuente)
PARTIDAS = {
 "estudios": ("Trabajo de campo: conteos de salidas y andenes, encuesta origen-destino, censo de operadores", "Estudios", 180_000, 0, "supuesto", "4 encuestadores x 2 meses + análisis"),
 "software": ("Plataforma de coordinación: despacho, información y datos maestros (software libre, equipo local)", "Software", 350_000, 0, "estimado", "3 personas x 10 meses x Bs 9.000 + 30 % cargas"),
 "equipos": ("Pantallas de salidas (8), tabletas de andén (12), red, UPS", "Equipamiento", 132_000, 0, "estimado", "Precios de mercado 2026"),
 "integracion": ("Adaptadores (capa anticorrupción) para los sistemas de venta de 10 operadores", "Integración", 150_000, 0, "supuesto", "Bs 15.000 por operador"),
 "capacitacion": ("Capacitación de despachadores, ventanilleros y choferes; campaña al usuario", "Capacitación", 80_000, 0, "supuesto", "Talleres + material + difusión"),
 "op_plataforma": ("Operación de la plataforma: alojamiento, soporte, mensajería", "Operación", 0, 146_000, "supuesto", "Bs 400/día (igual que el modelo de eficiencia)"),
 "orden_dep": ("Ordenamiento de la Av. Ostria Gutiérrez: bahía de espera, señalización, control de acceso", "Infraestructura", 250_000, 0, "supuesto", "Obra menor"),
 "conexion": ("Conexión peatonal segura departamental-interprovincial (600 m): acera, iluminación, cruce, señalética", "Infraestructura", 480_000, 0, "supuesto", "600 m x Bs 800/m"),
 "andenes_int": ("Adecuación de andenes compartidos en la interprovincial: demarcación, control, área de espera", "Infraestructura", 300_000, 0, "supuesto", "Obra menor"),
 "reserva_cyp": ("Caza y Pesca en reserva activa: equipamiento básico, servicios provisionales, señalización de la ruta provisional", "Infraestructura", 1_700_000, 0, "estimado", "Parte del módulo de equipamiento (Bs 3,8 M) + tanques sépticos y cisterna"),
 "op_reserva": ("Caza y Pesca en reserva: vigilancia, mantenimiento y 20 días de activación al año", "Operación", 0, 2_500 * 365 + 20 * 3_000, "supuesto", "Bs 2.500/día + Bs 3.000 por día activada"),
 "ocio_cyp": ("Caza y Pesca sin uso: vigilancia y deterioro", "Operación", 0, 1_500 * 365, "supuesto", "Modelo de eficiencia"),
 "accesos": ("Accesos internos de Caza y Pesca (Alcaldía)", "Infraestructura", 44_000_000, 0, "estimado", "Bs 33-56 M según la nota; Bs 44 M (diputada, abr-2026)"),
 "equip_cyp": ("Módulo de equipamiento y mobiliario de Caza y Pesca", "Equipamiento", 3_800_000, 0, "verificado", "Gobernación, abr-2026 (sin licitar)"),
 "op_cyp": ("Operación plena de Caza y Pesca", "Operación", 0, 6_000 * 365, "supuesto", "Modelo de eficiencia (~1,3 % de la obra al año)"),
 "via_sur": ("Vía directa de Caza y Pesca a la RN5 sur (La Calancha)", "Infraestructura", 100_000_000, 0, "estimado", "Bs 100 M (diputada); Bs 140 M (alcaldesa)"),
 "op_dep": ("Operación de la terminal departamental", "Operación", 0, 3_000 * 365, "supuesto", "Modelo de eficiencia"),
 "op_int": ("Operación de la terminal interprovincial", "Operación", 0, 1_000 * 365, "supuesto", "Modelo de eficiencia"),
 "traslado": ("Traslado de operadores: mudanza de oficinas, difusión, señalética en toda la ciudad", "Migración", 400_000, 0, "supuesto", "Campaña y logística"),
}
PLATAFORMA = ["estudios", "software", "equipos", "integracion", "capacitacion", "op_plataforma"]
ALT = {
 "A0 Situación actual": ["op_dep", "op_int", "ocio_cyp"],
 "A Continuidad optimizada": PLATAFORMA + ["orden_dep", "op_dep", "op_int", "ocio_cyp"],
 "B1 Interdepartamental a Caza y Pesca": PLATAFORMA + ["accesos", "equip_cyp", "op_cyp", "op_int", "traslado"],
 "B2 Interprovincial a Caza y Pesca": PLATAFORMA + ["accesos", "equip_cyp", "op_cyp", "op_dep", "traslado"],
 "C1 Red por corredores": PLATAFORMA + ["accesos", "equip_cyp", "op_cyp", "op_dep", "op_int", "traslado"],
 "C2 Red por corredores + vía directa": PLATAFORMA + ["accesos", "equip_cyp", "op_cyp", "op_dep", "op_int", "traslado", "via_sur"],
 "D Propuesta: una terminal en tres edificios": PLATAFORMA + ["orden_dep", "conexion", "andenes_int", "reserva_cyp", "op_reserva", "op_dep", "op_int"],
}
# Fases de la propuesta D (mes de inicio, mes de fin, partidas)
FASES = {
 "F0 Acuerdo y datos (meses 0-3)": (0, 3, ["estudios"]),
 "F1 Piloto de despacho en la departamental (meses 3-9)": (3, 9, ["software", "equipos", "capacitacion", "orden_dep"]),
 "F2 Complejo noreste integrado (meses 9-18)": (9, 18, ["integracion", "conexion", "andenes_int"]),
 "F3 Caza y Pesca en reserva activa (meses 12-24)": (12, 24, ["reserva_cyp"]),
 "F4 Activación plena de Caza y Pesca (solo si se cumplen los disparadores)": (None, None, ["accesos", "equip_cyp"]),
}
CONTINGENCIA = 0.15


def van(capex, opex):
    return capex + sum(opex / (1 + TASA) ** t for t in range(1, ANIOS + 1))


if __name__ == "__main__":
    out = {"supuestos": {"tasa": TASA, "anios": ANIOS, "contingencia_capex": CONTINGENCIA},
           "partidas": {k: dict(zip(["descripcion", "categoria", "capex", "opex_anual", "estado", "fuente"], v)) for k, v in PARTIDAS.items()},
           "alternativas": {}, "fases_D": {}}
    for a, ids in ALT.items():
        capex = sum(PARTIDAS[i][2] for i in ids) * (1 + CONTINGENCIA)
        opex = sum(PARTIDAS[i][3] for i in ids)
        cat = {}
        for i in ids:
            cat[PARTIDAS[i][1]] = cat.get(PARTIDAS[i][1], 0) + PARTIDAS[i][2] + PARTIDAS[i][3]
        out["alternativas"][a] = {"capex": round(capex), "opex_anual": round(opex), "van_10_anios": round(van(capex, opex)),
                                  "partidas": ids}
    for f, (ini, fin, ids) in FASES.items():
        capex = sum(PARTIDAS[i][2] for i in ids) * (1 + CONTINGENCIA)
        out["fases_D"][f] = {"inicio_mes": ini, "fin_mes": fin, "capex": round(capex), "partidas": ids}
    json.dump(out, open(f"{AQUI}/../resultados/capex_opex.json", "w"), ensure_ascii=False, indent=1)
    for a, v in out["alternativas"].items():
        print(f"{a:45s} CAPEX {v['capex']/1e6:7.2f} M  OPEX {v['opex_anual']/1e6:5.2f} M/año  VAN10 {v['van_10_anios']/1e6:7.2f} M")
    for f, v in out["fases_D"].items():
        print(f"  {f:70s} {v['capex']/1e6:6.2f} M")
