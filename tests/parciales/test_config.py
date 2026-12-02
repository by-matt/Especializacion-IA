"""Pruebas parciales aisladas para servicio/config.py usando monkeypatch."""

import pytest

from servicio import config


def test_entorno_por_omision_es_desarrollo(monkeypatch):
    monkeypatch.delenv("ENTORNO", raising=False)
    assert config.entorno() == "desarrollo"


def test_entorno_toma_el_valor_de_la_variable(monkeypatch):
    monkeypatch.setenv("ENTORNO", "produccion")
    assert config.entorno() == "produccion"


def test_sin_clave_el_modelo_no_esta_configurado(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert config.modelo_configurado() is False


def test_con_clave_el_modelo_esta_configurado(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert config.modelo_configurado() is True


def test_clave_vacia_cuenta_como_ausente(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    assert config.modelo_configurado() is False


def test_sin_clave_pedirla_falla_nombrando_la_variable(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(config.ConfiguracionIncompleta) as error:
        config.clave_modelo()
    assert "GEMINI_API_KEY" in str(error.value)


def test_modelo_pedido_y_respaldo_por_omision(monkeypatch):
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    assert config.modelo_pedido() == "simulado"
    assert config.respaldo_permitido() is False
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert config.modelo_pedido() == "real"
    assert config.respaldo_permitido() is True


def test_contrato_la_clave_es_un_texto_y_no_se_filtra_al_error(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-de-prueba")
    assert isinstance(config.clave_modelo(), str)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(config.ConfiguracionIncompleta) as error:
        config.clave_modelo()
    assert "clave-de-prueba" not in str(error.value)
