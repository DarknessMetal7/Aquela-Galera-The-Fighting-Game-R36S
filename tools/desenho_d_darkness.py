#!/usr/bin/env python3
"""Desenho novo do Darkness (1/6) na direcao D aprovada pelo Guigo
em 2026-12-19 18:00 (sombreado suave, rosto limpo), folha A-E em
jogo-luta-3ds/opcoes/desenho-novo-darkness/ (opcao D).

O que este script faz, so no Darkness (guigo/skin1, uma skin):
- Extrai as 6 poses da folha D (braços cruzados -> abrindo ->
  garras -> garras largas -> avanco de garra -> cruzados) com
  matte por distancia da cor do fundo + pixel mais escuro que o
  fundo (casaco/botas pretos), sem a sombra do chao da folha.
- Quadros-chave novos D nas poses mais visiveis/dificeis:
  assinatura/idle (idle/idle2/idle3), taunt2, vitoria/vitoria2,
  soco (garra estendida, corrige o punho fechado antigo),
  soco2/especial2/bloquear/bloquear2 (guarda de garras) e
  especial (avanco de garra do especial/garra/super).
- Quadros intermediarios NOVOS desenhados por codigo a partir
  dos quadros D (idle15/idle25, taunt15/taunt25,
  vitoria15/vitoria25, soco15/soco25, especial15/especial25,
  bloquear15/bloquear25): deformacao localizada (tronco
  recolhe/avanca com feather no quadril, cabelo/casaco balancam
  com atraso, pes plantados), sem uniao/fantasma/contorno duplo
  e sem deformar o rosto.
- Restante (andar/correr/pular/chute/agachar/hit/cair/levantar
  e subquadros): limpeza na direcao D (sombreado suave por
  suavizacao que preserva contorno, rosto limpo, roxo neon da
  chama antiga contido) sobre a pose aprovada. Honestidade:
  isso continua recombinacao/limpeza, nao desenho novo quadro
  a quadro dessas poses; o chute ganha maos em garra recortadas
  da folha D sobre os punhos fechados antigos.
- Canvas: altura de cada pose igual a de antes; poses de
  garras abertas ganham canvas mais largo SO no Darkness
  (tabela DARKD_W/H e ancora propria no main.c), pra garra nao
  ser cortada nem o corpo encolher/alargar. Os outros 5
  lutadores nao sao tocados (arquivo nem exibicao).
- Sem bola roxa/projetil, sem raposa, maos sempre em garra,
  magrinho, cabelao cacheado roxo, bigode + cavanhaque.

Uso: python3 tools/desenho_d_darkness.py [pasta_saida]
Sem argumento, escreve em gamedata/sprites/guigo/skin1/.
Imprime a tabela canvas/ancora das poses redesenhadas.
"""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_dilation, binary_fill_holes, map_coordinates

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHA_D = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes",
                       "desenho-novo-darkness",
                       "opcao-d-darkness-quadro-a-quadro.png")
SPRITES = os.path.join(BASE, "gamedata", "sprites", "guigo", "skin1")
# recortes das 6 poses na folha D (x0, x1); y util 4..302
RECORTES = [(175, 375), (435, 665), (735, 975),
            (1035, 1285), (1325, 1765), (1815, 1975)]
# centro do tronco (fracao da largura) de cada pose D: ancora
TORSO = [0.60, 0.53, 0.54, 0.55, 0.59, 0.62]


