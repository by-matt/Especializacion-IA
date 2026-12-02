"""Suite pytest desde dentro para AgroExport Compliance AI."""

import logging

import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio import logica
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:120]}"
    )


def test_error_500_oculta_detalle_interno(monkeypatch):
    def falla(_pregunta):
        raise RuntimeError("detalle_interno_no_exponer")

    monkeypatch.setattr(logica, "responder", falla)
    r = cliente.post(
        "/consultar",
        json={"pregunta": "¿Cuál es el LMR de Captán en cerezas para UE?"},
    )
    assert r.status_code == 500
    datos = r.json()
    assert datos["codigo"] == "error_interno"
    assert datos["mensaje"] == "Ocurrio un error inesperado."
    assert "detalle_interno_no_exponer" not in r.text


def test_privacidad_logs_y_422_sin_pii(caplog):
    correo = "qa.prueba@exportadora.cl"
    with caplog.at_level(logging.INFO, logger="servicio.auditoria"):
        r_ok = cliente.post(
            "/consultar",
            json={
                "pregunta": f"Consulta de {correo}: LMR de Captán en uva de mesa para UE?"
            },
        )
    assert r_ok.status_code == 200
    assert caplog.records
    for registro in caplog.records:
        assert correo not in registro.getMessage()
        assert "trace_id" in registro.getMessage()
        assert "pregunta_len" in registro.getMessage()

    r_err = cliente.post("/consultar", json={"pregunta": "a" * 501 + correo})
    assert r_err.status_code == 422
    assert correo not in r_err.text
