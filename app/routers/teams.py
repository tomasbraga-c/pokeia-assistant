"""Endpoints de times: análise, sugestão (IA) e comparação."""
import json

from fastapi import APIRouter, HTTPException

from app.data.pokemon_data import (
    FAMILIA_INICIAL,
    FORMAS_REGIONAIS_POR_JOGO,
    INICIAIS_POR_JOGO,
)
from app.models.schemas import RequestCompararTimes, RequestSugestao
from app.services.llm import (
    GROQ_MODEL,
    GROQ_REASONING_EFFORT,
    cliente_ia,
    montar_system_prompt,
    montar_user_prompt,
)
from app.services.name_utils import corrigir_nome
from app.services.pokeapi import buscar_jogo, buscar_localizacao, buscar_pokemons_jg
from app.services.team_analysis import logica_analisar_time, logica_comparar_times

router = APIRouter()


@router.post("/analisar-time")
def analisar_time(time: list[str]):
    return logica_analisar_time(time)


@router.post("/sugerir-time")
def sugerir_time(request: RequestSugestao):
    try:
        jogo_existente = buscar_jogo(request.jogo)
        if "erro" in jogo_existente:
            raise HTTPException(
                status_code=404,
                detail="Jogo não encontrado. Tente usar apenas o final do nome, ex: 'red', 'x', 'sword', 'scarlet'..."
            )

        pokemons_disponiveis = buscar_pokemons_jg(request.jogo)["pokemons"]
        formas_extras = FORMAS_REGIONAIS_POR_JOGO.get(request.jogo.lower(), [])
        lista_valida = pokemons_disponiveis + [f for f in formas_extras if f not in pokemons_disponiveis]
        iniciais = INICIAIS_POR_JOGO.get(request.jogo.lower(), None)

        system_prompt = montar_system_prompt()
        user_prompt = montar_user_prompt(request.jogo, request.estilo, request.favoritos, lista_valida, iniciais, request.incluir_lendarios)

        MAX_TENTATIVAS = 3
        erro_validacao = None

        for tentativa in range(MAX_TENTATIVAS):
            mensagens = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
            if tentativa > 0 and erro_validacao:
                mensagens.append({"role": "assistant", "content": texto_resposta})
                mensagens.append({"role": "user", "content": f"[INVALID] Time inválido: {erro_validacao}. Corrija e retorne apenas o JSON corrigido."})

            resposta_ia = cliente_ia.chat.completions.create(
                model=GROQ_MODEL,
                messages=mensagens,
                max_completion_tokens=8000,
                reasoning_effort=GROQ_REASONING_EFFORT,
                temperature=0.7,
                response_format={"type": "json_object"},
            )

            texto_resposta = resposta_ia.choices[0].message.content

            dados_ia = json.loads(texto_resposta)
            if len(dados_ia.get("time", [])) != 6:
                erro_validacao = f"time com {len(dados_ia.get('time', []))} Pokémons em vez de 6"
                continue

            nomes_time = [p["pokemon"] for p in dados_ia["time"]]
            erro_validacao = None

            nomes_invalidos = [n for n in nomes_time if n not in lista_valida]
            if nomes_invalidos:
                for pokemon in dados_ia["time"]:
                    if pokemon["pokemon"] not in lista_valida:
                        pokemon["pokemon"] = corrigir_nome(pokemon["pokemon"], lista_valida)
                nomes_time = [p["pokemon"] for p in dados_ia["time"]]
                nomes_invalidos = [n for n in nomes_time if n not in lista_valida]
                if nomes_invalidos:
                    erro_validacao = f"nomes inválidos: {nomes_invalidos}"
                    continue

            if iniciais:
                familias_no_time = {}
                for p in dados_ia["time"]:
                    familia = FAMILIA_INICIAL.get(p["pokemon"])
                    if familia and familia in iniciais:
                        familias_no_time[familia] = p["pokemon"]
                if len(familias_no_time) > 1:
                    erro_validacao = f"mais de uma família de inicial incluída: {familias_no_time}. Inclua apenas UMA."
                    continue

            break

        if erro_validacao:
            raise HTTPException(status_code=400, detail=f"A IA não conseguiu gerar um time válido após {MAX_TENTATIVAS} tentativas. Último erro: {erro_validacao}")

        analise_time_gerado = logica_analisar_time(nomes_time)

        if "erro" in analise_time_gerado:
            raise HTTPException(
            status_code=400,
            detail=f"Erro ao analisar time: {analise_time_gerado['erro']}. A IA pode ter sugerido um Pokémon com nome inválido."
        )

        for i, pokemon in enumerate(dados_ia["time"]):
            pokemon["tipos"] = analise_time_gerado["detalhes_por_pokemon"][i]["tipos"]
            pokemon["id"] = analise_time_gerado["detalhes_por_pokemon"][i]["id"]

            if request.incluir_localizacao:
                loc = buscar_localizacao(pokemon["pokemon"], request.jogo)
                pokemon["localizacao"] = loc


        return {
        "time_sugerido": dados_ia,
        "analise": {
            "maior_fraqueza": analise_time_gerado["maior_fraqueza"],
            "maior_vantagem": analise_time_gerado["maior_vantagem"],
            "fraquezas_do_time": analise_time_gerado["fraquezas_do_time"],
            "vantagens_do_time": analise_time_gerado["vantagens_do_time"],
        }
    }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/comparar-times")
def comparar_times(request: RequestCompararTimes):
    return logica_comparar_times(request.time_a, request.time_b)
