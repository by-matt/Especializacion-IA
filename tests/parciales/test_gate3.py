"""Pruebas de rubrica_gate3.py y verificar_gate3.py.

No ejecutan ninguna fuente: prueban las funciones puras con resultados
inventados.
"""

from pathlib import Path

import pytest

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos():
    return {nombre: (5, 5) for nombre in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_el_umbral_es_la_exigencia_del_programa():
    assert r.UMBRAL == 60


def test_toda_fuente_de_la_rubrica_tiene_comando_y_viceversa():
    citadas = {f for c in r.CRITERIOS for f in c["fuentes"]}
    citadas |= {f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]}
    assert citadas == set(g.FUENTES)


def test_cada_comando_apunta_a_un_archivo_que_existe():
    for orden, _ in g.FUENTES.values():
        archivos = [a for a in orden[1:] if a.endswith(".py")]
        for archivo in archivos:
            assert Path(archivo).is_file(), archivo


def test_todo_perfecto_da_cien():
    filas = g.puntuar(perfectos())
    assert sum(p for _, p, _ in filas) == pytest.approx(100)


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {
        f: v
        for f, v in perfectos().items()
        if f not in ("readme", "transferencia")
    }
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    # lo que solo confirma el evaluador no lo decide ningun programa
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_sin_docker_el_resultado_es_provisional():
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"
    assert g.decidir(100.0, [], [])[0] == "APRUEBA"
    assert g.decidir(59.9, [], [])[0] == "NO APRUEBA"


def test_la_nota_usa_la_escala_con_sesenta_por_ciento():
    assert g.nota(60) == pytest.approx(4.0)
    assert g.nota(80) == pytest.approx(5.5)
    assert g.nota(100) == pytest.approx(7.0)
    assert g.nota(0) == pytest.approx(1.0)


def test_leer_cifras_entiende_cada_forma_de_salida():
    assert g.leer_cifras("\n8 de 9 comprobaciones cumplidas\n", 1) == (8, 9)
    assert g.leer_cifras("5 de 5 comprobaciones cumplidas", 1) == (5, 6)
    assert g.leer_cifras("12 passed, 2 failed in 0.1s", 1, True) == (12, 14)
    assert g.leer_cifras("sin cuenta", 0) == (1, 1)
    assert g.leer_cifras("sin cuenta", 3) == (0, 1)


def test_primera_causa_junta_las_lineas_sangradas():
    salida = "PASA  A -> ok\nFALLA B cifras -> dice 1\n      y hay 2\nfin"
    assert g.primera_causa(salida, 1) == "B cifras -> dice 1 y hay 2"
