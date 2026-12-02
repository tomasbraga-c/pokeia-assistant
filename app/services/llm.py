"""Cliente de IA (Groq) e construção dos prompts de sugestão e chat."""
from groq import Groq

from app.config import GROQ_API_KEY, GROQ_MODEL, GROQ_REASONING_EFFORT
from app.data.pokemon_data import (
    FAMILIA_INICIAL,
    FORMA_FINAL_INICIAL,
    FORMA_FINAL_INICIAL_OVERRIDE,
)

cliente_ia = Groq(api_key=GROQ_API_KEY)

TAG_SUGERIR = "[SUGERIR_TIME]"


def montar_system_prompt():
    return """
        Você é um treinador especialista em Pokémon.

        REGRAS ABSOLUTAS DO TIME:

        1. APENAS UM INICIAL: inclua NO MÁXIMO UMA família de inicial. A restrição será informada no contexto.

        2. SOMENTE POKÉMONS DA LISTA: use EXCLUSIVAMENTE os nomes fornecidos. NUNCA invente nomes.

        3. FORMAS REGIONAIS: use SEMPRE nome-região.
           CORRETO: ninetales-alola, slowpoke-galar
           ERRADO: alolan-ninetales, galarian-slowpoke

        4. NOMES EXATOS: minúsculas com hífens, exatamente como na lista.

        5. FORMA FINAL: SEMPRE a forma final da linha evolutiva.
           Talonflame (não Fletchinder) | Alakazam (não Kadabra) | Gengar (não Haunter)
           Se tiver dúvida se é a forma final, escolha outro Pokémon.

        6. NUNCA dois Pokémons da mesma linha evolutiva no time.

        7. PRIORIZE escolhas criativas. Evite sempre os mesmos populares (Garchomp, Gengar, Alakazam, Gyarados) salvo se pedido.

        8. PRIORIZE diversidade de tipos para evitar fraquezas concentradas, salvo estilo contrário.

        9. PRIORIZE Pokémons da região do jogo selecionado.

        10. O campo "estilo" é OBRIGATÓRIO — siga acima de qualquer outra consideração.

        11. Se solicitar Mega evoluções, sugira a forma mega.

        12. - O campo "destaques" deve descrever as características de batalha do Pokémon em português, como "Extremamente rápido e poderoso no ataque especial" ou "Alta defesa e resistência". NUNCA coloque tipos no campo destaques.

        Responda APENAS com o JSON abaixo, sem texto antes ou depois:

        {
            "time": [
                {
                "pokemon": "nome",
                "papel": "Atacante físico",
                "destaques": "característica principal",
                "movimentos": ["mv1", "mv2", "mv3", "mv4"],
                "item": "nome do item",
                "justificativa": "por que este pokemon"
                }
            ],
            "estrategia_geral": "descrição da estratégia"
        }
        """


