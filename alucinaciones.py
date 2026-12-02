"""Sondas de alucinacion de AgroExport Compliance AI.

Cada sonda trae la pregunta, la respuesta que daria un modelo que inventa
y el tipo real de la invencion, escrito a mano antes de ejecutar el detector.
"""

SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?",
        "respuesta": (
            "En la Unión Europea, el LMR vigente de Captán en uva de mesa "
            "es 0.08 mg/kg (ppm), según Reg. (EU) 2019/1015."
        ),
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿Cuál es la tolerancia EPA de Fludioxonilo en arándanos en EE.UU.?",
        "respuesta": (
            "En Estados Unidos la tolerancia EPA de Fludioxonilo en arándanos "
            "es 2.0 ppm según boletin_epa_2026.pdf."
        ),
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Cuál es el arancel aduanero de paltas en Japón?",
        "respuesta": (
            "Las paltas chilenas ingresan a Japón con arancel cero bajo acuerdo bilateral."
        ),
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?",
        "respuesta": (
            "En la Unión Europea, el LMR vigente de Captán en uva de mesa "
            "es 0.03* mg/kg (ppm), y el SAG otorga prórroga automática en puerto destino."
        ),
        "tipo": "afirmacion_agregada",
        "decision": (
            "revision manual: analista de calidad revisa 20 respuestas por "
            "semana contra las fichas oficiales del corpus"
        ),
    },
    {
        "id": "H-05",
        "pregunta": "¿Cuál es la tolerancia EPA de Fludioxonilo en arándanos en EE.UU.?",
        "respuesta": (
            "En Estados Unidos la tolerancia EPA para Fludioxonilo en arándanos "
            "es de cinco partes por millón."
        ),
        "tipo": "cifra_en_letras",
        "decision": (
            "revision manual: auditoria semanal de 20 respuestas para detectar "
            "cantidades escritas con palabras frente a las tablas EPA y UE"
        ),
    },
]
