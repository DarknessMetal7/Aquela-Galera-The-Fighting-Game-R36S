#!/usr/bin/env python3
"""Desenho novo do Piu (5/6) na opcao C aprovada pelo Guigo
em 2026-12-19 21:47 (sombras mais profundas, um pouco mais
escura/contrastada -- NAO converter pra D), folha A-E em
jogo-luta-3ds/opcoes/desenho-novo-piu/ (opcao C, 6 quadros:
assinatura relaxada/boba apontando o dedo de maos livres ->
preparacao agachado armando o soco -> golpe saindo com nota
musical no punho -> golpe ativo com rastro de notas ->
retorno -> guarda).

Mesmo padrao das levas anteriores, so no Piu (piu/skin1, uma
skin; bone azul/branco pra tras, camiseta e jeans azuis,
cordao dourado reto/simetrico/centrado com pingente no centro
do peito nos quadros em que aparece, sem embleminha na manga,
magrinho na proporcao do Darkness, sem raposa):
- Quadros-chave novos C: idle (guarda), idle2 (retorno),
  idle3 (preparacao), taunt/taunt2 e vitoria/vitoria2
  (assinatura apontando), soco2/especial2/chute2/agachar2/
  bloquear2 (preparacao), soco/especial15/chute15 (golpe
  saindo, nota no punho), especial (golpe ativo, rastro de
  notas -- sai o teclado antigo), soco25/especial25/chute25
  (retorno), bloquear (guarda), agachar (preparacao baixa).
  Nota musical SO nos quadros do golpe; nenhum teclado.
- Intermediarios NOVOS por codigo dos quadros C (idle15/
  idle25, taunt15/taunt25, vitoria15/vitoria25, soco15,
  bloquear15/bloquear25, agachar15/agachar25): deformacao
  localizada (tronco recolhe/avanca com feather no quadril,
  bone/cordao atrasam, pes plantados, rosto rigido).
- Restante (andar/correr/pular/chute/hit/cair/levantar):
  harmonizacao pra paleta C (mais escura/contrastada que a
  antiga: lum mediana da folha 75 contra ~82 das poses) +
  limpeza de componentes soltos (notas fora do golpe). O
  chute ativo mantem as notas dele (quadro do golpe).
  Honestidade: continua recombinacao fina, nao desenho novo
  dessas poses nem mao a mao padrao KOF 2002.
- Canvas natural da folha com tabela PIUC_W/ancora ch3 no
  main.c: largura exibida comprime na proporcao magrinha de
  sempre (k=0,60 guarda/retorno/preparacao -- a folha tem
  base larga --, 0,62 assinatura, 0,85 golpe/rastro), corpo
  nao alarga nem encolhe. Outros 5 intactos.

Uso: python3 tools/desenho_c_piu.py [pasta_saida]
Sem argumento, escreve em gamedata/sprites/piu/skin1/.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import label

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHA_C = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes",
                       "desenho-novo-piu",
                       "opcao-c-piu-quadro-a-quadro.png")
SPRITES = os.path.join(BASE, "gamedata", "sprites", "piu", "skin1")
dd.RECORTES = [(170, 425), (425, 630), (630, 1010),
               (1010, 1435), (1435, 1725), (1725, 1970)]
# centro do quadril (fracao da largura) de cada pose C: ancora
TORSO = [0.32, 0.40, 0.29, 0.30, 0.45, 0.46]

# pose -> (indice C, canvas_h = DARK_H da pose, escala_altura,
#          k magreza, deformacao ou None)
CHAVES = {
    "idle":      (5, 440, 1.00, 0.60, None),
    "idle15":    (5, 440, 1.00, 0.60, (-8, 4, -6)),
    "idle2":     (4, 440, 1.00, 0.60, None),
    "idle25":    (4, 440, 1.00, 0.60, (6, -3, 5)),
    "idle3":     (1, 440, 1.00, 0.60, None),
    "taunt":     (0, 247, 1.00, 0.62, None),
    "taunt15":   (0, 247, 1.00, 0.62, (-5, 3, -4)),
    "taunt2":    (0, 440, 1.00, 0.62, None),
    "taunt25":   (5, 440, 1.00, 0.60, (-7, 4, -6)),
    "vitoria":   (0, 261, 1.00, 0.62, None),
    "vitoria15": (0, 261, 1.00, 0.62, (4, -4, 5)),
    "vitoria2":  (0, 440, 1.00, 0.62, None),
    "vitoria25": (5, 440, 1.00, 0.60, (-4, 4, -5)),
    # soco: preparacao -> golpe saindo (nota) -> retorno
    "soco2":     (1, 440, 1.00, 0.60, None),
    "soco15":    (1, 440, 1.00, 0.60, (10, -3, 7)),
    "soco":      (2, 381, 0.94, 0.85, None),
    "soco25":    (4, 440, 1.00, 0.60, None),
    # chute: preparacao -> golpe saindo (nota) -> retorno;
    # o chute ativo antigo fica harmonizado (notas do golpe)
    "chute2":    (1, 440, 1.00, 0.60, None),
    "chute15":   (2, 440, 0.92, 0.85, None),
    "chute25":   (4, 440, 1.00, 0.60, None),
    # especial/beat/super: preparacao -> saindo -> ativo com
    # rastro de notas (sem teclado) -> retorno
    "especial2":  (1, 440, 1.00, 0.60, None),
    "especial15": (2, 440, 0.92, 0.85, None),
    "especial":   (3, 418, 0.96, 0.85, None),
    "especial25": (4, 440, 1.00, 0.60, None),
    "bloquear":   (5, 244, 1.00, 0.82, None),
    "bloquear15": (5, 244, 1.00, 0.82, (-5, 3, -4)),
    "bloquear2":  (1, 440, 1.00, 0.60, None),
    "bloquear25": (5, 244, 1.00, 0.82, (5, -2, 4)),
    "agachar":   (1, 204, 0.92, 0.85, None),
    "agachar15": (1, 204, 0.92, 0.85, (-6, 4, -5)),
    "agachar2":  (1, 360, 0.95, 0.65, None),
    "agachar25": (1, 360, 0.97, 0.65, (7, -4, 6)),
}


def harmonizar_c(im):
    """Paleta C sobre pose aprovada: sombreado suave sem
    borrar contorno + curva mais escura/contrastada (sombras
    profundas da folha C, lum mediana 75 contra ~82 antiga),
    croma levemente contido. Alfa/silhueta intactos."""
    rgb = im.convert("RGB")
    suave = rgb.filter(ImageFilter.MedianFilter(3)).filter(
        ImageFilter.GaussianBlur(0.7))
    a = np.asarray(rgb).astype(float)
    b = np.asarray(suave).astype(float)
    out = a * 0.62 + b * 0.38
    luma = (0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] +
            0.114 * out[:, :, 2])[:, :, None]
    out = luma + (out - luma) * 0.78
    out = np.clip((out - 128.0) * 1.08 + 120.0, 0, 255)
    alfa = np.asarray(im.getchannel("A"))
    return Image.fromarray(
        np.dstack([out, alfa]).astype(np.uint8), "RGBA")


def limpar_soltos(im, nome):
    """Remove componentes soltos grandes (notas fora do
    golpe); o chute ativo mantem as notas (quadro do golpe).
    Devolve (imagem, pixels removidos)."""
    if nome == "chute":
        return im, 0
    a = np.asarray(im).copy()
    lab, n = label(a[:, :, 3] > 160)
    if n <= 1:
        return im, 0
    tamanhos = [(lab == i).sum() for i in range(1, n + 1)]
    maior = int(np.argmax(tamanhos)) + 1
    removidos = 0
    for i, t in enumerate(tamanhos, 1):
        if i != maior and t > 60:
            a[lab == i, 3] = 0
            removidos += int(t)
    return Image.fromarray(a, "RGBA"), removidos


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else SPRITES
    os.makedirs(saida, exist_ok=True)
    poses = dd.extrair_folha_d(FOLHA_C)
    print("poses C extraidas:", [p.size for p in poses])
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
        print(f"{nome}: C{idx + 1} canvas {cw}x{ch} "
              f"PIUC_W {tabela[nome][2]} ancora {TORSO[idx]:.2f}"
              + (" intermediario codigo" if defo
                 else " quadro-chave"))
    for arq in sorted(os.listdir(SPRITES)):
        nome = arq[:-4]
        if nome in CHAVES or not arq.endswith(".png"):
            continue
        im = Image.open(os.path.join(SPRITES, arq)).convert("RGBA")
        im, removidos = limpar_soltos(im, nome)
        harmonizar_c(im).save(os.path.join(saida, arq))
        print(f"{nome}: harmonizacao paleta C (recombinacao)"
              + (f", soltos removidos {removidos}px"
                 if removidos else ""))
    print("TABELA", tabela)


if __name__ == "__main__":
    main()
