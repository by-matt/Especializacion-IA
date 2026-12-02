# Presupuesto de alcance para AgroExport Compliance AI (Bloque 33)

# Tareas con tecnologia nueva se ponderan por 1.5
FACTOR_NOVEDAD = 1.5
# Horas reales disponibles para laboratorio y construccion en el Modulo 3
HORAS_DISPONIBLES = 20
# Reserva para pruebas, documentacion y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30
# Margen de imprevistos
MARGEN_IMPREVISTOS = 0.20

CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {
        "id": "RF-01",
        "horas": 2,
        "capa": "api",
        "nombre": "Endpoint FastAPI de consulta fitosanitaria con respuesta JSON y trace_id",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-02",
        "horas": 2,
        "capa": "rag",
        "nombre": "Recuperacion con citas sobre corpus oficial (UE, EPA, SAG, Ley 21.349) y filtro anti-inyeccion",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-03",
        "horas": 2,
        "capa": "otra",
        "nombre": "Evaluacion de lote simulado (LMR UE/EE.UU.) con sugerencia de bioinsumo SAG",
        "tipo": "imprescindible",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-04",
        "horas": 2,
        "capa": "contenedor",
        "nombre": "Contenedor Docker con indice persistente y secretos en .env",
        "tipo": "imprescindible",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-05",
        "horas": 3,
        "capa": "otra",
        "nombre": "Supervision humana con LangGraph antes de liberar cambios criticos",
        "tipo": "deseable",
        "novedad": False,
        "sistema_real": False,
    },
    {
        "id": "RF-06",
        "horas": 12,
        "capa": "otra",
        "nombre": "Interfaz web grafica con historial y graficos por temporada",
        "tipo": "deseable",
        "novedad": True,
        "sistema_real": False,
    },
    {
        "id": "RF-07",
        "horas": 10,
        "capa": "otra",
        "nombre": "Conexion directa al ERP agricola y cuaderno de campo real de una exportadora",
        "tipo": "deseable",
        "novedad": True,
        "sistema_real": True,
    },
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(
        lista,
        key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)),
    )
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(
        f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
        f"({pedido / presupuesto():.1f} veces lo disponible)"
    )
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(
            f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]"
        )
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")

    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print(
            "\nATENCION: capas obligatorias sin cubrir:",
            ", ".join(sorted(faltantes)),
        )
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
