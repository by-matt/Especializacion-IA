"""Verificacion rapida de las librerias de FastAPI requeridas en la Unidad 3.2."""

import importlib.metadata as meta

PAQUETES = ("fastapi", "uvicorn", "pydantic", "httpx2")

for paquete in PAQUETES:
    print(f"{paquete}: {meta.version(paquete)}")

import fastapi  # noqa: E402, F401
import httpx2  # noqa: E402, F401
import pydantic  # noqa: E402, F401
import uvicorn  # noqa: E402, F401
from fastapi.testclient import TestClient  # noqa: E402, F401

print("Importaciones correctas")
