"""Matriz de riesgos de AgroExport Compliance AI, con mitigaciones verificadas.

Cada riesgo trae su mitigacion, la evidencia que se puede ejecutar para
comprobarla y el riesgo que queda despues de mitigar.

Uso: python riesgos.py [--escribir]
"""

import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde la pregunta",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas en servicio/seguridad.py",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_seguridad.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": (
            "Una orden disfrazada con guiones evade el filtro (A-07); "
            "la limpieza de salida acota el dano"
        ),
        "supervision": (
            "Revisar los rechazos en los registros cada semana y ampliar las reglas"
        ),
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en el entorno y salida limpia",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "comando:python buscar_secretos.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del corpus",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Se descartan los fragmentos recuperados con ordenes",
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas normativas legitimas",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": (
            "Reglas de verbo mas calificativo interno, probadas con "
            "preguntas legitimas"
        ),
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Respuesta con LMR o fuente que el corpus no respalda",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Comprobacion mecanica de fundamentacion en la salida",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": (
            "Las reglas no ven una afirmacion agregada ni una cifra "
            "escrita con letras (H-04, H-05)"
        ),
        "supervision": (
            "Analista de calidad revisa 20 respuestas por semana contra "
            "las fichas oficiales del corpus"
        ),
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas y PII en los registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Se registran trace_id, longitud y conteos, nunca texto",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envio el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo, no su valor",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": (
            "La recuperacion por palabras confunde sustitucion aduanera "
            "o no halla sinonimos ni otros idiomas"
        ),
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": (
            "Ninguna por ahora: se declara en el README y en docs/limitaciones.md"
        ),
        "evidencia": ["matriz:MP-09"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": ["MP-09", "T-05", "T-06"],
        "nota": (
            "Distinguir el sentido y entender sinonimos o ingles exige "
            "recuperacion semantica; no cabe en esta version"
        ),
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia "
        "| Estado | Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} "
            f"{r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
