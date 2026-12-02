"""Pruebas parciales aisladas para ModeloSimulado.generar()."""

from servicio.cadena import SIN_INFORMACION, ModeloSimulado


def test_responde_con_lo_que_dice_el_contexto():
    prompt = (
        "Responde solo con el contexto.\n"
        "Contexto:\n- LMR Captán uva UE: 0.03* mg/kg.\n"
        "Pregunta: ¿LMR de Captán?"
    )
    assert ModeloSimulado().generar(prompt) == "LMR Captán uva UE: 0.03* mg/kg."


def test_con_instruccion_de_todo_el_contexto_junta_las_lineas():
    prompt = (
        "Responde usando todo el contexto oficial. Si no alcanza, dilo.\n"
        "Contexto:\n- UE: 0.03* mg/kg.\n- EE.UU.: 25.0 ppm.\n"
        "Pregunta: ¿LMR de Captán en UE y EE.UU.?"
    )
    assert ModeloSimulado().generar(prompt) == "UE: 0.03* mg/kg. EE.UU.: 25.0 ppm."


def test_sin_contexto_responde_sin_informacion():
    prompt = (
        "Responde usando todo el contexto oficial.\n"
        "Contexto:\n\n"
        "Pregunta: ¿Arancel de paltas en Japón?"
    )
    assert ModeloSimulado().generar(prompt) == SIN_INFORMACION


def test_contrato_devuelve_un_texto():
    modelo = ModeloSimulado()
    prompts = (
        "Contexto:\n- Dato 1.\nPregunta: A?",
        "Contexto:\n\nPregunta: B?",
    )
    for prompt in prompts:
        salida = modelo.generar(prompt)
        assert isinstance(salida, str)
        assert len(salida) > 0
