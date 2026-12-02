"""Capa HTTP FastAPI de AgroExport Compliance AI."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from fastapi.responses import JSONResponse

from servicio import config, logica, respaldo
from servicio.errores import registrar
from servicio.esquemas import (
    Consulta,
    ErrorRespuesta,
    EstadoLote,
    LoteEvaluacion,
    RespuestaConsulta,
    RespuestaLote,
    SaludResponse,
)

app = FastAPI(
    title="AgroExport Compliance AI",
    version="0.4.0",
    description=(
        "Servicio fitosanitario de cumplimiento LMR (UE Reg. 396/2005, US EPA 40 CFR 180) "
        "y sustitucion con bioinsumos registrados en el SAG de Chile."
    ),
)
registrar(app)

ERRORES_SALUD = {
    503: {
        "model": ErrorRespuesta,
        "description": "El modelo no esta disponible.",
    },
}
ERRORES_CONSULTA = {
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
    503: {
        "model": ErrorRespuesta,
        "description": "El modelo no esta disponible.",
    },
}
ERRORES_ENTRADA = {
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}
ERRORES_RECURSO = {
    404: {"model": ErrorRespuesta, "description": "El recurso no existe."},
    422: {"model": ErrorRespuesta, "description": "Entrada invalida."},
}


@app.get(
    "/salud",
    response_model=SaludResponse,
    tags=["sistema"],
    summary="Comprobar el estado del servicio",
    responses=ERRORES_SALUD,
)
def salud():
    """Confirma disponibilidad, entorno, credencial y modelo activo (503 si no hay modelo)."""
    modelo = "configurado" if config.modelo_configurado() else "sin clave"
    datos = {
        "servicio": "AgroExport Compliance AI",
        "entorno": config.entorno(),
        "modelo": modelo,
    }
    try:
        activo = respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoDisponible as err:
        datos |= {
            "estado": "error",
            "modelo_activo": "ninguno",
            "motivo": str(err),
        }
        return JSONResponse(datos, status_code=503)
    return SaludResponse(estado="ok", modelo_activo=activo, **datos)


@app.get(
    "/health",
    response_model=SaludResponse,
    tags=["sistema"],
    summary="Alias de comprobacion de salud",
    responses=ERRORES_SALUD,
)
def health():
    """Alias de disponibilidad compatible con el diagrama de arquitectura."""
    return salud()


@app.post(
    "/consultar",
    response_model=RespuestaConsulta,
    tags=["consultas"],
    summary="Consultar normativa fitosanitaria oficial",
    responses=ERRORES_CONSULTA,
)
def consultar(consulta: Consulta):
    """Responde consultas regulatorias con fuentes verificadas y trace_id."""
    texto, fuentes, trace_id = logica.responder(consulta.pregunta)
    return RespuestaConsulta(respuesta=texto, fuentes=fuentes, trace_id=trace_id)


@app.post(
    "/evaluar-lote",
    response_model=RespuestaLote,
    tags=["lotes"],
    summary="Evaluar cumplimiento LMR de un lote simulado",
    responses=ERRORES_ENTRADA,
)
def evaluar_lote(lote: LoteEvaluacion):
    """Evalua si un lote cumple el LMR destino y sugiere alternativas SAG."""
    dictamen = logica.evaluar_lote(
        lote.especie,
        lote.ingrediente_activo,
        lote.residuo_ppm,
        lote.mercado,
    )
    return RespuestaLote(**dictamen)


@app.get(
    "/lotes/{lote_id}",
    response_model=EstadoLote,
    tags=["lotes"],
    summary="Consultar el estado de liberacion de un lote",
    responses=ERRORES_RECURSO,
)
def consultar_lote(
    lote_id: Annotated[
        str,
        Path(
            pattern=r"^LOT-\d{4}$",
            description="Identificador del lote con formato LOT-0000.",
            examples=["LOT-1001"],
        ),
    ],
):
    """Devuelve el estado de un lote simulado o 404 si no existe."""
    lote = logica.estado_lote(lote_id)
    if lote is None:
        raise HTTPException(404, f"No existe el lote {lote_id}.")
    return EstadoLote(**lote)
