import os
import requests
import json
from groq import Groq
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from difflib import get_close_matches
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

cliente_ia = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODELO_IA = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
ESFORCO_RACIOCINIO = os.getenv("GROQ_REASONING_EFFORT", "medium")  # low, medium ou high
app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class RequestSugestao(BaseModel):
    jogo: str
    estilo: str
    favoritos: list[str] = []       
    incluir_localizacao: bool = True
    incluir_lendarios: bool = False


FRAQUEZAS = {
    "normal":   ["fighting"],
    "fire":     ["water", "ground", "rock"],
    "water":    ["electric", "grass"],
    "electric": ["ground"],
    "grass":    ["fire", "ice", "poison", "flying", "bug"],
    "ice":      ["fire", "fighting", "rock", "steel"],
    "fighting": ["flying", "psychic", "fairy"],
    "poison":   ["ground", "psychic"],
    "ground":   ["water", "grass", "ice"],
    "flying":   ["electric", "ice", "rock"],
    "psychic":  ["bug", "ghost", "dark"],
    "bug":      ["fire", "flying", "rock"],
    "rock":     ["water", "grass", "fighting", "ground", "steel"],
    "ghost":    ["ghost", "dark"],
    "dragon":   ["ice", "dragon", "fairy"],
    "dark":     ["fighting", "bug", "fairy"],
    "steel":    ["fire", "fighting", "ground"],
    "fairy":    ["poison", "steel"],
}


VANTAGENS = {
    "normal":   [],
    "fire":     ["grass", "ice", "bug", "steel"],
    "water":    ["fire", "ground", "rock"],
    "electric": ["water", "flying"],
    "grass":    ["water", "ground", "rock"],
    "ice":      ["grass", "ground", "flying", "dragon"],
    "fighting": ["normal", "ice", "rock", "dark", "steel"],
    "poison":   ["grass", "fairy"],
    "ground":   ["fire", "electric", "poison", "rock", "steel"],
    "flying":   ["grass", "fighting", "bug"],
    "psychic":  ["fighting", "poison"],
    "bug":      ["grass", "psychic", "dark"],
    "rock":     ["fire", "ice", "flying", "bug"],
    "ghost":    ["psychic", "ghost"],
    "dragon":   ["dragon"],
    "dark":     ["psychic", "ghost"],
    "steel":    ["ice", "rock", "fairy"],
    "fairy":    ["fighting", "dragon", "dark"],
}

INICIAIS_POR_JOGO = {
    "red": ["bulbasaur", "charmander", "squirtle"],
    "blue": ["bulbasaur", "charmander", "squirtle"],
    "yellow": ["pikachu"],
    "gold": ["chikorita", "cyndaquil", "totodile"],
    "silver": ["chikorita", "cyndaquil", "totodile"],
    "crystal": ["chikorita", "cyndaquil", "totodile"],
    "ruby": ["treecko", "torchic", "mudkip"],
    "sapphire": ["treecko", "torchic", "mudkip"],
    "emerald": ["treecko", "torchic", "mudkip"],
    "firered": ["bulbasaur", "charmander", "squirtle"],
    "leafgreen": ["bulbasaur", "charmander", "squirtle"],
    "diamond": ["turtwig", "chimchar", "piplup"],
    "pearl": ["turtwig", "chimchar", "piplup"],
    "platinum": ["turtwig", "chimchar", "piplup"],
    "heartgold": ["chikorita", "cyndaquil", "totodile"],
    "soulsilver": ["chikorita", "cyndaquil", "totodile"],
    "black": ["snivy", "tepig", "oshawott"],
    "white": ["snivy", "tepig", "oshawott"],
    "black-2": ["snivy", "tepig", "oshawott"],
    "white-2": ["snivy", "tepig", "oshawott"],
    "x": ["chespin", "fennekin", "froakie"],
    "y": ["chespin", "fennekin", "froakie"],
    "omega-ruby": ["treecko", "torchic", "mudkip"],
    "alpha-sapphire": ["treecko", "torchic", "mudkip"],
    "sun": ["rowlet", "litten", "popplio"],
    "moon": ["rowlet", "litten", "popplio"],
    "ultra-sun": ["rowlet", "litten", "popplio"],
    "ultra-moon": ["rowlet", "litten", "popplio"],
    "lets-go-pikachu": ["pikachu"],
    "lets-go-eevee": ["eevee"],
    "sword": ["grookey", "scorbunny", "sobble"],
    "shield": ["grookey", "scorbunny", "sobble"],
    "brilliant-diamond": ["turtwig", "chimchar", "piplup"],
    "shining-pearl": ["turtwig", "chimchar", "piplup"],
    "legends-arceus": ["rowlet", "cyndaquil", "oshawott"],
    "scarlet": ["sprigatito", "fuecoco", "quaxly"],
    "violet": ["sprigatito", "fuecoco", "quaxly"],
    "legends-za": ["chikorita","tepig","totodile"],
}

