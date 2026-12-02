"""Pruebas de guardias de contrato en frontera (servicio/contratos.py)."""

import pytest

from servicio import cadena
from servicio.contratos import ContratoIncumplido, Fragmento, exigir


class ModeloQueDevuelveUnObjeto:
    def generar(self, prompt: str):
        return {"respuesta": "0.03* mg/kg"}


def test_un_fragmento_correcto_cumple_el_contrato():
    fragmentos = [
        {"fuente": "lmr_union_europea_reg396_2005.md", "texto": "0.03* mg/kg"}
    ]
    exigir(list[Fragmento], fragmentos, "recuperar")


def test_un_campo_con_otro_nombre_nombra_al_componente():
    fragmentos = [
        {"fuente": "lmr_union_europea_reg396_2005.md", "contenido": "0.03* mg/kg"}
    ]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    mensaje = str(error.value)
    assert mensaje.startswith("recuperar no cumple su contrato")
    assert "0.texto: Field required" in mensaje
    assert "0.contenido: Extra inputs are not permitted" in mensaje


def test_el_mensaje_no_incluye_el_contenido_recibido():
    fragmentos = [{"fuente": "doc.md", "contenido": "SECRETO_CONFIDENCIAL"}]
    with pytest.raises(ContratoIncumplido) as error:
        exigir(list[Fragmento], fragmentos, "recuperar")
    assert "SECRETO_CONFIDENCIAL" not in str(error.value)


def test_la_cadena_rechaza_un_recuperador_con_otro_contrato(monkeypatch):
    monkeypatch.setattr(cadena, "recuperar", lambda pregunta: [{"contenido": "x"}])
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("¿LMR de Captán en uva de mesa UE?")
    assert "recuperar" in str(error.value)


def test_la_cadena_rechaza_un_modelo_que_devuelve_un_objeto():
    modelo = ModeloQueDevuelveUnObjeto()
    with pytest.raises(ContratoIncumplido) as error:
        cadena.ejecutar("¿LMR de Captán en uva de mesa UE?", modelo=modelo)
    assert "generar" in str(error.value)
