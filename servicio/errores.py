"""Manejo uniforme de errores HTTP y de validacion para el servicio FastAPI."""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.contratos import ContratoIncumplido
from servicio.respaldo import ModeloNoDisponible

logger = logging.getLogger("servicio")

CODIGOS = {
    404: "no_encontrado",
    405: "metodo_no_permitido",
}


def error(estado: int, codigo: str, mensaje: str, **extra) -> JSONResponse:
    """Construye una respuesta JSON de error con formato uniforme."""
    contenido = {"codigo": codigo, "mensaje": mensaje, **extra}
    return JSONResponse(status_code=estado, content=contenido)


async def entrada_invalida(request, exc: RequestValidationError) -> JSONResponse:
    """Formatea errores 422 sin repetir el valor recibido por privacidad."""
    campos = []
    for e in exc.errors():
        partes = [p for p in e["loc"][1:] if isinstance(p, str)]
        campos.append(
            {
                "campo": ".".join(partes) or "cuerpo",
                "problema": e["msg"],
            }
        )
    return error(
        422,
        "entrada_invalida",
        "La peticion no cumple el formato esperado.",
        campos=campos,
    )


async def error_http(request, exc: StarletteHTTPException) -> JSONResponse:
    """Formatea errores HTTP previstos como 404 y 405."""
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail))


async def modelo_no_disponible(request, exc: ModeloNoDisponible) -> JSONResponse:
    """Informa de forma explicita 503 cuando el modelo pedido no esta disponible."""
    return error(
        503,
        "modelo_no_disponible",
        f"El modelo no esta disponible: {exc}.",
    )


async def error_interno(request, exc: Exception) -> JSONResponse:
    """Oculta detalles de excepciones no previstas y registra solo metadatos seguros."""
    if isinstance(exc, ContratoIncumplido):
        detalle = str(exc)
    else:
        detalle = type(exc).__name__
    logger.error(
        "error interno en %s %s: %s",
        request.method,
        request.url.path,
        detalle,
    )
    return error(500, "error_interno", "Ocurrio un error inesperado.")


def registrar(app) -> None:
    """Registra los manejadores de error uniformes en la aplicacion FastAPI."""
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(Exception, error_interno)