FORMA_FINAL_INICIAL = {
    "bulbasaur": "venusaur",    "charmander": "charizard",  "squirtle": "blastoise",
    "pikachu": "pikachu",       "eevee": "eevee",
    "chikorita": "meganium",    "cyndaquil": "typhlosion",  "totodile": "feraligatr",
    "treecko": "sceptile",      "torchic": "blaziken",      "mudkip": "swampert",
    "turtwig": "torterra",      "chimchar": "infernape",    "piplup": "empoleon",
    "snivy": "serperior",       "tepig": "emboar",          "oshawott": "samurott",
    "chespin": "chesnaught",    "fennekin": "delphox",      "froakie": "greninja",
    "rowlet": "decidueye",      "litten": "incineroar",     "popplio": "primarina",
    "grookey": "rillaboom",     "scorbunny": "cinderace",   "sobble": "inteleon",
    "sprigatito": "meowscarada","fuecoco": "skeledirge",    "quaxly": "quaquaval",
}

FORMA_FINAL_INICIAL_OVERRIDE = {
    "legends-arceus": {
        "rowlet": "decidueye-hisui",
        "cyndaquil": "typhlosion-hisui",
        "oshawott": "samurott-hisui",
    }
}

FAMILIA_INICIAL = {
    "bulbasaur": "bulbasaur",   "ivysaur": "bulbasaur",     "venusaur": "bulbasaur",
    "charmander": "charmander", "charmeleon": "charmander", "charizard": "charmander",
    "squirtle": "squirtle",     "wartortle": "squirtle",    "blastoise": "squirtle",
    "pikachu": "pikachu",       "raichu": "pikachu",
    "eevee": "eevee",
    "chikorita": "chikorita",   "bayleef": "chikorita",     "meganium": "chikorita",
    "cyndaquil": "cyndaquil",   "quilava": "cyndaquil",     "typhlosion": "cyndaquil",
    "typhlosion-hisui": "cyndaquil",
    "totodile": "totodile",     "croconaw": "totodile",     "feraligatr": "totodile",
    "treecko": "treecko",       "grovyle": "treecko",       "sceptile": "treecko",
    "torchic": "torchic",       "combusken": "torchic",     "blaziken": "torchic",
    "mudkip": "mudkip",         "marshtomp": "mudkip",      "swampert": "mudkip",
    "turtwig": "turtwig",       "grotle": "turtwig",        "torterra": "turtwig",
    "chimchar": "chimchar",     "monferno": "chimchar",     "infernape": "chimchar",
    "piplup": "piplup",         "prinplup": "piplup",       "empoleon": "piplup",
    "snivy": "snivy",           "servine": "snivy",         "serperior": "snivy",
    "tepig": "tepig",           "pignite": "tepig",         "emboar": "tepig",
    "oshawott": "oshawott",     "dewott": "oshawott",       "samurott": "oshawott",
    "samurott-hisui": "oshawott",
    "chespin": "chespin",       "quilladin": "chespin",     "chesnaught": "chespin",
    "fennekin": "fennekin",     "braixen": "fennekin",      "delphox": "fennekin",
    "froakie": "froakie",       "frogadier": "froakie",     "greninja": "froakie",
    "rowlet": "rowlet",         "dartrix": "rowlet",        "decidueye": "rowlet",
    "decidueye-hisui": "rowlet",
    "litten": "litten",         "torracat": "litten",       "incineroar": "litten",
    "popplio": "popplio",       "brionne": "popplio",       "primarina": "popplio",
    "grookey": "grookey",       "thwackey": "grookey",      "rillaboom": "grookey",
    "scorbunny": "scorbunny",   "raboot": "scorbunny",      "cinderace": "scorbunny",
    "sobble": "sobble",         "drizzile": "sobble",       "inteleon": "sobble",
    "sprigatito": "sprigatito", "floragato": "sprigatito",  "meowscarada": "sprigatito",
    "fuecoco": "fuecoco",       "crocalor": "fuecoco",      "skeledirge": "fuecoco",
    "quaxly": "quaxly",         "quaxwell": "quaxly",       "quaquaval": "quaxly",
}

