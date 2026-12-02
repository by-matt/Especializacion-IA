"""Pruebas de ensayo_demo.py: sin arrancar servicios ni usar la red."""

import json

import ensayo_demo as e


def paso(id_):
    return next(p for p in e.PASOS if p["id"] == id_)


def test_hay_siete_pasos_con_identificadores_en_orden():
    assert [p["id"] for p in e.PASOS] == [f"PASO-{i}" for i in range(1, 8)]


def test_cada_paso_tiene_lo_que_dices_y_lo_que_debe_verse():
    for p in e.PASOS:
        assert p["dices"].strip()
        assert p["contiene"]
        assert p["servidor"] in e.PUERTOS


def test_solo_el_ultimo_paso_usa_el_servicio_sin_modelo():
    sin_modelo = [p["id"] for p in e.PASOS if p["servidor"] == "sin_modelo"]
    assert sin_modelo == ["PASO-7"]


def test_un_paso_con_la_respuesta_esperada_pasa():
    p = paso("PASO-4")
    ok, _ = e.evaluar(p, 404, '{"codigo":"no_encontrado","mensaje":"x"}', 0.1)
    assert ok


def test_un_estado_distinto_falla():
    p = paso("PASO-4")
    ok, evidencia = e.evaluar(p, 200, '{"codigo":"no_encontrado"}', 0.1)
    assert not ok
    assert "404" in evidencia


def test_un_texto_ausente_falla():
    p = paso("PASO-3")
    ok, evidencia = e.evaluar(p, 200, '{"estado":"retenido"}', 0.1)
    assert not ok
    assert "aprobado para embarque UE" in evidencia


def test_una_respuesta_lenta_falla():
    p = paso("PASO-1")
    ok, evidencia = e.evaluar(p, 200, '{"modelo_activo":"simulado"}', 2.5)
    assert not ok
    assert "tope" in evidencia


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_el_tiempo_cuenta_el_teclado():
    _, evidencia = e.tiempo(habla=0, servicio=0.0)
    assert f"{len(e.PASOS) * e.SEGUNDOS_POR_PASO} s de teclado" in evidencia


def test_la_huella_cambia_si_cambia_una_respuesta():
    a = [[200, "uno"], [404, "dos"]]
    b = [[200, "uno"], [404, "tres"]]
    assert e.huella(a) != e.huella(b)
    assert e.huella(a) == e.huella([list(x) for x in a])


def test_el_trace_id_se_normaliza_para_que_el_respaldo_sea_estable():
    texto = json.dumps({"respuesta": "x", "trace_id": "tr-1a2b3c"})
    normal = json.loads(e.normalizar_respuesta(paso("PASO-2"), texto))
    assert normal["trace_id"] == "tr-demo-paso-2"


def test_el_respaldo_tiene_una_seccion_por_paso():
    registros = [[p["estado"], "{}"] for p in e.PASOS]
    texto = e.documento(registros)
    for p in e.PASOS:
        assert f"## {p['id']} {p['titulo']}" in texto
    assert f"Huella del respaldo: {e.huella(registros)}" in texto
