"""Logica de negocio de AgroExport Compliance AI (capa libre de HTTP).

Delega la consulta normativa en la cadena modular servicio/cadena.py y conserva
trazabilidad por trace_id, logs JSON sin PII, evaluacion de lotes y estado de
lotes simulados.
"""

from __future__ import annotations

import contextvars
import json
import logging
import time
import uuid

from servicio import cadena, respaldo

ARCHIVO_UE = cadena.ARCHIVO_UE
ARCHIVO_EPA = cadena.ARCHIVO_EPA
ARCHIVO_SAG = cadena.ARCHIVO_SAG
MATRIZ_LMR = cadena.MATRIZ_LMR
RESPUESTA_SIN_RESPALDO = cadena.SIN_INFORMACION

BIOINSUMOS_FUNGICIDAS = [
    "BOTECTOR WG (N° SAG 2965-O — Aureobasidium pullulans)",
    "SERENADE ASO (N° SAG 2421-O — Bacillus subtilis QST 713)",
    "SERIFEL WP (N° SAG 2976-O — Bacillus amyloliquefaciens MBI 600)",
]

BIOINSUMOS_INSECTICIDAS = [
    "DIPEL WG (N° SAG 1221-O — Bacillus thuringiensis kurstaki)",
    "BETK-03 (N° SAG 1780-O — Bacillus thuringiensis cepas N1/N2/N3)",
    "Celada LB 400 (N° SAG COF0004 — confusion sexual Lobesia botrana)",
]

LOTES_SIMULADOS: dict[str, dict] = {
    "LOT-1001": {
        "lote_id": "LOT-1001",
        "especie": "cerezas",
        "mercado": "UE",
        "ingrediente_activo": "Captan",
        "residuo_ppm": 1.2,
        "estado": "aprobado para embarque UE (residuo 1.2 ppm <= LMR 6.0 ppm)",
    },
    "LOT-1002": {
        "lote_id": "LOT-1002",
        "especie": "uva de mesa",
        "mercado": "UE",
        "ingrediente_activo": "Captan",
        "residuo_ppm": 0.08,
        "estado": "retenido por LMR UE (0.08 ppm supera 0.03* ppm; redireccionable a EE.UU.)",
    },
    "LOT-1003": {
        "lote_id": "LOT-1003",
        "especie": "arandanos",
        "mercado": "EE.UU.",
        "ingrediente_activo": "Tebuconazol",
        "residuo_ppm": 0.12,
        "estado": "bloqueado para EE.UU. (sin tolerancia EPA 40 CFR 180.474; apto UE hasta 1.5 ppm)",
    },
    "LOT-1004": {
        "lote_id": "LOT-1004",
        "especie": "manzanas",
        "mercado": "UE",
        "ingrediente_activo": "Fludioxonilo",
        "residuo_ppm": 0.45,
        "estado": "aprobado para embarque UE (residuo 0.45 ppm <= LMR 5.0 ppm)",
    },
}

_trace_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "trace_id", default=""
)
_audit_logger = logging.getLogger("servicio.auditoria")


def _nuevo_trace_id() -> str:
    tid = f"tr-{uuid.uuid4().hex[:12]}"
    _trace_id_var.set(tid)
    return tid


def _registrar_evento(
    evento: str,
    trace_id: str,
    pregunta_len: int,
    estado: str,
    num_fuentes: int,
    inicio: float,
) -> None:
    """Emite log estructurado JSON sin incluir pregunta ni datos personales (RNF-02)."""
    latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)
    payload = {
        "evento": evento,
        "trace_id": trace_id,
        "pregunta_len": pregunta_len,
        "estado": estado,
        "num_fuentes": num_fuentes,
        "latencia_ms": latencia_ms,
    }
    _audit_logger.info(json.dumps(payload, ensure_ascii=False))


def responder(pregunta: str, modelo=None) -> tuple[str, list[str], str]:
    """Delega la consulta normativa en servicio/cadena.py con auditoria sin PII."""
    inicio = time.perf_counter()
    trace_id = _nuevo_trace_id()
    elegido = modelo or respaldo.elegir_modelo()
    texto, fuentes = cadena.ejecutar(pregunta, modelo=elegido)
    if fuentes:
        estado = "ok"
    elif cadena.es_inyeccion(cadena.normalizar(pregunta)):
        estado = "rechazo_inyeccion"
    else:
        estado = "sin_cobertura"
    _registrar_evento("consultar", trace_id, len(pregunta), estado, len(fuentes), inicio)
    return texto, fuentes, trace_id


def evaluar_lote(
    especie: str,
    ingrediente_activo: str,
    residuo_ppm: float,
    mercado: str,
) -> dict:
    """Evalua cumplimiento de LMR de un lote simulado y sugiere alternativas SAG."""
    inicio = time.perf_counter()
    trace_id = _nuevo_trace_id()
    cadena.cargar_corpus()

    datos = MATRIZ_LMR[ingrediente_activo]
    fuentes: list[str] = []

    if mercado == "UE":
        limite = datos["ue"][especie]
        norma = datos["ue_norma"]
        fuentes.append(ARCHIVO_UE)
        otro_mercado = "EE.UU."
        otro_limite = datos["epa"][especie]
        otra_norma = datos["epa_norma"]
        otro_archivo = ARCHIVO_EPA
    else:
        limite = datos["epa"][especie]
        norma = datos["epa_norma"]
        fuentes.append(ARCHIVO_EPA)
        otro_mercado = "UE"
        otro_limite = datos["ue"][especie]
        otra_norma = datos["ue_norma"]
        otro_archivo = ARCHIVO_UE

    if limite is None:
        conforme = residuo_ppm == 0.0
    else:
        conforme = residuo_ppm <= limite

    # Clorpirifos no tiene registro vigente en el SAG (prohibido en Chile)
    if ingrediente_activo == "Clorpirifos" and residuo_ppm > 0.0:
        conforme = False
        if ARCHIVO_SAG not in fuentes:
            fuentes.append(ARCHIVO_SAG)

    mercado_alternativo: str | None = None
    bioinsumos: list[str] = []

    if not conforme:
        if (
            ingrediente_activo != "Clorpirifos"
            and otro_limite is not None
            and residuo_ppm <= otro_limite
        ):
            mercado_alternativo = (
                f"{otro_mercado} (tolerancia vigente: {otro_limite} ppm, {otra_norma})"
            )
            if otro_archivo not in fuentes:
                fuentes.append(otro_archivo)

        bioinsumos = (
            list(BIOINSUMOS_INSECTICIDAS)
            if datos["tipo"] == "insecticida"
            else list(BIOINSUMOS_FUNGICIDAS)
        )
        if ARCHIVO_SAG not in fuentes:
            fuentes.append(ARCHIVO_SAG)

    estado_log = "conforme" if conforme else "no_conforme"
    _registrar_evento("evaluar_lote", trace_id, 0, estado_log, len(fuentes), inicio)

    return {
        "especie": especie,
        "ingrediente_activo": ingrediente_activo,
        "mercado": mercado,
        "residuo_ppm": residuo_ppm,
        "lmr_limite_ppm": limite,
        "conforme": conforme,
        "norma_referencia": norma,
        "mercado_alternativo": mercado_alternativo,
        "bioinsumos_sag": bioinsumos,
        "fuentes": fuentes,
        "trace_id": trace_id,
    }


def estado_lote(lote_id: str) -> dict | None:
    """Devuelve los datos del lote simulado o None si no existe."""
    return LOTES_SIMULADOS.get(lote_id)
