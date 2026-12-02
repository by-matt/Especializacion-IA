# Verificación cruzada del despliegue

Revisor: Byron Calderón González (autorrevisión)
Repositorio revisado: Especializacion-IA (rama main)
Fecha: 2026-12-02
Se siguió únicamente: README.md

## Resultado por criterio

- VC-1 (clon limpio): PASA - `git clone` en carpeta temporal compiló `agroexport-compliance/api:0.3` (95.76 KB) y `agroexport-compliance/interfaz:0.1` (2.04 KB) sin archivos locales; `verificar_dockerfile.py` dio 7/7 en raíz y en `interfaz/Dockerfile`.
- VC-2 (configuración documentada): PASA - `.env.example` lista `GEMINI_API_KEY` (vacía) y `ENTORNO=desarrollo`; el README explica ambas y `Copy-Item .env.example .env` funcionó sin pasos extra.
- VC-3 (arranque con un comando): PASA - `docker compose config --quiet` retornó código 0 y `docker compose up -d --build --wait` levantó ambos servicios respetando `depends_on: service_healthy`.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró `api` (`8000`) e `interfaz` (`8080`) en `healthy`; `GET /salud` respondió `modelo: "sin clave"` y `GET /preguntar` devolvió 200 con `lmr_union_europea_reg396_2005.md`.
- VC-5 (comportamiento verificable): PASA - `python verificar_stack.py` cumplió 7 de 7 en el clon limpio, incluyendo 18 de 18 casos contra la API.
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py agroexport-compliance/api:0.3` dio 5 de 5 y `docker compose down` dejó `docker ps -a` sin contenedores residuales.

## Hallazgos

- Hallazgo 1 (VC-6): al construir desde `python:3.13-slim` oficial de Docker Hub, `buscar_secretos.py` marcó inicialmente 2 coincidencias en `SEC-5` por la huella pública `GPG_KEY` de CPython heredada de la imagen base.
  Decisión: aceptado - se excluyó específicamente `GPG_KEY` como variable pública de la imagen base en `buscar_secretos.py` manteniendo intacta la detección de claves y secretos, y se volvió a verificar (5 de 5).
- Hallazgo 2 (VC-5): en un entorno Windows con proxy HTTP configurado sin `NO_PROXY`, los scripts de verificación enrutaban llamadas locales a `127.0.0.1` hacia el proxy en lugar del contenedor local.
  Decisión: aceptado - se configuró `trust_env=False` para las peticiones locales en `verificar_imagen.py` y `verificar_stack.py` y se volvió a comprobar en un clon limpio (6 de 6 y 7 de 7).
