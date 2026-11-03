"""Utilitários puros de correção de nomes e extração de condições de evolução."""
from difflib import get_close_matches

from app.data.pokemon_data import PREFIXOS_REGIONAIS


def corrigir_nome(nome: str, lista: list[str]) -> str:
    if nome in lista:
        return nome

    for prefixo, sufixo in PREFIXOS_REGIONAIS.items():
        if nome.startswith(prefixo):
            base = nome[len(prefixo):]
            candidato = f"{base}{sufixo}"
            if candidato in lista:
                return candidato

    sugestoes = get_close_matches(nome, lista, n=1, cutoff=0.6)
    return sugestoes[0] if sugestoes else nome


def extrair_condicao(detalhes: list, nome_pokemon: str) -> str:
    if not detalhes:
        return "condição desconhecida"

    d = detalhes[0]
    trigger = d["trigger"]["name"]

    if trigger == "level-up":
        nivel = d.get("min_level", "desconhecido")

        if d.get("gender") == 1:
            return f"Evoluir {nome_pokemon} fêmea no nível {nivel}"

        elif d.get("gender") == 2:
            return f"Evoluir {nome_pokemon} macho no nível {nivel}"

        return f"evolui no nível {nivel}"

    elif trigger == "use-item":
        item = d.get("item", {}).get("name", "desconhecido")

        if d.get("gender") == 1:
            return f"Usar {item} em fêmea"

        return f"evolui usando o item {item}"

    elif trigger == "trade":
        return "evolui por troca"

    else:
        return trigger
