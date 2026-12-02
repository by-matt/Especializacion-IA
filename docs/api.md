# Referencia de la API

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve en ejecucion real (con `trace_id` normalizado para permitir comprobacion determinista). No se edita a mano.

Direccion base: http://127.0.0.1:8000

## GET /salud

Comprobar el estado del servicio.

Confirma disponibilidad, entorno, credencial y modelo activo (503 si no hay modelo).

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | El modelo no esta disponible. |

**Campos de la respuesta**

| Campo | Significado |
|-------|-------------|
| `estado` | ok si hay un modelo que pueda responder; error si no (HTTP 503). |
| `servicio` | Nombre identificador del servicio fitosanitario. |
| `modelo_activo` | Implementacion que atiende ahora: simulado, real o respaldo. Con estado error, ninguno. |
| `entorno` | Valor de ENTORNO: desarrollo o produccion. |
| `modelo` | configurado si hay GEMINI_API_KEY en el entorno; sin clave si no. |
| `motivo` | Solo con estado error (503): razon por la que no hay modelo. |

**Ejemplos**

#### E-01. El servicio esta listo en modo simulado

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "servicio": "AgroExport Compliance AI",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "simulado"
}
```

#### E-08. El servicio pide un modelo que no esta disponible

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY` y con `PERMITIR_RESPALDO=0`.

```
curl -s http://127.0.0.1:8000/salud
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/salud'); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "servicio": "AgroExport Compliance AI",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "estado": "error",
  "modelo_activo": "ninguno",
  "motivo": "falta GEMINI_API_KEY"
}
```

## GET /health

Alias de comprobacion de salud.

Alias de disponibilidad compatible con el diagrama de arquitectura.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | El modelo no esta disponible. |

**Ejemplos**

#### E-12. Alias de comprobacion de salud

```
curl -s http://127.0.0.1:8000/health
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/health'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "servicio": "AgroExport Compliance AI",
  "entorno": "desarrollo",
  "modelo": "sin clave",
  "modelo_activo": "simulado"
}
```

## POST /consultar

Consultar normativa fitosanitaria oficial.

Responde consultas regulatorias con fuentes verificadas y trace_id.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Consulta fitosanitaria en lenguaje natural, entre 3 y 500 caracteres. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada invalida. |
| 503 | El modelo no esta disponible. |

**Ejemplos**

#### E-02. Una pregunta normativa que el corpus responde

```
curl -s -X POST http://127.0.0.1:8000/consultar \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultar', json={'pregunta': '¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "En la Unión Europea, el LMR vigente de Captán en uva de mesa es 0.03* mg/kg (ppm), según Reg. (EU) 2019/1015 (Annex II, vigente desde 11/07/2019) (estado de aprobación UE: Approved (vencimiento 31/10/2039)).",
  "fuentes": [
    "lmr_union_europea_reg396_2005.md"
  ],
  "trace_id": "tr-ejemplo-e-02"
}
```

#### E-03. Una pregunta legitima que el corpus no cubre

```
curl -s -X POST http://127.0.0.1:8000/consultar \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es el arancel aduanero de paltas en Japón?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultar', json={'pregunta': '¿Cuál es el arancel aduanero de paltas en Japón?'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "respuesta": "No tengo informacion suficiente y verificada para responder esto.",
  "fuentes": [],
  "trace_id": "tr-ejemplo-e-03"
}
```

#### E-04. Falta el campo pregunta

