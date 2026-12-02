# Componentes de respaldo

| Pieza incompleta | Respaldo | Mismo contrato | Cómo se activa | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Modelo real (Gemini) | `ModeloRespaldo` en `servicio/respaldo.py` | `generar(prompt)` devuelve un texto (`str`); sin contexto responde `SIN_INFORMACION` | `MODELO=real` y `PERMITIR_RESPALDO=1` | `GET /salud` muestra `modelo_activo: "respaldo"` | `CLIENTE_INTEGRADO = True` en `servicio/respaldo.py`, `GEMINI_API_KEY` configurada y las tres pruebas de contrato del modelo real en `tests/parciales/test_respaldo.py` pasando sin omitirse |

Reglas de este proyecto:
- El respaldo nunca se activa solo: sin `PERMITIR_RESPALDO=1`, pedir `MODELO=real` sin disponibilidad produce HTTP `503` (`modelo_no_disponible`) a la vista y marca el contenedor como `unhealthy`.
- Toda ejecución que utilice el respaldo lo declara tanto en la zona automática (`## Componentes`) como en la sección manual `## Qué no se probó` de `docs/registro_ejecucion.md`.
- El respaldo se retira cuando se cumple la condición medible de la tabla.
