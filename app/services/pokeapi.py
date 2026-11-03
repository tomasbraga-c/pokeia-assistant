"""Integração com a PokéAPI: busca de pokémons, jogos, pokédex, localização e evoluções."""
import requests

from app.config import POKEAPI_BASE_URL
from app.data.pokemon_data import SUFIXO_REGIONAL_POR_JOGO
from app.services.name_utils import extrair_condicao


def busca_pokemon(nome: str):
    resposta = requests.get(f"{POKEAPI_BASE_URL}/pokemon/{nome.lower()}", timeout=10)

    if resposta.status_code != 200:
        return {"erro": f"Pokemon, {nome} não encontrado"}

    dados = resposta.json()

    return {
        "nome": dados["name"],
        "id": dados["id"],
        "tipos": [t["type"]["name"] for t in dados["types"]],
        "stats": {s["stat"]["name"]: s["base_stat"] for s in dados["stats"]},
        "altura": dados["height"],
        "peso": dados["weight"]
    }


def buscar_jogo(nome: str):
    resposta = requests.get(f"{POKEAPI_BASE_URL}/version/{nome.lower()}", timeout=10)

    if resposta.status_code != 200:
        return {"erro": f"Jogo '{nome}' não encontrado"}

    dados = resposta.json()

    version_grupo = dados["version_group"]["url"]
    resposta_grupo = requests.get(version_grupo)
    dados_group = resposta_grupo.json()

    pokedexes = [p["name"] for p in dados_group["pokedexes"]]

    return {
        "jogo": dados["name"],
        "pokedexes": pokedexes
    }


def buscar_pokedex(nome: str):
    resposta = requests.get(f"{POKEAPI_BASE_URL}/pokedex/{nome.lower()}", timeout=10)

    if resposta.status_code != 200:
        return {"erro": f"Pokédex '{nome}' não encontrada"}

    dados = resposta.json()

    pokemons = [p["pokemon_species"]["name"] for p in dados["pokemon_entries"]]

    return {
        "pokedex": dados["name"],
        "total": len(pokemons),
        "pokemons": pokemons
    }


def buscar_pokemons_jg(nome: str):
    resposta = requests.get(f"{POKEAPI_BASE_URL}/version/{nome.lower()}", timeout=10)

    if resposta.status_code != 200:
        return {"erro": f"Jogo '{nome}' não encontrado"}

    dados = resposta.json()

    dados_group = requests.get(dados["version_group"]["url"]).json()

    pokemons = []
    pokedexes_usadas = []

    for pokedex in dados_group["pokedexes"]:
        nome_pokedex = pokedex["name"]
        dados_pokedex = requests.get(f"{POKEAPI_BASE_URL}/pokedex/{nome_pokedex}").json()

        novos = [p["pokemon_species"]["name"] for p in dados_pokedex["pokemon_entries"]]

        for p in novos:
            if p not in pokemons:
                pokemons.append(p)

        pokedexes_usadas.append(nome_pokedex)

    return {
        "jogo": nome,
        "pokedexes": pokedexes_usadas,
        "total": len(pokemons),
        "pokemons": pokemons
    }


def buscar_dados_pokemon(nome: str):
    resposta = requests.get(f"{POKEAPI_BASE_URL}/pokemon/{nome}", timeout=10)
    if resposta.status_code == 200:
        return resposta.json()

    especie = requests.get(f"{POKEAPI_BASE_URL}/pokemon-species/{nome}", timeout=10)
    if especie.status_code == 200:
        for variety in especie.json().get("varieties", []):
            if variety["is_default"]:
                r = requests.get(variety["pokemon"]["url"], timeout=10)
                if r.status_code == 200:
                    return r.json()

    return None


def corrigir_forma_regional(nome: str, jogo: str) -> str:
    sufixo = SUFIXO_REGIONAL_POR_JOGO.get(jogo)
    if sufixo and not nome.endswith(sufixo):
        forma_regional = f"{nome}{sufixo}"
        r = requests.get(f"{POKEAPI_BASE_URL}/pokemon/{forma_regional}", timeout=10)
        if r.status_code == 200:
            return forma_regional
    return nome


def is_lendario(nome: str) -> bool:
    dados = buscar_dados_pokemon(nome)
    if dados is None:
        return False
    r = requests.get(dados["species"]["url"], timeout=10)
    if r.status_code == 200:
        d = r.json()
        return d.get("is_legendary", False) or d.get("is_mythical", False)
    return False


def buscar_localizacao(nome_pokemon: str, jogo: str):
    try:
        return _buscar_localizacao(nome_pokemon, jogo)
    except Exception:
        return {
            "pokemon_base": nome_pokemon,
            "localizacao": "Localização não disponível. Consulte Bulbapedia ou Serebii.",
            "evolucao": "Não disponível"
        }


def _buscar_localizacao(nome_pokemon: str, jogo: str):
    def buscar_na_cadeia(no, nome_alvo, caminho=[]):
        nome_atual = no["species"]["name"]

        if nome_atual == nome_alvo:
            return caminho

        for evolucao in no["evolves_to"]:

            detalhes = evolucao["evolution_details"]
            condicao = extrair_condicao(detalhes, nome_pokemon)

            resultado = buscar_na_cadeia(
                evolucao,
                nome_alvo,
                caminho + [condicao]
            )

            if resultado is not None:
                return resultado

        return None

    especie = requests.get(f"{POKEAPI_BASE_URL}/pokemon-species/{nome_pokemon}").json()
    url_cadeia = especie["evolution_chain"]["url"]
    cadeia = requests.get(url_cadeia).json()

    pokemon_base = cadeia["chain"]["species"]["name"]

    encontros_raw = requests.get(f"{POKEAPI_BASE_URL}/pokemon/{pokemon_base}/encounters").json()

    locais = []

    for encontro in encontros_raw:
        for versao in encontro["version_details"]:
            if versao["version"]["name"] == jogo:
                locais.append(encontro["location_area"]["name"])
                break

    if not locais:
        localizacao_str = "Localização não disponível. Consulte Bulbapedia ou Serebii."
    else:
        localizacao_str = ', '.join(locais)

    condicoes = buscar_na_cadeia(cadeia["chain"], nome_pokemon)

    return {
        "pokemon_base": pokemon_base,
        "localizacao": localizacao_str,
        "evolucao": condicoes if condicoes else "Não precisa evoluir"
    }