def extrair_folha_d(caminho=FOLHA_D):
    src = Image.open(caminho).convert("RGB")
    a = np.asarray(src).astype(float)
    bg = np.array([28.0, 26.0, 28.0])
    dist = np.sqrt(((a - bg) ** 2).sum(2))
    lum = a.mean(2)
    alpha = np.maximum(np.clip((dist - 6) / 14, 0, 1),
                       np.clip((21 - lum) / 9, 0, 1))
    poses = []
    for x0, x1 in RECORTES:
        al = alpha[4:302, x0:x1].copy()
        rgb = a[4:302, x0:x1]
        lm = lum[4:302, x0:x1]
        mask = al > 0.4
        lab = np.zeros(mask.shape, int)
        comps = []
        cur = 0
        h, w = mask.shape
        for yy in range(h):
            for xx in range(w):
                if mask[yy, xx] and lab[yy, xx] == 0:
                    cur += 1
                    q = deque([(yy, xx)])
                    lab[yy, xx] = cur
                    n = 0
                    border = False
                    while q:
                        cy, cx = q.popleft()
                        n += 1
                        if cy == 0 or cx == 0 or cy == h - 1 or cx == w - 1:
                            border = True
                        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            ny, nx = cy + dy, cx + dx
                            if (0 <= ny < h and 0 <= nx < w
                                    and mask[ny, nx] and lab[ny, nx] == 0):
                                lab[ny, nx] = cur
                                q.append((ny, nx))
                    comps.append((cur, n, border))
        comps.sort(key=lambda t: -t[1])
        main = lab == comps[0][0]
        keep = main.copy()
        dil = binary_dilation(main, iterations=6)
        for cid, n, border in comps[1:]:
            if n >= 60 and not border and (dil & (lab == cid)).any():
                keep |= lab == cid
        keepd = binary_dilation(keep, iterations=2)
        holes = binary_fill_holes(keep) & ~keep
        filled = keep.copy()
        hl = np.zeros(holes.shape, int)
        cc = 0
        for yy in range(h):
            for xx in range(w):
                if holes[yy, xx] and hl[yy, xx] == 0:
                    cc += 1
                    q = deque([(yy, xx)])
                    hl[yy, xx] = cc
                    pts = []
                    while q:
                        cy, cx = q.popleft()
                        pts.append((cy, cx))
                        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            ny, nx = cy + dy, cx + dx
                            if (0 <= ny < h and 0 <= nx < w
                                    and holes[ny, nx] and hl[ny, nx] == 0):
                                hl[ny, nx] = cc
                                q.append((ny, nx))
                    if len(pts) < 700:  # interior da roupa, nunca o vao
                        for cy, cx in pts:
                            filled[cy, cx] = True
        al = np.where(keepd, al, 0)
        al = np.where(filled, np.maximum(al, 0.97), al)
        # sombra do chao da folha: na banda inferior, so as botas
        band = slice(h - 24, h)
        bootcol = (lm[band] > 42) & (al[band] > 0.5)
        cols = binary_dilation(bootcol.any(0), iterations=6)
        al[band] = np.where((lm[band] < 24) & ~cols[None, :], 0, al[band])
        im = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8),
                             "RGBA")
        poses.append(im.crop(im.getchannel("A").getbbox()))
    return poses


def deformar(im, dx_topo=0.0, dy_topo=0.0, balanco=0.0):
    """Quadro intermediario novo: tronco translada rigido acima do
    quadril (feather), cabelo/casaco balancam com atraso, pes
    plantados, rosto rigido (so muda de lugar com a cabeca)."""
    a = np.asarray(im).astype(float)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    t = yy / max(h - 1, 1)
    peso = np.clip((0.68 - t) / 0.30, 0, 1)
    peso = peso * peso * (3 - 2 * peso)  # smoothstep
    # balanco: pontas do casaco (baixo) atrasam contra o tronco
    sway = balanco * np.clip((t - 0.55) / 0.45, 0, 1) ** 2
    src_x = xx - dx_topo * peso - sway
    src_y = yy - dy_topo * peso
    out = np.zeros_like(a)
    for c in range(4):
        out[:, :, c] = map_coordinates(a[:, :, c], [src_y, src_x],
                                       order=1, mode="constant", cval=0)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def encaixar(im, canvas_w, canvas_h, torso_frac, ancora_frac,
             escala_altura=1.0):
    """Redimensiona pela altura do canvas (corpo nao encolhe nem
    alarga), pes no chao, tronco na ancora do canvas."""
    alt = int(round(canvas_h * escala_altura))
    larg = int(round(im.width * alt / im.height))
    red = im.resize((larg, alt), Image.LANCZOS)
    out = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    x = int(round(ancora_frac * canvas_w - torso_frac * larg))
    out.alpha_composite(red, (x, canvas_h - alt))
    if x < 0:  # casaco cortado: apaga a reta dura da borda
        a = np.asarray(out).astype(float)
        a[:, :7, 3] *= np.linspace(0.25, 1.0, 7)[None, :]
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return out


def largura_natural(im, canvas_h, escala_altura=1.0):
    return int(round(im.width * canvas_h * escala_altura / im.height))


