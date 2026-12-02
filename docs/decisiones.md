# Decisiones de arquitectura

Cada decisión registra qué se decidió, por qué, qué alternativas se descartaron y qué costo operativo asume el proyecto. `README.md` las resume y enlaza aquí el detalle completo.

## D-01 Recuperación por palabras clave y matriz normativa local, sin embeddings

- **Estado:** vigente
- **Contexto:** El corpus normativo público cubre cinco fichas oficiales concretas (UE Reg. 396/2005, US EPA 40 CFR 180, SAG Chile, *Lobesia botrana* y Ley 21.349) y el servicio HTTP debe dar resultados deterministas y repetibles sin red ni claves en pruebas automatizadas.
- **Decisión:** `servicio/cadena.py` recupera fragmentos oficiales combinando la carga perezosa de `corpus/` con palabras clave normalizadas (sin tildes ni mayúsculas) y la matriz LMR consolidada.
- **Alternativas descartadas:** Búsqueda vectorial por embeddings en el arranque HTTP: exige un modelo de embeddings y red o índices pesados que rompen la repetibilidad sin clave. Búsqueda de texto completo con motor externo: suma infraestructura adicional sin resolver ambigüedad semántica.
- **Costo:** No distingue el sentido de una palabra fuera del contexto fitosanitario ni reconoce sinónimos genéricos ni consultas en otros idiomas. Lo declaran LIM-01 y LIM-02.

## D-02 Modelo simulado por omisión, y falla a la vista

- **Estado:** vigente
- **Contexto:** Las pruebas unitarias, la prueba en frío y las demostraciones no pueden depender de cuotas externas ni claves, pero en operación real un modelo no disponible jamás debe sustituirse en silencio por otro.
- **Decisión:** `MODELO` vale `simulado` por omisión. Al pedir `MODELO=real` sin cliente integrado o sin `GEMINI_API_KEY`, el servicio responde HTTP 503 (`modelo_no_disponible`). El respaldo (`ModeloRespaldo`) solo actúa si se habilita explícitamente con `PERMITIR_RESPALDO=1`, y `/salud` informa qué modelo atiende en `modelo_activo`.
- **Alternativas descartadas:** Caer siempre al simulado de forma automática: oculta caídas del modelo real y entrega respuestas que nadie solicitó. Exigir siempre el modelo real: impide arrancar y probar el repositorio en un entorno limpio sin clave.
- **Costo:** Quien solicita el modelo real sin clave o sin integración completa recibe un error 503 en lugar de una respuesta, y el cliente de Gemini aún no está conectado en `servicio/respaldo.py` (`docs/respaldos.md`).

## D-03 Un contrato en cada borde y errores uniformes

- **Estado:** vigente
- **Contexto:** La entrada HTTP puede llegar mal formada o fuera de rango y un desacuerdo interno entre componentes de la cadena puede provocar errores 500 difíciles de diagnosticar o filtrar datos sensibles.
- **Decisión:** Pydantic valida todas las rutas HTTP, `servicio/contratos.py` valida las fronteras internas (`Fragmento` con `extra="forbid"` y `exigir()`), y `servicio/errores.py` unifica 404, 405, 422, 500 y 503 con `ErrorRespuesta` sin repetir el texto enviado por el usuario.
- **Alternativas descartadas:** Validar únicamente en los endpoints HTTP: un bug en `recuperar` o `generar` propagaría estructuras corruptas hasta fallar más adelante. Dejar mensajes de error por omisión de FastAPI: expondrían `input` en 422 y respuestas heterogéneas.
- **Costo:** Mayor código de validación en cada frontera interna y mensajes técnicos de validación de Pydantic en inglés, como muestra el ejemplo E-04 de `docs/api.md`.

## D-04 Defensa en capas, no solo un prompt

- **Estado:** vigente
- **Contexto:** Confiar la seguridad y la fidelidad factual a una sola instrucción en el prompt es insuficiente frente a inyección directa, fragmentos envenenados, fuga de claves o alucinaciones de cifras LMR.
- **Decisión:** `servicio/cadena.py` aplica cuatro controles sucesivos: filtro léxico de entrada (`servicio/seguridad.py`), descarte de fragmentos sospechosos tras validar contrato, limpieza de instrucciones y claves en la salida, y verificación mecánica de fundamentación (`servicio/fundamentacion.py`). Los logs guardan únicamente `trace_id`, longitudes y conteos, nunca el texto de la pregunta.
- **Alternativas descartadas:** Confiar solo en el prompt del sistema: un modelo vulnerable puede ignorar la instrucción. Aplicar solo un filtro de entrada: una inyección indirecta escondida en un fragmento del corpus atravesaría la primera capa.
- **Costo:** Las reglas léxicas y mecánicas no detectan órdenes ofuscadas con guiones, afirmaciones agregadas sin cifras ni cantidades escritas con palabras. Lo declaran LIM-03, LIM-04 y LIM-05, cubiertos con revisión manual semanal.

## D-05 Dos contenedores desacoplados: API e interfaz

- **Estado:** vigente
- **Contexto:** La interfaz web sirve para operar y demostrar consultas desde navegador, pero no debe tener acceso directo a credenciales del modelo ni al código interno del motor normativo.
- **Decisión:** `compose.yaml` declara dos servicios independientes (`api` e `interfaz`) con Dockerfiles y dependencias propias; `interfaz` solo consume `http://api:8000` por la red interna tras `service_healthy`.
- **Alternativas descartadas:** Empaquetar API e interfaz en un único contenedor: la interfaz heredaría las variables de entorno y la clave del modelo. Servir un HTML estático directo desde la API: no ejercitaría la comunicación entre servicios ni el aislamiento de secretos.
- **Costo:** Dos imágenes Docker que construir y mantener sincronizadas, más el tiempo adicional de arranque secuencial mientras la API alcanza estado saludable.

## D-06 La documentación de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Una referencia de endpoints escrita a mano se desactualiza cada vez que cambia una ruta, un código HTTP o un mensaje de error, induciendo a error a quien integra o hereda el servicio.
- **Decisión:** `docs/api.md` se genera ejecutando peticiones reales en memoria con `generar_api_md.py` a partir del contrato OpenAPI y `ejemplos_api.py`, y `python generar_api_md.py --comprobar` falla si el archivo difiere del comportamiento actual.
- **Alternativas descartadas:** Mantener la documentación de endpoints a mano en Markdown: deriva en silencio respecto al código. Depender únicamente de Swagger `/docs`: no documenta ejemplos ejecutados de errores 503, tabla de lotes simulados ni alternativas PowerShell.
- **Costo:** Cada operación nueva del servicio exige agregar al menos un ejemplo en `ejemplos_api.py`, y las tablas aclaratorias fuera de OpenAPI (`SALUD_CAMPOS`) deben mantenerse junto a los ejemplos.