PREFIXOS_REGIONAIS = {
    "alolan-": "-alola",
    "galarian-": "-galar",
    "hisuian-": "-hisui",
    "paldean-": "-paldea",
}

FORMAS_REGIONAIS_POR_JOGO = {
    "sun": [
        "rattata-alola", "raticate-alola", "raichu-alola", "sandshrew-alola",
        "sandslash-alola", "vulpix-alola", "ninetales-alola", "meowth-alola",
        "persian-alola", "diglett-alola", "dugtrio-alola", "geodude-alola",
        "graveler-alola", "golem-alola", "grimer-alola", "muk-alola",
        "exeggutor-alola", "marowak-alola",
    ],
    "sword": [
        "meowth-galar", "ponyta-galar", "rapidash-galar", "slowpoke-galar",
        "slowbro-galar", "farfetchd-galar", "weezing-galar", "mr-mime-galar",
        "corsola-galar", "zigzagoon-galar", "linoone-galar", "darumaka-galar",
        "darmanitan-galar", "yamask-galar", "stunfisk-galar",
    ],
    "legends-arceus": [
        "growlithe-hisui", "arcanine-hisui", "voltorb-hisui", "electrode-hisui",
        "typhlosion-hisui", "qwilfish-hisui", "sneasel-hisui", "samurott-hisui",
        "lilligant-hisui", "zorua-hisui", "zoroark-hisui", "braviary-hisui",
        "sliggoo-hisui", "goodra-hisui", "avalugg-hisui", "decidueye-hisui",
    ],
    "scarlet": ["tauros-paldea", "wooper-paldea"],
    "violet":  ["tauros-paldea", "wooper-paldea"],
}

FORMAS_REGIONAIS_POR_JOGO["moon"]        = FORMAS_REGIONAIS_POR_JOGO["sun"]
FORMAS_REGIONAIS_POR_JOGO["ultra-sun"]   = FORMAS_REGIONAIS_POR_JOGO["sun"]
FORMAS_REGIONAIS_POR_JOGO["ultra-moon"]  = FORMAS_REGIONAIS_POR_JOGO["sun"]
FORMAS_REGIONAIS_POR_JOGO["shield"]      = FORMAS_REGIONAIS_POR_JOGO["sword"]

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


SUFIXO_REGIONAL_POR_JOGO = {
    "sun": "-alola", "moon": "-alola", "ultra-sun": "-alola", "ultra-moon": "-alola",
    "sword": "-galar", "shield": "-galar",
    "legends-arceus": "-hisui",
    "scarlet": "-paldea", "violet": "-paldea",
}

def corrigir_forma_regional(nome: str, jogo: str) -> str:
    sufixo = SUFIXO_REGIONAL_POR_JOGO.get(jogo)
    if sufixo and not nome.endswith(sufixo):
        forma_regional = f"{nome}{sufixo}"
        r = requests.get(f"https://pokeapi.co/api/v2/pokemon/{forma_regional}", timeout=10)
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

############################################################

@app.get("/")
def inicio():
    return {"mensagem": "PokeIA Assistant funcionando!"}

############################################################

@app.get("/pokemon/{nome}")
def busca_pokemon(nome: str):
    resposta = requests.get(f"https://pokeapi.co/api/v2/pokemon/{nome.lower()}", timeout=10)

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

############################################################

@app.get("/jogo/{nome}")
def buscar_jogo(nome: str):
    resposta = requests.get(f"https://pokeapi.co/api/v2/version/{nome.lower()}", timeout=10)
    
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

############################################################