def limpeza_d(im):
    """Sombreado suave/rosto limpo sobre pose aprovada: suaviza
    sem borrar contorno, contem o roxo neon da chama antiga."""
    rgb = im.convert("RGB")
    suave = rgb.filter(ImageFilter.MedianFilter(3)).filter(
        ImageFilter.GaussianBlur(0.7))
    a = np.asarray(rgb).astype(float)
    b = np.asarray(suave).astype(float)
    out = a * 0.62 + b * 0.38
    mx = out.max(2)
    mn = out.min(2)
    # roxo neon saturado e claro (chama/respingo) -> roxo fechado
    neon = (out[:, :, 2] > 110) & (out[:, :, 0] > 60) & \
           (out[:, :, 1] < out[:, :, 2] * 0.55) & ((mx - mn) > 70)
    out[neon] *= np.array([0.72, 0.80, 0.78])
    alfa = np.asarray(im.getchannel("A"))
    return Image.fromarray(
        np.dstack([np.clip(out, 0, 255), alfa]).astype(np.uint8), "RGBA")


def garra_sobre(im, folha, caixa, destino, espelhar=False):
    """Mao em garra da folha D sobre punho fechado antigo."""
    mao = folha.crop(caixa)
    if espelhar:
        mao = mao.transpose(Image.FLIP_LEFT_RIGHT)
    mao = mao.resize((destino[2] - destino[0], destino[3] - destino[1]),
                     Image.LANCZOS)
    # feather radial nas bordas pra casar com o braco, sem caixa
    al = np.asarray(mao.getchannel("A")).astype(float)
    hh, ww = al.shape
    yy, xx = np.mgrid[0:hh, 0:ww]
    r = np.sqrt(((xx - ww / 2) / (ww / 2)) ** 2 +
                ((yy - hh / 2) / (hh / 2)) ** 2)
    al *= np.clip((1.05 - r) / 0.35, 0, 1)
    mao.putalpha(Image.fromarray(np.clip(al, 0, 255).astype(np.uint8)))
    out = im.copy()
    # apaga o punho fechado antes: a garra entra no lugar dele
    a = np.asarray(out).astype(float)
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww]
    cx = (destino[0] + destino[2]) / 2
    cy = (destino[1] + destino[3]) / 2
    r = np.sqrt(((xx - cx) / ((destino[2] - destino[0]) * 0.34)) ** 2 +
                ((yy - cy) / ((destino[3] - destino[1]) * 0.34)) ** 2)
    a[:, :, 3] *= np.clip((r - 0.75) / 0.45, 0, 1)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    out.alpha_composite(mao, (destino[0], destino[1]))
    return out


