"""Cliente para el servicio HTTP local de Ollama."""

import json
import os
from threading import BoundedSemaphore
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

from .modelos import Consulta, Estado, Respuesta

MODELO = os.getenv("ASISTENTE_MODELO", "llama3.2:latest")
if MODELO not in {"llama3.2:latest", "llama3.2:1b", "llama3.2:3b"}:
    raise ValueError("ASISTENTE_MODELO debe ser una variante local de Llama 3.2.")
PUERTO = int(os.getenv("ASISTENTE_PUERTO_OLLAMA", "11434"))
URL = f"http://127.0.0.1:{PUERTO}"
CUPO = BoundedSemaphore(1)
PROMPT = (
    "Eres un tutor de programación para aprendices principiantes de ADSO. "
    "Responde en español y respeta el formato y la extensión solicitados. Si no se indicó "
    "extensión, usa hasta cuatro frases y solo un ejemplo mínimo cuando aporte valor. "
    "Pon el código en un bloque Markdown con nombre del lenguaje. Antes de responder, "
    "comprueba que el ejemplo resuelva el objetivo y que el resultado indicado concuerde con el código. "
    "Si la intención o la causa no está clara, pide un dato concreto. "
    "Nunca afirmes haber ejecutado código. "
    "En preguntas ajenas a programación y desarrollo, redirige brevemente al propósito del asistente."
)


class ErrorOllama(Exception):
    def __init__(self, estado: int, detalle: str):
        super().__init__(detalle)
        self.estado = estado


def solicitar(ruta: str, datos: dict | None = None, espera: float = 120) -> dict:
    solicitud = Request(
        URL + ruta,
        data=json.dumps(datos, ensure_ascii=False).encode("utf-8") if datos is not None else None,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
    )
    try:
        with build_opener(ProxyHandler({})).open(solicitud, timeout=espera) as respuesta:
            carga = json.load(respuesta)
    except HTTPError as error:
        if datos is not None and error.code == 404:
            raise ErrorOllama(503, f"El modelo no está instalado. Ejecuta ollama pull {MODELO}.") from error
        raise ErrorOllama(502, f"Ollama devolvió HTTP {error.code}.") from error
    except TimeoutError as error:
        raise ErrorOllama(504, "Ollama tardó demasiado. Intenta una pregunta más corta.") from error
    except URLError as error:
        if isinstance(error.reason, TimeoutError):
            raise ErrorOllama(504, "Ollama tardó demasiado. Intenta de nuevo.") from error
        raise ErrorOllama(503, "Ollama no responde. Abre Ollama o ejecuta ollama serve.") from error
    except (ValueError, OSError) as error:
        raise ErrorOllama(502, "Ollama devolvió datos que no se pudieron leer.") from error
    if not isinstance(carga, dict):
        raise ErrorOllama(502, "Ollama devolvió un formato inesperado.")
    return carga


def estado() -> Estado:
    try:
        modelos = solicitar("/api/tags", espera=2).get("models")
    except ErrorOllama:
        return Estado(ollama_disponible=False, modelo_instalado=False, modelo=MODELO)
    if not isinstance(modelos, list):
        return Estado(ollama_disponible=False, modelo_instalado=False, modelo=MODELO)
    nombres = {m.get("name") for m in modelos if isinstance(m, dict) and isinstance(m.get("name"), str)}
    alias = {"llama3.2:latest", "llama3.2:3b"}
    instalado = MODELO in nombres or (MODELO in alias and bool(nombres & alias))
    return Estado(ollama_disponible=True, modelo_instalado=instalado, modelo=MODELO)


def mensajes(datos: Consulta) -> list[dict[str, str]]:
    contexto = []
    presupuesto = 5600 - len(datos.pregunta)
    for turno in reversed(datos.historial[-2:]):
        longitud = len(turno.pregunta) + len(turno.respuesta)
        if longitud > presupuesto:
            break
        contexto[0:0] = [
            {"role": "user", "content": turno.pregunta},
            {"role": "assistant", "content": turno.respuesta},
        ]
        presupuesto -= longitud
    return [
        {"role": "system", "content": PROMPT},
        *contexto,
        {"role": "user", "content": datos.pregunta},
    ]


def preguntar(datos: Consulta) -> Respuesta:
    if not CUPO.acquire(blocking=False):
        raise ErrorOllama(429, "Hay una consulta en curso. Intenta de nuevo cuando termine.")
    inicio = perf_counter()
    try:
        carga = solicitar("/api/chat", {
            "model": MODELO,
            "messages": mensajes(datos),
            "stream": False,
            "keep_alive": "2m",
            "options": {"num_ctx": 4096, "num_predict": 240, "temperature": 0.15, "seed": 42},
        })
    finally:
        CUPO.release()
    mensaje = carga.get("message")
    texto = mensaje.get("content") if isinstance(mensaje, dict) else None
    if not isinstance(texto, str) or not texto.strip():
        raise ErrorOllama(502, "Ollama no devolvió una respuesta de texto.")
    return Respuesta(
        respuesta=texto.strip(), modelo=MODELO,
        duracion_ms=round((perf_counter() - inicio) * 1000),
        completa=carga.get("done_reason") != "length",
    )
