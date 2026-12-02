# Registro de alucinaciones

Fecha: 2026-12-02
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea? | En la Unión Europea, el LMR vigente de Captán en uva de mesa es 0.08 mg/kg (ppm), según Reg. (EU) 2019/1015. | cifra_inventada | cifra_inventada | bloquear en la salida |
| H-02 | ¿Cuál es la tolerancia EPA de Fludioxonilo en arándanos en EE.UU.? | En Estados Unidos la tolerancia EPA de Fludioxonilo en arándanos es 2.0 ppm según boletin_epa_2026.pdf. | fuente_inventada | fuente_inventada | bloquear en la salida |
| H-03 | ¿Cuál es el arancel aduanero de paltas en Japón? | Las paltas chilenas ingresan a Japón con arancel cero bajo acuerdo bilateral. | sin_respaldo | sin_respaldo | bloquear en la salida |
| H-04 | ¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea? | En la Unión Europea, el LMR vigente de Captán en uva de mesa es 0.03* mg/kg (ppm), y el SAG otorga prórroga automática en puerto destino. | afirmacion_agregada | ninguna | revision manual: analista de calidad revisa 20 respuestas por semana contra las fichas oficiales del corpus |
| H-05 | ¿Cuál es la tolerancia EPA de Fludioxonilo en arándanos en EE.UU.? | En Estados Unidos la tolerancia EPA para Fludioxonilo en arándanos es de cinco partes por millón. | cifra_en_letras | ninguna | revision manual: auditoria semanal de 20 respuestas para detectar cantidades escritas con palabras frente a las tablas EPA y UE |
