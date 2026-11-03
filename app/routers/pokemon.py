"""Endpoints de consulta à PokéAPI: pokémon, jogo e pokédex."""
from fastapi import APIRouter

from app.services import pokeapi

router = APIRouter()


@router.get("/pokemon/{nome}")
def busca_pokemon(nome: str):
    return pokeapi.busca_pokemon(nome)


@router.get("/jogo/{nome}")
def buscar_jogo(nome: str):
    return pokeapi.buscar_jogo(nome)


@router.get("/pokedex/{nome}")
def buscar_pokedex(nome: str):
    return pokeapi.buscar_pokedex(nome)


@router.get("/jogo/{nome}/pokemons")
def buscar_pokemons_jg(nome: str):
    return pokeapi.buscar_pokemons_jg(nome)
