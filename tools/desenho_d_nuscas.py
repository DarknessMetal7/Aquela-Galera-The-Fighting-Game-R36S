#!/usr/bin/env python3
"""Desenho novo do Nuscas (3/6) na opcao D aprovada pelo Guigo
em 2026-12-19 20:52 (luz de borda fria azulada no cabelo/
ombros, sombreado suave, rosto limpo), folha A-E em
jogo-luta-3ds/opcoes/desenho-novo-nuscas/ (opcao D, 6 quadros:
assinatura relaxada tipo Ramon chamando com a mao aberta ->
preparacao agachado torcendo o tronco -> giro baixo com rastro
de folhas de samambaia -> giro alto com anel de folhas ->
retorno/pouso com folhas assentando -> guarda de luta).

Mesmo padrao do Darkness D/Batuta D, so no Nuscas
(nuscas/skin1, uma skin; cabelo cacheado preto volumoso, barba
cheia, camiseta verde/oliva lisa, calca cargo escura, magrinho
na proporcao do Darkness, ZERO computador/janela verde de erro
-- a janela verde antiga do especial/vitoria sai --, zero
casaco, zero touca, sem raposa):
- Quadros-chave novos D: idle (guarda), idle2 (retorno),
  idle3 (preparacao), taunt/taunt2 e vitoria/vitoria2
  (assinatura chamando), soco (punho do retorno), soco2/
  especial2/chute2 (preparacao), especial15 (giro baixo),
  especial/chute (giro alto com anel de folhas), especial25/
  chute25 (retorno), bloquear/bloquear2 (guarda/preparacao),
  agachar (giro baixo), agachar2 (preparacao agachada).
- Intermediarios NOVOS por codigo dos quadros D (idle15/
  idle25, taunt15/taunt25, vitoria15/vitoria25, soco15/
  soco25, chute15, bloquear15/bloquear25, agachar15/
  agachar25): deformacao localizada (tronco recolhe/avanca
  com feather no quadril, cabelo/barba atrasam, pes
  plantados, rosto rigido).
- Restante (andar/correr/pular/hit/cair/levantar):
  harmonizacao pra paleta D (compressao de croma preservando
  luma + sombreado suave), saturacao mediana antiga 0,34-0,46
  contra 0,28-0,42 da folha D. Honestidade: continua
  recombinacao fina, nao desenho novo dessas poses.
- Canvas natural da folha (sem cortar pe/folhas) com tabela
  NUSD_W/ancora ch2 no main.c: a largura exibida comprime na
  mesma proporcao magrinha de sempre (k=0,74 na guarda -- idle
  exibido 98px, igual a referencia --, 0,85-0,88 no giro),
  corpo nao alarga nem encolhe. Outros 5 intactos.

Uso: python3 tools/desenho_d_nuscas.py [pasta_saida]
Sem argumento, escreve em gamedata/sprites/nuscas/skin1/.
Imprime a tabela canvas/NUSD_W/ancora das poses redesenhadas.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHA_D = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes",
                       "desenho-novo-nuscas",
                       "opcao-d-nuscas-quadro-a-quadro.png")
SPRITES = os.path.join(BASE, "gamedata", "sprites", "nuscas",
                       "skin1")
dd.RECORTES = [(150, 385), (390, 640), (645, 1010),
               (1010, 1405), (1405, 1730), (1730, 2000)]
# centro do quadril (fracao da largura) de cada pose D: ancora
TORSO = [0.42, 0.48, 0.34, 0.36, 0.40, 0.52]

# pose -> (indice D, canvas_h = DARK_H da pose, escala_altura,
#          k magreza, deformacao ou None)
CHAVES = {
    # guarda -> retorno -> preparacao (respiracao do idle)
    "idle":      (5, 440, 1.00, 0.74, None),
    "idle15":    (5, 440, 1.00, 0.74, (-8, 4, -6)),
    "idle2":     (4, 440, 1.00, 0.74, None),
    "idle25":    (4, 440, 1.00, 0.74, (6, -3, 5)),
    "idle3":     (1, 440, 1.00, 0.74, None),
    # provocacao: assinatura chamando com a mao aberta
    "taunt":     (0, 247, 1.00, 0.74, None),
    "taunt15":   (0, 247, 1.00, 0.74, (-5, 3, -4)),
    "taunt2":    (0, 440, 1.00, 0.74, None),
    "taunt25":   (5, 440, 1.00, 0.74, (-7, 4, -6)),
    # comemoracao na assinatura (sai a janela verde antiga)
    "vitoria":   (0, 261, 1.00, 0.74, None),
    "vitoria15": (0, 261, 1.00, 0.74, (4, -4, 5)),
    "vitoria2":  (0, 440, 1.00, 0.74, None),
    "vitoria25": (5, 440, 1.00, 0.74, (-4, 4, -5)),
    # soco curto: preparacao -> punho do retorno -> guarda
    "soco2":     (1, 440, 1.00, 0.74, None),
    "soco15":    (5, 440, 1.00, 0.74, (-10, 5, -8)),
    "soco":      (4, 381, 0.94, 0.85, None),
    "soco25":    (5, 440, 1.00, 0.74, (8, -2, 7)),
    # chute: preparacao -> giro baixo -> giro alto -> retorno
    "chute2":    (1, 440, 1.00, 0.74, None),
    "chute15":   (2, 440, 0.92, 0.85, (-10, 5, -8)),
    "chute":     (3, 383, 0.96, 0.88, None),
    "chute25":   (4, 440, 1.00, 0.74, None),
    # especial/super/MAX: giro samambaia da folha, sem janela
    "especial2":  (1, 440, 1.00, 0.74, None),
    "especial15": (2, 440, 0.92, 0.85, None),
    "especial":   (3, 418, 0.96, 0.88, None),
    "especial25": (4, 440, 1.00, 0.74, None),
    # guarda fechada
    "bloquear":   (5, 244, 1.00, 0.80, None),
    "bloquear15": (5, 244, 1.00, 0.80, (-5, 3, -4)),
    "bloquear2":  (1, 440, 1.00, 0.74, None),
    "bloquear25": (5, 244, 1.00, 0.80, (5, -2, 4)),
    # agachado: giro baixo no fundo, preparacao na subida
    "agachar":   (2, 204, 0.92, 0.85, None),
    "agachar15": (2, 204, 0.92, 0.85, (-6, 4, -5)),
    "agachar2":  (1, 360, 0.95, 0.80, None),
    "agachar25": (1, 360, 0.97, 0.80, (7, -4, 6)),
}


def harmonizar_d(im):
    """Paleta D sobre pose aprovada: compressao de croma
    preservando luma (saturacao antiga 0,34-0,46 -> faixa da
    folha D 0,28-0,42) + sombreado suave sem borrar contorno.
    Alfa/dimensoes/silhueta intactos."""
    rgb = im.convert("RGB")
    suave = rgb.filter(ImageFilter.MedianFilter(3)).filter(
        ImageFilter.GaussianBlur(0.7))
    a = np.asarray(rgb).astype(float)
    b = np.asarray(suave).astype(float)
    out = a * 0.62 + b * 0.38
    luma = (0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] +
            0.114 * out[:, :, 2])[:, :, None]
    mx = out.max(2, keepdims=True)
    mn = out.min(2, keepdims=True)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    # rampa: cor neutra intacta, saturada mantem ~78% do croma
    fator = 1.0 - 0.22 * np.clip((sat - 0.18) / 0.45, 0, 1)
    out = luma + (out - luma) * fator
    alfa = np.asarray(im.getchannel("A"))
    return Image.fromarray(
        np.dstack([np.clip(out, 0, 255), alfa]).astype(np.uint8),
        "RGBA")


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
              f"NUSD_W {tabela[nome][2]} ancora {TORSO[idx]:.2f}"
              + (" intermediario codigo" if defo
                 else " quadro-chave"))
    for arq in sorted(os.listdir(SPRITES)):
        nome = arq[:-4]
        if nome in CHAVES or not arq.endswith(".png"):
            continue
        im = Image.open(os.path.join(SPRITES, arq)).convert("RGBA")
        # sonda anti-repetir: ja harmonizada (saturacao na faixa
        # D) nao harmoniza de novo
        a = np.asarray(im).astype(float)
        m = a[:, :, 3] > 128
        rgb = a[:, :, :3][m]
        sat = np.median((rgb.max(1) - rgb.min(1)) /
                        np.maximum(rgb.max(1), 1))
        if sat <= 0.32:
            im.save(os.path.join(saida, arq))
            print(f"{nome}: ja na paleta D (sat {sat:.2f}), intacta")
            continue
        harmonizar_d(im).save(os.path.join(saida, arq))
        print(f"{nome}: harmonizacao paleta D (recombinacao, "
              f"sat {sat:.2f})")
    print("TABELA", tabela)


if __name__ == "__main__":
    main()
