"""Modelos Pydantic de entrada, salida y error para AgroExport Compliance AI."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ESPECIES_VALIDAS = {
    "cerezas": "cerezas",
    "cereza": "cerezas",
    "cerezas dulces": "cerezas",
    "uva de mesa": "uva de mesa",
    "uva": "uva de mesa",
    "uvas": "uva de mesa",
    "arandanos": "arandanos",
    "arándanos": "arandanos",
    "arandano": "arandanos",
    "arándano": "arandanos",
    "manzanas": "manzanas",
    "manzana": "manzanas",
}

ACTIVOS_VALIDOS = {
    "captan": "Captan",
    "captán": "Captan",
    "clorpirifos": "Clorpirifos",
    "chlorpyrifos": "Clorpirifos",
    "fludioxonil": "Fludioxonilo",
    "fludioxonilo": "Fludioxonilo",
    "tebuconazol": "Tebuconazol",
    "tebuconazole": "Tebuconazol",
    "fenhexamida": "Fenhexamida",
    "fenhexamid": "Fenhexamida",
    "mancozeb": "Mancozeb",
    "procloraz": "Procloraz",
    "prochloraz": "Procloraz",
    "difenoconazol": "Difenoconazol",
    "difenoconazole": "Difenoconazol",
}


class SaludResponse(BaseModel):
    """Respuesta de estado operativo del servicio."""

    estado: str = Field(
        description="Estado operativo del servicio ('ok' cuando esta disponible)."
    )
    servicio: str = Field(
        description="Nombre identificador del servicio fitosanitario."
    )
    entorno: str = Field(
        description="Entorno de ejecucion configurado (por ejemplo desarrollo o produccion)."
    )
    modelo: str = Field(
        description="Disponibilidad de credencial de modelo ('configurado' o 'sin clave')."
    )
    modelo_activo: str = Field(
        description="Implementacion de modelo que atiende actualmente ('simulado', 'respaldo' o 'real')."
    )


class Consulta(BaseModel):
    """Entrada para consultar normativa fitosanitaria oficial."""

    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Consulta fitosanitaria en lenguaje natural, entre 3 y 500 caracteres.",
        examples=["¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"],
    )


class RespuestaConsulta(BaseModel):
    """Salida estructurada de una consulta normativa fitosanitaria."""

    respuesta: str = Field(
        description="Dictamen regulatorio respaldado en el corpus oficial o aviso de falta de respaldo."
    )
    fuentes: list[str] = Field(
        description="Archivos oficiales del corpus citados; lista vacia si no hay respaldo verificable."
    )
    trace_id: str = Field(
        description="Identificador unico de trazabilidad de la consulta para auditoria sin PII."
    )


class LoteEvaluacion(BaseModel):
    """Entrada para evaluar el cumplimiento LMR de un lote simulado."""

    model_config = ConfigDict(str_strip_whitespace=True)

    especie: str = Field(
        min_length=3,
        max_length=60,
        description=(
            "Especie fruticola exportada: cerezas, uva de mesa, arandanos o manzanas."
        ),
        examples=["uva de mesa"],
    )
    ingrediente_activo: str = Field(
        min_length=3,
        max_length=80,
        description=(
            "Sustancia activa medida en laboratorio (Captan, Clorpirifos, Fludioxonilo, "
            "Tebuconazol, Fenhexamida, Mancozeb, Procloraz o Difenoconazol)."
        ),
        examples=["Captan"],
    )
    residuo_ppm: float = Field(
        ge=0.0,
        le=1000.0,
        description="Concentracion medida de residuo en el lote, entre 0.0 y 1000.0 ppm (mg/kg).",
        examples=[0.08],
    )
    mercado: Literal["UE", "EE.UU."] = Field(
        description="Mercado de destino a evaluar: 'UE' o 'EE.UU.'.",
        examples=["UE"],
    )

    @field_validator("especie")
    @classmethod
    def validar_especie(cls, valor: str) -> str:
        clave = valor.strip().lower()
        if clave not in ESPECIES_VALIDAS:
            raise ValueError(
                "Especie no soportada. Usa cerezas, uva de mesa, arandanos o manzanas."
            )
        return ESPECIES_VALIDAS[clave]

    @field_validator("ingrediente_activo")
    @classmethod
    def validar_ingrediente(cls, valor: str) -> str:
        clave = valor.strip().lower()
        if clave not in ACTIVOS_VALIDOS:
            raise ValueError(
                "Ingrediente activo no cubierto en el corpus oficial (Captan, Clorpirifos, "
                "Fludioxonilo, Tebuconazol, Fenhexamida, Mancozeb, Procloraz o Difenoconazol)."
            )
        return ACTIVOS_VALIDOS[clave]


class RespuestaLote(BaseModel):
    """Dictamen estructurado de cumplimiento LMR para un lote simulado."""

    especie: str = Field(description="Especie fruticola normalizada del lote.")
    ingrediente_activo: str = Field(
        description="Sustancia activa evaluada frente a la norma vigente."
    )
    mercado: str = Field(description="Mercado de destino evaluado ('UE' o 'EE.UU.').")
    residuo_ppm: float = Field(
        description="Residuo analitico informado para el lote en ppm (mg/kg)."
    )
    lmr_limite_ppm: float | None = Field(
        default=None,
        description="Limite maximo de residuo vigente en ppm; nulo si aplica tolerancia cero.",
    )
    conforme: bool = Field(
        description="Indica si el lote cumple el limite regulatorio del mercado evaluado."
    )
    norma_referencia: str = Field(
        description="Reglamento europeo o seccion 40 CFR aplicada al dictamen."
    )
    mercado_alternativo: str | None = Field(
        default=None,
        description="Destino alternativo viable si el lote incumple en el mercado inicial.",
    )
    bioinsumos_sag: list[str] = Field(
        description="Alternativas biologicas registradas en el SAG sugeridas ante incumplimiento."
    )
    fuentes: list[str] = Field(
        description="Archivos oficiales del corpus utilizados para respaldar el dictamen."
    )
    trace_id: str = Field(
        description="Identificador unico de trazabilidad de la evaluacion."
    )


class EstadoLote(BaseModel):
    """Estado de liberacion fitosanitaria de un lote registrado."""

    lote_id: str = Field(
        description="Identificador unico del lote con formato LOT-0000."
    )
    especie: str = Field(description="Especie fruticola del lote simulado.")
    mercado: str = Field(description="Mercado de destino asignado al despacho.")
    ingrediente_activo: str = Field(
        description="Sustancia activa relevante del analisis multirresiduo."
    )
    residuo_ppm: float = Field(
        description="Concentracion de residuo registrada en ppm (mg/kg)."
    )
    estado: str = Field(
        description="Estado operativo de liberacion fitosanitaria segun datos simulados."
    )


class CampoInvalido(BaseModel):
    """Detalle individual de un campo que no cumplio las reglas de validacion."""

    campo: str = Field(description="Campo o seccion de la peticion que no cumple la regla.")
    problema: str = Field(description="Descripcion de la regla de validacion incumplida.")


class ErrorRespuesta(BaseModel):
    """Formato comun de error para respuestas 404, 405, 422 y 500."""

    codigo: str = Field(description="Codigo estable del error para consumo programatico.")
    mensaje: str = Field(description="Explicacion legible del error sin trazas internas.")
    campos: list[CampoInvalido] | None = Field(
        default=None,
        description="Lista de campos invalidos cuando corresponde a un error 422.",
    )
