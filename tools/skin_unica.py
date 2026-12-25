#!/usr/bin/env python3
"""v1.7.0 (decisao do Guigo): UMA skin por personagem, paridade.

Darkness principal e Batuta ficam como estao (skin1 intocada).
Os outros quatro ganham a roupa unica nas 30 poses da skin1,
repintando os pixels que ja existem (luz/sombra originais
preservadas, sem resize, sem borrao, rosto e proporcao intactos):

- Alex MAFIOSO estilo Poderoso Chefao: paleto preto fechado com
  camisa branca so no triangulo do pescoco, gravata escura,
  lapelas, lenco de bolso, manga longa com punho branco, calca
  social escura e CHAPEU DE MAFIA (fedora) no lugar da bandana
  azul (a bandana sai, a testa volta a ser pele).
- Mushi TATUADOR vermelho/preto (inspirado no @mush.tattooist,
  sem raio e sem escudo): camiseta vermelha, avental preto com
  vivo vermelho, bolso e emblema redondo, bracos tatuados
  (tinta escura sobre a pele) e luva preta de tatuador com
  punho vermelho. O raio azul do especial/vitoria sai do sprite.
- Nuscas de CASACO + TOUCA: casaco longo verde-escuro aberto
  sobre a camiseta, lapelas, botoes, bolsos, saia do casaco nas
  laterais, manga longa e touca preta de barra canelada sobre o
  cabelo (rosto/barba/cachos preservados). A tela/escudo verde
  do especial/vitoria sai do sprite (o X dele e o giro).
- Piu com ACABAMENTO DETALHADO igual aos outros: faixa no peito,
  dobras e bolso na camiseta, punho de manga, munhequeira,
  costura aparente e desbotado na calca jeans, cinto com fivela,
  bone com costura e nota, cadarco detalhado, contorno firme e
  contraste vivo (sem borrao).

Backup do estado anterior (so na 1a rodada, nunca sobrescreve):
tools/sprites-antes-skin-unica.zip -- rodar de novo restaura dele
antes de repintar, entao nao acumula pintura. As pastas skin2-5
foram removidas do gamedata: o jogo carrega sempre a skin1.
"""
import math
import os
import zipfile
from collections import deque

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPRITES = os.path.join(BASE, "gamedata", "sprites")
BACKUP = os.path.join(BASE, "tools", "sprites-antes-skin-unica.zip")
ALTERADOS = ["alex", "mushi", "nuscas", "piu"]
POSES = ["idle", "idle2", "idle3", "andar", "andar2", "andar3",
         "correr", "correr2", "correr3", "pular", "pular2", "soco2",
         "soco", "chute2", "chute", "especial2", "especial", "hit2",
         "hit", "bloquear", "bloquear2", "agachar", "agachar2",
         "cair", "cair2", "levantar", "taunt", "taunt2", "vitoria",
         "vitoria2"]
# faixa do tronco (fracao da altura), mesma das ferramentas anteriores
BANDA = {"vitoria": (0.26, 0.65), "agachar": (0.14, 0.57),
         "agachar2": (0.14, 0.57), "levantar": (0.14, 0.59),
         "bloquear": (0.14, 0.55), "cair2": (0.10, 0.58)}
# inclinacao da cabeca por pose (graus, p/ chapeu/touca acompanharem)
ANGULO = {"cair": -88, "cair2": -52, "hit": -34, "hit2": -26,
          "levantar": 14, "agachar": 12, "agachar2": 10,
          "bloquear": 8, "bloquear2": 8, "correr": 10,
          "correr2": 10, "correr3": 10, "especial": 8,
          "especial2": 8, "soco2": 8, "chute2": 6}


def canais(arr):
    return arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]


def lum(arr):
    return (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] +
            0.114 * arr[:, :, 2])


def rampa(luz, escuro, claro):
    """Cor nova preservando a luz/sombra do pixel original."""
    t = np.clip(luz / 255.0, 0, 1)[..., None]
    return (np.array(escuro) * (1 - t) + np.array(claro) * t)


def maior_componente(mask):
    lab, n = ndimage.label(mask)
    if n == 0:
        return mask
    tam = ndimage.sum(mask, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(tam)))


def bbox(mask):
    ys, xs = np.where(mask)
    if len(ys) == 0:
        return None
    return xs.min(), ys.min(), xs.max(), ys.max()


def mascara_tronco(arr, pose, candidato):
    """Maior bloco de roupa na faixa do tronco, buracos internos
    preenchidos (estampa/braco sobre o peito nao quebra)."""
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    if pose == "cair":
        faixa = (xx >= int(w * 0.10)) & (xx < int(w * 0.50))
    else:
        fa, fb = BANDA.get(pose, (0.12, 0.52))
        faixa = (yy >= int(h * fa)) & (yy < int(h * fb))
    # sem fill_holes: o buraco encerrado pode ser rosto/braco na
    # frente do peito, que nao pode ser pintado de roupa
    return maior_componente(candidato & faixa)


