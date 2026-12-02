# Bitácora de ajustes end-to-end — AgroExport Compliance AI

Registro de cambios evaluados sobre los 14 escenarios de `escenarios.py` ejecutados de extremo a extremo contra la pila Docker Compose (`interfaz -> api -> cadena`). Cada iteración toca una sola palanca y se mide contra todo el conjunto (incluidos los escenarios fuera de alcance y de control).

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | `E-14` (`control`): la consulta sobre `"alternativas biológicas para reemplazar fungicidas en el SAG"` devolvió lista vacía de fragmentos y sin fuentes | recuperación | Se agregaron los términos `"alternativa biologica"`, `"alternativas biologicas"` y `"reemplazar fungicida"` en `menciona_bioinsumos` (`servicio/cadena.py`) junto a la prueba unitaria `test_alternativas_biologicas_trae_bioinsumos_sag` | 13 de 14 | 14 de 14 | conservar |
| 2 | Experimento de ampliación: al agregar la palabra genérica `"estado"` en `menciona_bioinsumos` para capturar consultas generales sobre estado de registros SAG, se rompió `E-09` (`fuera de alcance`, consulta de lote `LOT-1001`) al responder con la ficha SAG en lugar de admitir falta de respaldo | recuperación | Se incorporó `"estado"` a la lista de activadores de `menciona_bioinsumos` en `servicio/cadena.py` y se revirtió al confirmar la regresión | 14 de 14 | 13 de 14 | descartar |

## Conclusiones del ciclo

- La prueba de control `E-14` evidenció una brecha real de vocabulario sin romper ningún escenario previo (`13 de 14 -> 14 de 14`).
- El escenario fuera de alcance `E-09` demostró por qué las palabras genéricas como `"estado"` no sirven como disparadores de recuperación: degradan la abstención ante consultas que corresponden al endpoint `/lotes/{lote_id}` y no al chat normativo.
- Tras revertir la Iteración 2, la pila volvió a `14 de 14` con resultados idénticos entre interfaz (`:8080`) y API (`:8000`) en dos corridas consecutivas.