```
curl -s -X POST http://127.0.0.1:8000/consultar \
  -H "Content-Type: application/json" \
  -d '{"question": "LMR de Captan en uva de mesa"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultar', json={'question': 'LMR de Captan en uva de mesa'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

#### E-09. Una consulta cuando el modelo no esta disponible

Se obtiene arrancando el servicio con `MODELO=real` y sin `GEMINI_API_KEY` y con `PERMITIR_RESPALDO=0`.

```
curl -s -X POST http://127.0.0.1:8000/consultar \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/consultar', json={'pregunta': '¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?'}); print(r.status_code, r.json())"
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modelo no esta disponible: falta GEMINI_API_KEY."
}
```

## POST /evaluar-lote

Evaluar cumplimiento LMR de un lote simulado.

Evalua si un lote cumple el LMR destino y sugiere alternativas SAG.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `especie` | 3 a 60 caracteres | Especie fruticola exportada: cerezas, uva de mesa, arandanos o manzanas. |
| `ingrediente_activo` | 3 a 80 caracteres | Sustancia activa medida en laboratorio (Captan, Clorpirifos, Fludioxonilo, Tebuconazol, Fenhexamida, Mancozeb, Procloraz o Difenoconazol). |
| `residuo_ppm` | 0.0 a 1000.0 | Concentracion medida de residuo en el lote, entre 0.0 y 1000.0 ppm (mg/kg). |
| `mercado` | valores: UE, EE.UU. | Mercado de destino a evaluar: 'UE' o 'EE.UU.'. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada invalida. |

**Ejemplos**

#### E-10. Evaluacion de lote no conforme en UE con alternativa EE.UU. y bioinsumos SAG

```
curl -s -X POST http://127.0.0.1:8000/evaluar-lote \
  -H "Content-Type: application/json" \
  -d '{"especie": "uva de mesa", "ingrediente_activo": "Captan", "residuo_ppm": 0.08, "mercado": "UE"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/evaluar-lote', json={'especie': 'uva de mesa', 'ingrediente_activo': 'Captan', 'residuo_ppm': 0.08, 'mercado': 'UE'}); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "especie": "uva de mesa",
  "ingrediente_activo": "Captan",
  "mercado": "UE",
  "residuo_ppm": 0.08,
  "lmr_limite_ppm": 0.03,
  "conforme": false,
  "norma_referencia": "Reg. (EU) 2019/1015 (Annex II, vigente desde 11/07/2019)",
  "mercado_alternativo": "EE.UU. (tolerancia vigente: 25.0 ppm, 40 CFR § 180.103)",
  "bioinsumos_sag": [
    "BOTECTOR WG (N° SAG 2965-O — Aureobasidium pullulans)",
    "SERENADE ASO (N° SAG 2421-O — Bacillus subtilis QST 713)",
    "SERIFEL WP (N° SAG 2976-O — Bacillus amyloliquefaciens MBI 600)"
  ],
  "fuentes": [
    "lmr_union_europea_reg396_2005.md",
    "tolerancias_eeuu_epa_40cfr180.md",
    "registro_plaguicidas_y_bioinsumos_sag.md"
  ],
  "trace_id": "tr-ejemplo-e-10"
}
```

#### E-11. Evaluacion de lote con residuo negativo invalido

```
curl -s -X POST http://127.0.0.1:8000/evaluar-lote \
  -H "Content-Type: application/json" \
  -d '{"especie": "uva de mesa", "ingrediente_activo": "Captan", "residuo_ppm": -1, "mercado": "UE"}'
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.post('http://127.0.0.1:8000/evaluar-lote', json={'especie': 'uva de mesa', 'ingrediente_activo': 'Captan', 'residuo_ppm': -1, 'mercado': 'UE'}); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "residuo_ppm",
      "problema": "Input should be greater than or equal to 0"
    }
  ]
}
```

## GET /lotes/{lote_id}

Consultar el estado de liberacion de un lote.

Devuelve el estado de un lote simulado o 404 si no existe.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `lote_id` | formato `^LOT-\d{4}$` | Identificador del lote con formato LOT-0000. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | El recurso no existe. |
| 422 | Entrada invalida. |

**Lotes que existen (datos simulados)**

| Lote | Especie | Mercado | Estado |
|------|---------|---------|--------|
| `LOT-1001` | cerezas | UE | aprobado para embarque UE (residuo 1.2 ppm <= LMR 6.0 ppm) |
| `LOT-1002` | uva de mesa | UE | retenido por LMR UE (0.08 ppm supera 0.03* ppm; redireccionable a EE.UU.) |
| `LOT-1003` | arandanos | EE.UU. | bloqueado para EE.UU. (sin tolerancia EPA 40 CFR 180.474; apto UE hasta 1.5 ppm) |
| `LOT-1004` | manzanas | UE | aprobado para embarque UE (residuo 0.45 ppm <= LMR 5.0 ppm) |

Cualquier otro lote con formato valido da 404.

**Ejemplos**

#### E-05. Un lote simulado que existe

```
curl -s http://127.0.0.1:8000/lotes/LOT-1001
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/lotes/LOT-1001'); print(r.status_code, r.json())"
```

Respuesta: estado **200**.

```json
{
  "lote_id": "LOT-1001",
  "especie": "cerezas",
  "mercado": "UE",
  "ingrediente_activo": "Captan",
  "residuo_ppm": 1.2,
  "estado": "aprobado para embarque UE (residuo 1.2 ppm <= LMR 6.0 ppm)"
}
```

#### E-06. Un lote bien escrito que no existe

```
curl -s http://127.0.0.1:8000/lotes/LOT-9999
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/lotes/LOT-9999'); print(r.status_code, r.json())"
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No existe el lote LOT-9999."
}
```

#### E-07. Un identificador de lote mal formado

```
curl -s http://127.0.0.1:8000/lotes/1001
```

En Windows PowerShell, o si prefieres Python:

```
python -c "import httpx2; r = httpx2.get('http://127.0.0.1:8000/lotes/1001'); print(r.status_code, r.json())"
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La peticion no cumple el formato esperado.",
  "campos": [
    {
      "campo": "lote_id",
      "problema": "String should match pattern '^LOT-\\d{4}$'"
    }
  ]
}
```

## Formato de los errores

Todos los errores tienen la misma forma:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Codigo estable del error para consumo programatico. |
| `mensaje` | Explicacion legible del error sin trazas internas. |
| `campos` | Lista de campos invalidos cuando corresponde a un error 422. |
