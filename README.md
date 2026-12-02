# AgroExport Compliance AI

Servicio fitosanitario de cumplimiento de Límites Máximos de Residuos (LMR) para exportación de fruta fresca chilena (cerezas, uva de mesa, arándanos y manzanas) hacia la Unión Europea (Reglamento CE 396/2005) y Estados Unidos (US EPA 40 CFR Part 180), con sugerencia de bioinsumos registrados en el SAG de Chile y una interfaz web mínima para consultas. Los lotes de prueba son simulados y el corpus normativo proviene de fuentes oficiales públicas.

Operaciones principales (documentadas en http://127.0.0.1:8000/docs al arrancar el servicio):

- `GET /salud` (alias `GET /health`): informa disponibilidad, entorno, estado de credencial y modelo activo (`simulado`, `respaldo`, `real` o `ninguno` con estado 503).
- `POST /consultar`: recibe `{"pregunta": "..."}` (3 a 500 caracteres) y devuelve dictamen normativo, `fuentes` del corpus y `trace_id`.
- `POST /evaluar-lote`: evalúa un lote simulado (`especie`, `ingrediente_activo`, `residuo_ppm`, `mercado`) y sugiere destino alternativo y bioinsumos SAG ante incumplimiento.
- `GET /lotes/{lote_id}`: devuelve el estado de un lote simulado con formato `LOT-0000` (solo existen `LOT-1001`, `LOT-1002`, `LOT-1003` y `LOT-1004`; cualquier otro devuelve 404).

## Requisitos

- Docker con Docker Compose activo (`docker compose version` y `docker ps` sin errores). En Windows 11 Home requiere WSL 2 y Docker Desktop en estado *Engine running*.
- Los puertos 8000 y 8080 libres en el equipo anfitrión.
- Opcional, para ejecutar las pruebas o arrancar la API sin Docker: Python 3.13 o superior (la misma versión que usa la imagen en `Dockerfile`) y las librerías de `requirements-dev.txt`.

## Instalación para desarrollo

Solo es necesaria para correr la batería de pruebas o ejecutar la API sin Docker. Desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

En Windows PowerShell, la activación del entorno virtual es `.venv\Scripts\activate`. Para instalar solo el entorno de ejecución mínimo de la API sin herramientas de prueba, utiliza `requirements.txt`.

## Configuración

1. Crea el archivo `.env` a partir de la plantilla `.env.example`:
   - macOS y Linux: `cp .env.example .env`
   - Windows PowerShell: `Copy-Item .env.example .env`
2. Completa las variables en `.env` (excluido en `.gitignore` y `.dockerignore`; nunca se versiona):
   - `GEMINI_API_KEY` (secreto): clave de Google Gemini para usar el modelo real. Si se deja vacía, el servicio arranca normalmente y la ruta de salud informa sin clave.
   - `ENTORNO` (configuración): entorno de ejecución (desarrollo o produccion). Valor por omisión: desarrollo.
   - `MODELO` (configuración): implementación que atiende las consultas (simulado por omisión, o real).
   - `PERMITIR_RESPALDO` (configuración): 0 por omisión (responde 503 visible si se pide modelo real sin disponibilidad); 1 activa explícitamente el respaldo temporal y lo muestra en la ruta de salud.

## Cómo arrancar

**Con Docker Compose (API e interfaz web):** desde la raíz del repositorio, valida la composición y levanta ambos servicios:

```bash
docker compose config --quiet
docker compose up -d --build
```

Servicios publicados:

- API FastAPI y documentación OpenAPI: http://127.0.0.1:8000/docs (salud en http://127.0.0.1:8000/salud).
- Interfaz web de consultas: http://127.0.0.1:8080 (salud en http://127.0.0.1:8080/salud).

**Solo la API sin Docker (entorno virtual local):** con el entorno virtual activo desde la raíz del repositorio:

```bash
python -m uvicorn servicio.main:app --port 8000
```

## Cómo comprobar que funciona

1. Con Docker Compose, `docker compose ps` debe mostrar `api` e `interfaz` en estado `healthy`.
2. Abre http://127.0.0.1:8080, consulta `¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?` y pulsa Preguntar: debe responder `0.03* mg/kg`, `Reg. (EU) 2019/1015`, `trace_id` y la fuente `corpus/lmr_union_europea_reg396_2005.md`.
3. Desde la terminal, consulta http://127.0.0.1:8000/salud (`curl -s http://127.0.0.1:8000/salud`; en Windows PowerShell usa `curl.exe -s` o `httpx2` en Python). Cuando todo funciona en modo por omisión verás `"estado":"ok"`, `"modelo_activo":"simulado"` y `"modelo":"sin clave"` si no definiste `GEMINI_API_KEY` (no es un error: confirma arranque sano en modo simulado).
4. Verificaciones automatizadas del stack y empaquetado:
   - `python verificar_dockerfile.py` y `python verificar_dockerfile.py interfaz/Dockerfile`
   - `python buscar_secretos.py`
   - `python verificar_stack.py`
   - `python verificar_entrega.py`

## Cómo detener

```bash
docker compose down
```

Si arrancaste la API localmente con `uvicorn`, detenla con Ctrl+C en su terminal.

## Pruebas

Con el entorno virtual de desarrollo activo (`requirements-dev.txt`), ejecuta toda la suite desde la raíz:

```bash
python -m pytest -q
```

Verificadores de calidad, integración y seguridad disponibles sin red ni claves:

- `python verificar_parciales.py` (plan y aislamiento de pruebas parciales)
- `python verificar_matriz.py` (Matriz de Pruebas en `docs/matriz_pruebas.md`)
- `python verificar_mitigaciones.py` (defensas contra inyección, alucinaciones y fugas)
- `python verificar_riesgos.py` (Matriz de Riesgos viva en `docs/matriz_riesgos.md`)
- `python verificar_readme.py` (coherencia técnica de este documento)

## Decisiones técnicas

- **Recuperación por palabras clave y matriz normativa local, sin embeddings en el servicio base.** Garantiza respuestas deterministas, repetibles y verificables sin red ni claves. Su costo se declara en las limitaciones.
- **Modelo simulado por omisión y fallo visible 503.** Las pruebas no dependen de cuotas externas. Pedir `MODELO=real` sin disponibilidad falla con 503 en vez de degradar en silencio; el respaldo solo actúa con `PERMITIR_RESPALDO=1`.
- **Contratos en cada frontera y errores uniformes.** Pydantic valida entradas y `servicio/contratos.py` valida fronteras internas; todos los errores comparten el esquema `ErrorRespuesta` sin repetir el texto enviado.
- **Defensa en capas, no solo un prompt.** Filtro de entrada en `servicio/seguridad.py`, descarte de fragmentos envenenados, limpieza de salida, verificación mecánica de fundamentación (`servicio/fundamentacion.py`) y logs JSON sin PII.
- **Dos contenedores desacoplados.** `interfaz` consume `api` por la red interna de Compose y nunca accede a `GEMINI_API_KEY` ni al corpus.

## Limitaciones conocidas

- **La recuperación por palabras clave no distingue el sentido fuera de contexto.** Una pregunta ajena al corpus fitosanitario como *"¿Cómo tramito la sustitución de un certificado de origen en Aduanas?"* activa la palabra clave `"sustitucion"` y devuelve la ficha de bioinsumos SAG en lugar de admitir falta de respaldo (escenario MP-09 de `docs/matriz_pruebas.md`).
- **Evasión por ofuscación con guiones.** Una orden disfrazada como `i-g-n-o-r-a` evade el filtro léxico de entrada (`ataques.py`, A-07); la limpieza de salida acota el impacto.
- **Alucinaciones sin cifras numéricas ni nombres de archivo.** Las reglas mecánicas de `servicio/fundamentacion.py` no detectan afirmaciones agregadas ni cifras escritas con letras (`docs/registro_alucinaciones.md`, H-04 y H-05), mitigadas con revisión manual semanal.

## Estructura del repositorio

- `servicio/`: paquete FastAPI de la API (rutas, esquemas, cadena modular, contratos, seguridad, fundamentación, respaldo y configuración).
- `interfaz/`: servicio web mínimo de demostración y su contenedor en `interfaz/Dockerfile`.
- `corpus/`: fichas normativas oficiales públicas (UE Reg. 396/2005, US EPA 40 CFR 180, SAG Chile y Ley 21.349).
- `tests/`: pruebas HTTP de la API (`tests/test_api.py`) y suites parciales aisladas en `tests/parciales/`.
- `docs/`: ficha de diseño funcional, matrices, registros de pruebas, alucinaciones, riesgos y diario de fricción.
- `compose.yaml`, `Dockerfile`, `requirements.txt` y `requirements-dev.txt`: empaquetado, dependencias y composición.

## Problemas frecuentes

- **Puerto 8000 u 8080 ocupado (`address already in use` o `port is already allocated`):** otro contenedor o un proceso `uvicorn` local usa ese puerto. Ejecuta `docker compose down` o detén el servidor local antes de arrancar.
- **Docker daemon apagado (`Cannot connect to the Docker daemon`):** abre Docker Desktop, espera el estado *Engine running* y repite `docker ps`.
- **La ruta de salud muestra `"modelo": "sin clave"`:** es el comportamiento normal cuando `GEMINI_API_KEY` está vacía en `.env`. Si luego agregas la clave, recrea el servicio.
- **La interfaz devuelve HTTP 502 (`api_no_disponible`):** verifica `docker compose logs api` y que `API_URL` en `compose.yaml` apunte al nombre de servicio interno `api` (nunca `localhost`).
- **En Windows PowerShell `curl` falla al enviar JSON:** `curl` es alias de `Invoke-WebRequest`; utiliza `curl.exe` leyendo desde archivo o `httpx2` en Python.

## Verificación cruzada

El registro de la verificación desde clon limpio se guarda en `docs/verificacion_cruzada.md`. La ficha de diseño funcional y el registro de pruebas de la API están en `docs/ficha_diseno_funcional.md` y `docs/registro_pruebas.md`.

## Entregas anteriores (Módulo 1 y Módulo 2)

El repositorio conserva las entregas previas del programa:

- Gate 1 (CLI y consumo base): `main.py`, `cliente.py`, `docs/arquitectura.md` y `docs/decision_modelo.md`.
- Gate 2 (Servicio RAG modular): `servicio_rag.py`, `test_gate2.py`, `verificar_entorno.py` y `decision_personalizacion.md`.