@app.get("/pokedex/{nome}")
def buscar_pokedex(nome: str):
    resposta = requests.get(f"https://pokeapi.co/api/v2/pokedex/{nome.lower()}", timeout=10)
    
    if resposta.status_code != 200:
        return {"erro": f"Pokédex '{nome}' não encontrada"}
    
    dados = resposta.json()
    
    pokemons = [p["pokemon_species"]["name"] for p in dados["pokemon_entries"]]
    
    return {
        "pokedex": dados["name"],
        "total": len(pokemons),
        "pokemons": pokemons
    }

############################################################

@app.get("/jogo/{nome}/pokemons")
def buscar_pokemons_jg(nome:str):
    resposta = requests.get(f"https://pokeapi.co/api/v2/version/{nome.lower()}", timeout=10)

    if resposta.status_code != 200:
        return {"erro": f"Jogo '{nome}' não encontrado"}
    
    dados = resposta.json()

    dados_group = requests.get(dados["version_group"]["url"]).json()

    pokemons = []
    pokedexes_usadas = []
    
    for pokedex in dados_group["pokedexes"]:
        nome_pokedex = pokedex["name"]
        dados_pokedex = requests.get(f"https://pokeapi.co/api/v2/pokedex/{nome_pokedex}").json()
        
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

############################################################

def buscar_dados_pokemon(nome: str):
    resposta = requests.get(f"https://pokeapi.co/api/v2/pokemon/{nome}", timeout=10)
    if resposta.status_code == 200:
        return resposta.json()

    especie = requests.get(f"https://pokeapi.co/api/v2/pokemon-species/{nome}", timeout=10)
    if especie.status_code == 200:
        for variety in especie.json().get("varieties", []):
            if variety["is_default"]:
                r = requests.get(variety["pokemon"]["url"], timeout=10)
                if r.status_code == 200:
                    return r.json()

    return None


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

############################################################

@app.post("/analisar-time")
def analisar_time(time: list[str]):
    return logica_analisar_time(time)

############################################################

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
############################################################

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

############################################################

@app.post("/sugerir-time")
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
                model=MODELO_IA,
                messages=mensagens,
                max_completion_tokens=8000,
                reasoning_effort=ESFORCO_RACIOCINIO,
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
    
############################################################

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

############################################################

def buscar_localizacao(nome_pokemon: str, jogo: str):
    try:
        return _buscar_localizacao(nome_pokemon, jogo)
    except Exception:
        return {
            "pokemon_base": nome_pokemon,
            "localizacao": "Localização não disponível. Consulte Bulbapedia ou Serebii.",
            "evolucao": "Não disponível"
        }

############################################################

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
    
    especie = requests.get(f"https://pokeapi.co/api/v2/pokemon-species/{nome_pokemon}").json()
    url_cadeia = especie["evolution_chain"]["url"]
    cadeia = requests.get(url_cadeia).json()
    
    pokemon_base = cadeia["chain"]["species"]["name"]

    encontros_raw = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon_base}/encounters").json() 

    locais=[]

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

############################################################

class RequestCompararTimes(BaseModel):
    time_a: list[str] 
    time_b: list[str] 

#############################################################
def logica_comparar_times(time_a, time_b):
    matchups = []  

    for pokemon_b in time_b:
        try:
            resposta_b = requests.get(
                f"https://pokeapi.co/api/v2/pokemon/{pokemon_b.lower()}",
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
                    f"https://pokeapi.co/api/v2/pokemon/{pokemon_a.lower()}",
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

#############################################################

@app.post("/comparar-times")
def comparar_times(request: RequestCompararTimes):
    return logica_comparar_times(request.time_a, request.time_b)

############################################################

class MensagemChat(BaseModel):
    role: str 
    content: str

class RequestChat(BaseModel):
    jogo: str                        
    mensagens: list[MensagemChat]   
    incluir_lendarios: bool = False  
    incluir_localizacao: bool = True 


TAG_SUGERIR = "[SUGERIR_TIME]"

############################################################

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
############################################################

@app.post("/chat")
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
                model=MODELO_IA,
                messages=mensagens,
                max_completion_tokens=8000,
                reasoning_effort=ESFORCO_RACIOCINIO,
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