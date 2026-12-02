"""Pruebas parciales aisladas para empaquetar() de servicio/cadena.py."""

from servicio.cadena import empaquetar


def test_devuelve_texto_y_fuentes_en_orden():
    fragmentos = [
        {"fuente": "lmr_union_europea_reg396_2005.md", "texto": "UE: 0.03*"},
        {"fuente": "tolerancias_eeuu_epa_40cfr180.md", "texto": "EPA: 25.0"},
    ]
    texto, fuentes = empaquetar("Dictamen oficial", fragmentos)
    assert texto == "Dictamen oficial"
    assert fuentes == [
        "lmr_union_europea_reg396_2005.md",
        "tolerancias_eeuu_epa_40cfr180.md",
    ]


def test_no_repite_fuentes():
    fragmentos = [
        {"fuente": "registro_plaguicidas_y_bioinsumos_sag.md", "texto": "A"},
        {"fuente": "registro_plaguicidas_y_bioinsumos_sag.md", "texto": "B"},
        {"fuente": "lmr_union_europea_reg396_2005.md", "texto": "C"},
    ]
    _, fuentes = empaquetar("Respuesta", fragmentos)
    assert fuentes == [
        "registro_plaguicidas_y_bioinsumos_sag.md",
        "lmr_union_europea_reg396_2005.md",
    ]


def test_sin_fragmentos_devuelve_lista_vacia():
    texto, fuentes = empaquetar("Sin respaldo", [])
    assert texto == "Sin respaldo"
    assert fuentes == []


def test_contrato_devuelve_pareja_texto_y_lista_de_textos():
    for fragmentos in (
        [],
        [{"fuente": "doc.md", "texto": "x"}],
        [{"fuente": "a.md", "texto": "x"}, {"fuente": "a.md", "texto": "y"}],
    ):
        resultado = empaquetar("Respuesta", fragmentos)
        assert isinstance(resultado, tuple) and len(resultado) == 2
        texto, fuentes = resultado
        assert isinstance(texto, str)
        assert isinstance(fuentes, list)
        assert all(isinstance(f, str) for f in fuentes)
