"""Endpoint de chat conversacional guiado por IA para montagem de time."""
import json

from fastapi import APIRouter, HTTPException

from app.data.pokemon_data import (
    FAMILIA_INICIAL,
    FORMAS_REGIONAIS_POR_JOGO,
    INICIAIS_POR_JOGO,
)
from app.models.schemas import RequestChat
from app.services.llm import (
    GROQ_MODEL,
    GROQ_REASONING_EFFORT,
    TAG_SUGERIR,
    cliente_ia,
    montar_prompt_chat,
)
from app.services.name_utils import corrigir_nome
from app.services.pokeapi import (
    buscar_jogo,
    buscar_localizacao,
    buscar_pokemons_jg,
    corrigir_forma_regional,
    is_lendario,
)
from app.services.team_analysis import logica_analisar_time

router = APIRouter()


@router.post("/chat")
def chat(request: RequestChat):
    try:
        jogo_escolhido = buscar_jogo(request.jogo)
        if "erro" in jogo_escolhido:
            raise HTTPException(
                status_code=404,
                detail="Jogo não encontrado. Tente usar apenas o final do nome, ex: 'red', 'x', 'sword', 'scarlet'..."
            )

        pokemons_no_jogo = buscar_pokemons_jg(request.jogo)["pokemons"]
        formas_extras = FORMAS_REGIONAIS_POR_JOGO.get(request.jogo.lower(), [])
        lista_valida = pokemons_no_jogo + [f for f in formas_extras if f not in pokemons_no_jogo]
        iniciais_presentes = INICIAIS_POR_JOGO.get(request.jogo.lower(), None)

        system_prompt = montar_prompt_chat(request.jogo, lista_valida, iniciais_presentes, request.incluir_lendarios)

        mensagens = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": "Olá! Pode me ajudar a montar um time?"},
            {"role": "assistant", "content": "Claro! Vamos montar o melhor time possível para você."},
        ]

        mensagens += [
            {"role": m.role, "content": m.content} for m in request.mensagens
        ]

        MAX_TENTATIVAS = 3
        erro_validacao = None
        tipo_erro = None
        texto_resposta = None
        idx_tag = -1

        for tentativa in range(MAX_TENTATIVAS):
            if tentativa > 0:
                mensagens.append({"role": "assistant", "content": texto_resposta})
                if tipo_erro == "nomes_invalidos":
                    mensagens.append({"role": "user", "content": (
                        f"ERRO: Os seguintes Pokémons NÃO existem no jogo {request.jogo} e não estão na lista fornecida: {erro_validacao}. "
                        f"Substitua-os por Pokémons que estejam na lista de disponíveis. "
                        f"Retorne o time corrigido com {TAG_SUGERIR}."
                    )})
                elif tipo_erro == "lendarios":
                    mensagens.append({"role": "user", "content": (
                        f"ERRO: Os seguintes Pokémons são lendários ou míticos e não podem ser usados: {erro_validacao}. "
                        f"Substitua-os por Pokémons comuns da lista fornecida. "
                        f"Retorne o time corrigido com {TAG_SUGERIR}."
                    )})
                elif tipo_erro == "iniciais":
                    mensagens.append({"role": "user", "content": (
                        f"ERRO: {erro_validacao}. "
                        f"Remova todos os iniciais extras e mantenha apenas UM. "
                        f"Retorne o time corrigido com {TAG_SUGERIR}."
                    )})
                else:
                    mensagens.append({"role": "user", "content": f"Time inválido: {erro_validacao}. Corrija e retorne o time novamente com {TAG_SUGERIR}."})

            resposta_ia = cliente_ia.chat.completions.create(
                model=GROQ_MODEL,
                messages=mensagens,
                max_completion_tokens=8000,
                reasoning_effort=GROQ_REASONING_EFFORT,
                temperature=0.9
            )

            texto_resposta = resposta_ia.choices[0].message.content
            idx_tag = texto_resposta.upper().find(TAG_SUGERIR)

            if idx_tag == -1:
                return {"finalizado": False, "mensagem": texto_resposta}

            json_str = texto_resposta[idx_tag + len(TAG_SUGERIR):].strip()

            try:
                dados_ia = json.loads(json_str)
            except json.JSONDecodeError:
                erro_validacao = "JSON inválido após a tag [SUGERIR_TIME]"
                tipo_erro = "json_invalido"
                continue

            if len(dados_ia.get("time", [])) != 6:
                erro_validacao = f"time com {len(dados_ia.get('time', []))} Pokémons em vez de 6. Gere exatamente 6 Pokémons."
                tipo_erro = "time_incompleto"
                continue

            erro_validacao = None
            tipo_erro = None

            for pokemon in dados_ia["time"]:
                pokemon["pokemon"] = corrigir_forma_regional(pokemon["pokemon"], request.jogo)

            nomes_time = [p["pokemon"] for p in dados_ia["time"]]

            nomes_invalidos = [n for n in nomes_time if n not in lista_valida]
            if nomes_invalidos:
                for pokemon in dados_ia["time"]:
                    if pokemon["pokemon"] not in lista_valida:
                        pokemon["pokemon"] = corrigir_nome(pokemon["pokemon"], lista_valida)
                nomes_time = [p["pokemon"] for p in dados_ia["time"]]
                nomes_invalidos = [n for n in nomes_time if n not in lista_valida]
                if nomes_invalidos:
                    erro_validacao = nomes_invalidos
                    tipo_erro = "nomes_invalidos"
                    continue

            if not request.incluir_lendarios:
                lendarios_no_time = [p["pokemon"] for p in dados_ia["time"] if is_lendario(p["pokemon"])]
                if lendarios_no_time:
                    erro_validacao = lendarios_no_time
                    tipo_erro = "lendarios"
                    continue

            if iniciais_presentes:
                familias_no_time = {}
                for p in dados_ia["time"]:
                    familia = FAMILIA_INICIAL.get(p["pokemon"])
                    if familia and familia in iniciais_presentes:
                        familias_no_time[familia] = p["pokemon"]
                if len(familias_no_time) > 1:
                    erro_validacao = f"mais de uma família de inicial incluída: {familias_no_time}. O jogador só pode ter UM inicial — escolha apenas uma família e remova as demais."
                    tipo_erro = "iniciais"
                    continue

            break

        if erro_validacao:
            if tipo_erro == "nomes_invalidos":
                detalhe = f"Pokémons não encontrados no jogo: {erro_validacao}"
            elif tipo_erro == "lendarios":
                detalhe = f"Pokémons lendários incluídos indevidamente: {erro_validacao}"
            else:
                detalhe = str(erro_validacao)
            raise HTTPException(status_code=400, detail=f"A IA não conseguiu gerar um time válido após {MAX_TENTATIVAS} tentativas. {detalhe}")

        analise = logica_analisar_time(nomes_time)

        if "erro" in analise:
            raise HTTPException(status_code=400, detail=f"Erro ao analisar time: {analise['erro']}. A IA pode ter sugerido um Pokémon com nome inválido.")

        for i, pokemon in enumerate(dados_ia["time"]):
            pokemon["tipos"] = analise["detalhes_por_pokemon"][i]["tipos"]
            pokemon["id"] = analise["detalhes_por_pokemon"][i]["id"]
            if request.incluir_localizacao:
                pokemon["localizacao"] = buscar_localizacao(pokemon["pokemon"], request.jogo)

        mensagem_encerramento = texto_resposta[:idx_tag].strip()

        return {
            "finalizado": True,
            "mensagem": mensagem_encerramento,
            "time_sugerido": dados_ia,
            "analise": {
                "maior_fraqueza": analise["maior_fraqueza"],
                "maior_vantagem": analise["maior_vantagem"],
                "fraquezas_do_time": analise["fraquezas_do_time"],
                "vantagens_do_time": analise["vantagens_do_time"],
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
