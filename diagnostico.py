"""Ejecuta la cadena paso a paso mostrando la forma de cada salida intermedia."""

import sys

from servicio import cadena


def forma(valor):
    if isinstance(valor, list):
        claves = sorted({k for e in valor if isinstance(e, dict) for k in e})
        return f"lista de {len(valor)} elemento(s), claves {claves}"
    return f"{type(valor).__name__}: {str(valor)[:60]!r}"


def paso(nombre, funcion, *args):
    try:
        resultado = funcion(*args)
    except Exception as error:
        print(f"FALLA {nombre} -> {type(error).__name__}: {error}")
        raise SystemExit(1)
    print(f"ok {nombre} -> {forma(resultado)}")
    return resultado


def main(pregunta: str):
    modelo = cadena.ModeloSimulado()
    fragmentos = paso("recuperar", cadena.recuperar, pregunta)
    prompt = paso(
        "construir_prompt",
        cadena.construir_prompt,
        pregunta,
        fragmentos,
    )
    texto = paso("generar", modelo.generar, prompt)
    paso("empaquetar", cadena.empaquetar, texto, fragmentos)


if __name__ == "__main__":
    consulta = (
        " ".join(sys.argv[1:])
        or "¿Cuál es el LMR de Captán en uva de mesa para la Unión Europea?"
    )
    main(consulta)
