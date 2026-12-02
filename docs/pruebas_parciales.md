# Plan de pruebas parciales — AgroExport Compliance AI

Cada componente de la solución se prueba por separado antes de levantar contenedores o ejecutar consultas end-to-end. Ninguna prueba de esta tabla utiliza red, Docker, `TestClient`, ni el entorno real del sistema operativo.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| `recuperar` | Pregunta normativa en lenguaje natural (`str`) | Lista de fragmentos oficiales `{"fuente", "texto"}` o lista vacía | Sin doble (lee archivos locales de `corpus/`) | tests/parciales/test_recuperar.py | Renombrar clave `"texto"` a `"contenido"` en el fragmento UE | sí |
| `construir_prompt` | Pregunta (`str`) y lista de fragmentos `{"fuente", "texto"}` | Prompt estructurado con instrucción, contexto y pregunta (`str`) | Fragmentos sintéticos escritos a mano en memoria | tests/parciales/test_prompt.py | Omitir `{contexto}` en el bloque `Contexto:` del prompt | sí |
| `generar` (`ModeloSimulado`) | Prompt estructurado con sección `Contexto:` (`str`) | Texto de respuesta (`str`) o aviso de falta de respaldo | `ModeloSimulado` determinista sin red ni API key | tests/parciales/test_modelo.py | Devolver diccionario `{"respuesta": ...}` en vez de `str` | sí |
| `empaquetar` | Texto de respuesta (`str`) y lista de fragmentos | Tupla `(texto, fuentes)` con fuentes únicas y orden preservado | Texto y fragmentos fijos en memoria | tests/parciales/test_empaquetar.py | Desactivar deduplicación (`if True:` en vez de comprobar existencia) | sí |
| `configuración` | Variables de entorno (`ENTORNO`, `GEMINI_API_KEY`, `MODELO`, `PERMITIR_RESPALDO`) | Valores de configuración o `ConfiguracionIncompleta` sin filtrar secretos | `monkeypatch` sobre variables de entorno | tests/parciales/test_config.py | Fijar `"desarrollo"` ignorando `os.environ.get("ENTORNO", ...)` | sí |
| `estado de lotes` | Identificador de lote (`str`) o parámetros de evaluación de residuo | Diccionario de estado o `None`; dictamen de cumplimiento LMR | Diccionario en memoria `LOTES_SIMULADOS` | tests/parciales/test_lotes.py | Normalizar `lote_id.upper()` aceptando minúsculas fuera de contrato | sí |

## Pruebas complementarias de fronteras y respaldo

Además de las 6 suites aisladas de la tabla anterior, el directorio `tests/parciales/` incluye:

- `tests/parciales/test_cadena.py`: valida el recorrido completo de `servicio.cadena.ejecutar` con `ModeloSimulado` y con un doble fijo.
- `tests/parciales/test_contratos.py`: valida `exigir()`, `Fragmento(extra="forbid")` y que `ContratoIncumplido` nunca incluya valores de negocio ni secretos.
- `tests/parciales/test_respaldo.py`: valida la tabla de selección de `elegir_modelo()`, la degradación explícita con `PERMITIR_RESPALDO=1`, el rechazo con `ModeloNoDisponible` (HTTP 503) cuando falta permiso y el contrato parametrizado entre `ModeloSimulado`, `ModeloRespaldo` y `ModeloReal` (omitido automáticamente cuando no hay cliente/clave real).
