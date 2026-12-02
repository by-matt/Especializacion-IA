"""Genera la zona automatica de docs/registro_ejecucion.md preservando secciones manuales."""

import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee

REGISTRO = Path("docs/registro_ejecucion.md")
INICIO, FIN = "<!-- AUTO:INICIO -->", "<!-- AUTO:FIN -->"

COMPONENTES = [
    ("Interfaz web", "real", "contenedor agroexport-compliance/interfaz:0.1 (puerto 8080)"),
    ("API", "real", "contenedor agroexport-compliance/api:0.4 (puerto 8000)"),
    ("Recuperación", "simulado", "corpus oficial en disco + matriz normativa en servicio/cadena.py"),
    ("Datos de lotes", "simulado", "LOTES_SIMULADOS en servicio/logica.py"),
]

DETALLE_MODELO = {
    "simulado": "ModeloSimulado, sin red ni clave",
    "respaldo": "ModeloRespaldo, porque el modelo real no esta listo",
    "real": "modelo real de Gemini",
    "ninguno": "ningun modelo disponible",
}

PLANTILLA_MANUAL = """
## Qué se observó
[COMPLETAR] Describe qué ocurrió fuera de las cifras: latencias, comportamiento de la interfaz y puntos frágiles.

## Qué no se probó
[COMPLETAR] Declara qué piezas fueron simuladas o de respaldo y qué escenarios quedan fuera.

## Siguiente paso
[COMPLETAR] Define la siguiente acción concreta para acercar la solución al despliegue final.
"""


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def commit_actual():
    _, hash_ = git("rev-parse", "--short", "HEAD")
    _, sucios = git("status", "--porcelain")
    # Ignora docs/ si solo se esta actualizando el registro
    cambios_codigo = [
        ln for ln in sucios.splitlines() if ln and not ln[3:].startswith("docs/")
    ]
    estado = "con cambios sin confirmar" if cambios_codigo else "sin cambios"
    return f"{hash_} ({estado})"


def modelo_activo():
    """Pregunta a la API que modelo atiende: no lo declara el script."""
    try:
        with httpx2.Client(timeout=5, trust_env=False) as cliente:
            datos = cliente.get(ee.DESTINOS["api"] + "/salud").json()
    except (httpx2.HTTPError, ValueError):
        return "desconocido"
    return datos.get("modelo_activo", "desconocido")


def resumen_pytest():
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-q", "--tb=no"],
        capture_output=True,
        text=True,
    )
    ultima = (r.stdout.strip().splitlines() or [""])[-1]
    pasan = re.search(r"(\d+) passed", ultima)
    fallan = re.search(r"(\d+) failed", ultima)
    omitidas = re.search(r"(\d+) skipped", ultima)
    n_pasan = int(pasan.group(1)) if pasan else 0
    n_fallan = int(fallan.group(1)) if fallan else 0
    extra = f", {omitidas.group(1)} omitidas" if omitidas else ""
    return f"{n_pasan} pasan, {n_fallan} fallan{extra}"


def zona_automatica():
    resultados = ee.correr("interfaz")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    total = len(resultados)
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    modelo = modelo_activo()
    detalle = DETALLE_MODELO.get(modelo, "no se pudo consultar")
    filas_comp = COMPONENTES + [("Modelo", modelo, detalle)]

    lineas = [
        INICIO,
        "# Registro de ejecución completa",
        "",
        "## Contexto de la corrida",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha | {fecha} |",
        f"| Commit del código | {commit_actual()} |",
        f"| Destino probado | {ee.DESTINOS['interfaz']} -> {ee.DESTINOS['api']} |",
        "",
        "## Componentes",
        "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
    ]
    lineas += [f"| {c} | {m} | {d} |" for c, m, d in filas_comp]
    lineas += [
        "",
        "## Resultados",
        "",
        f"- Escenarios: {cumplidos} de {total} cumplidos",
        f"- Pruebas automáticas: {resumen_pytest()}",
        "",
        "| Escenario | Descripción | Resultado |",
        "|---|---|---|",
    ]
    for r in resultados:
        veredicto = "pasa" if not r["motivos"] else "falla"
        lineas.append(f"| {r['id']} | {r['descripcion']} | {veredicto} |")
    lineas.append(FIN)
    return "\n".join(lineas), cumplidos, total


def main():
    bloque_auto, cumplidos, total = zona_automatica()
    if REGISTRO.exists():
        actual = REGISTRO.read_text(encoding="utf-8")
        if FIN in actual:
            manual = actual.split(FIN, 1)[1]
        else:
            manual = PLANTILLA_MANUAL
    else:
        manual = PLANTILLA_MANUAL
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(bloque_auto + "\n" + manual.lstrip("\n"), encoding="utf-8")
    print(f"Registro escrito en {REGISTRO}: {cumplidos} de {total} escenarios")
    return 0 if cumplidos == total else 1


if __name__ == "__main__":
    sys.exit(main())
