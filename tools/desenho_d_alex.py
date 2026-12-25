#!/usr/bin/env python3
"""Desenho novo do Alex (4/6) na opcao D aprovada pelo Guigo
em 2026-12-19 21:22 (sombreado suave, rosto limpo, luz de
borda azul fria), folha A-E em
jogo-luta-3ds/opcoes/desenho-novo-alex/ (opcao D, 6 quadros:
assinatura poser apontando -> preparacao baixa -> avanco/
sumico com fantasmas azuis -> corte pelas costas com arco
azul -> retorno -> guarda).

Mesmo padrao do Darkness/Batuta/Nuscas D, so no Alex
(alex/skin1, uma skin; bandana azul, camiseta preta lisa SEM
escrita METAL, sem paleto mafioso/chapeu/chama/punho de fogo,
poser dramatico, magrinho na proporcao do Darkness, sem
raposa):
- Quadros-chave novos D: idle (guarda), idle2 (retorno),
  idle3 (preparacao), taunt/taunt2 e vitoria/vitoria2
  (assinatura apontando), soco (punho do retorno), soco2/
  especial2/chute2 (preparacao), especial15 (avanco com
  fantasmas), especial (corte com arco azul, sai o punho de
  fogo antigo), especial25/chute25 (retorno), bloquear
  (guarda), bloquear2 (preparacao), agachar/agachar2
  (preparacao baixa).
- Intermediarios NOVOS por codigo dos quadros D (idle15/
  idle25, taunt15/taunt25, vitoria15/vitoria25, soco15/
  soco25, chute15, bloquear15/bloquear25, agachar15/
  agachar25): deformacao localizada (tronco recolhe/avanca
  com feather no quadril, pontas da bandana atrasam, pes
  plantados, rosto rigido).
- Restante (andar/correr/pular/chute/hit/cair/levantar):
  limpeza do visual sujo (colete/gravata/camisa branca viram
  camiseta preta lisa por repintura de cor preservando o
  sombreado) + harmonizacao pra paleta D. Honestidade:
  continua recombinacao fina, nao desenho novo dessas poses.
- Canvas natural da folha com tabela ALEXD_W/ancora ch5 no
  main.c: largura exibida comprime na proporcao magrinha de
  sempre (k=0,56 guarda/retorno/preparacao -- a folha tem base
  larga --, 0,62 assinatura, 0,85-0,88 avanco/corte),
  corpo nao alarga nem encolhe. Outros 5 intactos.

Uso: python3 tools/desenho_d_alex.py [pasta_saida]
Sem argumento, escreve em gamedata/sprites/alex/skin1/.
"""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd
from desenho_d_nuscas import harmonizar_d

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHA_D = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes",
                       "desenho-novo-alex",
                       "opcao-d-alex-quadro-a-quadro.png")
SPRITES = os.path.join(BASE, "gamedata", "sprites", "alex", "skin1")
dd.RECORTES = [(170, 435), (440, 632), (650, 1045),
               (1050, 1425), (1430, 1685), (1690, 1995)]
# centro do quadril (fracao da largura) de cada pose D: ancora
TORSO = [0.32, 0.42, 0.60, 0.34, 0.45, 0.52]

