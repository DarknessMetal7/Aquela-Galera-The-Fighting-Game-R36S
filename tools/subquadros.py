#!/usr/bin/env python3
"""Subquadros NOVOS v1.35.0 + v1.36.0 + v1.37.0 + v1.39.0 + v1.41.0 (animacao quadro a quadro).

v1.41.0 (quadro a quadro 8 - TAUNT25/VITORIA25 + ENTRADA):
mais 2 poses novas por personagem (taunt25 da taunt2
aprovada, tronco recua/desce fechando o gesto; vitoria25
da vitoria2 aprovada, tronco desce/recua na descida da
comemoracao; 12 PNGs, 58/personagem, 348 no total),
translacao RIGIDA sem uniao, feather no quadril,
pernas/pes pixel a pixel iguais, rosto rigido. O 15
(1.39.0) era a IDA a partir de taunt/vitoria; o 25 e a
VOLTA a partir de taunt2/vitoria2. Cache teto 112->116
MEDIDO nos PNGs reais (tools/medir_cache.py): luta
2x58=116 residentes exatos, pior dupla Mushi+Alex
47,1 MB RGBA, 116 maiores 66,3 MB em 1 GB, reacesso
LRU da pior dupla sem descarte.

v1.39.0 (quadro a quadro 6 - AGACHAR/TAUNT/VITORIA): mais 2
poses novas por personagem (taunt15 da taunt aprovada, tronco
avanca na provocacao; vitoria15 da vitoria aprovada, tronco
sobe/avanca no pulo da comemoracao; 12 PNGs, 56/personagem,
336 no total), translacao RIGIDA sem uniao, feather no
quadril, pernas/pes pixel a pixel iguais, rosto rigido.
SO 2 por personagem de proposito: o cache continua teto 112
e a luta inteira usa 2x56=112 residentes (cabe exato, sem
recarregar PNG no meio da luta); o agachar avanca com os
subquadros que ja existem (agachar15/agachar25).

v1.36.0 (quadro a quadro 4 - GOLPES e PULO): mais 9 poses novas
por personagem (soco15/soco25, chute15/chute25,
especial15/especial25, pular15/pular25, agachar25; 54 PNGs) a
partir das poses de PREPARO aprovadas (soco2/chute2/especial2/
pular/pular2/agachar2): o 15 recolhe o tronco (antecipacao), o
25 avanca o tronco (follow-through/recuperacao; no pulo, subida/
apice e descida). Aqui a translacao e RIGIDA de verdade acima da
faixa (sem uniao com o original: nada de contorno duplo), feather
no quadril e pernas/pes pixel a pixel iguais abaixo da faixa.
As poses ATIVAS aprovadas (soco/chute/especial) nao sao origem
nem destino: o frame do impacto continua o sprite de sempre.

v1.37.0 (quadro a quadro 5 - APANHAR/BLOQUEAR/CAIR/LEVANTAR):
mais 7 poses novas por personagem (hit15/hit25, bloquear25,
cair15/cair25, levantar15/levantar25; 42 PNGs) das poses
aprovadas hit2/bloquear/cair2/levantar, translacao RIGIDA sem
uniao (15 recua/cai, 25 volta/prepara pra levantar), feather
no quadril, pernas/pes pixel a pixel iguais, rosto rigido.
Cache: teto 96->112 medido (luta 2x54=108 residentes, pior
dupla 46,2 MB RGBA, pior caso 112 maiores 66,5 MB << 1 GB).

Desenha 8 poses intermediarias por personagem a partir das 30
aprovadas, por transformacao LOCALIZADA com mascara: a parte de
cima do corpo (cabeca+tronco+bracos) translada RIGIDA alguns px
(respiracao/inclinacao), com feather suave na altura do quadril;
pernas/pes ficam pixel a pixel iguais (pe de apoio nao desliza)
e o rosto nao deforma (so muda de lugar junto com a cabeca, sem
morph/fluxo optico/borrar). Os 30 sprites aprovados nao sao
tocados: os subquadros sao arquivos novos (idle15, idle25,
andar15, andar25, correr15, correr25, agachar15, bloquear15).

Conferencia embutida: abaixo da faixa da mascara o subquadro e
IDENTICO ao original; acima dela e o original transladado.
Rodar de novo regenera os mesmos PNGs (6 personagens; o
Assombrado usa os mesmos sprites tingidos, como sempre).
Com argumentos, gera SO as poses nomeadas (ex.:
`python3 tools/subquadros.py taunt25 vitoria25`), sem
reescrever os subquadros ja aprovados.
"""
import os
import sys
import numpy as np
from PIL import Image

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CHARS = ["guigo", "rodolpho", "nuscas", "piu", "mushi", "alex"]
# nome novo -> (pose de origem, dx, dy) em px do canvas de origem.
# dx/dy pequenos de proposito: no tamanho de luta (216px) dao
# ~1-3px de movimento secundario, sem contorno duplo.
SUB = {
    "idle15":    ("idle",     3, -4),   # inspira: tronco sobe
    "idle25":    ("idle3",    2, -3),   # entre guarda e expira
    "andar15":   ("andar",    5, -3),   # inclinacao do contato
    "andar25":   ("andar2",   4, -4),   # passagem subindo
    "correr15":  ("correr",   7, -3),   # inclinacao da corrida
    "correr25":  ("correr2",  6, -5),   # voo subindo
    "agachar15": ("agachar",  3, -3),   # respiracao baixa
    "bloquear15": ("bloquear", 3, -2),  # guarda viva
}
BANDA = (0.50, 0.68)  # faixa do feather (fracao da altura)
# v1.36.0: golpes/pulo. 15 = recolhe (antecipacao), 25 = avanca
# (follow-through/recuperacao); pular15 tronco sobe, pular25 desce.
SUB136 = {
    "soco15":     ("soco2",     -6,  3),
    "soco25":     ("soco2",      7, -2),
    "chute15":    ("chute2",    -6,  4),
    "chute25":    ("chute2",     7,  2),
    "especial15": ("especial2", -7,  3),
    "especial25": ("especial2",  8, -3),
    "pular15":    ("pular",      4, -5),
    "pular25":    ("pular2",     6,  6),
    "agachar25":  ("agachar2",   7,  3),
}


