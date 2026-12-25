#!/usr/bin/env python3
"""Desenho novo do Mushi (6/6, ultimo) na opcao E aprovada pelo
Guigo em 2026-12-19 22:23 (luz de borda quente dourada,
dramatica, direcao sombreado suave/rosto limpo), folha A-E em
jogo-luta-3ds/opcoes/desenho-novo-mushi/ (opcao E, 6 quadros:
guarda de pegada de judo maos abertas -> preparacao agachado
alcancando -> pegada fechada -> empurrao de palma que joga
longe -> retorno -> guarda de punhos).

Mesmo padrao das levas anteriores, so no Mushi (mushi/skin1,
uma skin; camiseta vermelha lisa, SEM avental de tatuador,
SEM raio azul -- sai o raio antigo do especial/vitoria --,
cabelo preto cacheado, bigode/cavanhaque leves, magrinho na
proporcao do Darkness, sem raposa):
- Quadros-chave novos E: idle (guarda de pegada), idle2
  (retorno), idle3 (guarda de punhos), taunt/taunt2 e
  vitoria/vitoria2 (assinatura de pegada), soco2/especial2/
  chute2/bloquear2/agachar2 (preparacao agachado alcancando),
  especial15 (pegada fechada), soco/especial (empurrao de
  palma), soco25/especial25/chute25 (retorno), bloquear
  (guarda de pegada), agachar (preparacao baixa).
- Intermediarios NOVOS por codigo dos quadros E (idle15/
  idle25, taunt15/taunt25, vitoria15/vitoria25, soco15,
  chute15, bloquear15/bloquear25, agachar15/agachar25):
  deformacao localizada (tronco recolhe/avanca com feather
  no quadril, cabelo atrasa, pes plantados, rosto rigido).
- Restante (andar/correr/pular/chute/hit/cair/levantar):
  harmonizacao pra paleta E (sombreado suave + curva quente
  + luz de borda dourada na silhueta) e limpeza de soltos/
  raio azul. Honestidade: continua recombinacao fina, nao
  desenho novo dessas poses nem mao a mao padrao KOF 2002.
- Canvas natural da folha com tabela MUSHIE_W/ancora ch4 no
  main.c: largura exibida comprime na proporcao magrinha de
  sempre (k=0,60 guarda/retorno/preparacao -- a folha tem
  base larga --, 0,62 assinatura, 0,85 empurrao), corpo nao
  alarga nem encolhe. Outros 5 intactos.

Uso: python3 tools/desenho_e_mushi.py [pasta_saida]
Sem argumento, escreve em gamedata/sprites/mushi/skin1/.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_erosion, label

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHA_E = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes",
                       "desenho-novo-mushi",
                       "opcao-e-mushi-quadro-a-quadro.png")
SPRITES = os.path.join(BASE, "gamedata", "sprites", "mushi", "skin1")
# recortes nas folgas entre poses; E2/E3 se sobrepoem em x
# (mao da preparacao x pe de tras da pegada, alturas diferentes):
# o fragmento vizinho encosta na borda e a extracao descarta
dd.RECORTES = [(155, 410), (410, 675), (610, 905),
               (960, 1380), (1380, 1690), (1690, 1990)]
# centro do quadril (fracao da largura extraida) de cada pose E
TORSO = [0.42, 0.42, 0.55, 0.40, 0.46, 0.55]

# pose -> (indice E, canvas_h = DARK_H da pose, escala_altura,
#          k magreza, deformacao ou None)
CHAVES = {
    "idle":      (0, 440, 1.00, 0.60, None),
    "idle15":    (0, 440, 1.00, 0.60, (-8, 4, -6)),
    "idle2":     (4, 440, 1.00, 0.60, None),
    "idle25":    (4, 440, 1.00, 0.60, (6, -3, 5)),
    "idle3":     (5, 440, 1.00, 0.60, None),
    "taunt":     (0, 247, 1.00, 0.62, None),
    "taunt15":   (0, 247, 1.00, 0.62, (-5, 3, -4)),
    "taunt2":    (0, 440, 1.00, 0.62, None),
    "taunt25":   (5, 440, 1.00, 0.60, (-7, 4, -6)),
    "vitoria":   (0, 261, 1.00, 0.62, None),
    "vitoria15": (0, 261, 1.00, 0.62, (4, -4, 5)),
    "vitoria2":  (0, 440, 1.00, 0.62, None),
    "vitoria25": (5, 440, 1.00, 0.60, (-4, 4, -5)),
    # soco = empurrao de palma de judo
    "soco2":     (1, 440, 1.00, 0.60, None),
    "soco15":    (1, 440, 1.00, 0.60, (10, -3, 7)),
    "soco":      (3, 381, 0.94, 0.85, None),
    "soco25":    (4, 440, 1.00, 0.60, None),
    # chute: preparacao -> avanco -> retorno; o chute ativo
    # antigo fica harmonizado
    "chute2":    (1, 440, 1.00, 0.60, None),
    "chute15":   (1, 440, 1.00, 0.60, (10, -3, 7)),
    "chute25":   (4, 440, 1.00, 0.60, None),
    # especial/agarrao/super: alcanca -> pegada fechada ->
    # empurrao que joga longe (sem raio azul) -> retorno
    "especial2":  (1, 440, 1.00, 0.60, None),
    "especial15": (2, 440, 0.96, 0.80, None),
    "especial":   (3, 418, 0.96, 0.85, None),
    "especial25": (4, 440, 1.00, 0.60, None),
    "bloquear":   (0, 244, 1.00, 0.82, None),
    "bloquear15": (0, 244, 1.00, 0.82, (-5, 3, -4)),
    "bloquear2":  (1, 440, 1.00, 0.60, None),
    "bloquear25": (0, 244, 1.00, 0.82, (5, -2, 4)),
    "agachar":   (1, 204, 0.92, 0.85, None),
    "agachar15": (1, 204, 0.92, 0.85, (-6, 4, -5)),
    "agachar2":  (1, 360, 0.95, 0.65, None),
    "agachar25": (1, 360, 0.97, 0.65, (7, -4, 6)),
}


def harmonizar_e(im):
    """Paleta E sobre pose aprovada: sombreado suave sem
    borrar contorno, curva quente (luz dourada da folha E),
    azul saturado contido (raio azul nao volta; tenis fica)
    e luz de borda dourada fina na silhueta. Alfa intacto."""
    rgb = im.convert("RGB")
    suave = rgb.filter(ImageFilter.MedianFilter(3)).filter(
        ImageFilter.GaussianBlur(0.7))
    a = np.asarray(rgb).astype(float)
    b = np.asarray(suave).astype(float)
    out = a * 0.62 + b * 0.38
    luma = (0.299 * out[:, :, 0] + 0.587 * out[:, :, 1] +
            0.114 * out[:, :, 2])[:, :, None]
    out = luma + (out - luma) * 0.86
    out = out * np.array([1.05, 1.00, 0.90]) + np.array([4, 1, -2])
    # azul eletrico saturado -> azul fechado (sem raio)
    neon = (out[:, :, 2] > 120) & (out[:, :, 2] > out[:, :, 0] + 55) & \
           (out[:, :, 1] > 70)
    out[neon] *= np.array([0.85, 0.80, 0.72])
    alfa = np.asarray(im.getchannel("A"))
    # borda dourada: faixa interna da silhueta puxa pro quente
    mascara = alfa > 160
    borda = mascara & ~binary_erosion(mascara, iterations=3)
    dourado = np.array([255.0, 186.0, 92.0])
    out[borda] = out[borda] * 0.68 + dourado * 0.32
    return Image.fromarray(
        np.dstack([np.clip(out, 0, 255), alfa]).astype(np.uint8),
        "RGBA")


def limpar_soltos(im, nome):
    """Remove componentes soltos grandes (respingo/raio fora
    do corpo). Devolve (imagem, pixels removidos)."""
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
    # apaga o pe de tras da pose E3 que invade o recorte da
    # E2 (canto inferior direito): sem isso vira perna extra
    from PIL import ImageDraw
    folha_a = Image.open(FOLHA_E).convert("RGB")
    ImageDraw.Draw(folha_a).rectangle(
        [(600, 230), (675, 307)], fill=(28, 26, 28))
    folha_a.save("/tmp/folha-e-mushi-limpa-a.png")
    poses = dd.extrair_folha_d("/tmp/folha-e-mushi-limpa-a.png")
    # e a mao da E2 que invade o recorte da E3 (borda esquerda)
    folha_b = Image.open(FOLHA_E).convert("RGB")
    ImageDraw.Draw(folha_b).rectangle(
        [(610, 0), (685, 238)], fill=(28, 26, 28))
    folha_b.save("/tmp/folha-e-mushi-limpa-b.png")
    poses[2] = dd.extrair_folha_d("/tmp/folha-e-mushi-limpa-b.png")[2]
    print("poses E extraidas:", [p.size for p in poses])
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
        print(f"{nome}: E{idx + 1} canvas {cw}x{ch} "
              f"MUSHIE_W {tabela[nome][2]} ancora {TORSO[idx]:.2f}"
              + (" intermediario codigo" if defo
                 else " quadro-chave"))
    for arq in sorted(os.listdir(SPRITES)):
        nome = arq[:-4]
        if nome in CHAVES or not arq.endswith(".png"):
            continue
        im = Image.open(os.path.join(SPRITES, arq)).convert("RGBA")
        im, removidos = limpar_soltos(im, nome)
        harmonizar_e(im).save(os.path.join(saida, arq))
        print(f"{nome}: harmonizacao paleta E (recombinacao)"
              + (f", soltos removidos {removidos}px"
                 if removidos else ""))
    print("TABELA", tabela)


if __name__ == "__main__":
    main()
