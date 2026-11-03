"""Criação do app FastAPI, configuração de CORS e registro dos routers."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ALLOW_HEADERS, CORS_ALLOW_METHODS, CORS_ALLOW_ORIGINS
from app.routers import chat, pokemon, teams

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS,
    allow_methods=CORS_ALLOW_METHODS,
    allow_headers=CORS_ALLOW_HEADERS,
)


@app.get("/")
def inicio():
    return {"mensagem": "PokeIA Assistant funcionando!"}


app.include_router(pokemon.router)
app.include_router(teams.router)
app.include_router(chat.router)
