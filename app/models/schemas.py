"""Schemas Pydantic de entrada da API."""
from pydantic import BaseModel


class RequestSugestao(BaseModel):
    jogo: str
    estilo: str
    favoritos: list[str] = []
    incluir_localizacao: bool = True
    incluir_lendarios: bool = False


class RequestCompararTimes(BaseModel):
    time_a: list[str]
    time_b: list[str]


class MensagemChat(BaseModel):
    role: str
    content: str


class RequestChat(BaseModel):
    jogo: str
    mensagens: list[MensagemChat]
    incluir_lendarios: bool = False
    incluir_localizacao: bool = True
