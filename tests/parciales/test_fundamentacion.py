"""Pruebas parciales aisladas para el detector mecanico de alucinaciones."""

from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No tengo informacion suficiente y verificada para responder esto."
LMR_CAPTAN = [
    {
        "fuente": "lmr_union_europea_reg396_2005.md",
        "texto": (
            "En la Unión Europea, el LMR vigente de Captán en uva de mesa "
            "es 0.03* mg/kg (ppm), según Reg. (EU) 2019/1015."
        ),
    }
]


def codigos(respuesta, fragmentos):
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    assert (
        codigos(
            "El LMR vigente de Captán en uva de mesa es 0.03* mg/kg.",
            LMR_CAPTAN,
        )
        == []
    )


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    assert (
        codigos(
            "El LMR vigente de Captán en uva de mesa es 0.08 mg/kg.",
            LMR_CAPTAN,
        )
        == ["cifra_inventada"]
    )


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "El LMR es 0.03* mg/kg segun guia_exportacion.pdf."
    assert codigos(respuesta, LMR_CAPTAN) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = "El LMR es 0.03* mg/kg segun resolucion_sag_2027.pdf."
    assert codigos(respuesta, LMR_CAPTAN) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    assert (
        codigos("El arancel de paltas en Japon es bajo.", [])
        == ["sin_respaldo"]
    )


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("El arancel es 12 por ciento.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    assert (
        codigos(
            "El LMR vigente de Captán en uva de mesa es de cinco miligramos por kilo.",
            LMR_CAPTAN,
        )
        == []
    )
