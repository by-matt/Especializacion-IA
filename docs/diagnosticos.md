# Registro de diagnósticos de integración

## Fallo 1: 500 al consultar normativa LMR por desacuerdo de contrato
- Sintoma: la interfaz (`/preguntar`) y la API (`POST /consultar`) responden `500 error_interno`.
- Donde se rompio: `recuperar` entrego fragmentos con la clave `"contenido"` en lugar de `"texto"`, haciendo saltar `KeyError: 'texto'` en `construir_prompt`.
- Causa: renombre de un campo en el productor sin actualizar el contrato ni las pruebas.
- Arreglo: `recuperar` vuelve a entregar `{"fuente", "texto"}` conforme al contrato acordado.
- Que lo evita: guardia en frontera `exigir(list[Fragmento], fragmentos, "recuperar")` en `servicio/contratos.py` con `extra="forbid"` y suite `tests/parciales/test_contratos.py`.
