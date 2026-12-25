#!/usr/bin/env python3
"""Desenho novo do Batuta (2/6) na opcao D aprovada pelo Guigo
em 2026-12-19 20:28 (luz de borda fria discreta, direcao D:
sombreado suave, rosto limpo), folha A-E em
jogo-luta-3ds/opcoes/desenho-novo-batuta/ (opcao D, 6 quadros:
guarda -> preparacao -> carga agachada -> punho estendido com
rachadura/poeira -> retorno -> guarda).

Mesmo padrao do Darkness D (tools/desenho_d_darkness.py), so no
Batuta (rodolpho/skin1, uma skin; barba cheia, cabelo curto
castanho degrade, alargador, braco tatuado, regata/bermuda
pretas, pulseiras de tachas, sem bola roxa, sem raposa):
- Quadros-chave novos D: idle/idle2/idle3 (guarda/preparacao),
  taunt/taunt2, vitoria/vitoria2, soco2/especial2/agachar*
  (carga agachada), soco/especial (punho estendido, rachadura
  e poeira da folha, sai a espiral rosa antiga), soco25/
  especial25 (retorno), bloquear/bloquear2 (guarda).
- Intermediarios NOVOS por codigo dos quadros D (idle15/
  idle25, taunt15/taunt25, vitoria15/vitoria25, soco15,
  especial15, bloquear15/bloquear25, agachar15/agachar25):
  deformacao localizada (tronco recolhe/avanca com feather no
  quadril, barba/cabelo atrasam, pes plantados, rosto rigido).
- Restante (andar/correr/pular/chute/hit/cair/levantar):
  harmonizacao pra paleta D (compressao de croma preservando
  luma + sombreado suave), saturacao mediana antiga 0,45-0,57
  contra 0,26-0,28 da folha D. Honestidade: continua
  recombinacao fina, nao desenho novo dessas poses.
- Canvas natural da folha (sem cortar punho/pe/poeira) com
  tabela BATD_W/ancora ch1 no main.c: a largura exibida
  comprime na mesma proporcao magrinha de sempre (k=0,74 nas
  guardas, 0,85-0,88 na carga/punho estendido), corpo nao
  alarga nem encolhe. Outros 5 intactos.

Uso: python3 tools/desenho_d_batuta.py [pasta_saida]
Sem argumento, escreve em gamedata/sprites/rodolpho/skin1/.
Imprime a tabela canvas/BATD_W/ancora das poses redesenhadas.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHA_D = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes",
                       "desenho-novo-batuta",
                       "opcao-d-batuta-quadro-a-quadro.png")
SPRITES = os.path.join(BASE, "gamedata", "sprites", "rodolpho",
                       "skin1")
dd.RECORTES = [(150, 370), (420, 645), (685, 965),
               (990, 1350), (1370, 1710), (1775, 1990)]
# centro do quadril (fracao da largura) de cada pose D: ancora
TORSO = [0.52, 0.55, 0.54, 0.47, 0.43, 0.51]

# pose -> (indice D, canvas_h antigo, escala_altura, k magreza,
#          deformacao ou None)
CHAVES = {
    # guarda/preparacao (idle e inicio da carga do Punho)
    "idle":      (0, 440, 1.00, 0.74, None),
    "idle15":    (0, 440, 1.00, 0.74, (-8, 4, -6)),
    "idle2":     (5, 440, 1.00, 0.74, None),
    "idle25":    (5, 440, 1.00, 0.74, (6, -3, 5)),
    "idle3":     (1, 440, 1.00, 0.74, None),
    # provocacao: guarda -> preparacao -> volta
    "taunt":     (5, 264, 1.00, 0.74, None),
    "taunt15":   (1, 264, 1.00, 0.74, (-5, 3, -4)),
    "taunt2":    (1, 440, 1.00, 0.74, None),
    "taunt25":   (5, 440, 1.00, 0.74, (-7, 4, -6)),
    # comemoracao na guarda dele
    "vitoria":   (0, 264, 1.00, 0.74, None),
    "vitoria15": (5, 264, 1.00, 0.74, (4, -4, 5)),
    "vitoria2":  (5, 440, 1.00, 0.74, None),
    "vitoria25": (0, 440, 1.00, 0.74, (-4, 4, -5)),
    # soco/Punho Sismico: carga agachada -> estendido -> retorno
    "soco2":     (2, 440, 0.92, 0.85, None),
    "soco15":    (2, 440, 0.92, 0.85, (-10, 5, -8)),
    "soco":      (3, 416, 0.94, 0.88, None),
    "soco25":    (4, 440, 0.94, 0.88, (8, -2, 7)),
    # especial/super/MAX: mesma assinatura, sem espiral rosa
    "especial2":  (2, 440, 0.92, 0.85, None),
    "especial15": (2, 440, 0.92, 0.85, (-12, 6, -9)),
    "especial":   (3, 431, 0.96, 0.88, None),
    "especial25": (4, 440, 0.94, 0.88, (9, -3, 8)),
    # guarda fechada
    "bloquear":   (1, 249, 1.00, 0.80, None),
    "bloquear15": (1, 249, 1.00, 0.80, (-5, 3, -4)),
    "bloquear2":  (0, 440, 1.00, 0.74, None),
    "bloquear25": (1, 249, 1.00, 0.80, (5, -2, 4)),
    # agachado = carga dele (MAX comprime aqui)
    "agachar":   (2, 193, 0.92, 0.85, None),
    "agachar15": (2, 193, 0.92, 0.85, (-6, 4, -5)),
    "agachar2":  (2, 360, 0.95, 0.85, None),
    "agachar25": (2, 360, 0.97, 0.85, (7, -4, 6)),
}


def harmonizar_d(im):
    """Paleta D sobre pose aprovada: compressao de croma
    preservando luma (saturacao antiga 0,45-0,57 -> faixa da
    folha D 0,26-0,37) + sombreado suave sem borrar contorno.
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
    # rampa: cor neutra intacta, saturada mantem ~68% do croma
    fator = 1.0 - 0.32 * np.clip((sat - 0.18) / 0.45, 0, 1)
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
              f"BATD_W {tabela[nome][2]} ancora {TORSO[idx]:.2f}"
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
        if sat <= 0.40:
            im.save(os.path.join(saida, arq))
            print(f"{nome}: ja na paleta D (sat {sat:.2f}), intacta")
            continue
        harmonizar_d(im).save(os.path.join(saida, arq))
        print(f"{nome}: harmonizacao paleta D (recombinacao)")
    print("TABELA", tabela)


if __name__ == "__main__":
    main()
