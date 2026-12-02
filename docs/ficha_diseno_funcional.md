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
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
