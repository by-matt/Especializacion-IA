"""Registro de la prueba de transferencia de AgroExport Compliance AI.

Registra las observaciones obtenidas al poner en marcha y operar el servicio
usando unicamente README.md y docs/api.md, sus causas, arreglos verificables
y limitaciones declaradas.
"""

LECTOR = "Revisor en simulacion en limpio de transferencia, Windows 11"
META = {"minutos": 30, "preguntas": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {
        "numero": 1,
        "minutos": 34,
        "preguntas_al_autor": 2,
        "llego_a_respuesta": True,
    },
    {
        "numero": 2,
        "minutos": 18,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
]

OBSERVACIONES = [
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": (
            "Probo /lotes/LOT-1009 y recibio 404. No sabia que lotes "
            "simulados existen."
        ),
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": (
            "Tabla de lotes simulados en docs/api.md y listado explicito "
            "en README.md."
        ),
        "verificacion": ("docs/api.md", "Lotes que existen"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": (
            "No entendio la diferencia entre modelo y modelo_activo en /salud."
        ),
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Tabla con el significado de los campos de /salud en docs/api.md.",
        "verificacion": ("docs/api.md", "Campos de la respuesta"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "usar la API",
        "que_paso": "En Windows PowerShell, curl no acepto el cuerpo JSON.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": (
            "Un ejemplo en Python de una linea junto a cada curl en docs/api.md."
        ),
        "verificacion": ("docs/api.md", "En Windows PowerShell"),
        "estado": "resuelta",
    },
    {
        "id": "T-04",
        "pasada": 1,
        "momento": "probar un error",
        "que_paso": (
            "Arranco con MODELO=real sin clave, recibio 503 y no hallo ese "
            "estado documentado en docs/api.md."
        ),
        "pregunto": True,
        "causa": "documentacion",
        "arreglo": (
            "El 503 se declara en /salud, /health y /consultar con los "
            "ejemplos E-08 y E-09."
        ),
        "verificacion": ("docs/api.md", "E-08"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": (
            'Pregunto "pesticide residue limit for table grapes in Europe" '
            "y el servicio no encontro respuesta."
        ),
        "pregunto": False,
        "causa": "producto",
        "arreglo": (
            "Se declara como limitacion: solo reconoce palabras clave "
            "fitosanitarias en espanol."
        ),
        "ref": "LIM-02",
        "estado": "declarada",
    },
    {
        "id": "T-06",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": (
            'Pregunto "¿Qué tolerancia aplica a mi exportación agrícola?" '
            "sin nombrar ingrediente ni especie y no hubo respuesta."
        ),
        "pregunto": False,
        "causa": "producto",
        "arreglo": (
            "Es la misma limitacion: no resuelve sinonimos genericos sin "
            "terminos clave del corpus."
        ),
        "ref": "LIM-02",
        "estado": "declarada",
    },
]
