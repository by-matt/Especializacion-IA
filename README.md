# AgroExport Compliance AI

Servicio fitosanitario de cumplimiento de Límites Máximos de Residuos (LMR) para exportación de fruta fresca chilena (cerezas, uva de mesa, arándanos y manzanas) hacia la Unión Europea (Reglamento CE 396/2005) y Estados Unidos (US EPA 40 CFR Part 180), con sugerencia de bioinsumos registrados en el SAG de Chile y una interfaz web mínima para consultas. Los lotes de prueba son simulados y el corpus normativo proviene de fuentes oficiales públicas.

## Requisitos

- Docker con Docker Compose activo (`docker compose version` y `docker ps` sin errores). En Windows 11 Home requiere WSL 2 y Docker Desktop en estado *Engine running*.
- Los puertos **8000** y **8080** libres en el equipo anfitrión (y **8099** libre si ejecutas `verificar_imagen.py`).
- Opcional, para ejecutar los scripts de verificación local: Python 3.10 o superior y las librerías de `requirements-dev.txt`.

## Configuración

1. Crea el archivo `.env` a partir de la plantilla `.env.example`:
   - **macOS / Linux:** `cp .env.example .env`
   - **Windows PowerShell:** `Copy-Item .env.example .env`
2. Revisa y completa las variables en `.env` (este archivo está excluido en `.gitignore` y `.dockerignore`, nunca se sube al repositorio):
   - `GEMINI_API_KEY` *(secreto, opcional para arranque)*: clave de API de Google Gemini obtenida en Google AI Studio. Si se deja vacía, el servicio arranca normalmente en modo simulado y `GET /salud` informa `"modelo": "sin clave"`.
   - `ENTORNO` *(configuración)*: entorno de ejecución (`desarrollo` o `produccion`). Valor por omisión: `desarrollo`.
   - `MODELO` *(configuración)*: implementación que atiende consultas (`simulado` por omisión, o `real`).
   - `PERMITIR_RESPALDO` *(configuración)*: `0` por omisión (falla visible `503` si se pide `MODELO=real` sin disponibilidad); `1` activa explícitamente `ModeloRespaldo` y lo declara en `/salud`.

## Cómo arrancar

Desde la raíz del repositorio, valida la composición y levanta ambos servicios (`api` e `interfaz`) con un solo comando:

```bash
docker compose config --quiet
docker compose up -d --build
```

Al terminar el arranque, los servicios quedan disponibles en:

- **API FastAPI y documentación OpenAPI:** http://127.0.0.1:8000/docs (salud en http://127.0.0.1:8000/salud)
- **Interfaz web de consultas:** http://127.0.0.1:8080 (salud en http://127.0.0.1:8080/salud)

## Cómo comprobar que funciona

1. Comprueba el estado de salud de ambos contenedores:
   ```bash
   docker compose ps
   ```
   Debes ver los servicios `api` e `interfaz` en estado `healthy` en los puertos `8000` y `8080`.
2. Abre http://127.0.0.1:8080 en tu navegador, escribe `¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?` y pulsa **Preguntar**. Debe mostrar un JSON con `0.03* mg/kg`, `Reg. (EU) 2019/1015`, `trace_id` y la fuente `corpus/lmr_union_europea_reg396_2005.md`.
3. Ejecuta las verificaciones automatizadas (con Python y `requirements-dev.txt`):
   - `python verificar_dockerfile.py` y `python verificar_dockerfile.py interfaz/Dockerfile` → `7 de 7 reglas cumplidas`.
   - `python buscar_secretos.py agroexport-compliance/api:0.3` → `5 de 5 comprobaciones cumplidas`.
   - `python verificar_stack.py` → levanta el stack, ejecuta los 18 casos de `casos.py` contra la API, prueba la comunicación `interfaz -> api` y apaga el stack (`7 de 7 comprobaciones cumplidas`).
   - `python verificar_entrega.py` → valida composición, documentación, puertos, variables, revisión cruzada y ausencia de secretos (`7 de 7 comprobaciones cumplidas`).

## Cómo detener

```bash
docker compose down
```

Esto detiene y elimina los contenedores y la red privada del proyecto sin borrar las imágenes construidas.

## Problemas frecuentes

- **`Bind for 0.0.0.0:8000 failed: port is already allocated` (o puerto 8080 ocupado):** otro contenedor o un servidor `uvicorn` local ocupa ese puerto. Detenlo antes de arrancar o ajusta el puerto del anfitrión en `compose.yaml`.
- **`failed to connect to the docker API` / `Cannot connect to the Docker daemon`:** Docker Desktop está apagado. Ábrelo, espera a que indique *Engine running* y repite `docker ps`.
- **`/salud` responde `"modelo": "sin clave"`:** comportamiento esperado si `GEMINI_API_KEY` quedó vacía en `.env`. Si luego la agregas a `.env`, recrea los contenedores con `docker compose up -d`.
- **La interfaz devuelve HTTP `502` (`api_no_disponible`):** el servicio `api` no responde dentro de la red de Compose. Revisa `docker compose logs api` y confirma que `API_URL` en `compose.yaml` apunta a `http://api:8000` (nunca `localhost`).
- **Error `"/requirements.txt": not found` al construir:** verifica que ejecutas `docker compose` desde la raíz del repositorio y que existe `interfaz/requirements.txt`.

## Limitaciones conocidas

- **La recuperación por palabras clave no distingue el sentido fuera de contexto.** Una pregunta ajena al corpus fitosanitario como *"¿Cómo tramito la sustitución de un certificado de origen en Aduanas?"* activa la palabra clave `"sustitucion"` y devuelve la ficha de bioinsumos SAG en lugar de admitir falta de respaldo. Escenario `MP-09` de `docs/matriz_pruebas.md`, clasificado como `limitacion`.

## Verificación cruzada

El registro de la verificación desde clon limpio siguiendo únicamente este documento se guarda en `docs/verificacion_cruzada.md`. La ficha de diseño funcional y el registro de pruebas de la API están en `docs/ficha_diseno_funcional.md` y `docs/registro_pruebas.md`.

## Entregas anteriores (Módulo 1 y Módulo 2)

El repositorio conserva también las entregas previas del programa:

- **Gate 1 (CLI y consumo base):** `main.py`, `cliente.py`, `docs/arquitectura.md` y `docs/decision_modelo.md`.
- **Gate 2 (Servicio RAG modular):** `servicio_rag.py`, `test_gate2.py`, `verificar_entorno.py` y `decision_personalizacion.md`.
