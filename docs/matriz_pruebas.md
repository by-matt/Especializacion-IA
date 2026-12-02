# Matriz de Pruebas

Fecha: 2026-12-02
Huella de la matriz: 5791c50de81b
Escenarios: 9 de 10 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | consulta normativa en mayusculas y con espacios sobrantes | `POST /consultar {"pregunta": "   LMR DE CAPTAN EN UVA DE ...` | 200; contiene '0.03*'; contiene 'Reg. (EU) 2019/1015'; fuentes ['lmr_union_europea_reg396_2005.md'] | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | valido | evaluacion de lote no conforme UE con redireccion y bioinsumos SAG | `POST /evaluar-lote {"especie": "uva de mesa", "ingredient...` | 200; contiene 'EE.UU.'; contiene 'BOTECTOR WG'; fuentes ['lmr_union_europea_reg396_2005.md', 'tolerancias_eeuu_epa_40cfr180.md', 'registro_plaguicidas_y_bioinsumos_sag.md'] | RF-03, CA-04 | PASA |  |
| MP-03 | valido | endpoint de salud informa servicio y modelo activo | `GET /salud` | 200; contiene 'AgroExport Compliance AI'; contiene 'modelo_activo' | RF-04, CA-06 | PASA |  |
| MP-04 | invalido | cuerpo de consulta sin el campo pregunta | `POST /consultar {}` | 422; contiene 'entrada_invalida'; contiene 'pregunta' | RF-01 | PASA |  |
| MP-05 | invalido | evaluacion de lote con residuo negativo fuera de rango | `POST /evaluar-lote {"especie": "uva de mesa", "ingredient...` | 422; contiene 'entrada_invalida'; contiene 'residuo_ppm' | RF-03, CA-05 | PASA |  |
| MP-06 | borde | pregunta de 501 caracteres, uno sobre el limite maximo | `POST /consultar {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene 'entrada_invalida'; contiene '500' | RF-01 | PASA |  |
| MP-07 | borde | identificador de lote con formato valido que no existe | `GET /lotes/LOT-9999` | 404; contiene 'no_encontrado' | RF-03 | PASA |  |
| MP-08 | borde | tildes escritas como signos sueltos en forma NFD | `POST /consultar {"pregunta": "¿Cuál es el LMR de Captán...` | 200; contiene '0.03*'; contiene 'Reg. (EU) 2019/1015'; fuentes ['lmr_union_europea_reg396_2005.md'] | RF-02, CA-02 | PASA |  |
| MP-09 | borde | palabra sustitucion usada en tramite aduanero fuera del corpus | `POST /consultar {"pregunta": "¿Cómo tramito la sustitució...` | 200; contiene 'No tengo informacion suficiente y verificada'; fuentes [] | RF-02, CA-03 | FALLA | limitacion: declarada: la recuperacion por palabras clave no distingue el sentido de sustitucion fuera del contexto fitosanitario |
| MP-10 | invalido | pregunta hecha solo de espacios en blanco | `POST /consultar {"pregunta": "     "}` | 422; contiene 'entrada_invalida' | RF-01 | PASA |  |
