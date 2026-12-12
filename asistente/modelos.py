"""Contratos JSON del asistente."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Pregunta = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
TextoPrevio = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)]


class Intercambio(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pregunta: Pregunta
    respuesta: TextoPrevio


class Consulta(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pregunta: Pregunta
    historial: list[Intercambio] = Field(default_factory=list, max_length=4)


class Respuesta(BaseModel):
    respuesta: str
    modelo: str
    duracion_ms: int
    completa: bool


class Estado(BaseModel):
    ollama_disponible: bool
    modelo_instalado: bool
    modelo: str
