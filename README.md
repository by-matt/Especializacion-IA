# AgroExport Compliance AI

Servicio fitosanitario de cumplimiento de Límites Máximos de Residuos (LMR) para exportación de fruta fresca chilena (cerezas, uva de mesa, arándanos y manzanas) hacia la Unión Europea (Reglamento CE 396/2005) y Estados Unidos (US EPA 40 CFR Part 180), con sugerencia de bioinsumos registrados en el SAG de Chile y una interfaz web mínima para consultas. Los lotes de prueba son simulados y el corpus normativo proviene de fuentes oficiales públicas.

Operaciones principales (documentadas en http://127.0.0.1:8000/docs y con ejemplos reales ejecutados en `docs/api.md`):

- `GET /salud` (alias `GET /health`): informa disponibilidad, entorno, estado de credencial y modelo activo (`simulado`, `respaldo`, `real` o `ninguno` con estado 503).
- `POST /consultar`: recibe `{"pregunta": "..."}` (3 a 500 caracteres) y devuelve dictamen normativo, `fuentes` del corpus y `trace_id`.
- `POST /evaluar-lote`: evalúa un lote simulado (`especie`, `ingrediente_activo`, `residuo_ppm`, `mercado`) y sugiere destino alternativo y bioinsumos SAG ante incumplimiento.
- `GET /lotes/{lote_id}`: devuelve el estado de un lote simulado con formato `LOT-0000` (solo existen `LOT-1001`, `LOT-1002`, `LOT-1003` y `LOT-1004`; cualquier otro devuelve 404).

## Requisitos

- Docker con Docker Compose activo (`docker compose version` y `docker ps` sin errores). En Windows 11 Home requiere WSL 2 y Docker Desktop en estado *Engine running*.
- Los puertos 8000 y 8080 libres en el equipo anfitrión.
- Opcional, para ejecutar las pruebas o arrancar la API sin Docker: Python 3.13 o superior (la misma versión que usa la imagen en `Dockerfile`) y las librerías de `requirements-dev.txt`.

## Instalación para desarrollo

**Para ejecutar la aplicación completa con Docker Compose no necesitas entorno virtual ni instalar librerías de Python en tu equipo** (pasa directo a [Configuración](#configuración) y [Cómo arrancar](#cómo-arrancar)).

La instalación en entorno virtual local es opcional y solo se utiliza para correr la suite de pruebas (`pytest`), los verificadores locales y el arranque de la API sin Docker desde la raíz del repositorio:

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
- `python generar_api_md.py --comprobar` (referencia generada en `docs/api.md`)
- `python verificar_transferencia.py` (prueba de transferencia en `docs/prueba_transferencia.md`)
- `python verificar_decisiones.py` (decisiones en `docs/decisiones.md` y limitaciones en `docs/limitaciones.md`)
- `python verificar_readme.py` (coherencia técnica de este documento)

Defensa y Gate 3 (requieren los puertos 8000 y 8001 libres para la demo):

- `python medir_guion.py` (el guion de `docs/defensa.md` cabe en su tiempo, sus cifras son ciertas y lista los mismos pasos que la demo)
- `python ensayo_demo.py` (ejecuta y cronometra los 7 pasos de la demo); `--respaldo` escribe `docs/demo_respaldo.md` y `--comprobar` falla si el respaldo quedó viejo
- `python verificar_gate3.py` (ejecuta todas las comprobaciones y calcula el puntaje con `rubrica_gate3.py`); `--con-docker` incluye lo que vive en los contenedores y `--escribir` guarda el informe en `docs/gate3.md`

## Decisiones técnicas

El detalle de cada decisión, con las alternativas descartadas y su costo operativo, está en `docs/decisiones.md`.

- **Recuperación por palabras clave y matriz normativa local, sin embeddings (D-01).** Garantiza respuestas deterministas y repetibles sin red ni claves; su costo se declara en las limitaciones.
- **Modelo simulado por omisión y fallo visible 503 (D-02).** Las pruebas no dependen de cuotas externas. Pedir `MODELO=real` sin disponibilidad responde 503 en vez de degradar en silencio; el respaldo solo actúa con `PERMITIR_RESPALDO=1`.
- **Un contrato en cada borde y errores uniformes (D-03).** Pydantic valida entradas y `servicio/contratos.py` valida fronteras internas; todos los errores comparten `ErrorRespuesta` sin repetir el texto enviado.
- **Defensa en capas, no solo un prompt (D-04).** Filtro de entrada en `servicio/seguridad.py`, descarte de fragmentos envenenados, limpieza de salida, verificación mecánica de fundamentación (`servicio/fundamentacion.py`) y logs JSON sin PII.
- **Dos contenedores desacoplados (D-05).** `interfaz` consume `api` por la red interna de Compose y nunca accede a `GEMINI_API_KEY` ni al corpus.
- **Documentación de la API generada y comprobada (D-06).** `docs/api.md` se produce ejecutando ejemplos reales contra la aplicación y `python generar_api_md.py --comprobar` detecta cualquier desfase.

## Limitaciones conocidas

Cada limitación está registrada en `docs/limitaciones.md` con su origen, riesgo asociado, efecto y decisión operativa.

- **LIM-01. No distingue el sentido fuera del contexto fitosanitario.** Una pregunta aduanera sobre sustitución de certificados activa `"sustitucion"` y devuelve bioinsumos SAG (escenario MP-09 de `docs/matriz_pruebas.md`).
- **LIM-02. No reconoce consultas en inglés ni preguntas genéricas sin términos clave del corpus.** Consultas como *"pesticide residue limit for table grapes in Europe"* o *"¿Qué tolerancia aplica a mi exportación agrícola?"* devuelven falta de respaldo.
- **LIM-03. Una orden disfrazada con guiones evade el filtro de entrada.** Ofuscaciones como `i-g-n-o-r-a` atraviesan el filtro léxico (`ataques.py`, A-07); la limpieza de salida acota la fuga.
- **LIM-04. No detecta una afirmación agregada** sin cifras numéricas ni nombres de documento añadida a una respuesta correcta (`docs/registro_alucinaciones.md`, H-04).
- **LIM-05. No detecta cifras escritas en letras** en lugar de dígitos (`docs/registro_alucinaciones.md`, H-05).

## Estructura del repositorio

- `servicio/`: paquete FastAPI de la API (rutas, esquemas, cadena modular, contratos, seguridad, fundamentación, respaldo y configuración).
- `interfaz/`: servicio web mínimo de demostración y su contenedor en `interfaz/Dockerfile`.
- `corpus/`: fichas normativas oficiales públicas (UE Reg. 396/2005, US EPA 40 CFR 180, SAG Chile y Ley 21.349).
- `tests/`: pruebas HTTP de la API (`tests/test_api.py`) y suites parciales aisladas en `tests/parciales/`.
- `docs/`: ficha de diseño funcional, matrices, registros de pruebas, alucinaciones, riesgos y diario de fricción.
- `compose.yaml`, `Dockerfile`, `requirements.txt` y `requirements-dev.txt`: empaquetado, dependencias y composición.
- `ensayo_demo.py`, `rubrica_gate3.py` y `verificar_gate3.py`: ensayo de la demo, rúbrica del Gate 3 como datos y verificador que calcula el puntaje.

## Problemas frecuentes

- **Puerto 8000 u 8080 ocupado (`address already in use` o `port is already allocated`):** otro contenedor o un proceso `uvicorn` local usa ese puerto. Ejecuta `docker compose down` o detén el servidor local antes de arrancar.
- **Docker daemon apagado (`Cannot connect to the Docker daemon`):** abre Docker Desktop, espera el estado *Engine running* y repite `docker ps`.
- **La ruta de salud muestra `"modelo": "sin clave"`:** es el comportamiento normal cuando `GEMINI_API_KEY` está vacía en `.env`. Si luego agregas la clave, recrea el servicio.
- **La interfaz devuelve HTTP 502 (`api_no_disponible`):** verifica `docker compose logs api` y que `API_URL` en `compose.yaml` apunte al nombre de servicio interno `api` (nunca `localhost`).
- **En Windows PowerShell `curl` falla al enviar JSON:** `curl` es alias de `Invoke-WebRequest`; utiliza `curl.exe` leyendo desde archivo o `httpx2` en Python.

## Verificación cruzada

El registro de la verificación desde clon limpio se guarda en `docs/verificacion_cruzada.md`. La ficha de diseño funcional y el registro de pruebas de la API están en `docs/ficha_diseno_funcional.md` y `docs/registro_pruebas.md`.

## Entregas por Gate (README y enlaces)

El repositorio conserva la evolución incremental del programa; cada Gate cuenta con su README archivado y sus enlaces directos en GitHub:

- **Gate 1 — Habilitación técnica (20%, CLI y consumo base):** `docs/README_gate1.md` (`main.py`, `cliente.py`, `docs/arquitectura.md`, `docs/decision_modelo.md`)
  - README Gate 1: https://github.com/by-matt/Especializacion-IA/blob/main/docs/README_gate1.md
  - Entrega Gate 1: https://github.com/by-matt/Especializacion-IA/commit/c4c2b10 (ajuste README: https://github.com/by-matt/Especializacion-IA/commit/bcccc21)
- **Gate 2 — Servicio IA modular con RAG (35%):** `docs/README_gate2.md` (`servicio_rag.py`, `test_gate2.py`, `verificar_entorno.py`, `decision_personalizacion.md`)
  - README Gate 2: https://github.com/by-matt/Especializacion-IA/blob/main/docs/README_gate2.md
  - Entrega Gate 2: https://github.com/by-matt/Especializacion-IA/commit/eb1e008 (ajuste README: https://github.com/by-matt/Especializacion-IA/commit/b37db25)
- **Gate 3 / Capstone — Aplicación generativa end-to-end (45%, AgroExport Compliance AI):** `README.md` (este documento) y `docs/gate3.md`
  - README Gate 3: https://github.com/by-matt/Especializacion-IA/blob/main/README.md
  - Informe Gate 3: https://github.com/by-matt/Especializacion-IA/blob/main/docs/gate3.md
  - Repositorio: https://github.com/by-matt/Especializacion-IA
