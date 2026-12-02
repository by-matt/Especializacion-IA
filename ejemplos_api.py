"""Ejemplos reales que ilustran la API de AgroExport Compliance AI.

Se ejecutan al generar docs/api.md: cada ejemplo declara la peticion y el
entorno requerido, mientras la respuesta la produce el servicio real en memoria.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo en modo simulado",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Una pregunta normativa que el corpus responde",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {
            "pregunta": "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"
        },
    },
    {
        "id": "E-03",
        "titulo": "Una pregunta legitima que el corpus no cubre",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {"pregunta": "¿Cuál es el arancel aduanero de paltas en Japón?"},
    },
    {
        "id": "E-04",
        "titulo": "Falta el campo pregunta",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {"question": "LMR de Captan en uva de mesa"},
    },
    {
        "id": "E-05",
        "titulo": "Un lote simulado que existe",
        "metodo": "GET",
        "ruta": "/lotes/LOT-1001",
    },
    {
        "id": "E-06",
        "titulo": "Un lote bien escrito que no existe",
        "metodo": "GET",
        "ruta": "/lotes/LOT-9999",
    },
    {
        "id": "E-07",
        "titulo": "Un identificador de lote mal formado",
        "metodo": "GET",
        "ruta": "/lotes/1001",
    },
    {
        "id": "E-08",
        "titulo": "El servicio pide un modelo que no esta disponible",
        "metodo": "GET",
        "ruta": "/salud",
        "entorno": {
            "MODELO": "real",
            "GEMINI_API_KEY": None,
            "PERMITIR_RESPALDO": "0",
        },
    },
    {
        "id": "E-09",
        "titulo": "Una consulta cuando el modelo no esta disponible",
        "metodo": "POST",
        "ruta": "/consultar",
        "json": {
            "pregunta": "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"
        },
        "entorno": {
            "MODELO": "real",
            "GEMINI_API_KEY": None,
            "PERMITIR_RESPALDO": "0",
        },
    },
    {
        "id": "E-10",
        "titulo": "Evaluacion de lote no conforme en UE con alternativa EE.UU. y bioinsumos SAG",
        "metodo": "POST",
        "ruta": "/evaluar-lote",
        "json": {
            "especie": "uva de mesa",
            "ingrediente_activo": "Captan",
            "residuo_ppm": 0.08,
            "mercado": "UE",
        },
    },
    {
        "id": "E-11",
        "titulo": "Evaluacion de lote con residuo negativo invalido",
        "metodo": "POST",
        "ruta": "/evaluar-lote",
        "json": {
            "especie": "uva de mesa",
            "ingrediente_activo": "Captan",
            "residuo_ppm": -1,
            "mercado": "UE",
        },
    },
    {
        "id": "E-12",
        "titulo": "Alias de comprobacion de salud",
        "metodo": "GET",
        "ruta": "/health",
    },
]

# Significado de cada campo devuelto por /salud y /health.
SALUD_CAMPOS = {
    "estado": "ok si hay un modelo que pueda responder; error si no (HTTP 503).",
    "servicio": "Nombre identificador del servicio fitosanitario.",
    "modelo_activo": (
        "Implementacion que atiende ahora: simulado, real o respaldo. "
        "Con estado error, ninguno."
    ),
    "entorno": "Valor de ENTORNO: desarrollo o produccion.",
    "modelo": "configurado si hay GEMINI_API_KEY en el entorno; sin clave si no.",
    "motivo": "Solo con estado error (503): razon por la que no hay modelo.",
}
