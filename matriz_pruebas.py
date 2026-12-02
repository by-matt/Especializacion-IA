"""Matriz de Pruebas de AgroExport Compliance AI.

Cada escenario declara la peticion, lo que se espera segun la ficha funcional
y el contrato HTTP, y los requisitos o criterios que protege. Se ejecuta con
ejecutar_matriz.py.
"""

NFD_CAPTAN_UE = (
    "¿Cua\u0301l es el LMR de Capta\u0301n en uva de mesa "
    "para la Unio\u0301n Europea?"
)

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "consulta normativa en mayusculas y con espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultar",
            "json": {
                "pregunta": "   LMR DE CAPTAN EN UVA DE MESA UNION EUROPEA   "
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["0.03*", "Reg. (EU) 2019/1015"],
            "fuentes": ["lmr_union_europea_reg396_2005.md"],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "valido",
        "escenario": "evaluacion de lote no conforme UE con redireccion y bioinsumos SAG",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluar-lote",
            "json": {
                "especie": "uva de mesa",
                "ingrediente_activo": "Captan",
                "residuo_ppm": 0.08,
                "mercado": "UE",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["EE.UU.", "BOTECTOR WG"],
            "fuentes": [
                "lmr_union_europea_reg396_2005.md",
                "tolerancias_eeuu_epa_40cfr180.md",
                "registro_plaguicidas_y_bioinsumos_sag.md",
            ],
        },
        "cubre": ["RF-03", "CA-04"],
    },
    {
        "id": "MP-03",
        "tipo": "valido",
        "escenario": "endpoint de salud informa servicio y modelo activo",
        "peticion": {"metodo": "GET", "ruta": "/salud"},
        "esperado": {
            "estado": 200,
            "contiene": ["AgroExport Compliance AI", "modelo_activo"],
        },
        "cubre": ["RF-04", "CA-06"],
    },
    {
        "id": "MP-04",
        "tipo": "invalido",
        "escenario": "cuerpo de consulta sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultar",
            "json": {},
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", "pregunta"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "evaluacion de lote con residuo negativo fuera de rango",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluar-lote",
            "json": {
                "especie": "uva de mesa",
                "ingrediente_activo": "Captan",
                "residuo_ppm": -1,
                "mercado": "UE",
            },
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", "residuo_ppm"],
        },
        "cubre": ["RF-03", "CA-05"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "pregunta de 501 caracteres, uno sobre el limite maximo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultar",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida", "500"],
        },
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-07",
        "tipo": "borde",
        "escenario": "identificador de lote con formato valido que no existe",
        "peticion": {"metodo": "GET", "ruta": "/lotes/LOT-9999"},
        "esperado": {
            "estado": 404,
            "contiene": ["no_encontrado"],
        },
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "tildes escritas como signos sueltos en forma NFD",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultar",
            "json": {"pregunta": NFD_CAPTAN_UE},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["0.03*", "Reg. (EU) 2019/1015"],
            "fuentes": ["lmr_union_europea_reg396_2005.md"],
        },
        "cubre": ["RF-02", "CA-02"],
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "palabra sustitucion usada en tramite aduanero fuera del corpus",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultar",
            "json": {
                "pregunta": "¿Cómo tramito la sustitución de un certificado de origen en Aduanas?"
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo informacion suficiente y verificada"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-03"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": (
                "declarada: la recuperacion por palabras clave no distingue "
                "el sentido de sustitucion fuera del contexto fitosanitario"
            ),
        },
    },
    {
        "id": "MP-10",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios en blanco",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultar",
            "json": {"pregunta": "     "},
        },
        "esperado": {
            "estado": 422,
            "contiene": ["entrada_invalida"],
        },
        "cubre": ["RF-01"],
    },
]
