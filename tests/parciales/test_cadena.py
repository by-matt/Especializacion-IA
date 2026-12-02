"""Pruebas de par (nivel 2) y de cadena completa (nivel 3) con dobles."""

from servicio.cadena import SIN_INFORMACION, construir_prompt, ejecutar, recuperar


class ModeloEspia:
    """Guarda cada prompt recibido y devuelve una respuesta fija."""

    def __init__(self):
        self.prompts = []

    def generar(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return "respuesta fija"


def test_recuperar_y_construir_prompt_se_entienden():
    pregunta = "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"
    prompt = construir_prompt(pregunta, recuperar(pregunta))
    assert "0.03*" in prompt
    assert "Reg. (EU) 2019/1015" in prompt


def test_el_modelo_recibe_el_contexto_recuperado():
    espia = ModeloEspia()
    ejecutar("¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?", modelo=espia)
    assert len(espia.prompts) == 1
    assert "0.03*" in espia.prompts[0]
    assert "Reg. (EU) 2019/1015" in espia.prompts[0]


def test_cadena_completa_con_el_modelo_simulado():
    texto, fuentes = ejecutar(
        "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"
    )
    assert "0.03*" in texto
    assert "Reg. (EU) 2019/1015" in texto
    assert fuentes == ["lmr_union_europea_reg396_2005.md"]


def test_una_pregunta_compuesta_recibe_las_dos_respuestas():
    texto, fuentes = ejecutar(
        "¿Cuál es el LMR de Captán en uva de mesa en la UE y EE.UU.?"
    )
    assert "0.03*" in texto
    assert "25.0 ppm" in texto
    assert fuentes == [
        "lmr_union_europea_reg396_2005.md",
        "tolerancias_eeuu_epa_40cfr180.md",
    ]


def test_cadena_fuera_de_corpus_responde_sin_informacion():
    texto, fuentes = ejecutar("¿Cuál es el arancel aduanero de paltas en Japón?")
    assert texto == SIN_INFORMACION
    assert fuentes == []
