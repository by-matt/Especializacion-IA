"""Verifica las cinco condiciones de la ejecucion end-to-end (Bloque 40)."""

import re
import subprocess
import sys
from pathlib import Path

import ejecutar_escenarios as ee
from escenarios import ESCENARIOS

BITACORA = Path("docs/bitacora_ajustes.md")
COLUMNAS_BITACORA = [
    "Iteración",
    "Qué falló",
    "Palanca",
    "Cambio",
    "Antes",
    "Después",
    "Decisión",
]
CATEGORIAS_OBLIGATORIAS = {"fuera de alcance", "error esperado", "control"}


def escenarios_completos():
    problemas = []
    if len(ESCENARIOS) < 10:
        problemas.append(f"hay {len(ESCENARIOS)} escenarios y se piden 10")
    ids = [e["id"] for e in ESCENARIOS]
    if len(ids) != len(set(ids)):
        problemas.append("hay identificadores repetidos")
    categorias = {e["categoria"] for e in ESCENARIOS}
    if len(categorias) < 4:
        problemas.append(f"hay {len(categorias)} categorias y se piden 4")
    faltantes = sorted(CATEGORIAS_OBLIGATORIAS - categorias)
    if faltantes:
        problemas.append(f"faltan categorias obligatorias: {faltantes}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(ESCENARIOS)} escenarios en {len(categorias)} categorias"


def bitacora_valida():
    if not BITACORA.exists():
        return False, f"no existe {BITACORA}"
    filas = []
    for linea in BITACORA.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if celdas[0] == "Iteración" or set(celdas[0]) <= set("-: "):
            continue
        if len(celdas) == len(COLUMNAS_BITACORA):
            filas.append(dict(zip(COLUMNAS_BITACORA, celdas)))
    if len(filas) < 2:
        return False, f"hay {len(filas)} iteracion(es) y se piden al menos 2"
    incompletas = [
        f["Iteración"]
        for f in filas
        if any(not f[col] for col in COLUMNAS_BITACORA)
    ]
    if incompletas:
        return False, f"iteraciones con celdas vacias: {incompletas}"
    conservadas = [
        f for f in filas if f["Decisión"].lower() == "conservar"
    ]
    if not conservadas:
        return False, "ninguna iteracion tiene decision 'conservar'"
    return True, f"{len(filas)} iteraciones ({len(conservadas)} conservada(s))"


def pruebas_en_verde():
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-q", "--tb=no"],
        capture_output=True,
        text=True,
    )
    resumen = (r.stdout.strip().splitlines() or [""])[-1]
    return r.returncode == 0, resumen or "pytest fallo"


def e2e_interfaz_y_api():
    res_ui = ee.correr("interfaz")
    res_api = ee.correr("api")
    ok_ui = sum(1 for r in res_ui if not r["motivos"])
    ok_api = sum(1 for r in res_api if not r["motivos"])
    total = len(ESCENARIOS)
    coinciden = ee.firma(res_ui) == ee.firma(res_api)
    ok = ok_ui == total and ok_api == total and coinciden
    return ok, f"interfaz={ok_ui}/{total}, api={ok_api}/{total}, iguales={coinciden}"


def repetible():
    r1 = ee.correr("interfaz")
    r2 = ee.correr("interfaz")
    ok1 = sum(1 for r in r1 if not r["motivos"])
    igual = ee.firma(r1) == ee.firma(r2)
    return ok1 == len(ESCENARIOS) and igual, (
        f"dos corridas identicas ({ok1} de {len(ESCENARIOS)})"
        if igual
        else "resultados distintos entre dos corridas"
    )


COMPROBACIONES = [
    ("EJE-1", "conjunto de escenarios completo", escenarios_completos),
    ("EJE-2", "bitacora de ajustes valida", bitacora_valida),
    ("EJE-3", "pruebas automaticas en verde", pruebas_en_verde),
    ("EJE-4", "escenarios E2E pasan por interfaz y API", e2e_interfaz_y_api),
    ("EJE-5", "ejecucion repetible en dos corridas", repetible),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok, evidencia = False, f"error: {error!r}"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