# pose -> (indice D, canvas_h = DARK_H da pose, escala_altura,
#          k magreza, deformacao ou None)
CHAVES = {
    "idle":      (5, 440, 1.00, 0.56, None),
    "idle15":    (5, 440, 1.00, 0.56, (-8, 4, -6)),
    "idle2":     (4, 440, 1.00, 0.56, None),
    "idle25":    (4, 440, 1.00, 0.56, (6, -3, 5)),
    "idle3":     (1, 440, 1.00, 0.56, None),
    "taunt":     (0, 247, 1.00, 0.62, None),
    "taunt15":   (0, 247, 1.00, 0.62, (-5, 3, -4)),
    "taunt2":    (0, 440, 1.00, 0.62, None),
    "taunt25":   (5, 440, 1.00, 0.56, (-7, 4, -6)),
    "vitoria":   (0, 261, 1.00, 0.62, None),
    "vitoria15": (0, 261, 1.00, 0.62, (4, -4, 5)),
    "vitoria2":  (0, 440, 1.00, 0.62, None),
    "vitoria25": (5, 440, 1.00, 0.56, (-4, 4, -5)),
    "soco2":     (1, 440, 1.00, 0.56, None),
    "soco15":    (5, 440, 1.00, 0.56, (-10, 5, -8)),
    "soco":      (4, 381, 0.94, 0.70, None),
    "soco25":    (5, 440, 1.00, 0.56, (8, -2, 7)),
    "chute2":    (1, 440, 1.00, 0.56, None),
    "chute15":   (2, 440, 0.92, 0.85, (-10, 5, -8)),
    "chute25":   (4, 440, 1.00, 0.56, None),
    "especial2":  (1, 440, 1.00, 0.56, None),
    "especial15": (2, 440, 0.92, 0.85, None),
    "especial":   (3, 418, 0.96, 0.88, None),
    "especial25": (4, 440, 1.00, 0.56, None),
    "bloquear":   (5, 244, 1.00, 0.80, None),
    "bloquear15": (5, 244, 1.00, 0.80, (-5, 3, -4)),
    "bloquear2":  (1, 440, 1.00, 0.56, None),
    "bloquear25": (5, 244, 1.00, 0.80, (5, -2, 4)),
    "agachar":   (1, 204, 0.92, 0.85, None),
    "agachar15": (1, 204, 0.92, 0.85, (-6, 4, -5)),
    "agachar2":  (1, 360, 0.95, 0.65, None),
    "agachar25": (1, 360, 0.97, 0.65, (7, -4, 6)),
}


def limpar_visual_sujo(im):
    """Colete/gravata/camisa branca antigos -> camiseta preta
    lisa: repinta so essas cores preservando o sombreado
    (luma), sem tocar pele/bandana/calca. Alfa intacto."""
    a = np.asarray(im).astype(float)
    rgb, al = a[:, :, :3], a[:, :, 3]
    h, w = al.shape
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    mx, mn = rgb.max(2), rgb.min(2)
    yy = np.mgrid[0:h, 0:w][0]
    gravata = (r > 35) & (r < 175) & (g < r * 0.45) & \
              (b < r * 0.75) & (yy > h * 0.10)
    camisa = (luma > 105) & ((mx - mn) < 42) & (yy > h * 0.16)
    colete = (b >= r) & ((b - r) <= 18) & (luma < 72)
    out = rgb.copy()
    for mask, escala in [(gravata, 0.55), (camisa, 0.22),
                         (colete, 0.82)]:
        m = mask & (al > 10)
        vals = np.clip(luma[:, :, None] * escala *
                       np.array([0.92, 0.95, 1.08]), 0, 255)
        out[m] = vals[m]
    return Image.fromarray(
        np.dstack([out, al]).astype(np.uint8), "RGBA")


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else SPRITES
    os.makedirs(saida, exist_ok=True)
    poses = dd.extrair_folha_d(FOLHA_D)
    print("poses D extraidas:", [p.size for p in poses])
    tabela = {}
    for nome, (idx, ch, esc, k, defo) in CHAVES.items():
        im = poses[idx]
        if defo:
            kk = ch / im.height
            im = dd.deformar(im, defo[0] * kk, defo[1] * kk,
                             defo[2] * kk)
        cw = dd.largura_natural(poses[idx], ch, esc)
        out = dd.encaixar(im, cw, ch, TORSO[idx], TORSO[idx], esc)
        out.save(os.path.join(saida, nome + ".png"))
        tabela[nome] = (cw, ch, int(round(cw * k)),
                        int(round(TORSO[idx] * 100)))
        print(f"{nome}: D{idx + 1} canvas {cw}x{ch} "
              f"ALEXD_W {tabela[nome][2]} ancora {TORSO[idx]:.2f}"
              + (" intermediario codigo" if defo
                 else " quadro-chave"))
    for arq in sorted(os.listdir(SPRITES)):
        nome = arq[:-4]
        if nome in CHAVES or not arq.endswith(".png"):
            continue
        im = Image.open(os.path.join(SPRITES, arq)).convert("RGBA")
        harmonizar_d(limpar_visual_sujo(im)).save(
            os.path.join(saida, arq))
        print(f"{nome}: limpeza colete/gravata + paleta D "
              f"(recombinacao)")
    print("TABELA", tabela)


if __name__ == "__main__":
    main()