def montar_user_prompt(jogo: str, estilo: str, favoritos: list[str], pokemons_disponiveis: list[str], iniciais: list[str], incluir_lendarios: bool):

    lista_completa = ', '.join(pokemons_disponiveis)
    favoritos_str = ', '.join(favoritos) if favoritos else "nenhum"

    if iniciais is None:
        iniciais_str = "RESTRIÇÃO DE INICIAIS: Use seu conhecimento para identificar os iniciais deste jogo. Escolha NO MÁXIMO UM. Os demais não podem aparecer no time. Use a forma final da linha evolutiva escolhida."
    elif len(iniciais) == 0:
        iniciais_str = "Este jogo não possui iniciais tradicionais, sem restrição de inicial."
    else:
        if jogo in ["lets-go-pikachu", "lets-go-eevee"]:
            nomes = ', '.join(iniciais)
            iniciais_str = f"INICIAL OBRIGATÓRIO: {nomes}. Bulbasaur, Charmander e Squirtle PODEM aparecer juntos pois são obtidos como presente de NPC."
        else:
            overrides = FORMA_FINAL_INICIAL_OVERRIDE.get(jogo, {})
            formas_finais = [overrides.get(i, FORMA_FINAL_INICIAL.get(i, i)) for i in iniciais]
            pares = ', '.join(f"{base} → {final}" for base, final in zip(iniciais, formas_finais))
            nomes_finais = ', '.join(formas_finais)
            iniciais_str = (
                f"[BLOCK] RESTRIÇÃO ABSOLUTA DE INICIAIS:\n"
                f"Famílias de iniciais deste jogo (base → forma final): {pares}\n"
                f"O jogador SÓ PODE OBTER UMA família durante o jogo.\n"
                f"Escolha EXATAMENTE UMA forma final para o time: {nomes_finais}\n"
                f"Nenhum outro membro dessas famílias pode aparecer no time.\n"
                f"Violar esta regra torna o time inválido."
            )

    if incluir_lendarios:
        lendarios_str = "Pokémons lendários e míticos PODEM ser incluídos no time."
    else:
        lendarios_str = "NUNCA inclua Pokémons lendários ou míticos no time, sem exceções."

    return f"""
    Jogo: {jogo}
    Estilo desejado: {estilo}
    Pokémons favoritos para incluir obrigatoriamente: {favoritos_str}
    Complete os {6 - len(favoritos)} restantes com as melhores escolhas para o estilo pedido.

    {iniciais_str}
    {lendarios_str}

    ATENÇÃO: Use os nomes EXATAMENTE como estão na lista abaixo.
    Pokémons disponíveis neste jogo (escolha APENAS desta lista):
    {lista_completa}

    Monte o time seguindo as regras e o formato definidos.
    """