def _suaviza(valores):
    med = []
    for i in range(len(valores)):
        viz = sorted(valores[j] for j in range(max(0, i - 15),
                                                min(len(valores), i + 16))
                     if valores[j] is not None)
        med.append(viz[len(viz) // 2] if viz else None)
    for i in range(1, len(med)):
        if med[i] is not None and med[i - 1] is not None:
            med[i] = max(med[i - 1] - 1.2, min(med[i - 1] + 1.2, med[i]))
    validos = sorted(v for v in med if v is not None)
    if validos:
        gm = validos[len(validos) // 2]
        med = [None if v is None else max(gm - 14, min(gm + 14, v))
               for v in med]
    for i in range(len(med) - 2, -1, -1):
        if med[i] is not None and med[i + 1] is not None:
            med[i] = max(med[i + 1] - 1.2, min(med[i + 1] + 1.2, med[i]))
    return med


def pinta_tronco(arr, pose, comp, regra):
    """regra(t, d, luz) -> rgb ou None. t: 0 pescoco -> 1 barra;
    d: -1..1 do centro do tronco a borda da linha."""
    h, w = arr.shape[:2]
    luz = lum(arr)
    if pose == "cair":  # deitado: linhas viram colunas
        x0, x1 = int(w * 0.10), int(w * 0.50)
        centros, larguras, faixas = [], [], []
        for x in range(x0, x1):
            ys = np.where(comp[:, x])[0]
            if len(ys) >= 16 and ys.max() - ys.min() >= 24:
                centros.append((ys.min() + ys.max()) / 2)
                larguras.append(float(ys.max() - ys.min()))
                faixas.append((int(ys.min()), int(ys.max())))
            else:
                centros.append(None); larguras.append(None)
                faixas.append(None)
        centros, larguras = _suaviza(centros), _suaviza(larguras)
        for i in range(x1 - x0):
            if not faixas[i] or centros[i] is None:
                continue
            lo, hi = faixas[i]
            t = i / max(1, x1 - x0)
            for y in range(lo, hi + 1):
                if comp[y, x0 + i]:
                    d = (y - centros[i]) / max(1.0, larguras[i] / 2)
                    cor = regra(t, d, luz[y, x0 + i], x0 + i, y)
                    if cor is not None:
                        arr[y, x0 + i, :3] = cor
        return
    fa, fb = BANDA.get(pose, (0.12, 0.52))
    y0, y1 = int(h * fa), int(h * fb)
    centros, larguras, faixas = [], [], []
    for y in range(y0, y1):
        xs = np.where(comp[y])[0]
        if len(xs) >= 16 and xs.max() - xs.min() >= 24:
            centros.append((xs.min() + xs.max()) / 2)
            larguras.append(float(xs.max() - xs.min()))
            faixas.append((int(xs.min()), int(xs.max())))
        else:
            centros.append(None); larguras.append(None)
            faixas.append(None)
    centros, larguras = _suaviza(centros), _suaviza(larguras)
    for i in range(y1 - y0):
        if not faixas[i] or centros[i] is None:
            continue
        lo, hi = faixas[i]
        t = i / max(1, y1 - y0)
        for x in range(lo, hi + 1):
            if comp[y0 + i, x]:
                d = (x - centros[i]) / max(1.0, larguras[i] / 2)
                cor = regra(t, d, luz[y0 + i, x], x, y0 + i)
                if cor is not None:
                    arr[y0 + i, x, :3] = cor


def pele_mask(arr):
    r, g, b, a = canais(arr)
    return (a > 100) & (r > 105) & (r > g + 16) & (g > b + 10) & \
        (r - b > 42) & (r - b < 178) & (r < 252) & (g > 52) & (g < 196)


def cabeca(arr, ch, pose):
    """(cx, cy, largura, bbox) da cabeca, p/ proteger o rosto e
    vestir chapeu/touca. Alex: maior bandana azul da zona da
    cabeca; Nuscas/Mushi: bloco de cabelo mais alto; Piu: bone."""
    r, g, b, a = canais(arr)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    if ch == "alex":
        azul = (a > 100) & (b > r + 35) & (b > g + 15) & (b > 70)
        zona = xx < w * 0.30 if pose == "cair" else yy < h * 0.30
        lab, n = ndimage.label(azul & zona)
        melhor = None
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < 50:
                continue
            bb = bbox(m)
            if pose != "cair" and (bb[3] - bb[1] > 66 or
                                   bb[2] - bb[0] > 104):
                continue  # perna de jeans levantada, nao bandana
            if melhor is None or m.sum() > melhor[0]:
                melhor = (m.sum(), bb)
        if melhor is None:  # bandana fundida c/ outra peca (hit)
            lab, n = ndimage.label(azul & zona)
            for i in range(1, n + 1):
                m = lab == i
                if m.sum() >= 50 and (melhor is None or
                                      m.sum() > melhor[0]):
                    melhor = (m.sum(), bbox(m))
        x0, y0, x1, y1 = melhor[1]
        larg = max(min(x1 - x0, 72), int(h * 0.11), 30)
        if pose == "cair":
            larg = max(larg, 42)
        return (x0 + x1) / 2, (y0 + y1) / 2 + larg * 0.42, larg, \
            (x0, y0, x1, y1)
    if ch == "piu":
        bone = (a > 100) & (yy < h * 0.24) & (
            ((r > 175) & (g > 175) & (b > 160)) |
            ((b > r + 45) & (b > 110)))
        lab, n = ndimage.label(bone)
        melhor = None
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < 60:
                continue
            bb = bbox(m)
            chave = bb[0] if pose == "cair" else bb[1]
            if melhor is None or chave < melhor[0] or \
                    (chave == melhor[0] and m.sum() > melhor[1]):
                melhor = (chave, m.sum(), bb)
        x0, y0, x1, y1 = melhor[2]
        larg = max(30, x1 - x0)
        return (x0 + x1) / 2, y0 + larg * 0.62, larg, (x0, y0, x1, y1)
    # cabelo escuro: bloco mais alto (o de baixo e roupa/calca)
    v = arr[:, :, :3].max(2)
    zona = xx < w * 0.32 if pose == "cair" else yy < h * 0.36
    escuro = (a > 100) & (v < 80) & zona
    lab, n = ndimage.label(escuro)
    melhor = None
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() < 90:
            continue
        bb = bbox(m)
        chave = bb[0] if pose == "cair" else bb[1]
        if melhor is None or chave < melhor[0] or \
                (chave == melhor[0] and m.sum() > melhor[1]):
            melhor = (chave, m.sum(), bb)
    x0, y0, x1, y1 = melhor[2]
    larg = max(30, x1 - x0)
    if pose == "cair":
        return x0 + larg * 0.55, (y0 + y1) / 2, larg, (x0, y0, x1, y1)
    return (x0 + x1) / 2, y0 + larg * 0.48, larg, (x0, y0, x1, y1)


def bracos(arr, tronco, cab):
    """Pele dos bracos (fora da elipse da cabeca) com distancia
    geodesica a partir do tronco: t=0 ombro -> t=1 ponta da mao.
    E o que separa manga/punho/mao sem redesenhar o braco."""
    h, w = arr.shape[:2]
    cx, cy, larg, _ = cab
    yy, xx = np.mgrid[0:h, 0:w]
    elipse = (((xx - cx) / (min(larg, 76) * 0.62)) ** 2 +
              ((yy - cy) / (min(larg, 76) * 0.80)) ** 2) < 1.0
    pele = pele_mask(arr) & ~elipse
    fechada = ndimage.binary_closing(pele, iterations=2) & \
        (arr[:, :, 3] > 80) & ~elipse & ~tronco
    lab0, n0 = ndimage.label(fechada)
    pele = np.zeros_like(pele)
    for i in range(1, n0 + 1):
        m = lab0 == i
        if (m & pele_mask(arr)).sum() > 100:
            pele |= ndimage.binary_fill_holes(m) & \
                (arr[:, :, 3] > 80) & ~elipse & ~tronco
    perto = ndimage.binary_dilation(tronco, iterations=3)
    lab, n = ndimage.label(pele)
    tmap = np.full((h, w), -1.0)
    distmap = np.full((h, w), -1.0)
    for i in range(1, n + 1):
        comp = lab == i
        if comp.sum() < 120:
            continue
        sementes = np.argwhere(comp & perto)
        if len(sementes) == 0:  # antebraco separado: semente = ponto
            ys, xs = np.where(comp)  # mais perto do tronco
            tys, txs = np.where(tronco)
            if len(tys) == 0:
                continue
            d2 = ((xs[:, None] - txs[None, ::7]) ** 2 +
                  (ys[:, None] - tys[None, ::7]) ** 2)
            k = int(np.argmin(d2.min(1)))
            sementes = np.array([[ys[k], xs[k]]])
        dist = {}
        fila = deque()
        for y, x in sementes:
            if (y, x) not in dist:
                dist[(y, x)] = 0
                fila.append((y, x))
        while fila:
            y, x = fila.popleft()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and comp[ny, nx] and \
                        (ny, nx) not in dist:
                    dist[(ny, nx)] = dist[(y, x)] + 1
                    fila.append((ny, nx))
        if not dist:
            continue
        maxd = max(dist.values())
        if maxd < 22:
            continue
        for (y, x), dd in dist.items():
            tmap[y, x] = dd / maxd
            distmap[y, x] = dd
    return tmap, distmap


def pinta_bracos(arr, tmap, distmap, regra):
    """regra(t, dist, luz, x, y) -> rgb ou None (None = pele)."""
    luz = lum(arr)
    ys, xs = np.where(tmap >= 0)
    for y, x in zip(ys, xs):
        cor = regra(tmap[y, x], distmap[y, x], luz[y, x], x, y)
        if cor is not None:
            arr[y, x, :3] = cor


def mistura(base, cor, t):
    return tuple(int(base[i] * (1 - t) + cor[i] * t) for i in range(3))


# ---------- Alex mafioso ----------
def alex(arr, pose):
    r, g, b, a = canais(arr)
    v = arr[:, :, :3].max(2)
    sat = v - arr[:, :, :3].min(2)
    cand = (a > 20) & (b <= r + 30) & (
        ((v < 150) & (sat < 72)) | ((sat < 52) & (r - b < 20)))
    tronco = mascara_tronco(arr, pose, cand)
    cab = cabeca(arr, "alex", pose)

    def regra(t, d, luz, x, y):
        meia = 0.37 * max(0.0, 1.0 - t / 0.50)  # V da camisa
        if meia > 0.03 and abs(d) <= 0.055:      # gravata escura
            return mistura((16, 16, 24), (52, 52, 66), luz / 255)
        if meia > 0.03 and abs(d) <= meia:       # camisa branca
            return mistura((196, 198, 202), (252, 252, 250), luz / 255)
        if meia > 0.03 and abs(d) <= meia + 0.10:  # lapela firme
            return mistura((8, 8, 12), (38, 38, 48), luz / 255)
        if 0.40 < t < 0.47 and 0.52 < d < 0.66:  # lenco de bolso
            return (238, 236, 230) if t < 0.44 else (150, 24, 32)
        if t >= 0.40 and abs(d) <= 0.035:        # fechamento/botoes
            if any(abs(t - bt) < 0.035 for bt in (0.52, 0.68, 0.84)):
                return (86, 86, 98)
            return (10, 10, 14)
        base = mistura((14, 14, 19), (74, 74, 88), luz / 255)
        if (x // 6) % 4 == 0:                    # risca de giz sutil
            base = mistura(base, (104, 104, 120), 0.16)
        return base
    pinta_tronco(arr, pose, tronco, regra)

    # calca social: o jeans azul (fora da bandana) vira cinza escuro
    cx, cy, larg, _ = cab
    yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
    cabeca_zona = (((xx - cx) / (larg * 0.95)) ** 2 +
                   ((yy - cy) / (larg * 1.05)) ** 2) < 1.0
    jeans = (a > 100) & (b > r + 22) & (b > 55) & ~cabeca_zona
    if pose == "cair":
        jeans &= xx > arr.shape[1] * 0.42
    luz = lum(arr)
    arr[jeans, :3] = rampa(luz[jeans], (16, 16, 21), (88, 88, 100))

    # manga longa do paleto + punho branco, mao de pele
    tmap, distmap = bracos(arr, tronco, cab)

    def manga(t, dist, luz, x, y):
        if t < 0.82:
            base = mistura((14, 14, 19), (72, 72, 86), luz / 255)
            if (x // 6) % 4 == 0:
                base = mistura(base, (100, 100, 116), 0.14)
            return base
        if t < 0.865:
            return mistura((190, 192, 196), (250, 250, 248), luz / 255)
        return None
    pinta_bracos(arr, tmap, distmap, manga)

    # bandana sai: testa volta a ser pele (chapeu entra por cima)
    perto_cabeca = ((xx - cx) ** 2 + (yy - cy) ** 2) < (larg * 1.7) ** 2
    azul = (a > 100) & (b > r + 12) & (b > g + 6) & (b > 45) & \
        perto_cabeca & ~pele_mask(arr)
    pele = pele_mask(arr)
    tom = np.median(arr[pele, :3], axis=0) if pele.any() else \
        np.array([196, 140, 100])
    _, _, _, (bx0, by0, bx1, by1) = cab
    na_testa = azul & (xx >= bx0 - 8) & (xx <= bx1 + 8) & \
        (yy >= by0 - 4) & (yy <= by1 + 8)
    arr[na_testa, :3] = rampa(luz[na_testa],
                              tuple((tom * 0.55).astype(int)),
                              tuple(np.minimum(255, tom * 1.12).astype(int)))
    arr[azul & ~na_testa, 3] = 0  # pontas da bandana somem
    pontas = (a > 100) & (xx < bx0 - 4) & (yy < by1 + 30) & \
        perto_cabeca & ~pele_mask(arr) & (arr[:, :, :3].max(2) < 165)
    arr[pontas, 3] = 0
    return cab


def chapeu_mafia(im, cab, pose):
    """Fedora preto de aba larga e faixa cinza, desenhado limpo
    (supersampling so da forma, sem borrao no rosto)."""
    cx, cy, larg, (x0, y0, x1, y1) = cab
    ang = ANGULO.get(pose, -4)
    S = 3
    W, H = im.size
    ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # aba na linha da antiga bandana; copa baixa p/ caber no canvas
    brim_y = (y0 + (y1 - y0) * 0.42) * S
    if pose == "cair":
        cx, brim_y = (x0 + 34), (y0 + y1) / 2
        cx, brim_y = cx * S, brim_y * S
    else:
        cx = cx * S
    bw = larg * 1.62 * S          # largura da aba
    cw = larg * 0.92 * S          # largura da copa
    chh = larg * 0.52 * S         # altura da copa
    if pose != "cair" and brim_y - chh < 2 * S:
        chh = max(larg * 0.30 * S, brim_y - 2 * S)
    contorno = (6, 6, 9, 255)
    # aba (elipse achatada, frente um pouco mais baixa)
    d.ellipse([cx - bw / 2, brim_y - bw * 0.10, cx + bw / 2,
               brim_y + bw * 0.13], fill=(24, 24, 30, 255),
              outline=contorno, width=2 * S)
    d.ellipse([cx - bw / 2, brim_y - bw * 0.10, cx + bw / 2,
               brim_y + bw * 0.05], fill=(40, 40, 50, 255))
    # copa com topo vincado
    topo = brim_y - chh
    d.polygon([(cx - cw / 2, brim_y), (cx - cw * 0.42, topo + chh * 0.16),
               (cx - cw * 0.20, topo), (cx, topo + chh * 0.13),
               (cx + cw * 0.24, topo), (cx + cw * 0.44, topo + chh * 0.16),
               (cx + cw / 2, brim_y)], fill=(30, 30, 38, 255),
              outline=contorno)
    d.polygon([(cx - cw * 0.42, topo + chh * 0.16), (cx - cw * 0.20, topo),
               (cx, topo + chh * 0.13), (cx - cw * 0.06, brim_y),
               (cx - cw / 2, brim_y)], fill=(48, 48, 60, 255))
    # faixa do chapeu + fivela
    fy = brim_y - chh * 0.30
    d.rectangle([cx - cw / 2, fy, cx + cw / 2, brim_y],
                fill=(96, 20, 28, 255))
    if brim_y - fy > 6 * S:
        d.rectangle([cx + cw * 0.18, fy + 2 * S, cx + cw * 0.34,
                     brim_y - 2 * S], outline=(214, 178, 92, 255),
                    width=2 * S)
    d.line([cx - cw / 2, brim_y, cx + cw / 2, brim_y],
           fill=contorno, width=2 * S)
    if ang:
        ov = ov.rotate(-ang, resample=Image.BICUBIC,
                       center=(cx, brim_y))
    ov = ov.resize((W, H), Image.LANCZOS)
    im.alpha_composite(ov)
    return im


# ---------- Mushi tatuador ----------
def mushi(arr, pose):
    r, g, b, a = canais(arr)
    # sem raio: o efeito eletrico azul/ciano sai do sprite
    raio = (a > 40) & (b > 68) & (g > 58) & (b > r + 16)
    arr[raio, 3] = 0
    if pose in ("especial", "especial2", "vitoria"):
        # faiscas brancas restantes + pedacos soltos do efeito
        branco = (arr[:, :, 3] > 40) & (r > 198) & (g > 198) & \
            (b > 190)
        lab, n = ndimage.label(branco)
        for i in range(1, n + 1):
            m = lab == i
            ys, xs = np.where(m)
            if len(ys) and xs.min() > arr.shape[1] * 0.30:
                arr[m, 3] = 0
        solido = arr[:, :, 3] > 60
        lab, n = ndimage.label(solido)
        for i in range(1, n + 1):
            m = lab == i
            if m.sum() < 260:
                arr[m, 3] = 0
        cab0 = cabeca(arr, "mushi", pose)
        yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
        fora = (((xx - cab0[0]) / (min(cab0[2], 76) * 0.62)) ** 2 +
                ((yy - cab0[1]) / (min(cab0[2], 76) * 0.80)) ** 2) >= 1.0
        faisca = fora & (arr[:, :, 3] > 40) & (r > 156) & \
            (g > 156) & (b >= r - 22)
        arr[faisca, 3] = 0
    r, g, b, a = canais(arr)
    cand = (a > 20) & (r > 78) & (g < 102) & (r > g + 52) & (r > b + 42)
    tronco = mascara_tronco(arr, pose, cand)
    cab = cabeca(arr, "mushi", pose)

    def regra(t, d, luz, x, y):
        if abs(d) <= 0.70:  # avental preto
            if 0.16 < t < 0.34 and abs(d) < 0.20:  # emblema redondo
                dist = math.hypot(d / 0.20, (t - 0.25) / 0.09)
                if dist < 1.0:
                    return (156, 28, 36) if dist > 0.62 else (16, 14, 16)
            if 0.60 < t < 0.86 and abs(d) < 0.34:  # bolso do avental
                if t < 0.635 or abs(d) > 0.30:
                    return (156, 28, 36)
                return mistura((10, 10, 12), (44, 42, 46), luz / 255)
            if abs(abs(d) - 0.30 * (1 - t)) < 0.045 and t < 0.55:
                return (150, 22, 30)  # alca do avental
            return mistura((12, 12, 14), (58, 56, 60), luz / 255)
        if abs(d) <= 0.77:  # vivo vermelho do avental
            return mistura((96, 14, 20), (206, 38, 46), luz / 255)
        # camiseta vermelha (ombros/mangas), vermelho vivo e limpo
        return mistura((92, 12, 18), (232, 52, 56), luz / 255)
    pinta_tronco(arr, pose, tronco, regra)

    # cinto vermelho na calca preta
    yy = np.mgrid[0:arr.shape[0], 0:arr.shape[1]][0]
    if tronco.any() and pose != "cair":
        fundo_col = np.where(tronco.any(0),
                             arr.shape[0] - 1 -
                             np.argmax(tronco[::-1], axis=0), -99)
        cinto = (a > 100) & (yy > fundo_col[None, :]) & \
            (yy <= fundo_col[None, :] + 9) & \
            (arr[:, :, :3].max(2) < 120)
        arr[cinto, :3] = (150, 24, 32)

    # bracos tatuados + luva preta de tatuador
    tmap, distmap = bracos(arr, tronco, cab)

    def tattoo(t, dist, luz, x, y):
        if t >= 0.84:  # luva
            return mistura((10, 10, 12), (52, 50, 56), luz / 255)
        if t >= 0.80:  # punho vermelho da luva
            return mistura((96, 14, 20), (206, 38, 46), luz / 255)
        # tinta: faixas e espirais escuras sobre a pele
        faixa = (dist % 30) < 6
        espiral = math.sin((x * 0.55 + y * 0.85) / 6.5) > 0.90
        if faixa or espiral:
            pele = tuple(arr[y, x, :3])
            return mistura(pele, (26, 22, 30), 0.88)
        return None
    pinta_bracos(arr, tmap, distmap, tattoo)
    return cab


# ---------- Nuscas casaco + touca ----------
def nuscas(arr, pose):
    r, g, b, a = canais(arr)
    # sem escudo/tela: o holograma verde sai do sprite
    brilho = (a > 40) & (((g > 84) & (g > r + 30)) |
                         ((b > 88) & (b > r + 24) & (r > 64)))
    lab, n = ndimage.label(brilho)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() > 380:  # a tela; pedaco pequeno e brilho na mao
            arr[m, 3] = 0
    if pose in ("especial", "especial2", "vitoria"):
        yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
        zona_tela = (xx > arr.shape[1] * 0.55) & (arr[:, :, 3] > 40) & \
            (g >= r - 8) & (b >= r - 18) & \
            (arr[:, :, :3].max(2) > 52) & ~pele_mask(arr)
        arr[zona_tela, 3] = 0
        solido = arr[:, :, 3] > 60
        lab, n = ndimage.label(solido)
        if n > 1:
            tam = ndimage.sum(solido, lab, range(1, n + 1))
            corpo = 1 + int(np.argmax(tam))
            arr[solido & (lab != corpo), 3] = 0
        arr[xx > arr.shape[1] * 0.70, 3] = 0
    resto = brilho & (arr[:, :, 3] > 40)
    if resto.any():  # mao com brilho verde volta a tom de pele
        pele = pele_mask(arr)
        tom = np.median(arr[pele, :3], axis=0) if pele.any() else \
            np.array([196, 140, 100])
        arr[resto, :3] = rampa(lum(arr)[resto],
                               tuple((tom * 0.55).astype(int)),
                               tuple(np.minimum(255, tom * 1.1).astype(int)))
    r, g, b, a = canais(arr)
    cand = (a > 20) & (g >= r - 8) & (g > b + 26) & (g > 56) & (r < 175)
    tronco = mascara_tronco(arr, pose, cand)
    cab = cabeca(arr, "nuscas", pose)

    def regra(t, d, luz, x, y):
        if abs(d) <= 0.17:  # camiseta por baixo do casaco aberto
            if abs(d) <= 0.035:
                return mistura((24, 34, 22), (52, 70, 44), luz / 255)
            return mistura((58, 72, 40), (142, 162, 106), luz / 255)
        if abs(d) <= 0.34:  # lapela
            if abs(abs(d) - 0.34) < 0.035:
                return (16, 22, 18)
            return mistura((12, 20, 16), (46, 66, 50), luz / 255)
        if 0.66 < t < 0.84 and 0.58 < abs(d) < 0.92:  # bolso
            if t < 0.695 or abs(d) > 0.87:
                return (14, 20, 16)
            return mistura((14, 24, 19), (48, 68, 54), luz / 255)
        if 0.24 < d < 0.34 and any(abs(t - bt) < 0.03
                                   for bt in (0.38, 0.56, 0.74)):
            return (196, 170, 96)  # botao dourado
        base = mistura((16, 27, 22), (60, 84, 66), luz / 255)
        if (y // 9) % 3 == 0:  # textura do tecido, limpa
            base = mistura(base, (104, 130, 102), 0.22)
        return base
    pinta_tronco(arr, pose, tronco, regra)

    # manga longa do casaco + punho, mao de pele
    tmap, distmap = bracos(arr, tronco, cab)

    def manga(t, dist, luz, x, y):
        if t < 0.82:
            base = mistura((16, 27, 22), (58, 82, 64), luz / 255)
            if (y // 9) % 3 == 0:
                base = mistura(base, (102, 128, 100), 0.22)
            return base
        if t < 0.865:
            return mistura((14, 22, 17), (52, 70, 54), luz / 255)
        return None
    pinta_bracos(arr, tmap, distmap, manga)
    return cab, tronco


def saia_casaco(im, tronco, pose):
    """Saia longa do casaco nas laterais (casaco, nao jaqueta):
    paineis que descem do tronco ate a coxa, sem cobrir as pernas
    no centro. Poses deitado/agachado: saia curta ou nenhuma."""
    if pose in ("cair", "cair2", "levantar"):
        return im
    ys, xs = np.where(tronco)
    if len(ys) == 0:
        return im
    yb, x0, x1 = ys.max(), xs.min(), xs.max()
    cx = (x0 + x1) / 2
    comp = 44 if pose in ("agachar", "agachar2", "bloquear",
                          "bloquear2") else 88
    comp = min(comp, im.height - yb - 6)
    if comp < 24:
        return im
    S = 3
    ov = Image.new("RGBA", (im.width * S, im.height * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for lado in (-1, 1):
        bx = cx + lado * (x1 - x0) * 0.38
        ex = cx + lado * (x1 - x0) * 0.54
        pts = [(bx * S, (yb - 14) * S), (ex * S, (yb - 8) * S),
               ((ex - lado * 6) * S, (yb + comp) * S),
               ((bx + lado * 10) * S, (yb + comp - 10) * S)]
        d.polygon(pts, fill=(24, 38, 31, 255), outline=(8, 14, 11, 255))
        d.line([pts[1], pts[2]], fill=(86, 112, 88, 255), width=3 * S)
        meio = ((pts[0][0] + pts[1][0]) / 2, pts[0][1])
        d.line([meio, ((pts[2][0] + pts[3][0]) / 2, pts[2][1])],
               fill=(14, 24, 19, 255), width=3 * S)
        d.line([pts[0], pts[3]], fill=(14, 22, 17, 255), width=3 * S)
    ov = ov.resize(im.size, Image.LANCZOS)
    # so onde nao ha perna no centro: compoe atras do que ja existe
    base = Image.alpha_composite(ov, im)
    im.paste(base, (0, 0))
    return im


def touca(im, cab, pose):
    """Touca preta de barra canelada sobre o topo do cabelo;
    rosto, barba e cachos das laterais ficam de fora."""
    cx, cy, larg, (x0, y0, x1, y1) = cab
    ang = ANGULO.get(pose, 0)
    S = 3
    W, H = im.size
    ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    if pose == "cair":  # cabeca a esquerda, topo p/ esquerda
        cxp, cyp = (x0 + larg * 0.30) * S, cy * S
        raio_x, raio_y = larg * 0.34 * S, larg * 0.54 * S
    else:
        cxp = cx * S
        cyp = (y0 + larg * 0.30) * S
        raio_x, raio_y = larg * 0.45 * S, larg * 0.25 * S
    # copa da touca
    d.ellipse([cxp - raio_x, cyp - raio_y, cxp + raio_x, cyp + raio_y],
              fill=(26, 27, 32, 255), outline=(8, 8, 11, 255),
              width=2 * S)
    d.ellipse([cxp - raio_x * 0.72, cyp - raio_y * 0.92,
               cxp + raio_x * 0.30, cyp - raio_y * 0.05],
              fill=(52, 54, 62, 255))
    # barra canelada dobrada, curva acompanhando a copa
    by = cyp + raio_y * 0.34
    arco = []
    for k in range(25):
        ang2 = math.pi * (0.08 + 0.84 * k / 24)
        arco.append((cxp + raio_x * math.cos(ang2),
                     cyp + raio_y * math.sin(ang2)))
    d.polygon([(cxp - raio_x * 0.97, by), (cxp + raio_x * 0.97, by)] +
              arco[::-1], fill=(18, 19, 23, 255),
              outline=(8, 8, 11, 255))
    for i in range(-8, 9):  # canelado
        x = cxp + i * raio_x / 8.5
        fundo_y = cyp + raio_y * math.sqrt(max(
            0.0, 1 - (i / 8.5) ** 2)) - 2 * S
        d.line([x, by + 3 * S, x, fundo_y],
               fill=(56, 58, 66, 255), width=2 * S)
    d.line([(cxp - raio_x * 0.97, by + 3 * S),
            (cxp + raio_x * 0.97, by + 3 * S)],
           fill=(74, 116, 72, 255), width=3 * S)
    if ang:
        ov = ov.rotate(-ang, resample=Image.BICUBIC,
                       center=(cxp, cyp))
    ov = ov.resize((W, H), Image.LANCZOS)
    im.alpha_composite(ov)
    return im


# ---------- Piu acabamento detalhado ----------
def piu(arr, pose):
    r, g, b, a = canais(arr)
    cand = (a > 20) & (b > r + 38) & (b > g + 16) & (b > 118)
    tronco = mascara_tronco(arr, pose, cand)
    cab = cabeca(arr, "piu", pose)

    def regra(t, d, luz, x, y):
        if 0.335 < t < 0.360 and abs(d) < 0.62:  # listra fina
            return mistura((196, 210, 228), (252, 254, 255), luz / 255)
        if t > 0.92:  # barra da camiseta
            return mistura((16, 52, 128), (44, 96, 200), luz / 255)
        if abs(d) > 0.88 and t < 0.48:  # punho da manga
            return mistura((14, 44, 108), (44, 96, 200), luz / 255)
        if 0.46 < t < 0.62 and 0.34 < d < 0.62:  # bolso
            if t < 0.485 or d > 0.57:
                return (14, 44, 108)
            return mistura((20, 70, 168), (66, 128, 232), luz / 255)
        base = mistura((18, 62, 152), (84, 156, 252), luz / 255)
        if math.sin((x * 0.8 + y * 1.9) / 10.0) > 0.93:  # dobra
            base = mistura(base, (12, 40, 104), 0.55)
        if math.sin((x * 0.8 + y * 1.9) / 10.0) < -0.95:  # brilho
            base = mistura(base, (150, 200, 255), 0.4)
        return base
    pinta_tronco(arr, pose, tronco, regra)

    # calca jeans: costura aparente, desbotado, cinto com fivela
    luz = lum(arr)
    jeans = (a > 100) & (b > r + 18) & (b > g + 4) & (b > 52) & \
        ~tronco
    yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
    if pose == "cair":
        jeans &= xx > arr.shape[1] * 0.40
    else:
        ys, _ = np.where(tronco)
        if len(ys):
            jeans &= yy > ys.max() - 26
    jeans = ndimage.binary_opening(jeans, iterations=1)
    arr[jeans, :3] = rampa(luz[jeans], (24, 46, 84), (102, 142, 192))
    silhueta = ndimage.binary_dilation(arr[:, :, 3] < 60,
                                       iterations=2)
    borda = jeans & silhueta
    costura = borda & (((xx + yy) // 9) % 2 == 0)
    arr[costura, :3] = (196, 152, 92)
    ys, _ = np.where(tronco)
    if len(ys) and pose != "cair":
        fundo_col = np.where(tronco.any(0),
                             arr.shape[0] - 1 -
                             np.argmax(tronco[::-1], axis=0), -99)
        cinto = jeans & (yy > fundo_col[None, :] - 2) & \
            (yy <= fundo_col[None, :] + 8)
        arr[cinto, :3] = (24, 22, 26)
        xs_c = np.where(cinto.any(0))[0]
        if len(xs_c):
            cx = int(np.median(xs_c))
            fivela = cinto & (np.abs(xx - cx) < 9)
            arr[fivela, :3] = (214, 178, 92)

    # munhequeira branca/azul nos dois bracos
    tmap, distmap = bracos(arr, tronco, cab)

    def munhequeira(t, dist, luz, x, y):
        if 0.64 <= t < 0.76:
            if t < 0.68 or t >= 0.72:
                return mistura((20, 70, 168), (66, 128, 232), luz / 255)
            return mistura((204, 216, 234), (252, 254, 255), luz / 255)
        return None
    pinta_bracos(arr, tmap, distmap, munhequeira)

    # bone: costura dos paineis + nota; aba azul viva
    cx, cy, larg, (x0, y0, x1, y1) = cab
    zona = (yy >= y0 - 2) & (yy <= y0 + (y1 - y0) * 0.82) & \
        (xx >= x0 - 2) & (xx <= x1 + 2) & (a > 100)
    branco = maior_componente(zona & (r > 168) & (g > 168) &
                              (b > 150))
    azul_bone = maior_componente(zona & (b > r + 38) & (b > 92))
    arr[azul_bone, :3] = rampa(luz[azul_bone], (16, 56, 138),
                               (84, 156, 252))
    if branco.any():
        ys_b, xs_b = np.where(branco)
        cxb = (xs_b.min() + xs_b.max()) / 2
        costura_bone = branco & (np.abs(xx - cxb) < 2)
        arr[costura_bone, :3] = (120, 150, 190)
        nota = branco & (((xx - cxb - 4) / 4.5) ** 2 +
                         ((yy - (ys_b.min() + 13)) / 4.0) ** 2 < 1)
        haste = branco & (np.abs(xx - cxb) < 1.6) & \
            (yy > ys_b.min() + 3) & (yy < ys_b.min() + 14)
        arr[nota | haste, :3] = (18, 44, 110)

    # cadarco: linhas escuras no tenis claro da parte de baixo
    tenis = (a > 100) & (r > 170) & (g > 170) & (b > 160) & \
        (yy > arr.shape[0] * 0.80)
    cadarco = tenis & (((xx - yy) // 7) % 3 == 0)
    arr[cadarco, :3] = (90, 110, 140)

    # acabamento: contraste vivo + contorno firme, sem borrao
    rgb = arr[:, :, :3].astype(float)
    cinza = rgb.mean(2, keepdims=True)
    rgb = cinza + (rgb - cinza) * 1.10
    rgb = (rgb - 128) * 1.06 + 128
    arr[:, :, :3] = np.clip(rgb, 0, 255)
    solido = arr[:, :, 3] > 200
    borda_ext = solido & ~ndimage.binary_erosion(solido, iterations=1)
    arr[borda_ext, :3] = (arr[borda_ext, :3] * 0.62).astype(int)
    return cab


def processa(ch, pose):
    p = os.path.join(SPRITES, ch, "skin1", pose + ".png")
    im = Image.open(p).convert("RGBA")
    arr = np.array(im).astype(int)
    if ch == "alex":
        cab = alex(arr, pose)
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
        im = chapeu_mafia(im, cab, pose)
    elif ch == "mushi":
        mushi(arr, pose)
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    elif ch == "nuscas":
        cab, tronco = nuscas(arr, pose)
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
        im = saia_casaco(im, tronco, pose)
        im = touca(im, cab, pose)
    elif ch == "piu":
        piu(arr, pose)
        im = Image.fromarray(arr.astype(np.uint8), "RGBA")
    im.save(p)


def main():
    if not os.path.exists(BACKUP):
        with zipfile.ZipFile(BACKUP, "w", zipfile.ZIP_DEFLATED) as bk:
            for ch in ALTERADOS:
                for pose in POSES:
                    rel = f"sprites/{ch}/skin1/{pose}.png"
                    bk.write(os.path.join(BASE, "gamedata", rel), rel)
        print("backup:", BACKUP)
    else:  # restaura antes: rodar de novo nao acumula pintura
        with zipfile.ZipFile(BACKUP) as bk:
            for rel in bk.namelist():
                with open(os.path.join(BASE, "gamedata", rel),
                          "wb") as f:
                    f.write(bk.read(rel))
        print("restaurado do backup p/ repintar limpo")
    n = 0
    for ch in ALTERADOS:
        for pose in POSES:
            processa(ch, pose)
            n += 1
        print(ch, "skin unica aplicada nas 30 poses")
    print(f"{n} sprites (Alex/Mushi/Nuscas/Piu x 30); "
          "Darkness e Batuta intocados")


if __name__ == "__main__":
    main()
