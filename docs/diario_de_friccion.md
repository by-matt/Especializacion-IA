# Diario de fricción del caso modelo

Proyecto seguido: `agroexport-ajeno`, clon limpio del repositorio con un README mínimo de seis líneas. Cada fila registra un momento en que fue necesario detenerse, adivinar o abrir un archivo no mencionado por el README.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La carpeta raíz tiene 88 entradas mezclando servicio, corpus, pruebas, verificadores y entregas previas sin guía. | Qué contiene cada carpeta y qué archivos importan para arrancar. | Estructura |
| 2 | El README solo decía `docker compose up`, sin indicar si se necesita Docker, qué versión de Python usar ni qué puertos liberar. | Los requisitos previos de software, versión de Python y puertos. | Requisitos |
| 3 | En un entorno virtual nuevo tras instalar `requirements.txt`, `pytest` falló con `No module named pytest`. | Los pasos exactos de creación de entorno e instalación para pruebas. | Instalación |
| 4 | Al instalar `pytest` a mano falló la colección por falta de `httpx2`; existen dos archivos de dependencias sin explicación. | Qué archivo instalar (`requirements-dev.txt`) y para qué sirve cada uno. | Instalación |
| 5 | Sin Docker no quedó claro cómo arrancar la API; hubo que leer la última línea de `Dockerfile` para encontrar `uvicorn servicio.main:app`. | El comando exacto para arrancar la API sin contenedores. | Cómo arrancar |
| 6 | `GET /salud` respondió `"modelo": "sin clave"` y no quedaba claro si eso era un error o el estado normal. | Qué respuesta exacta debe verse cuando todo funciona bien. | Cómo comprobar |
| 7 | El archivo `.env.example` estaba oculto y ninguna variable (`GEMINI_API_KEY`, `ENTORNO`, `MODELO`, `PERMITIR_RESPALDO`) estaba descrita. | Cada variable, si es secreto o configuración y su valor por omisión. | Configuración |
| 8 | Al probar `POST /consultar` con el campo `question` o sin cabecera `Content-Type` devolvió `422`. | La lista de operaciones, sus cuerpos JSON y ejemplos copiables. | Descripción |
| 9 | Al llamar a `GET /lotes/1001` devolvió `422` y solo en el error apareció el patrón `^LOT-\d{4}$`. | El formato exacto del identificador de lote (`LOT-0000`) en la descripción. | Descripción |
| 10 | La pregunta sobre sustitución de certificado aduanero devolvió bioinsumos SAG en vez de admitir falta de respaldo. | Declaración visible de las limitaciones conocidas para distinguirlas de fallos. | Limitaciones |
| 11 | `/salud` devolvió `"modelo_activo": "simulado"` y las respuestas eran deterministas del corpus sin explicar por qué. | Justificación de las decisiones técnicas de diseño y modo por omisión. | Decisiones |
| 12 | Con el puerto 8000 ocupado, `uvicorn` arrojó `address already in use` sin guía de recuperación. | Solución paso a paso para errores frecuentes de puerto y arranque. | Problemas frecuentes |
