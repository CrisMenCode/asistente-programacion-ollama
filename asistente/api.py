"""Endpoints de FastAPI y archivos de la interfaz local."""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import ollama_local
from .modelos import Consulta, Estado, Respuesta

WEB = Path(__file__).with_name("web")
app = FastAPI(
    title="Asistente virtual de programación",
    description="Proyecto B. Orientación en programación con Llama 3.2 y Ollama local.",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory=WEB), name="static")

# Llamado del chat por medio de este primer decorador 
@app.get("/", include_in_schema=False)
def pagina() -> FileResponse:
    return FileResponse(WEB / "index.html", media_type="text/html")

# El segundo decorador consulta el estado de Ollama
@app.get("/api/estado", response_model=Estado, summary="Consultar Ollama y el modelo local")
def consultar_estado() -> Estado:
    return ollama_local.estado()

# El tercer decorador recibe la pregunta y devuelve la respuesta
@app.post(
    "/api/preguntar",
    response_model=Respuesta,
    summary="Responder una pregunta de programación",
    responses={
        429: {"description": "Existe una consulta en curso"},
        502: {"description": "Ollama devolvió una respuesta inválida"},
        503: {"description": "Ollama o el modelo no están disponibles"},
        504: {"description": "Ollama excedió el límite de espera"},
    },
)
def consultar(datos: Consulta) -> Respuesta:
    try:
        return ollama_local.preguntar(datos)
    except ollama_local.ErrorOllama as error:
        raise HTTPException(status_code=error.estado, detail=str(error)) from error
