"""Interfaz web minima que consume la API de AgroExport Compliance AI."""

import json
import os
import urllib.error
import urllib.request

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

API_URL = os.environ.get("API_URL", "http://api:8000")

app = FastAPI(title="Interfaz AgroExport Compliance AI")

PAGINA = """<!doctype html>
<meta charset="utf-8">
<title>AgroExport Compliance AI</title>
<h1>AgroExport Compliance AI</h1>
<p>Consulta normativa fitosanitaria oficial (UE Reg. 396/2005, US EPA 40 CFR 180 y SAG Chile).</p>
<input id="q" size="60" placeholder="Ej: ¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?">
<button onclick="preguntar()">Preguntar</button>
<pre id="r"></pre>
<script>
async function preguntar() {
  const q = encodeURIComponent(document.getElementById("q").value);
  const r = await fetch("/preguntar?texto=" + q);
  document.getElementById("r").textContent = JSON.stringify(await r.json(), null, 2);
}
</script>"""


@app.get("/", response_class=HTMLResponse)
def inicio():
    return PAGINA


@app.get("/salud")
def salud():
    return {"estado": "ok", "api": API_URL}


@app.get("/preguntar")
def preguntar(texto: str):
    datos = json.dumps({"pregunta": texto}).encode("utf-8")
    peticion = urllib.request.Request(
        API_URL + "/consultar",
        data=datos,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(peticion, timeout=5) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return JSONResponse(json.loads(e.read()), status_code=e.code)
    except OSError:
        return JSONResponse(
            {
                "codigo": "api_no_disponible",
                "mensaje": "No se pudo contactar a la API.",
            },
            status_code=502,
        )