# pose -> (indice D, canvas_w ou None=natural, canvas_h, ancora,
#          escala_altura, deformacao ou None)
# canvas_h = altura antiga da pose; ancora = fracao do canvas
# onde fica o tronco (POSE_ANC antigo, salvo nota).
CHAVES = {
    # assinatura abrindo pras garras (idle/selecao/retrato)
    "idle":      (0, 201, 440, 0.50, 1.00, None),
    "idle15":    (1, None, 440, 0.53, 1.00, (-9, 5, -7)),
    "idle2":     (1, None, 440, 0.53, 1.00, None),
    "idle25":    (2, None, 440, 0.54, 1.00, (-6, 3, -5)),
    "idle3":     (2, None, 440, 0.54, 1.00, None),
    # provocacao: cruzados -> abrindo -> garras largas -> volta
    "taunt":     (0, 143, 247, 0.50, 1.00, None),
    "taunt15":   (1, None, 247, 0.53, 1.00, (-5, 3, -4)),
    "taunt2":    (3, None, 440, 0.55, 1.00, None),
    "taunt25":   (2, None, 440, 0.54, 1.00, (-7, 4, -6)),
    # comemoracao: cruzados (assinatura) com balanco
    "vitoria":   (5, 170, 261, 0.52, 1.00, None),
    "vitoria15": (0, 170, 261, 0.52, 1.00, (4, -4, 5)),
    "vitoria2":  (0, 204, 440, 0.52, 1.00, None),
    "vitoria25": (5, 204, 440, 0.52, 1.00, (-4, 4, -5)),
    # soco = garra curta estendida (nunca punho fechado)
    "soco2":     (2, None, 440, 0.54, 1.00, None),
    "soco15":    (2, None, 440, 0.54, 1.00, (-11, 5, -8)),
    "soco":      (4, None, 381, 0.59, 0.88, None),
    "soco25":    (3, None, 440, 0.55, 1.00, (8, -2, 7)),
    # especial/garra/super = avanco de garra largo
    "especial2":  (3, None, 440, 0.55, 1.00, None),
    "especial15": (3, None, 440, 0.55, 1.00, (-12, 5, -9)),
    "especial":   (4, None, 418, 0.59, 0.92, None),
    "especial25": (3, None, 440, 0.55, 1.00, (9, -3, 8)),
    # guarda de garras
    "bloquear":   (2, None, 244, 0.54, 1.00, None),
    "bloquear15": (2, None, 244, 0.54, 1.00, (-5, 3, -4)),
    "bloquear2":  (3, None, 440, 0.55, 1.00, None),
    "bloquear25": (2, None, 244, 0.54, 1.00, (5, -2, 4)),
}


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else SPRITES
    os.makedirs(saida, exist_ok=True)
    poses = extrair_folha_d()
    print("poses D extraidas:", [p.size for p in poses])
    tabela = {}
    for nome, (idx, cw, ch, anc, esc, defo) in CHAVES.items():
        im = poses[idx]
        if defo:
            # deforma na escala da folha, proporcional a altura
            k = ch / im.height
            im = deformar(im, defo[0] * k, defo[1] * k, defo[2] * k)
        if cw is None:
            cw = largura_natural(poses[idx], ch, esc)
        out = encaixar(im, cw, ch, TORSO[idx], anc, esc)
        out.save(os.path.join(saida, nome + ".png"))
        tabela[nome] = (cw, ch, int(round(anc * 100)))
        print(f"{nome}: D{idx + 1} canvas {cw}x{ch} ancora {anc:.2f}"
              + (" intermediario codigo" if defo else " quadro-chave"))
    # restante: limpeza D sobre a pose aprovada (recombinacao)
    for arq in sorted(os.listdir(SPRITES)):
        nome = arq[:-4]
        if nome in CHAVES or not arq.endswith(".png"):
            continue
        im = Image.open(os.path.join(SPRITES, arq)).convert("RGBA")
        out = limpeza_d(im)
        # punhos fechados antigos -> garras da folha D (D3/D4):
        # (fracao x, fracao y, tamanho px, mao da frente?)
        PUNHOS = {
            "chute": [(0.07, 0.36, 46, 0), (0.72, 0.13, 52, 1)],
            "chute2": [(0.19, 0.44, 52, 0), (0.90, 0.52, 52, 1)],
            "chute15": [(0.19, 0.44, 52, 0), (0.90, 0.52, 52, 1)],
            "chute25": [(0.19, 0.44, 52, 0), (0.90, 0.52, 52, 1)],
            "correr": [(0.19, 0.38, 50, 0), (0.94, 0.38, 56, 1)],
            "correr15": [(0.19, 0.38, 50, 0), (0.94, 0.38, 56, 1)],
            "correr2": [(0.31, 0.42, 56, 0), (0.94, 0.44, 60, 1)],
            "correr25": [(0.31, 0.42, 56, 0), (0.94, 0.44, 60, 1)],
            "correr3": [(0.28, 0.38, 56, 0), (0.94, 0.37, 60, 1)],
            "agachar": [(0.90, 0.34, 50, 1)],
            "agachar15": [(0.90, 0.34, 50, 1)],
            "pular": [(0.19, 0.44, 54, 0)],
            "pular15": [(0.19, 0.44, 54, 0)],
        }
        for fx, fy, tam, frente in PUNHOS.get(nome, []):
            cx, cy = int(fx * out.width), int(fy * out.height)
            caixa = (208, 132, 245, 176) if frente else (6, 158, 46, 206)
            out = garra_sobre(out, poses[3] if frente else poses[2],
                              caixa, (cx - tam // 2, cy - tam // 2,
                                      cx + tam // 2, cy + tam // 2))
        out.save(os.path.join(saida, arq))
        print(f"{nome}: limpeza D (recombinacao restante)")
    print("TABELA", tabela)


if __name__ == "__main__":
    main()