# v1.37.0: reacao/queda. 15 = recua/absorve/cai pra tras,
# 25 = volta a cabeca/prepara pra levantar (dx+ = frente).
# v1.39.0: taunt/vitoria. 15 = tronco avanca/sobe entre a
# pose aprovada e a pose 2 (provocacao empurra, vitoria pula).
SUB139 = {
    "taunt15":   ("taunt",    4, -3),
    "vitoria15": ("vitoria",  3, -4),
}

# v1.41.0: volta do gesto. 25 sai da pose 2 aprovada com o
# tronco recuando/descendo (fecha a provocacao / desce da
# comemoracao), espelhando o 15 que avancava/subia.
SUB141 = {
    "taunt25":   ("taunt2",   -5,  3),
    "vitoria25": ("vitoria2", -3,  5),
}


SUB137 = {
    "hit15":       ("hit2",     -8,  3),
    "hit25":       ("hit2",      6, -2),
    "bloquear25":  ("bloquear", -5,  3),
    "cair15":      ("cair2",    -7,  5),
    "cair25":      ("cair2",     6, -4),
    "levantar15":  ("levantar",  4, -4),
    "levantar25":  ("levantar",  8, -7),
}


def subquadro_rigido(orig, dx, dy):
    """v1.36.0: acima da faixa e SO o original transladado (sem
    uniao/contorno duplo); na faixa, feather; abaixo, original."""
    a = np.array(orig).astype(np.float32)
    h, w = a.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    sx, sy = xs - dx, ys - dy
    valid = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
    shifted = np.zeros_like(a)
    shifted[valid] = a[sy[valid], sx[valid]]
    y0, y1 = BANDA[0] * h, BANDA[1] * h
    m = np.clip((y1 - ys) / (y1 - y0), 0, 1)
    m = m * m * (3 - 2 * m)  # smoothstep
    out = shifted * m[:, :, None] + a * (1 - m[:, :, None])
    return np.clip(out, 0, 255).astype(np.uint8), shifted, m


