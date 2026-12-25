#!/usr/bin/env python3
# Aquela Galera - The Fighting Game (R36S/R36H), Darkness, 2026-12-21.
# Terceira rodada direcao D (escolha do Guigo 21:06 -03), FORA dos
# especiais/super (folha de coreografias A-E aguardando aprovacao:
# nenhuma pose nova de corpo de especial/super entra aqui).
# Fecha as lacunas restantes do Darkness fora dos especiais:
# - virar nas posturas (agachado/guarda/correndo) 3/5 distintas:
#   agachar_d/e, bloquear_d/e, correr_d/e;
# - cair no ar 8/10 distintas: cair2_c, cair15_c, cair25_c, cair_c;
# - apanhar aereo (6 distintas em 34 ticks): hit2_c, pular2_c
#   (+ cair2_c acima);
# - tonto (6 distintas em 36 ticks): tonto_c, tonto2_c, tonto3_c.
# Mesmo desenho das rodadas anteriores (gerar_darkness_quadros_d2):
# cachos do cabelao cacheado roxo + dobras da saia do casaco so
# sobre pixel opaco escuro/roxo ja existente, com o passe D (traco
# ~1,9x mais marcado, roxo mais vivo). Pele (rosto limpo, maos
# sempre em garra, nunca punho fechado) pixel-identica, alfa/
# silhueta/ancora/proporcao intactos, magrinho, cabelao roxo, uma
# skin, sem projetil. Regioes = as ja conferidas nas rodadas b/d2
# para as mesmas bases; so a semente muda (quadro distinto novo).
# Backup anterior: tools/backup-darkness-d3-2026-12-21/.
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_darkness_quadros_d2_2026_12_21 import BASE, gera, passe_d

# (base, sufixo, centro/raio do cabelao, centro/raio da saia, semente)
QUADROS = [
    # virar agachado 3/5 -> 5/5
    ("agachar",  "_d", (.63,.23,.30,.21), (.28,.56,.28,.30), 701),
    ("agachar",  "_e", (.63,.23,.30,.21), (.28,.56,.28,.30), 709),
    # virar guarda 3/5 -> 5/5
    ("bloquear", "_d", (.48,.30,.28,.22), (.30,.68,.24,.26), 719),
    ("bloquear", "_e", (.48,.30,.28,.22), (.30,.68,.24,.26), 727),
    # virar correndo 3/5 -> 5/5
    ("correr",   "_d", (.54,.22,.22,.18), (.22,.58,.24,.26), 733),
    ("correr",   "_e", (.54,.22,.22,.18), (.22,.58,.24,.26), 739),
    # cair no ar 8/10 -> 12 distintas (3 por faixa do vy)
    ("cair2",    "_c", (.16,.28,.15,.24), (.42,.62,.20,.30), 743),
    ("cair15",   "_c", (.24,.24,.18,.20), (.28,.60,.22,.28), 751),
    ("cair25",   "_c", (.24,.72,.18,.20), (.32,.84,.22,.16), 757),
    ("cair",     "_c", (.18,.38,.16,.30), (.36,.58,.24,.30), 761),
    # apanhar aereo: mais intermediarios distintos
    ("hit2",     "_c", (.34,.18,.20,.15), (.36,.68,.20,.22), 769),
    ("pular2",   "_c", (.52,.20,.22,.16), (.34,.70,.20,.22), 773),
    # tonto: mais intermediarios distintos
    ("tonto",    "_c", (.30,.20,.18,.16), (.36,.66,.20,.22), 787),
    ("tonto2",   "_c", (.64,.24,.26,.20), (.28,.62,.24,.28), 797),
    ("tonto3",   "_c", (.62,.24,.24,.18), (.34,.66,.20,.22), 809),
]

if __name__ == "__main__":
    hashes = []
    for nome, sufixo, cabelo, casaco, semente in QUADROS:
        gera(nome, sufixo, cabelo, casaco, semente)
        hashes.append(passe_d(nome, sufixo))
    assert len(set(hashes)) == len(hashes) == len(QUADROS) == 15
    # distinto tambem de todos os quadros que ja existiam
    todos = {}
    for arq in sorted(os.listdir(BASE)):
        if arq.endswith(".png"):
            hh = hashlib.sha256(
                open(os.path.join(BASE, arq), "rb").read()).hexdigest()
            todos.setdefault(hh, []).append(arq)
    dup = [v for v in todos.values() if len(v) > 1]
    print(f"arquivos={sum(len(v) for v in todos.values())} "
          f"hashes_distintos={len(todos)} duplicatas={dup}")
    # duplicatas pre-existentes dos aprovados (conferido no backup
    # de 144 arquivos: 142 hashes); nenhum quadro novo duplica
    assert dup == [["especial2.png", "taunt2.png"],
                   ["idle3.png", "soco2.png"]], dup
    print("OK 15 quadros novos direcao D fora dos especiais "
          "(6 *_d/*_e virar + 9 *_c cair/apanhar-aereo/tonto)")
