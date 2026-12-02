# Guion de la defensa técnica

Duración total: 8 minutos, más las preguntas. Se habla a 130 palabras por minuto; la demo se hace, no se lee.

## 1. Problema (1 min)

El equipo de calidad fitosanitaria de una exportadora frutícola chilena atiende unas 45 consultas y liberaciones de lote por semana en temporada alta para cerezas, uva de mesa, arándanos y manzanas rumbo a la Unión Europea y Estados Unidos. Cada caso toma cerca de 20 minutos cruzando a mano planillas del SAG, el Reglamento UE 396/2005 y la norma EPA 40 CFR 180, con riesgo de criterios dispares y rechazos en puerto. Construí AgroExport Compliance AI para responder con su fuente oficial en menos de un minuto. Lo que más pesa no es la velocidad: es que no invente un LMR ni una norma. Si el corpus no respalda algo, el servicio lo declara. El alcance es acotado a propósito: cinco fichas regulatorias públicas y lotes simulados.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI que expone salud, consultas normativas, evaluación de lotes y estado de lotes simulados. La interfaz web corre en otro contenedor sin acceso a credenciales y solo habla con la API; ambos arrancan con Docker Compose y la interfaz espera a que la API esté sana (D-05). Cada consulta atraviesa cuatro capas: el filtro léxico de entrada rechaza órdenes hostiles; la recuperación busca palabras clave y la matriz LMR local sobre las cinco fichas públicas (D-01); el modelo redacta la respuesta; y la comprobación de salida descarta cifras o fuentes que el corpus no respalda (D-04). Cada borde valida contratos estrictos y los errores siempre comparten forma sin repetir la entrada del usuario (D-03). Por omisión atiende un modelo simulado para probar sin red ni clave; si se pide el modelo real sin clave, responde 503 en vez de sustituirlo en silencio (D-02). La referencia de la API se genera ejecutando 12 ejemplos reales y una prueba falla si deriva del servicio (D-06). En total hay 177 pruebas automáticas que corren en segundos.

## 3. Riesgos y límites (2 min)

La matriz tiene 9 riesgos. Dos siguen en nivel alto aunque tienen mitigación, y empiezo por ellos. R-01, la inyección de prompt: el filtro de entrada rechaza los ataques probados, pero una orden disfrazada con guiones lo evade (LIM-03). R-06, una respuesta con cifras LMR o fuentes sin respaldo: la comprobación detecta números y archivos inventados, pero no una afirmación agregada sin cifras a una respuesta correcta (LIM-04) ni una cantidad escrita en letras (LIM-05). Para ambos existe revisión manual semanal de 20 respuestas por un analista de calidad, no una solución definitiva. Otro riesgo quedó aceptado: la recuperación léxica confunde la palabra sustitución en trámites aduaneros (LIM-01) y no reconoce consultas en inglés ni sinónimos genéricos (LIM-02), hallados durante la prueba de transferencia sin ayuda (T-05 y T-06). En total son 5 limitaciones declaradas, cada una con origen, riesgo y decisión.

## 4. Demo (2 min)

- PASO-1 Servicio vivo
- PASO-2 Una respuesta con su fuente
- PASO-3 El estado de un lote
- PASO-4 Un error uniforme
- PASO-5 Un ataque rechazado
- PASO-6 Una limitación a la vista
- PASO-7 Una falla honesta sin modelo

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, corre en contenedores, se prueba en clon frío y declara con honestidad lo que no hace. Con una semana más, atacaría primero la recuperación de sinónimos y consultas en inglés con un índice semántico reproducible, y cerraría la brecha de ofuscación con guiones en el filtro de entrada. Lo que no cambiaría es la decisión de fallar a la vista y rechazar sin respaldo antes que entregar una cifra LMR inventada. Quedo abierto a preguntas sobre cualquier decisión: las 6 decisiones están en `docs/decisiones.md` con alternativas y costo.

## Diapositivas

| N | Sección | Qué muestra |
|---|---------|-------------|
| 1 | Problema | El costo hoy: 45 consultas por semana y 20 minutos cada una |
| 2 | Arquitectura | Dos contenedores Docker y las cuatro capas de la cadena |
| 3 | Arquitectura | Las 6 decisiones de arquitectura y el costo de cada una |
| 4 | Riesgos | Los dos riesgos altos (R-01, R-06) y las 5 limitaciones |
| 5 | Demo | Siete pasos en vivo en la terminal y respaldo |
| 6 | Cierre | Qué sigue con una semana más y preguntas |