def subquadro(orig, dx, dy):
    a = np.array(orig).astype(np.float32)
    h, w = a.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    sx, sy = xs - dx, ys - dy
    valid = (sx >= 0) & (sx < w) & (sy >= 0) & (sy < h)
    shifted = np.zeros_like(a)
    shifted[valid] = a[sy[valid], sx[valid]]
    y0, y1 = BANDA[0] * h, BANDA[1] * h
    m = np.clip((y1 - ys) / (y1 - y0), 0, 1)
    m = m * m * (3 - 2 * m)  # smoothstep
    sa = shifted[:, :, 3:4] / 255.0 * m[:, :, None]
    out = a.copy()
    out[:, :, :3] = shifted[:, :, :3] * sa + a[:, :, :3] * (1 - sa)
    out[:, :, 3:4] = np.maximum(a[:, :, 3:4],
                                 shifted[:, :, 3:4] * m[:, :, None])
    return np.clip(out, 0, 255).astype(np.uint8), shifted, m


def main():
    todos = list(SUB.items()) + list(SUB136.items()) + \
        list(SUB137.items()) + list(SUB139.items()) + \
        list(SUB141.items())
    if len(sys.argv) > 1:  # so as poses nomeadas
        pedidos = sys.argv[1:]
        conhecidos = {nome for nome, _ in todos}
        assert set(pedidos) <= conhecidos, pedidos
        todos = [(n, v) for n, v in todos if n in pedidos]
    total = 0
    for ch in CHARS:
        pasta = os.path.join(BASE, "gamedata", "sprites", ch, "skin1")
        for nome, (src, dx, dy) in todos:
            orig = Image.open(os.path.join(pasta, src + ".png")) \
                        .convert("RGBA")
            if nome in SUB136 or nome in SUB137 or nome in SUB139 \
                    or nome in SUB141:
                arr, shifted, m = subquadro_rigido(orig, dx, dy)
            else:
                arr, shifted, m = subquadro(orig, dx, dy)
            # conferencia: pes/pernas identicos, topo transladado
            h = arr.shape[0]
            corte = int(BANDA[1] * h) + 1
            assert np.array_equal(arr[corte:], np.array(orig)[corte:]), \
                (ch, nome, "pernas mudaram")
            topo = int(BANDA[0] * h)
            # onde o subquadro desenha (alfa>0), e o original
            # transladado pixel a pixel: rosto rigido, sem morph
            desenhado = shifted[:topo, :, 3] == 255
            assert np.array_equal(arr[:topo][desenhado],
                                  shifted[:topo][desenhado]), \
                (ch, nome, "topo nao e translacao rigida")
            if nome in SUB136 or nome in SUB137 or nome in SUB139 \
                    or nome in SUB141:  # rigido sem uniao: topo = shifted
                assert np.array_equal(arr[:topo], shifted[:topo]), \
                    (ch, nome, "topo tem contorno duplo")
            # paleta 256 igual aos sprites de origem (nao incha o port)
            Image.fromarray(arr).quantize(colors=256,
                method=Image.FASTOCTREE).save(
                os.path.join(pasta, nome + ".png"), optimize=True)
            total += 1
    print("subquadros v1.35.0+v1.36.0+v1.37.0+v1.39.0+v1.41.0: "
          "%d PNGs (total geral 48+54+42+12+12=168), pes "
          "identicos e rosto rigido conferidos" % total)


if __name__ == "__main__":
    main()
