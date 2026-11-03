"""Dados estáticos de domínio: iniciais, famílias evolutivas e formas regionais por jogo."""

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
    "legends-za": ["chikorita", "tepig", "totodile"],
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
    "sprigatito": "meowscarada", "fuecoco": "skeledirge",   "quaxly": "quaquaval",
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

SUFIXO_REGIONAL_POR_JOGO = {
    "sun": "-alola", "moon": "-alola", "ultra-sun": "-alola", "ultra-moon": "-alola",
    "sword": "-galar", "shield": "-galar",
    "legends-arceus": "-hisui",
    "scarlet": "-paldea", "violet": "-paldea",
}
