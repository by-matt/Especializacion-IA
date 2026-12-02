# Revisión del alcance

Revisor: Byron Calderón González (autorrevisión)
Fecha: 2026-12-02

- Hallazgo 1 (criterio 4): En el primer borrador, CA-03 no especificaba el mensaje exacto de denegación ni exigía que la lista de fuentes regresara vacía ante preguntas fuera de corpus o intentos de inyección.
  Decisión: aceptado. Cambio: CA-03 exige ahora explícitamente la frase "No tengo informacion suficiente y verificada para responder esto." y "fuentes" vacía ([]).
- Hallazgo 2 (criterio 5): H5 concentra en 6 h las pruebas de rendimiento, logs sin PII, citas, documentación y ensayo de defensa dentro de un mismo bloque.
  Decisión: rechazado. Motivo: H5 representa exactamente la reserva del 30 % del presupuesto y se verifica de forma independiente mediante tres criterios automatizables (CA-07, CA-08 y CA-09).
- Hallazgo 3 (criterio 2): RF-05 (supervisión humana con LangGraph antes de liberar cambios críticos) ya cuenta con prototipo del Módulo 2 y podría pasar al MVP si H1 o H3 toman menos tiempo del estimado.
  Decisión: aplazado. Se reevaluará al completar H4 si quedan al menos 2 horas disponibles antes de iniciar H5, sin consumir el margen de imprevistos.

Acierto: Los criterios CA-01 a CA-09 usan valores normativos reales verificados en fuentes públicas (Captán 0,03 ppm en UE frente a 25,0 ppm en EE.UU. y bioinsumos registrados en el SAG) y conservan exactamente las cifras definidas en los RNF de la sección 2.
