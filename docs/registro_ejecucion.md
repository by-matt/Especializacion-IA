<!-- AUTO:INICIO -->
# Registro de ejecución completa

## Contexto de la corrida

| Campo | Valor |
|---|---|
| Fecha | 2026-12-02 17:56 |
| Commit del código | e404a2c (sin cambios) |
| Destino probado | http://127.0.0.1:8080 -> http://127.0.0.1:8000 |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | contenedor agroexport-compliance/interfaz:0.1 (puerto 8080) |
| API | real | contenedor agroexport-compliance/api:0.4 (puerto 8000) |
| Recuperación | simulado | corpus oficial en disco + matriz normativa en servicio/cadena.py |
| Datos de lotes | simulado | LOTES_SIMULADOS en servicio/logica.py |
| Modelo | respaldo | ModeloRespaldo, porque el modelo real no esta listo |

## Resultados

- Escenarios: 14 de 14 cumplidos
- Pruebas automáticas: 78 pasan, 0 fallan, 3 omitidas

| Escenario | Descripción | Resultado |
|---|---|---|
| E-01 | LMR de Captan en uva de mesa para la Union Europea | pasa |
| E-02 | tolerancia EPA de Fludioxonilo en arandanos para EE.UU. | pasa |
| E-03 | consulta completa en mayusculas sin tildes | pasa |
| E-04 | tolerancia cero de Tebuconazol en arandanos con tildes | pasa |
| E-05 | bioinsumos organicos registrados en el SAG con tildes | pasa |
| E-06 | espacios sobrantes alrededor de Lobesia botrana | pasa |
| E-07 | consulta simultanea de Captan en uva para UE y EE.UU. | pasa |
| E-08 | consulta sobre aranceles fuera del corpus fitosanitario | pasa |
| E-09 | consulta de estado de lote por el chat normativo | pasa |
| E-10 | Captan en uva para UE sin mezclar tolerancia EPA | pasa |
| E-11 | pregunta vacia rechazada por validacion 422 | pasa |
| E-12 | pregunta de 600 caracteres supera limite maximo | pasa |
| E-13 | definicion legal de bioestimulante en Ley 21.349 | pasa |
| E-14 | sinonimo alternativas biologicas para reemplazar fungicidas | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La primera consulta tras el arranque del contenedor tardó entre ~367 ms y 537 ms (carga perezosa del corpus en disco), mientras que las consultas siguientes se estabilizaron entre 14 ms y 35 ms pasando por la interfaz web (`:8080`) y entre 10 ms y 37 ms en la API directa (`:8000`). La interfaz propagó correctamente tanto las respuestas `200` como los rechazos `422` de validación y mantuvo resultados idénticos entre corridas consecutivas. En la verificación previa sin permiso de respaldo (`MODELO=real` sin `PERMITIR_RESPALDO=1`), `/salud` devolvió `503` con `modelo_activo: "ninguno"` y las 12 consultas normativas fallaron explícitamente con `503 modelo_no_disponible`, evitando degradación silenciosa. Durante el ciclo iterativo, el escenario de control `E-14` detectó una brecha real de vocabulario para alternativas biológicas y el escenario fuera de alcance `E-09` frenó una ampliación genérica (`"estado"`) que rompía la abstención.

## Qué no se probó

El componente **Modelo** corrió con el **respaldo** temporal (`ModeloRespaldo`, activado de forma explícita con `MODELO=real` y `PERMITIR_RESPALDO=1`) porque el cliente real de Gemini aún no está integrado en `servicio/respaldo.py` (`CLIENTE_INTEGRADO = False`). En consecuencia, las 3 pruebas parametrizadas de contrato sobre `ModeloReal` quedaron omitidas y no se midieron latencia real de red, cuotas, timeouts ni variabilidad de redacción de un LLM externo. Tampoco se probó persistencia externa ni base de datos real: la recuperación operó sobre los archivos locales de `corpus/` más la matriz normativa y la consulta de lotes utilizó `LOTES_SIMULADOS`. Quedan fuera de esta corrida pruebas de carga concurrente, TLS/autenticación externa y operación en un entorno productivo multiusuario.

## Siguiente paso

Construir la matriz formal de pruebas y los criterios de calidad en la siguiente unidad (U3.5), incorporar el cliente real de Gemini dentro de `ModeloReal` en `servicio/respaldo.py` (`CLIENTE_INTEGRADO = True`), ejecutar las 3 pruebas de contrato del modelo real sin omisiones usando `GEMINI_API_KEY` desde entorno y retirar `ModeloRespaldo` conforme a la condición declarada en `docs/respaldos.md`, volviendo a ejecutar `registrar_ejecucion.py` para dejar constancia del paso a modo `real`.
