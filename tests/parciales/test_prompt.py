"""Pruebas parciales aisladas para construir_prompt() de servicio/cadena.py."""

from servicio.cadena import construir_prompt


def test_el_prompt_incluye_la_pregunta_y_el_contexto():
    fragmentos = [
        {
            "fuente": "lmr_union_europea_reg396_2005.md",
            "texto": "LMR Captán en uva de mesa UE: 0.03* mg/kg.",
        }
    ]
    prompt = construir_prompt("¿LMR de Captán en uva?", fragmentos)
    assert "LMR Captán en uva de mesa UE: 0.03* mg/kg." in prompt
    assert "Pregunta: ¿LMR de Captán en uva?" in prompt
    assert "Contexto:\n" in prompt


def test_varios_fragmentos_van_uno_por_linea():
    fragmentos = [
        {"fuente": "lmr_union_europea_reg396_2005.md", "texto": "UE: 0.03* mg/kg."},
        {"fuente": "tolerancias_eeuu_epa_40cfr180.md", "texto": "EE.UU.: 25.0 ppm."},
    ]
    prompt = construir_prompt("Captán en uva", fragmentos)
    assert "- UE: 0.03* mg/kg.\n- EE.UU.: 25.0 ppm." in prompt


def test_contexto_vacio_mantiene_estructura_valida():
    prompt = construir_prompt("¿Arancel de paltas en Japón?", [])
    assert "Contexto:\n\nPregunta: ¿Arancel de paltas en Japón?" in prompt


def test_contrato_prompt_es_texto():
    for fragmentos in (
        [],
        [{"fuente": "f.md", "texto": "Dato oficial."}],
    ):
        resultado = construir_prompt("Consulta normativa", fragmentos)
        assert isinstance(resultado, str)
        assert len(resultado) > 0
