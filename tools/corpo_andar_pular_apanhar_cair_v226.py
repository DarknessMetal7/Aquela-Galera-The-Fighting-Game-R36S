#!/usr/bin/env python3
"""Desenho novo de ANDAR, PULAR, APANHAR e CAIR/LEVANTAR dos
seis (v2.26.0), folhas compartilhadas geradas e conferidas em
jogo-luta-3ds/opcoes/desenho-novo-<personagem>/
corpo-andar-pular-apanhar-cair.png (2048x1232, 4 linhas x 6
quadros) + recortes por linha corpo-<linha>.png. Direcoes
aprovadas: Darkness D, Batuta D, Nuscas D, Alex D, Piu C
(cordao reto/centrado), Mushi E. Ordem Darkness -> Batuta ->
Nuscas -> Alex -> Piu -> Mushi.

Essas poses eram recombinacao fina das poses aprovadas; agora
vem das folhas novas. Mapeamento nos slots existentes (58/
personagem, nenhum slot novo, clips/frame data intocados):
- ANDAR q1..q5 (sequencia completa do ciclo, variacao sutil
  mantida quadro a quadro) -> andar/andar15/andar2/andar25/
  andar3. q6 e o retorno a guarda (o idle ja cobre).
- PULAR q2 subida -> pular2, q3 apice encolhido -> pular,
  q4 descida -> pular25; pular15 e intermediario NOVO por
  deformacao localizada do q3 (tronco recolhe, cabelo atrasa,
  pes plantados, rosto rigido). q1 impulso/q5 pouso/q6 guarda
  nao entram (pouso usa agachar no clip).
- APANHAR q2 impacto -> hit2, q4 recuo maximo -> hit,
  q5 volta curvado -> hit25; hit15 e intermediario NOVO por
  deformacao do q3 (dobra/absorve). q1/q6 sao guarda.
- CAIR q1 lancado -> cair2, q2 tombando -> cair15,
  q3 bate no chao -> cair25, q4 deitado -> cair,
  q5 sentado apoiado -> levantar15, q6 ajoelhado ->
  levantar; levantar25 e intermediario NOVO por deformacao
  do q6. Cair invertido espelhado: Batuta q3-q5, Nuscas
  q3-q4, Alex q1-q4 (conferido na folha: q5 sentado e q6 ajoelhado
  dele ja estao virados pro oponente; espelhar a linha
  inteira viraria o levantar de costas).
Canvas natural da folha por pose (altura = DARK_H da pose,
tabela *_W/ancora de cada um no main.c ja com a compressao
magrinha), altura igual pra todos (POSE_ALT comum), uma skin,
sem raposa. Honestidade: folhas geradas + intermediarios por
codigo, nao e desenho a mao quadro a quadro padrao KOF 2002.

Uso: python3 tools/corpo_andar_pular_apanhar_cair_v226.py [saida]
Sem argumento escreve em gamedata/sprites/<pers>/skin1/.
Imprime a tabela (canvas, *_W, ancora) em JSON.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import (binary_dilation, binary_fill_holes,
                           center_of_mass, find_objects, label,
                           sum_labels)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHAS = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes")

# ordem do Guigo: (folha, pasta sprite, ch, fator k, espelhar cair)
PERSONAGENS = [
    ("darkness", "guigo", 0, 0.88, ()),
    ("batuta", "rodolpho", 1, 1.00, (3, 4, 5)),
    ("nuscas", "nuscas", 2, 1.00, (3, 4)),
    ("alex", "alex", 5, 0.96, (1, 2, 3, 4)),
    ("piu", "piu", 3, 1.00, ()),
    ("mushi", "mushi", 4, 1.00, ()),
]

# DARK_H das poses tocadas (canvas_h, igual ao main.c)
CANVAS_H = {
    "andar": 422, "andar15": 422, "andar2": 440, "andar25": 440,
    "andar3": 440, "pular": 307, "pular15": 307, "pular2": 380,
    "pular25": 380, "hit2": 440, "hit15": 440, "hit": 480,
    "hit25": 440, "cair": 78, "cair2": 300, "cair15": 300,
    "cair25": 300, "levantar": 171, "levantar15": 171,
    "levantar25": 171,
}
# pose -> (linha, quadro 1..6, escala_altura, k magreza, deformacao)
MAPA = {
    "andar":      ("andar", 1, 1.00, 0.82, None),
    "andar15":    ("andar", 2, 1.00, 0.82, None),
    "andar2":     ("andar", 3, 1.00, 0.82, None),
    "andar25":    ("andar", 4, 1.00, 0.82, None),
    "andar3":     ("andar", 5, 1.00, 0.82, None),
    "pular":      ("pular", 3, 1.00, 0.80, None),
    "pular15":    ("pular", 3, 1.00, 0.80, (-8, 4, -6)),
    "pular2":     ("pular", 2, 1.00, 0.85, None),
    "pular25":    ("pular", 4, 1.00, 0.85, None),
    "hit2":       ("apanhar", 2, 1.00, 0.82, None),
    "hit15":      ("apanhar", 3, 1.00, 0.82, (-9, 3, -6)),
    "hit":        ("apanhar", 4, 0.96, 0.85, None),
    "hit25":      ("apanhar", 5, 1.00, 0.82, None),
    "cair2":      ("cair", 1, 1.00, 0.88, None),
    "cair15":     ("cair", 2, 1.00, 0.88, None),
    "cair25":     ("cair", 3, 0.48, 0.88, None),
    "cair":       ("cair", 4, 1.00, 0.92, None),
    "levantar15": ("cair", 5, 0.92, 0.62, None),
    "levantar25": ("cair", 6, 0.94, 0.92, (-7, 4, -5)),
    "levantar":   ("cair", 6, 1.00, 0.95, None),
}


def extrair_linha(caminho, espelhar=()):
    """6 quadros da linha: matte por distancia do fundo +
    pixel mais escuro que o fundo (roupa preta), componentes
    agrupados por centro x, sem rotulo nem sombra do chao."""
    src = Image.open(caminho).convert("RGB")
    a = np.asarray(src).astype(float)
    borda = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                            a[:, :6].reshape(-1, 3),
                            a[:, -6:].reshape(-1, 3)])
    bg = np.median(borda, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(2))
    lum = a.mean(2)
    alpha = np.maximum(np.clip((dist - 6) / 14, 0, 1),
                       np.clip((21 - lum) / 9, 0, 1))
    mask = alpha > 0.4
    mask[:, :110] = False  # rotulo da linha
    lab, n = label(mask)
    tamanhos = sum_labels(mask, lab, range(1, n + 1))
    centros = center_of_mass(mask, lab, range(1, n + 1))
    caixas = find_objects(lab)
    comps = []
    for i in range(1, n + 1):
        caixa = caixas[i - 1]
        if tamanhos[i - 1] < 500 or caixa[0].stop - caixa[0].start < 40:
            continue
        comps.append([i, int(tamanhos[i - 1]), centros[i - 1][1],
                      caixa[0].start, caixa[0].stop - 1,
                      caixa[1].start, caixa[1].stop - 1])
    comps.sort(key=lambda c: -c[1])
    principais = sorted(comps[:6], key=lambda c: c[2])
    assert len(principais) == 6, (caminho, len(principais))
    quadros = []
    for idx, (cid, _tam, cx, *_resto) in enumerate(principais):
        keep = lab == cid
        dil = binary_dilation(keep, iterations=6)
        for c in comps[6:]:
            if abs(c[2] - cx) < 170 and (dil & (lab == c[0])).any():
                keep |= lab == c[0]
        keepd = binary_dilation(keep, iterations=2)
        holes = binary_fill_holes(keep) & ~keep
        hlab, hn = label(holes)
        filled = keep.copy()
        if hn:
            htam = sum_labels(holes, hlab, range(1, hn + 1))
            pequenos = np.nonzero(htam < 700)[0] + 1
            # interior da roupa, nunca o vao entre membros
            filled |= np.isin(hlab, pequenos)
        al = np.where(keepd, alpha, 0)
        al = np.where(filled, np.maximum(al, 0.97), al)
        # sombra do chao: na banda inferior so onde ha corpo claro
        band = slice(al.shape[0] - 24, al.shape[0])
        corpo = (lum[band] > 42) & (al[band] > 0.5)
        cols = binary_dilation(corpo.any(0), iterations=6)
        al[band] = np.where((lum[band] < 24) & ~cols[None, :], 0,
                            al[band])
        im = Image.fromarray(
            np.dstack([a, al * 255]).astype(np.uint8), "RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        if idx + 1 in espelhar:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        quadros.append(im)
    return quadros


# cair deitado: comprimento normalizado entre os seis (joelho
# dobrado x corpo esticado na folha) com POSE_ALT 46->56 no
# main.c; k por personagem pra exibicao ~135-160px, sem esticar
# alem do comprimento do corpo deitado
K_CAIR = {"guigo": 1.18, "rodolpho": 1.08, "nuscas": 0.92,
          "alex": 1.02, "piu": 0.74, "mushi": 0.68}


def ancora_de(im, pose):
    """Centro do tronco (fatia superior) ou do corpo deitado,
    fracao da largura, pra ancora da tabela."""
    al = np.asarray(im.getchannel("A")).astype(float)
    if pose.startswith("cair") or pose == "levantar15":
        fatia = al
    else:
        fatia = al[:max(1, int(al.shape[0] * 0.45))]
    cols = fatia.sum(0)
    cx = float((cols * np.arange(len(cols))).sum() / cols.sum())
    return min(0.75, max(0.25, cx / im.width))


def main():
    saida_base = sys.argv[1] if len(sys.argv) > 1 else None
    tabela = {}
    for folha, pasta, ch, fator_k, espelhar in PERSONAGENS:
        linhas = {}
        for linha in ("andar", "pular", "apanhar", "cair"):
            caminho = os.path.join(
                FOLHAS, "desenho-novo-" + folha,
                "corpo-%s.png" % linha)
            linhas[linha] = extrair_linha(
                caminho, espelhar if linha == "cair" else ())
        saida = (os.path.join(saida_base, pasta) if saida_base else
                 os.path.join(BASE, "gamedata", "sprites", pasta,
                              "skin1"))
        os.makedirs(saida, exist_ok=True)
        tabela[pasta] = {"ch": ch, "poses": {}}
        for pose, (linha, q, esc, k, defo) in MAPA.items():
            im = linhas[linha][q - 1]
            ch_h = CANVAS_H[pose]
            if defo:
                kk = ch_h / im.height
                im = dd.deformar(im, defo[0] * kk, defo[1] * kk,
                                 defo[2] * kk)
                im = im.crop(im.getchannel("A").getbbox())
            anc = ancora_de(im, pose)
            cw = dd.largura_natural(im, ch_h, esc)
            out = dd.encaixar(im, cw, ch_h, anc, anc, esc)
            out.save(os.path.join(saida, pose + ".png"))
            if pose == "cair":
                k = K_CAIR[pasta]
            w = int(round(cw * k * fator_k))
            tabela[pasta]["poses"][pose] = {
                "canvas": [cw, ch_h], "W": w,
                "anc": int(round(anc * 100)),
                "fonte": "%s q%d" % (linha, q),
                "intermediario": bool(defo)}
            print("%s %s: %s q%d canvas %dx%d W %d ancora %d%s"
                  % (pasta, pose, linha, q, cw, ch_h, w,
                     round(anc * 100),
                     " intermediario codigo" if defo else ""))
    print("TABELA_JSON " + json.dumps(tabela))


if __name__ == "__main__":
    main()
