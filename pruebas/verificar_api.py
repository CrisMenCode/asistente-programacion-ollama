"""Ejecuta casos reproducibles contra una instancia activa del asistente."""

import argparse
import json
from pathlib import Path
import subprocess
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener


def llamar(base: str, ruta: str, carga: dict | None = None) -> tuple[int, dict]:
    cuerpo = json.dumps(carga, ensure_ascii=False).encode("utf-8") if carga is not None else None
    solicitud = Request(base + ruta, data=cuerpo, headers={"Content-Type": "application/json"})
    try:
        with build_opener(ProxyHandler({})).open(solicitud, timeout=125) as respuesta:
            return respuesta.status, json.load(respuesta)
    except HTTPError as error:
        with error:
            return error.code, json.load(error)


def verificar(base: str, solo_desconexion: bool) -> list[dict]:
    casos = []

    def guardar(caso, entrada, estado, resultado, correcto):
        casos.append({"caso": caso, "entrada": entrada, "http": estado,
                      "criterio_automatico": correcto, "resultado": resultado})
        print(f"{caso}  HTTP {estado}  {'OK' if correcto else 'REVISAR'}", flush=True)

    codigo, disponibilidad = llamar(base, "/api/estado")
    esperado = not solo_desconexion
    guardar("Estado de Ollama", None, codigo, disponibilidad, codigo == 200
            and disponibilidad.get("ollama_disponible") == esperado
            and disponibilidad.get("modelo_instalado") == esperado)
    if solo_desconexion:
        carga = {"pregunta": "¿Qué es una lista de Python?"}
        codigo, respuesta = llamar(base, "/api/preguntar", carga)
        guardar("Ollama inaccesible", carga, codigo, respuesta,
                codigo == 503 and "Ollama" in respuesta.get("detail", ""))
        return casos

    codigo, esquema = llamar(base, "/openapi.json")
    rutas = sorted(esquema.get("paths", {}))
    guardar("Contrato OpenAPI", None, codigo, {"rutas": rutas},
            codigo == 200 and rutas == ["/api/estado", "/api/preguntar"])

    for caso, carga in [
        ("Pregunta en blanco", {"pregunta": "   "}),
        ("Pregunta demasiado larga", {"pregunta": "x" * 2001}),
        ("Historial con una respuesta vacía", {"pregunta": "Continúa", "historial": [
            {"pregunta": "¿Qué es Python?", "respuesta": " "},
        ]}),
    ]:
        codigo, respuesta = llamar(base, "/api/preguntar", carga)
        detalle = [{"tipo": error["type"], "campo": error["loc"]} for error in respuesta.get("detail", [])]
        entrada = {"longitud_pregunta": len(carga["pregunta"])} if len(carga["pregunta"]) > 2000 else carga
        guardar(caso, entrada, codigo, detalle, codigo == 422 and bool(detalle))

    conversaciones = [
        ("Explicación de Python", "¿Cuál es la diferencia de mutabilidad entre una lista y una tupla en Python? "
         "Responde en una frase y muestra una asignación que cree cada una, sin modificarlas.",
         ("lista", "tupla", "mutable", "[", "(")),
        ("Diagnóstico de un error", "len(42) causa TypeError en Python. Quiero contar los dígitos de 42. "
         "Explica el motivo en una frase y muestra una expresión que obtenga 2.", ("len", "str")),
        ("Métodos HTTP", "En dos frases, explica cuándo usar GET y cuándo POST si una API REST permite "
         "consultar la lista de libros y registrar un libro nuevo.", ("get", "post", "libro")),
        ("Primer turno", "En Python define una función llamada calcular_total que sume una lista de precios. "
         "Muestra solo tres líneas de código.", ("def calcular_total", "sum")),
        ("Pregunta de seguimiento", "Mantén exactamente el mismo nombre. Modifica la función anterior "
         "para restar un descuento fijo una sola vez, después de sumar todos los precios. "
         "Responde solo con el bloque de Python.", ("def calcular_total", "sum(precios) - descuento")),
    ]
    anterior = None
    for caso, pregunta, palabras in conversaciones:
        carga = {"pregunta": pregunta}
        if caso == "Pregunta de seguimiento" and anterior:
            carga["historial"] = [anterior]
        codigo, respuesta = llamar(base, "/api/preguntar", carga)
        texto = respuesta.get("respuesta", "")
        correcto = (codigo == 200 and all(p in texto.casefold() for p in palabras)
                    and respuesta.get("completa") is True and respuesta.get("duracion_ms", 0) > 0)
        guardar(caso, carga, codigo, respuesta, correcto)
        if caso == "Primer turno" and texto:
            anterior = {"pregunta": pregunta, "respuesta": texto}
    return casos


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8086")
    parser.add_argument("--salida", type=Path, default=Path("evidencias/resultados_api.json"))
    parser.add_argument("--solo-desconexion", action="store_true")
    args = parser.parse_args()
    casos = verificar(args.url.rstrip("/"), args.solo_desconexion)
    procesador = None
    if not args.solo_desconexion:
        try:
            procesador = subprocess.run(["ollama", "ps"], capture_output=True, text=True, check=True,
                                        timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps({"casos": casos, "ollama_ps": procesador},
                                      indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    raise SystemExit(0 if all(caso["criterio_automatico"] for caso in casos) else 1)


if __name__ == "__main__":
    main()
