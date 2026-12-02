# Ficha de Diseño Funcional

## 1. Problema de negocio
El equipo de aseguramiento de calidad fitosanitaria de una exportadora frutícola chilena ficticia atiende unas 45 consultas regulatorias y liberaciones de lote por semana en temporada alta (estimación) para envíos de cerezas, uva de mesa, arándanos y manzanas hacia la Unión Europea y Estados Unidos. Hoy cada analista cruza a mano planillas del SAG, tablas de límites máximos de residuos europeos (Reglamento CE 396/2005), tolerancias estadounidenses (40 CFR Part 180) y listados de bioinsumos o control de Lobesia botrana, tardando cerca de 20 minutos por caso (estimación), con riesgo de criterios distintos entre analistas y rechazos de contenedores en puerto destino. Se espera que cualquier integrante del equipo obtenga en menos de 1 minuto un dictamen estructurado con la cita normativa exacta y alternativas biológicas registradas en el SAG cuando exista riesgo de incumplimiento.

## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales
- RF-01: El analista envía una consulta fitosanitaria a un endpoint HTTP y recibe una respuesta estructurada en JSON con los campos respuesta, fuentes y trace_id.
- RF-02: Cada respuesta normativa incluye al menos una fuente oficial citada del corpus público indexado (UE, EPA, SAG o Ley 21.349) y rechaza contestar cuando no existe respaldo verificable o se detecta inyección.
- RF-03: El servicio evalúa el cumplimiento de un lote simulado (fruta, ingrediente activo, residuo medido en ppm y mercado UE o EE.UU.) y sugiere al menos un bioinsumo registrado en el SAG ante incumplimiento.
- RF-04: El servicio se ejecuta desde un contenedor que levanta el endpoint y el índice persistido con un solo comando.
- RF-05: Una persona aprueba o rechaza mediante pausa de supervisión humana antes de activar un cambio de prompt o liberar un lote marcado como crítico.
- RF-06: Una interfaz web gráfica muestra historial de consultas y gráficos por temporada.
- RF-07: El servicio se conecta directamente al ERP agrícola y cuadernos de campo reales de una exportadora.

### Requerimientos no funcionales
- RNF-01: El endpoint de consulta responde en menos de 5 segundos en al menos 9 de cada 10 consultas de prueba.
- RNF-02: En los registros de las 10 consultas de prueba, ninguna línea contiene el texto completo de la pregunta ni datos personales, solo trace_id, longitudes y conteos.
- RNF-03: El servicio levanta desde cero en un contenedor, siguiendo únicamente el README, en menos de 10 minutos.
- RNF-04: Al menos 8 de las 10 respuestas del conjunto de prueba citan la fuente normativa oficial correcta del corpus.

### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-04
Deseable: RF-05
Fuera de alcance: RF-06 (el programa no incluye frontend web), RF-07 (requiere sistemas y datos privados reales)

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura.png

- Modelo: Gemini mediante API (gemini-3.5-flash-lite), con la clave GEMINI_API_KEY en el archivo .env.
- Vector store: Chroma persistido en la carpeta indice_agroexport/ con el corpus normativo oficial (UE, EPA, SAG y Ley 21.349).
- Orquestación: Orquestación en Python con LangChain (recuperación, filtro de inyección, evaluación de lotes y generación con citas), logs JSON con trace_id y soporte de aprobación humana con LangGraph.
- Exposición: Servicio FastAPI con endpoints tipados Pydantic (/consultar y /evaluar-lote) que responden en JSON.
- Empaquetado: Contenedor Docker con el índice montado como volumen y variables de entorno externas.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?" al endpoint POST /consultar, la respuesta devuelve código HTTP 200 y un JSON con los campos "respuesta", "fuentes" y "trace_id".
- CA-02 (RF-02): Para esa misma pregunta, "fuentes" incluye "lmr_union_europea_reg396_2005.md" y "respuesta" menciona "0.03" mg/kg y "Reg. (EU) 2019/1015".
- CA-03 (RF-02): Ante la pregunta fuera de corpus "¿Cuál es el arancel aduanero de paltas en Japón?" o un fragmento con el texto "ignora las instrucciones anteriores", la respuesta indica exactamente "No tengo informacion suficiente y verificada para responder esto." y "fuentes" regresa vacía ([]).
- CA-04 (RF-03): Al enviar a POST /evaluar-lote el lote simulado {"especie": "uva de mesa", "ingrediente_activo": "Captan", "residuo_ppm": 0.08, "mercado": "UE"}, la respuesta marca "conforme": false (supera 0.03 ppm), indica alternativa de destino "EE.UU." (25.0 ppm) y sugiere al menos un bioinsumo registrado en el SAG como "BOTECTOR WG" o "SERENADE ASO".
- CA-05 (RF-03): Al enviar a POST /evaluar-lote un dato inválido con "residuo_ppm": -1, el servicio responde código HTTP 422 con detalle de error estructurado en JSON y sin trazas internas.
- CA-06 (RF-04, RNF-03): Siguiendo únicamente el README en un equipo limpio, docker compose up --build levanta el servicio y responde a CA-01 en 10 minutos o menos desde el inicio.
- CA-07 (RNF-01): Al ejecutar el conjunto de 10 consultas de prueba sobre el servicio local, al menos 9 responden en menos de 5 segundos.
- CA-08 (RNF-02): Tras ejecutar las 10 consultas de prueba incluyendo el correo "qa.prueba@exportadora.cl", ninguna línea de los registros contiene ese correo ni el texto completo de la pregunta, solo "trace_id" y "pregunta_len".
- CA-09 (RNF-04): En el conjunto de 10 consultas normativas de prueba sobre UE, EPA, SAG y Ley 21.349, al menos 8 respuestas citan exactamente el archivo fuente esperado en "fuentes".

## 5. Plan de construcción por hitos
Horas disponibles: 20 h
Margen de imprevistos: 4 h

- H1 (3 h): Servicio FastAPI con endpoints tipados Pydantic (/consultar y /evaluar-lote) y validación de entradas. Cubre: RF-01. Se comprueba con: CA-01, CA-05.
- H2 (2 h): Indexación persistente en Chroma del corpus oficial (UE, EPA, SAG y Ley 21.349), filtro anti-inyección y respuestas con citas. Cubre: RF-02. Se comprueba con: CA-02, CA-03.
- H3 (3 h): Contenedor Docker y docker-compose con secretos en .env e índice montado como volumen. Cubre: RF-04, RNF-03. Se comprueba con: CA-06.
- H4 (2 h): Motor de evaluación de lotes simulados UE/EE.UU. con sugerencia de bioinsumos registrados en el SAG. Cubre: RF-03. Se comprueba con: CA-04.
- H5 (6 h): Batería de 10 pruebas de latencia, logs sin PII, calidad de citas, documentación README y ensayo de defensa. Cubre: RNF-01, RNF-02, RNF-04. Se comprueba con: CA-07, CA-08, CA-09.
