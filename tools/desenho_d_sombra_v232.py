#!/usr/bin/env python3
"""Desenho novo da SOMBRA na opcao D aprovada pelo Guigo em
2026-12-20 (capuz pontudo, olhos vermelhos, magrinho, maos
em garra, manto rasgado roxo escuro), v2.32.0 R36S/R36H.

Fontes (jogo-luta-3ds/opcoes/desenho-novo-sombra/):
- opcao-d-sombra-quadro-a-quadro.png (folha D aprovada, 6
  quadros em pe: guarda baixa -> preparo agachado garras ->
  avanco garra -> corte com arco roxo -> garra estendida ->
  guarda) -> idle/assinatura (taunt/vitoria).
- corpo-andar-pular-apanhar-cair.png (folha gerada e
  conferida 2026-12-20, 4 linhas x 6: ANDAR/PULAR/APANHAR/
  CAIR) -> andar/pular/hit/cair/levantar.
- corpo-correr-agachar-bloquear-assinatura.png (idem:
  CORRER/AGACHAR/BLOQUEAR/ASSINATURA) -> correr/agachar/
  bloquear/taunt/vitoria.

46 poses proprias em gamedata/sprites/sombra/skin1/ (corpo
inteiro + assinatura). Soco/chute/especial/super NAO tem
pose propria de proposito: a identidade da Sombra e copiar
o golpe dos outros, entao no golpe ela veste a silhueta
tingida do estilo copiado (leitura/caixas/frame data de
todos os golpes preservados). Virar/dash/esquiva/tonto nao
tem slot (58/personagem, cache teto 116): clips de
transformacao sobre estas bases, fecham junto.
Intermediarios por deformacao localizada (idle15/idle25,
pular15, hit15, levantar25, agachar25, bloquear25,
taunt15, vitoria15) = derivado por codigo, declarado.
Folhas geradas, nao desenho a mao KOF 2002.

Uso: python3 tools/desenho_d_sombra_v232.py [pasta_saida]
Imprime a tabela (canvas, SOMBRAD_W, ancora) em JSON.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import (binary_dilation, binary_fill_holes,
                           label, sum_labels)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd
from corpo_andar_pular_apanhar_cair_v226 import ancora_de

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHAS = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes",
                      "desenho-novo-sombra")
SPRITES = os.path.join(BASE, "gamedata", "sprites", "sombra", "skin1")

# DARK_H das poses proprias (canvas_h, igual ao main.c)
CANVAS_H = {
    "idle": 440, "idle15": 440, "idle2": 440, "idle25": 440,
    "idle3": 440,
    "andar": 422, "andar15": 422, "andar2": 440, "andar25": 440,
    "andar3": 440,
    "correr": 360, "correr15": 360, "correr2": 440,
    "correr25": 440, "correr3": 440,
    "pular": 307, "pular15": 307, "pular2": 380, "pular25": 380,
    "hit2": 440, "hit15": 440, "hit": 480, "hit25": 440,
    "bloquear": 244, "bloquear15": 244, "bloquear25": 244,
    "bloquear2": 440,
    "agachar": 204, "agachar15": 204, "agachar25": 360,
    "agachar2": 360,
    "cair": 78, "cair2": 300, "cair15": 300, "cair25": 300,
    "levantar": 171, "levantar15": 171, "levantar25": 171,
    "taunt": 247, "taunt15": 247, "taunt2": 440, "taunt25": 440,
    "vitoria": 261, "vitoria15": 261, "vitoria2": 440,
    "vitoria25": 440,
}
# pose -> (fonte, quadro 1..6, escala_altura, k magreza, deformacao)
# fontes: D (folha aprovada), andar/pular/apanhar/cair (folha 1),
# correr/agachar/bloquear/assinatura (folha 2)
MAPA = {
    "idle":       ("D", 6, 1.00, 0.64, None),
    "idle15":     ("D", 6, 1.00, 0.64, (-8, 4, -6)),
    "idle2":      ("D", 1, 1.00, 0.62, None),
    "idle25":     ("D", 1, 1.00, 0.62, (6, -3, 5)),
    "idle3":      ("D", 3, 1.00, 0.66, None),
    "andar":      ("andar", 1, 1.00, 0.66, None),
    "andar15":    ("andar", 2, 1.00, 0.66, None),
    "andar2":     ("andar", 3, 1.00, 0.66, None),
    "andar25":    ("andar", 4, 1.00, 0.66, None),
    "andar3":     ("andar", 5, 1.00, 0.66, None),
    "correr":     ("correr", 1, 1.00, 0.70, None),
    "correr15":   ("correr", 2, 1.00, 0.70, None),
    "correr2":    ("correr", 4, 1.00, 0.70, None),
    "correr25":   ("correr", 5, 1.00, 0.70, None),
    "correr3":    ("correr", 3, 1.00, 0.72, None),
    "pular2":     ("pular", 2, 1.00, 0.70, None),
    "pular":      ("pular", 3, 1.00, 0.68, None),
    "pular15":    ("pular", 3, 1.00, 0.68, (-8, 4, -6)),
    "pular25":    ("pular", 4, 1.00, 0.70, None),
    "hit2":       ("apanhar", 2, 1.00, 0.68, None),
    "hit15":      ("apanhar", 3, 1.00, 0.66, (-9, 3, -6)),
    "hit":        ("apanhar", 4, 0.96, 0.70, None),
    "hit25":      ("apanhar", 5, 1.00, 0.66, None),
    # q3 tem arco de escudo desenhado (efeito, nao corpo):
    # bloquear usa o q4 firme, bloquear2 o q5 relaxando
    "bloquear15": ("bloquear", 2, 1.00, 0.72, None),
    "bloquear":   ("bloquear", 4, 1.00, 0.72, None),
    "bloquear25": ("bloquear", 4, 1.00, 0.72, (5, -2, 4)),
    "bloquear2":  ("bloquear", 5, 1.00, 0.66, None),
    "agachar":    ("agachar", 2, 0.92, 0.72, None),
    "agachar15":  ("agachar", 3, 0.92, 0.72, None),
    "agachar25":  ("agachar", 3, 0.95, 0.90, (7, -4, 6)),
    "agachar2":   ("agachar", 4, 0.95, 0.90, None),
    "cair2":      ("cair", 1, 1.00, 0.74, None),
    "cair15":     ("cair", 2, 1.00, 0.74, None),
    "cair25":     ("cair", 3, 0.48, 0.74, None),
    "cair":       ("cair", 4, 1.00, 0.68, None),
    "levantar15": ("cair", 5, 0.92, 0.66, None),
    "levantar25": ("cair", 6, 0.94, 1.05, (-7, 4, -5)),
    "levantar":   ("cair", 6, 1.00, 1.02, None),
    "taunt":      ("assinatura", 2, 1.00, 0.66, None),
    "taunt15":    ("assinatura", 2, 1.00, 0.66, (-5, 3, -4)),
    "taunt2":     ("assinatura", 3, 1.00, 0.70, None),
    "taunt25":    ("assinatura", 4, 1.00, 0.80, None),
    "vitoria":    ("assinatura", 5, 1.00, 0.66, None),
    "vitoria15":  ("assinatura", 5, 1.00, 0.66, (4, -4, 5)),
    "vitoria2":   ("assinatura", 5, 1.00, 0.66, None),
    "vitoria25":  ("assinatura", 4, 1.00, 0.62, None),
}


def extrair_celula(a, bg, x0, x1, y0, y1):
    """Um painel da folha: matte por distancia do fundo +
    pixel mais escuro que o fundo (manto roxo escuro),
    componentes do painel (faisca/arco saem depois em
    limpar_soltos), sem rotulo nem linha do painel."""
    cel = a[y0 + 3:y1 - 3, x0 + 3:x1 - 3]
    dist = np.sqrt(((cel - bg) ** 2).sum(2))
    lum = cel.mean(2)
    alpha = np.maximum(np.clip((dist - 6) / 14, 0, 1),
                       np.clip((21 - lum) / 9, 0, 1))
    mask = alpha > 0.4
    lab, n = label(mask)
    if n:
        tamanhos = sum_labels(mask, lab, range(1, n + 1))
        keep = np.isin(lab, np.nonzero(tamanhos >= 150)[0] + 1)
    else:
        keep = mask
    keepd = binary_dilation(keep, iterations=2)
    holes = binary_fill_holes(keep) & ~keep
    hlab, hn = label(holes)
    filled = keep.copy()
    if hn:
        htam = sum_labels(holes, hlab, range(1, hn + 1))
        filled |= np.isin(hlab, np.nonzero(htam < 700)[0] + 1)
    al = np.where(keepd, alpha, 0)
    al = np.where(filled, np.maximum(al, 0.97), al)
    # sombra eliptica do chao da folha D (preta, banda
    # inferior): fora -- o jogo desenha a sombra dele.
    # So na banda de baixo pra nao furar o vazio do capuz.
    banda = int(al.shape[0] * 0.90)
    al[banda:] = np.where(lum[banda:] < 16, 0, al[banda:])
    # contorno da elipse sobra fora das colunas das pernas:
    # na banda inferior so fica o que esta sob o corpo
    cols = binary_dilation(al[max(0, banda - 12):banda] > 0.4,
                           iterations=8).any(0)
    al[banda:] = np.where(cols[None, :], al[banda:], 0)
    # linha fina e larga do contorno da elipse (poucos
    # pixels espalhados na largura toda): zera a fileira
    for yy in range(banda, al.shape[0]):
        xs = np.nonzero(al[yy] > 0.4)[0]
        if len(xs) and len(xs) < al.shape[1] * 0.10 and \
                xs.max() - xs.min() > al.shape[1] * 0.45:
            al[yy] = 0
    im = Image.fromarray(
        np.dstack([cel, al * 255]).astype(np.uint8), "RGBA")
    return im.crop(im.getchannel("A").getbbox())


def linhas_da_folha(arquivo, nomes, cols, rows):
    """Folha em paineis (limites medidos nas linhas dos
    paineis) -> {nome: [6 quadros]}."""
    src = Image.open(os.path.join(FOLHAS, arquivo)).convert("RGB")
    a = np.asarray(src).astype(float)
    borda = np.concatenate([a[:6].reshape(-1, 3),
                            a[-6:].reshape(-1, 3),
                            a[:, :6].reshape(-1, 3),
                            a[:, -6:].reshape(-1, 3)])
    bg = np.median(borda, axis=0)
    out = {}
    for i, nome in enumerate(nomes):
        out[nome] = [extrair_celula(a, bg, cols[j], cols[j + 1],
                                    rows[i], rows[i + 1])
                     for j in range(6)]
    return out


def limpar_soltos(im):
    """Remove componentes soltos (faisca do impacto no
    apanhar q2, arco do bloquear q3): fica o maior + o que
    encosta nele."""
    a = np.asarray(im).copy()
    # faisca branca do impacto (apanhar q2): brilho acima
    # de qualquer pele/olho/manto da folha
    lum = a[:, :, :3].astype(float).mean(2)
    a[lum > 175, 3] = 0
    # resto violeta da faisca: canto superior direito,
    # azul bem acima do vermelho (pele/garra nao entra)
    h, w = lum.shape
    yy, xx = np.mgrid[0:h, 0:w]
    faisca = ((xx > w * 0.70) & (yy < h * 0.38) &
              (a[:, :, 2].astype(int) > a[:, :, 0].astype(int) + 35) &
              (lum > 55))
    a[faisca, 3] = 0
    a[a[:, :, 3] < 128, :3] = 0
    lab, n = label(a[:, :, 3] > 160)
    if n <= 1:
        return im
    tamanhos = [(lab == i).sum() for i in range(1, n + 1)]
    maior = int(np.argmax(tamanhos)) + 1
    for i, t in enumerate(tamanhos, 1):
        if i != maior and t > 40:
            a[lab == i, 3] = 0
    im = Image.fromarray(a, "RGBA")
    caixa = im.getchannel("A").getbbox()
    return im.crop(caixa) if caixa else im


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else SPRITES
    os.makedirs(saida, exist_ok=True)
    # limites dos paineis medidos nas linhas das folhas
    fontes = linhas_da_folha(
        "opcao-d-sombra-quadro-a-quadro.png", ("D",),
        [124, 416, 716, 1024, 1440, 1754, 2046], [0, 307])
    fontes.update(linhas_da_folha(
        "corpo-andar-pular-apanhar-cair.png",
        ("andar", "pular", "apanhar", "cair"),
        [192, 480, 788, 1100, 1440, 1754, 2046],
        [0, 304, 616, 928, 1232]))
    fontes.update(linhas_da_folha(
        "corpo-correr-agachar-bloquear-assinatura.png",
        ("correr", "agachar", "bloquear", "assinatura"),
        [124, 416, 716, 1068, 1440, 1754, 2046],
        [0, 306, 616, 922, 1232]))
    for nome, quadros in fontes.items():
        print(nome, [q.size for q in quadros])
    tabela = {}
    for pose, (fonte, q, esc, k, defo) in MAPA.items():
        im = limpar_soltos(fontes[fonte][q - 1])
        ch_h = CANVAS_H[pose]
        if defo:
            kk = ch_h / im.height
            im = dd.deformar(im, defo[0] * kk, defo[1] * kk,
                             defo[2] * kk)
            im = im.crop(im.getchannel("A").getbbox())
        anc = ancora_de(im, pose)
        cw = dd.largura_natural(im, ch_h, esc)
        out = dd.encaixar(im, cw, ch_h, anc, anc, esc)
        # RGB transparente zerado: sem isso a interpolacao
        # do resize ressuscita faisca/elipse removidas
        arr = np.asarray(out).copy()
        # resto da elipse do chao separado do corpo por
        # fileira vazia na banda inferior: corta abaixo
        banda = int(arr.shape[0] * 0.85)
        vazias = [yy for yy in range(banda, arr.shape[0])
                  if (arr[yy, :, 3] > 100).sum() < 3]
        if vazias and vazias[-1] < arr.shape[0] - 1 and \
                (arr[vazias[-1] + 1:, :, 3] > 100).any():
            arr[vazias[-1] + 1:] = 0
        arr[arr[:, :, 3] < 128, :3] = 0
        out = Image.fromarray(arr, "RGBA")
        out.save(os.path.join(saida, pose + ".png"))
        tabela[pose] = {"canvas": [cw, ch_h],
                        "W": int(round(cw * k)),
                        "anc": int(round(anc * 100)),
                        "fonte": "%s q%d" % (fonte, q),
                        "intermediario": bool(defo)}
        print("%s: %s q%d canvas %dx%d W %d ancora %d%s"
              % (pose, fonte, q, cw, ch_h, tabela[pose]["W"],
                 round(anc * 100),
                 " intermediario codigo" if defo else ""))
    print("TABELA_JSON " + json.dumps(tabela))


if __name__ == "__main__":
    main()
