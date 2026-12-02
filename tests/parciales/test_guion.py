"""Pruebas unitarias para medir_guion.py (Bloque S2)."""

import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (
        m.secciones_y_tiempo,
        m.palabras_por_seccion,
        m.identificadores,
        m.riesgos_mayores,
        m.tecnologias,
        m.diapositivas,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura",
        "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura",
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_identificador_inexistente_falla():
    ok, evidencia = m.identificadores(TEXTO.replace("D-06", "D-07"))
    assert not ok
    assert "D-07" in evidencia


def test_lot_1001_no_se_confunde_con_un_identificador():
    con_lote = TEXTO + "\nEjemplo de lote consultado: LOT-1001.\n"
    assert "T-10" not in m.citados(con_lote)
    ok, evidencia = m.identificadores(con_lote)
    assert ok, evidencia


def test_omitir_un_riesgo_mayor_falla():
    sin_r06 = TEXTO.replace("R-06", "R-02")
    ok, evidencia = m.riesgos_mayores(sin_r06)
    assert not ok
    assert "R-06" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_tecnologia_no_instalada_falla():
    con_redis = TEXTO.replace("FastAPI", "FastAPI y Redis", 1)
    ok, evidencia = m.tecnologias(con_redis)
    assert not ok
    assert "Redis" in evidencia


def test_exceso_de_diapositivas_falla():
    extras = (
        "| 7 | Demo | Paso extra uno |\n"
        "| 8 | Demo | Paso extra dos |\n"
        "| 9 | Cierre | Paso extra tres |\n"
    )
    ok, evidencia = m.diapositivas(TEXTO + extras)
    assert not ok
    assert "9 diapositivas" in evidencia


def test_pendiente_o_secreto_falla():
    ok_p, ev_p = m.pendientes_y_secretos(TEXTO + "\n[COMPLETAR] frase final\n")
    assert not ok_p and "pendiente" in ev_p
    clave = "AIza" + "Z" * 35
    ok_s, ev_s = m.pendientes_y_secretos(TEXTO + f"\nGEMINI_API_KEY={clave}\n")
    assert not ok_s
    assert clave not in ev_s


def test_la_demo_del_guion_coincide_con_el_ensayo():
    ok, evidencia = m.demo_coincide(TEXTO)
    assert ok, evidencia


def test_un_paso_con_otro_titulo_falla():
    cambiado = TEXTO.replace("- PASO-3 El estado de un lote", "- PASO-3 Un lote")
    ok, evidencia = m.demo_coincide(cambiado)
    assert not ok
    assert "PASO-3" in evidencia


def test_un_paso_de_menos_falla():
    sin_paso = TEXTO.replace("- PASO-7 Una falla honesta sin modelo\n", "")
    ok, evidencia = m.demo_coincide(sin_paso)
    assert not ok
    assert "6 pasos" in evidencia


def test_un_guion_sin_pasos_falla():
    sin_ids = re.sub(r"^- PASO-\d+ ", "- ", TEXTO, flags=re.M)
    ok, evidencia = m.demo_coincide(sin_ids)
    assert not ok
    assert "PASO-n" in evidencia


def test_mayusculas_y_tildes_no_cuentan():
    ok, evidencia = m.demo_coincide(
        TEXTO.replace("Una limitación a la vista", "UNA LIMITACION A LA VISTA")
    )
    assert ok, evidencia
