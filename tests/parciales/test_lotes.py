"""Pruebas parciales aisladas para estado_lote() y evaluar_lote() de servicio/logica.py."""

from servicio.logica import estado_lote, evaluar_lote


def test_lote_existente_devuelve_estado_aprobado():
    lote = estado_lote("LOT-1001")
    assert lote is not None
    assert lote["especie"] == "cerezas"
    assert "aprobado" in lote["estado"]


def test_lote_inexistente_devuelve_none():
    assert estado_lote("LOT-9999") is None


def test_no_corrige_identificadores_en_minuscula():
    assert estado_lote("lot-1001") is None


def test_evaluar_lote_no_conforme_ue_sugiere_eeuu_y_bioinsumo_sag():
    dictamen = evaluar_lote("uva de mesa", "Captan", 0.08, "UE")
    assert dictamen["conforme"] is False
    assert dictamen["lmr_limite_ppm"] == 0.03
    assert "EE.UU." in (dictamen["mercado_alternativo"] or "")
    assert any("BOTECTOR WG" in b for b in dictamen["bioinsumos_sag"])


def test_contrato_estado_lote_es_diccionario_o_none():
    claves_esperadas = {
        "lote_id",
        "especie",
        "mercado",
        "ingrediente_activo",
        "residuo_ppm",
        "estado",
    }
    for lote_id in ("LOT-1001", "LOT-1002", "LOT-1003", "LOT-9999"):
        resultado = estado_lote(lote_id)
        assert resultado is None or (
            isinstance(resultado, dict) and set(resultado) == claves_esperadas
        )
