#!/usr/bin/env python3
"""Desenho novo de CORRER, AGACHAR e BLOQUEAR dos seis
(v2.27.0), folhas compartilhadas
jogo-luta-3ds/opcoes/desenho-novo-<personagem>/
corpo-correr-agachar-bloquear-guarda.png (2048x1232,
4 linhas x 6 quadros: CORRER/AGACHAR/BLOQUEAR/GUARDA),
nas direcoes aprovadas Darkness D, Batuta D, Nuscas D,
Alex D, Piu C (cordao reto/centrado), Mushi E.
Ordem Darkness -> Batuta -> Nuscas -> Alex -> Piu -> Mushi.

Auditoria v2.26.0: correr era a recombinacao harmonizada
antiga (correr~correr15 e correr2~correr25 quase duplicados,
*_W=0 nos seis); agachar/bloquear vinham da folha de
assinatura (duplicados, samambaia do Nuscas no agachar,
halo do Mushi, Darkness bloqueando de bracos baixos).
Virar/dash/esquiva/tonto nao tem slot proprio (58/personagem,
cache teto 116): sao clips de transformacao sobre estas
poses-base (virar-agachado=agachar, virar-guarda=bloquear,
virar-correndo=correr, dash-frente=correr, dash-tras/
esquiva=agachar2+cair2+levantar, tonto=hit/idle3 ja novos
na v2.26.0) -- trocando a base, fecham junto; o clip em si
segue transformacao, declarado.

Mapeamento nos slots existentes (nenhum slot novo):
- CORRER q1 contato -> correr, q2 passagem -> correr15,
  q4 passagem outro pe -> correr2, q5 recolhido ->
  correr25, q3 voo largo -> correr3 (ciclo do motor:
  contato->15->passagem->25->voo). q6 contato outro pe
  nao entra (o ciclo reusa as 5).
- AGACHAR q2 descendo -> agachar, q3 agachado ->
  agachar15, q4 fundo recolhido -> agachar25 (preparo),
  q5 inclinado ativo -> agachar2 (ativo baixo, pouso,
  esquiva/dash-tras). q1 em pe/q6 subindo nao entram
  (transicao ja tem clip proprio).
- BLOQUEAR q3 bloqueio -> bloquear, q4 absorve ->
  bloquear25, q5 firme -> bloquear2, q2 fechando ->
  bloquear15. Mushi excecao: soco dele usa bloquear/
  bloquear2 como palma de judo, entao bloquear=GUARDA q1
  (palmas), bloquear2=GUARDA q2, bloquear25=BLOQUEAR q4
  (absorve), bloquear15=BLOQUEAR q2.
Escala: esc por quadro = 216*(altura do quadro/altura em
pe da folha)/POSE_ALT, clamp 0,78-1,00, pra agachado fundo
nao inflar nem voo encolher; canvas natural, compressao
magrinha de sempre, ancora no tronco. Honestidade: folhas
geradas, nao desenho a mao quadro a quadro KOF 2002.

Uso: python3 tools/corpo_correr_agachar_bloquear_v227.py [saida]
Sem argumento escreve em gamedata/sprites/<pers>/skin1/.
Imprime a tabela (canvas, *_W, ancora) em JSON.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd
from corpo_andar_pular_apanhar_cair_v226 import (ancora_de,
                                                 extrair_linha)

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHAS = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes")

# (folha, pasta sprite, ch, fator k) -- ordem do Guigo
PERSONAGENS = [
    ("darkness", "guigo", 0, 0.88),
    ("batuta", "rodolpho", 1, 1.00),
    ("nuscas", "nuscas", 2, 1.00),
    ("alex", "alex", 5, 0.96),
    ("piu", "piu", 3, 1.00),
    ("mushi", "mushi", 4, 1.00),
]

CANVAS_H = {  # DARK_H das poses tocadas
    "correr": 360, "correr15": 360, "correr2": 440,
    "correr25": 440, "correr3": 440,
    "agachar": 204, "agachar15": 204, "agachar25": 360,
    "agachar2": 360,
    "bloquear": 244, "bloquear15": 244, "bloquear25": 244,
    "bloquear2": 440,
}
POSE_ALT = {
    "correr": 198, "correr15": 198, "correr2": 208,
    "correr25": 208, "correr3": 208,
    "agachar": 132, "agachar15": 132, "agachar25": 142,
    "agachar2": 142,
    "bloquear": 200, "bloquear15": 200, "bloquear25": 200,
    "bloquear2": 210,
}
# pose -> (linha, quadro 1..6, k magreza)
MAPA = {
    "correr":      ("correr", 1, 0.88),
    "correr15":    ("correr", 2, 0.88),
    "correr2":     ("correr", 4, 0.88),
    "correr25":    ("correr", 5, 0.88),
    "correr3":     ("correr", 3, 0.88),
    "agachar":     ("agachar", 2, 1.00),
    "agachar15":   ("agachar", 3, 1.00),
    "agachar25":   ("agachar", 4, 1.00),
    "agachar2":    ("agachar", 5, 1.00),
    "bloquear":    ("bloquear", 3, 0.95),
    "bloquear15":  ("bloquear", 2, 0.95),
    "bloquear25":  ("bloquear", 4, 0.95),
    "bloquear2":   ("bloquear", 5, 0.95),
}
MAPA_MUSHI = dict(MAPA)
MAPA_MUSHI.update({
    "bloquear":    ("guarda", 1, 0.95),
    "bloquear2":   ("guarda", 2, 0.95),
})


def main():
    saida_base = sys.argv[1] if len(sys.argv) > 1 else None
    tabela = {}
    for folha, pasta, ch, fator_k in PERSONAGENS:
        linhas = {}
        for linha in ("correr", "agachar", "bloquear", "guarda"):
            caminho = os.path.join(
                FOLHAS, "desenho-novo-" + folha,
                "corpo-%s-v227.png" % linha)
            linhas[linha] = extrair_linha(caminho)
        href = max(im.height for linha in ("bloquear", "guarda")
                   for im in linhas[linha])
        mapa = MAPA_MUSHI if pasta == "mushi" else MAPA
        saida = (os.path.join(saida_base, pasta) if saida_base else
                 os.path.join(BASE, "gamedata", "sprites", pasta,
                              "skin1"))
        os.makedirs(saida, exist_ok=True)
        tabela[pasta] = {"ch": ch, "href": href, "poses": {}}
        for pose, (linha, q, k) in mapa.items():
            im = linhas[linha][q - 1]
            ch_h = CANVAS_H[pose]
            esc = 216.0 * (im.height / href) / POSE_ALT[pose]
            esc = min(1.00, max(0.78, esc))
            anc = ancora_de(im, pose)
            cw = dd.largura_natural(im, ch_h, esc)
            out = dd.encaixar(im, cw, ch_h, anc, anc, esc)
            out.save(os.path.join(saida, pose + ".png"))
            w = int(round(cw * k * fator_k))
            tabela[pasta]["poses"][pose] = {
                "canvas": [cw, ch_h], "W": w,
                "anc": int(round(anc * 100)),
                "esc": round(esc, 3),
                "fonte": "%s q%d" % (linha, q)}
            print("%s %s: %s q%d canvas %dx%d W %d ancora %d "
                  "esc %.2f" % (pasta, pose, linha, q, cw, ch_h,
                                w, round(anc * 100), esc))
    print("TABELA_JSON " + json.dumps(tabela))


if __name__ == "__main__":
    main()
