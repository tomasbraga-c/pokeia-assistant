"""Lógica de análise e comparação de times (fraquezas, vantagens e matchups)."""
import requests

from app.config import POKEAPI_BASE_URL
from app.data.type_chart import FRAQUEZAS, VANTAGENS
from app.services.pokeapi import buscar_dados_pokemon


def logica_analisar_time(time: list[str]):
    contagem_fraquezas = {}
    contagem_vantagens = {}
    detalhes_por_pokemon = []

    for nome_pokemon in time:
        dados = buscar_dados_pokemon(nome_pokemon.lower())
        if dados is None:
            return {"erro": f"Pokemon '{nome_pokemon}' não encontrado"}

        tipos = [t["type"]["name"] for t in dados["types"]]

        tipos_no_time = []
        tipos_no_time.extend(tipos)

        fraquezas_pokemon = []
        vantagens_pokemon = []

        for tipo in tipos:
            for f in FRAQUEZAS.get(tipo, []):
                if f not in fraquezas_pokemon:
                    fraquezas_pokemon.append(f)
            for v in VANTAGENS.get(tipo, []):
                if v not in vantagens_pokemon:
                    vantagens_pokemon.append(v)

        detalhes_por_pokemon.append({
            "pokemon": nome_pokemon.lower(),
            "id": dados["id"],
            "tipos": tipos,
            "fraquezas": fraquezas_pokemon,
            "vantagens": vantagens_pokemon,
        })

        for tipo in tipos:
            fraquezas = FRAQUEZAS.get(tipo, [])
            for f in fraquezas:
                contagem_fraquezas[f] = contagem_fraquezas.get(f, 0) + 1
            for v in VANTAGENS.get(tipo, []):
                contagem_vantagens[v] = contagem_vantagens.get(v, 0) + 1

    fraquezas_ordenadas = dict(sorted(contagem_fraquezas.items(), key=lambda x: x[1], reverse=True))
    vantagens_ordenadas = dict(sorted(contagem_vantagens.items(), key=lambda x: x[1], reverse=True))

    return {
        "fraquezas_do_time": fraquezas_ordenadas,
        "maior_fraqueza": max(fraquezas_ordenadas, key=fraquezas_ordenadas.get) if fraquezas_ordenadas else None,
        "vantagens_do_time": vantagens_ordenadas,
        "maior_vantagem": max(vantagens_ordenadas, key=vantagens_ordenadas.get) if vantagens_ordenadas else None,
        "detalhes_por_pokemon": detalhes_por_pokemon,
    }


def logica_comparar_times(time_a, time_b):
    matchups = []

    for pokemon_b in time_b:
        try:
            resposta_b = requests.get(
                f"{POKEAPI_BASE_URL}/pokemon/{pokemon_b.lower()}",
                timeout=10
            )
            if resposta_b.status_code != 200:
                continue
            dados_b = resposta_b.json()
        except Exception:
            continue

        tipos_b = [t["type"]["name"] for t in dados_b["types"]]

        fraquezas_b = []
        for tipo in tipos_b:
            for f in FRAQUEZAS.get(tipo, []):
                if f not in fraquezas_b:
                    fraquezas_b.append(f)

        scores = {}

        for pokemon_a in time_a:
            try:
                resposta_a = requests.get(
                    f"{POKEAPI_BASE_URL}/pokemon/{pokemon_a.lower()}",
                    timeout=10
                )
                if resposta_a.status_code != 200:
                    continue
                dados_a = resposta_a.json()
            except Exception:
                continue

            tipos_a = [t["type"]["name"] for t in dados_a["types"]]

            score = 0
            for tipo in tipos_a:
                if tipo in fraquezas_b:
                    score += 1
            scores[pokemon_a] = score

        top_counters = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:2]
        top_counters = [{"pokemon": p, "score": s} for p, s in top_counters if s > 0]
        matchups.append({
            "adversario": pokemon_b,
            "tipos_adversario": tipos_b,
            "fraquezas_adversario": fraquezas_b,
            "counters": top_counters if top_counters else [{"pokemon": "sem counter claro", "score": 0}]
        })
    return {"matchups": matchups}