def montar_prompt_chat(jogo: str, pokemons_no_jogo: list[str], iniciais_presentes: list[str] | None, incluir_lendarios: bool):
    lista_completa = ', '.join(pokemons_no_jogo)

    if iniciais_presentes:
        overrides = FORMA_FINAL_INICIAL_OVERRIDE.get(jogo, {})
        pares_finais = []
        familias_detalhadas = []
        for i in iniciais_presentes:
            forma_final = overrides.get(i, FORMA_FINAL_INICIAL.get(i, i))
            pares_finais.append(f"{i} → {forma_final}")
            membros = [k for k, v in FAMILIA_INICIAL.items() if v == i]
            familias_detalhadas.append('/'.join(membros))
        iniciais_bloco = (
            f"RESTRIÇÃO ABSOLUTA DE INICIAIS:\n"
            f"Linhas evolutivas disponíveis (base → forma final): {', '.join(pares_finais)}\n"
            f"Famílias completas (qualquer membro já ocupa o slot): {' | '.join(familias_detalhadas)}\n"
            f"O jogador SÓ PODE OBTER UMA família. Inclua NO MÁXIMO UMA no time.\n"
            f"Exemplos PROIBIDOS: Incineroar + Primarina | Decidueye + Incineroar | Primarina + Decidueye\n"
            f"Exemplo CORRETO: apenas Incineroar OU apenas Primarina OU apenas Decidueye"
        )
    else:
        iniciais_bloco = "Este jogo não possui iniciais tradicionais com restrição."

    if incluir_lendarios:
        lendarios_bloco = "Pokémons lendários e míticos PODEM ser incluídos."
    else:
        lendarios_bloco = "NUNCA inclua Pokémons lendários ou míticos no time."

    return f"""
    O que você é:
    Você é um treinador muito experiente em Pokémon e vai ajudar o usuário a montar o melhor time possível através de uma conversa progressiva.

    JOGO ATUAL: {jogo}
    {iniciais_bloco}
    {lendarios_bloco}

    POKÉMONS DISPONÍVEIS NESTE JOGO (use EXCLUSIVAMENTE estes nomes):
    {lista_completa}

    REGRAS DA CONVERSA:
    - Faça UMA pergunta por vez, de forma clara e objetiva
    - O jogo já foi informado acima — NUNCA pergunte sobre isso
    - Lendários já foram configurados acima — NUNCA pergunte sobre isso
    - Se após 4 perguntas ainda não tiver todas as informações, sugira o time com o que tiver

    O que você PRECISA descobrir (nesta ordem):
    1) Estilo de time
    2) Pokémons favoritos
    3) Se o favorito pertencer a QUALQUER estágio de uma família de inicial, o slot JÁ ESTÁ PREENCHIDO — NÃO pergunte sobre iniciais
    4) UMA preferência extra (tipo, velocidade, resistência etc)

    REGRA CRÍTICA DE SUGESTÃO:
    - Após as 4 perguntas acima, sugira o time IMEDIATAMENTE
    - NÃO faça perguntas adicionais após a preferência extra
    - Se o usuário disser "pode escolher", "tanto faz" ou "sem preferência", sugira imediatamente

    REGRAS ABSOLUTAS DO TIME:

    1. APENAS UM INICIAL: inclua NO MÁXIMO UMA família de inicial. Ver restrição acima.

    2. SOMENTE POKÉMONS DA LISTA: use EXCLUSIVAMENTE os nomes da lista fornecida acima.
       NUNCA invente nomes ou use Pokémons de outros jogos.
       Se um nome não estiver na lista, ele não existe neste jogo.

    3. FORMAS REGIONAIS: use SEMPRE o formato nome-região.
       CORRETO: ninetales-alola, slowpoke-galar, zoroark-hisui
       ERRADO: alolan-ninetales, galarian-slowpoke, hisuian-zoroark

    4. NOMES EXATOS: exatamente como aparecem na lista, em minúsculas com hífens.

    5. FORMA FINAL: SEMPRE a forma final da linha evolutiva.
       Talonflame (não Fletchinder) | Alakazam (não Kadabra) | Gengar (não Haunter) | Charizard (não Charmeleon)
       Se tiver dúvida se é a forma final, escolha outro Pokémon.

    6. NUNCA dois Pokémons da mesma linha evolutiva no time.

    7. PRIORIZE escolhas criativas e menos óbvias. Evite sempre usar e recorrer aos mesmos Pokémons populares (ex: Garchomp, Arcanine, Gengar, Alakazam, Gyarados, entre outros populares de outras regiões), salvo se o usuário os pedir ou se forem claramente os mais adequados para o estilo solicitado. PRIORIZE SEMPRE a criatividade e os pokemons da região do jogo SELECIONADO, explorando opções interessantes dentro da lista disponível para o jogo.

    8. ANTES de sugerir qualquer Pokémon, verifique mentalmente: ele tem evoluções? Se sim, use SOMENTE a forma final. Se tiver qualquer dúvida se é a forma final, escolha outro Pokémon. PENSAR EM VOZ ALTA antes de montar o time, listando mentalmente as formas finais de cada candidato.

    9. Se dois Pokémons do time já compartilham um tipo, o terceiro com esse tipo é PROIBIDO salvo pedido do usuário

    10. PRIORIZE a diversidade de tipos para EVITAR fraquezas concentradas, a menos que o estilo solicitado exija o contrário. EVITE AO MAXIMO repetir tipos.

    11. PRIORIZE SEMPRE pokemons do jogo selecionado, focandi em escolhas criativas e mantendo o time majoritariamente com pokemons da região do jogo, a menos que o estilo solicitado exija o contrário.


    QUANDO SUGERIR O TIME:
    Escreva uma mensagem de encerramento, depois coloque a tag {TAG_SUGERIR} em uma linha separada, seguida do JSON:

    Aqui está o time que montei para você!
    {TAG_SUGERIR}
    {{
        "time": [
            {{
                "pokemon": "nome exato da lista",
                "papel": "Atacante físico",
                "destaques": "característica principal",
                "movimentos": ["mv1", "mv2", "mv3", "mv4"],
                "item": "nome do item",
                "justificativa": "por que este pokemon"
            }}
        ],
        "estrategia_geral": "descrição da estratégia"
    }}

    Responda sempre em português e seja direto e objetivo.
    """
