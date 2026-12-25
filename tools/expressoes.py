#!/usr/bin/env python3
"""NAO RODAR (v1.7.0): o Guigo rejeitou a expressao redesenhada
("ta com borrao", "ta estranho") e a boca ORIGINAL nitida voltou
(tools/restaurar_boca_original_e_paleto_mafia.py). Este arquivo
fica so como historico.

Expressoes faciais por acao, SUTIS (v2; pedido do Guigo: nada de
sorriso permanente e nada de expressao exagerada/com rabisco).
Piu, Alex, Mushi e Batuta sorriam mostrando os dentes em quase
tudo, inclusive apanhando; Darkness e Nuscas ja eram serios e nao
sao tocados. Sorriso so no taunt e na vitoria (intactos):

  idle/andar/correr/pular .... serio/concentrado (boca fechada,
                               linha curta, fina e translucida)
  soco/chute/especial/agachar2 esforco (dentes cerrados, so um
                               pouco menos brilhantes; sem risco
                               atravessando a boca)
  bloquear/agachar/levantar .. tensao (boca fechada, linha leve)
  hit/hit2 ................... dor (boca entreaberta pequena e
                               suave, sem retangulo escuro nem
                               arco de contorno)
  cair/cair2 ................. K.O. (boca fechada, olho fechado)

Sem sobrancelha desenhada por cima: a do sprite ja basta. Como
funciona: detecta o bloco branco dos dentes na skin1 (a geometria
e identica nas 5 skins), preenche a boca com pele/barba amostrada
do proprio rosto (textura da bochecha espelhada, remendo pequeno
e com feather largo) e desenha a linha da boca em supersample,
fina e com alfa baixo. Poses em que a boca ja esta certa (aberta
de dor/grito, coberta pelo braco ou pela barba, K.O. de olho
fechado) ficam intocadas -- ver PULAR. Nao mexe em logo, icone,
corpo, roupa nem likeness: so a regiao da boca/olho.

Migracao v1->v2: sprite ja editado pela v1 (marcador
"expressoes-v1") nao e reeditado do zero (os dentes ja sumiram);
ele passa por suavizar_v1(): a dor perde o retangulo escuro
(inpaint por difusao a partir das bordas do rosto + boca suave)
e as linhas finas escuras sobre a pele perdem contraste. Depois
ganha o marcador "expressoes-v2" e e pulado nas proximas rodadas.

Uso:  python3 tools/expressoes.py            # aplica nos PNGs
      python3 tools/expressoes.py --debug    # folha com as caixas
Saida quantizada p/ paleta (mesmo formato leve dos originais)."""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from PIL.PngImagePlugin import PngInfo

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPRITES = os.path.join(BASE, "gamedata", "sprites")
CHARS = ["piu", "alex", "mushi", "rodolpho"]  # os que sorriam
POSES = ["idle", "idle2", "idle3", "andar", "andar2", "andar3",
         "correr", "correr2", "correr3", "pular", "pular2",
         "soco2", "soco", "chute2", "chute", "especial2", "especial",
         "hit2", "hit", "bloquear", "bloquear2", "agachar",
         "agachar2", "cair", "cair2", "levantar",
         "taunt", "taunt2", "vitoria", "vitoria2"]
EXPRESSAO = {}
for _p in ["idle", "idle2", "idle3", "andar", "andar2", "andar3",
           "correr", "correr2", "correr3", "pular", "pular2"]:
    EXPRESSAO[_p] = "serio"
for _p in ["soco2", "soco", "chute2", "chute", "especial2",
           "especial", "agachar2"]:
    EXPRESSAO[_p] = "esforco"
for _p in ["bloquear", "bloquear2", "agachar", "levantar"]:
    EXPRESSAO[_p] = "tensao"
for _p in ["hit", "hit2"]:
    EXPRESSAO[_p] = "dor"
for _p in ["cair", "cair2"]:
    EXPRESSAO[_p] = "ko"
# taunt/vitoria: sorriso liberado, sem entrada = nao mexe

# Boca ja certa ou coberta: nao tocar (conferido visualmente).
PULAR = {
    ("piu", "bloquear2"),                    # braco cobre a boca
    ("alex", "bloquear2"), ("alex", "hit"),  # coberta / dor aberta
    ("mushi", "agachar"), ("mushi", "bloquear"),
    ("mushi", "bloquear2"),                  # barba/braco cobrem
    ("mushi", "cair"),                       # K.O. olho fechado
    ("mushi", "cair2"), ("mushi", "hit"),
    ("mushi", "levantar"),                   # boca aberta de dor/esforco
    ("rodolpho", "agachar"), ("rodolpho", "bloquear"),
    ("rodolpho", "bloquear2"), ("rodolpho", "cair"),
    ("rodolpho", "levantar"),                # barba cobre / olho fechado
    ("rodolpho", "cair2"), ("rodolpho", "especial"),
    ("rodolpho", "especial2"),               # grito de esforco/dor
}
# Caixas manuais onde o detector confunde (efeito, braco, bone).
MANUAL = {
    ("piu", "cair"): (37, 85, 42, 97),       # deitado: boca vertical
    ("alex", "cair"): (50, 44, 55, 59),      # idem (detector pegava
                                             # a caveira da camiseta)
    ("piu", "cair2"): (86, 52, 100, 62),     # detector pegava o olho
    ("mushi", "soco"): (218, 70, 226, 73),
    ("mushi", "especial"): (279, 71, 289, 77),
    ("mushi", "chute"): (141, 63, 147, 65),
    ("rodolpho", "chute"): (85, 47, 92, 49),
}
MANUAL_OLHO = {("piu", "cair"): (24, 92, 29, 98),
               ("alex", "cair"): (35, 50, 40, 57),
               ("piu", "cair2"): (58, 36, 70, 48),
               ("alex", "cair2"): (48, 8, 55, 16)}
MARCADOR = "expressoes-v2"
MARCADOR_V1 = "expressoes-v1"
# Caixas do retangulo de dor da v1 (conferidas visualmente; a
# geometria e a mesma nas 5 skins). So p/ a migracao v1->v2.
DOR_V1 = {
    ("piu", "hit"): (159, 80, 191, 98),
    ("piu", "hit2"): (105, 29, 138, 50),
    ("alex", "hit2"): (78, 28, 105, 45),
    ("mushi", "hit2"): (85, 30, 113, 47),
    ("rodolpho", "hit"): (168, 74, 198, 89),
    ("rodolpho", "hit2"): (86, 26, 114, 44),
}


def componentes(mask):
    """Componentes conexos (8-vizinhos) de uma mascara booleana."""
    ys, xs = np.where(mask)
    pts = set(zip(ys.tolist(), xs.tolist()))
    out = []
    while pts:
        seed = pts.pop()
        fila = deque([seed])
        comp = [seed]
        while fila:
            cy, cx = fila.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    n = (cy + dy, cx + dx)
                    if n in pts:
                        pts.remove(n)
                        fila.append(n)
                        comp.append(n)
        yy = [p[0] for p in comp]
        xx = [p[1] for p in comp]
        out.append(dict(n=len(comp), x0=min(xx), y0=min(yy),
                        x1=max(xx), y1=max(yy)))
    return out


def candidatos(ch, pose):
    """Blocos brancos candidatos a dentes, melhor primeiro."""
    im = np.array(Image.open(os.path.join(
        SPRITES, ch, "skin1", pose + ".png")).convert("RGBA")).astype(int)
    h, w, _ = im.shape
    r, g, b, a = im[:, :, 0], im[:, :, 1], im[:, :, 2], im[:, :, 3]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    branco = (a > 200) & (mn > 165) & ((mx - mn) < 75) & \
        (r >= g - 5) & (g >= b - 15)
    if pose == "cair":                       # cabeca a esquerda
        branco[:, int(w * 0.42):] = False
    elif pose != "cair2":
        lim = int(h * (0.45 if pose in ("agachar", "agachar2",
                                        "levantar", "bloquear",
                                        "bloquear2") else 0.36))
        branco[lim:, :] = False
    cs = []
    for c in componentes(branco):
        cw, chh = c["x1"] - c["x0"] + 1, c["y1"] - c["y0"] + 1
        c["w"], c["h"] = cw, chh
        if 8 <= c["n"] <= 260 and 5 <= cw <= 36 and 3 <= chh <= 22 \
                and cw >= chh * 0.4:
            cs.append(c)
    pele_mask = (a > 200) & (r > 110) & (r > g + 18) & (g > b + 8) \
        & (r - b > 45)
    for c in cs:
        fill = c["n"] / (c["w"] * c["h"])
        c["score"] = c["n"] * fill * (1.6 if c["w"] >= 12 else 1.0)
        if c["y0"] < 8:                      # bone/efeito no topo
            c["score"] *= 0.15
        if c["x0"] == 0:                     # encostado na borda
            c["score"] *= 0.2
        frac = c["y0"] / h                   # boca fica na cabeca;
        if pose not in ("cair", "cair2", "especial", "especial2",
                        "hit", "hit2"):      # caveira/teclado abaixo
            if frac > 0.24:
                c["score"] *= 0.12
            elif frac < 0.06:
                c["score"] *= 0.4
        x0, x1 = max(0, c["x0"] - 7), min(w, c["x1"] + 8)
        y0, y1 = max(0, c["y0"] - 7), min(h, c["y1"] + 8)
        ring = pele_mask[y0:y1, x0:x1]       # bochecha ao redor
        c["score"] *= 0.35 + 2.2 * (float(ring.mean()) if ring.size
                                    else 0)
        for o in cs:                         # olho logo acima
            if o is not c and 10 <= c["y0"] - o["y1"] <= 38 and \
                    abs((o["x0"] + o["x1"]) - (c["x0"] + c["x1"])) <= 56 \
                    and o["n"] < c["n"]:
                c["score"] *= 1.8
                break
    cs.sort(key=lambda c: -c["score"])
    return cs


def caixa_boca(ch, pose):
    """(dentes, olho) ou (None, None) se nao e p/ mexer."""
    if pose not in EXPRESSAO or (ch, pose) in PULAR:
        return None, None
    if (ch, pose) in MANUAL:
        return MANUAL[(ch, pose)], MANUAL_OLHO.get((ch, pose))
    cs = candidatos(ch, pose)
    if not cs:
        return None, None
    c = cs[0]
    dentes = (c["x0"], c["y0"], c["x1"], c["y1"])
    olho = MANUAL_OLHO.get((ch, pose))
    for o in cs[1:] if olho is None else []:
        if o["y1"] < dentes[1] - 8 and abs(o["x0"] - dentes[0]) < 30 \
                and o["y0"] > 12:
            olho = (o["x0"], o["y0"], o["x1"], o["y1"])
            break
    return dentes, olho


def _mediana(arr, xa, xb, ya, yb, cond):
    xa, xb = max(0, xa), min(arr.shape[1], xb)
    ya, yb = max(0, ya), min(arr.shape[0], yb)
    if xb <= xa or yb <= ya:
        return None
    reg = arr[ya:yb, xa:xb]
    m = cond(reg)
    if m.sum() < 8:
        return None
    return np.median(reg[m][:, :3], axis=0)


def editar(im, dentes, expr, ch, olho=None):
    """Aplica a expressao na regiao da boca (e olho, se dor/K.O.)."""
    im = im.convert("RGBA").copy()
    x0, y0, x1, y1 = dentes
    if (y1 - y0) > (x1 - x0) * 1.3:
        # deitado (cair): gira, edita na horizontal, gira de volta
        girada = im.transpose(Image.ROTATE_90)
        caixa = (y0, im.width - 1 - x1, y1, im.width - 1 - x0)
        olho_g = None
        if olho:
            olho_g = (olho[1], im.width - 1 - olho[2], olho[3],
                      im.width - 1 - olho[0])
        return editar(girada, caixa, expr, ch, olho_g).transpose(
            Image.ROTATE_270)
    arr = np.array(im).astype(float)
    if ch in ("mushi", "rodolpho"):          # nucleo branco menor
        bx0, bx1, by0, by1 = x0 - 7, x1 + 4, y0 - 1, y1 + 3
    else:                                    # remendo pequeno (v2)
        bx0, bx1, by0, by1 = x0 - 6, x1 + 3, y0 - 1, y1 + 2
    bx0, by0 = max(0, bx0), max(0, by0)
    bx1 = min(im.width - 1, bx1)
    by1 = min(im.height - 1, by1)
    w, h = bx1 - bx0 + 1, by1 - by0 + 1
    pele = _mediana(arr, bx0 - 28, bx1, by0 - 32, by0 - 2,
                    lambda r: (r[:, :, 3] > 200) & (r[:, :, 0] > 110)
                    & (r[:, :, 0] > r[:, :, 1] + 18)
                    & (r[:, :, 1] > r[:, :, 2] + 8))
    if pele is None:
        pele = np.array([212., 152., 108.])
    queixo = _mediana(arr, bx0, bx1, by1 + 2, by1 + 16,
                      lambda r: (r[:, :, 3] > 200)
                      & (r[:, :, :3].mean(axis=2) < 120))
    if queixo is None:
        queixo = pele * 0.82
    # textura da bochecha acima da boca, espelhada (so luminancia)
    if by0 - 2 - h >= 0:
        tex = arr[by0 - 2 - h:by0 - 1, bx0:bx1 + 1, :3].copy()[::-1] \
            .mean(axis=2)[:h, :w]
    else:
        tex = np.full((h, w), 140.)
    tex = np.clip(tex / max(tex.mean(), 1), 0.86, 1.12)
    t = np.clip((np.linspace(0, 1, h) - 0.45) / 0.55, 0, 1) \
        [:, None, None] ** 1.3
    patch = np.zeros((h, w, 4))
    patch[:, :, :3] = (pele[None, None, :] * (1 - t)
                       + queixo[None, None, :] * t) * tex[:, :, None]
    patch[:, :, 3] = 255
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.maximum(np.abs(xx - w / 2) / (w / 2),
                   np.abs(yy - h / 2) / (h / 2))
    alpha = np.clip((1.05 - d) * 2.6, 0, 0.96)[:, :, None]
    alpha *= (arr[by0:by1 + 1, bx0:bx1 + 1, 3:4] > 200)
    reg = arr[by0:by1 + 1, bx0:bx1 + 1]
    if expr == "dor":
        # boca entreaberta pequena e suave sobre o remendo de pele:
        # elipse macia, cor discreta, sem retangulo nem contorno
        reg[:] = reg * (1 - alpha) + patch * alpha
        cx, cy = w * 0.56, h * 0.52
        dd = np.sqrt(((xx - cx) / max(w * 0.26, 1)) ** 2
                     + ((yy - cy) / max(h * 0.24, 1)) ** 2)
        boca = (np.clip((1.12 - dd) / 0.5, 0, 1) ** 1.6)[:, :, None]
        boca *= alpha
        cor_boca = np.array([104., 50., 42.])
        reg[:, :, :3] = reg[:, :, :3] * (1 - boca * 0.88) \
            + cor_boca * boca * 0.88
    elif expr == "esforco":
        # dentes cerrados: achata topo/base e tira o brilho
        flat = np.zeros_like(alpha)
        k = max(1, h // 4)
        flat[:k] = alpha[:k]
        flat[-k:] = alpha[-k:]
        reg[:] = reg * (1 - flat) + patch * flat
        dentes_mask = reg[:, :, :3].min(axis=2, keepdims=True) > 150
        reg[:, :, :3] = np.where(
            dentes_mask,
            reg[:, :, :3] * np.array([0.88, 0.83, 0.75]),
            reg[:, :, :3])
    else:                                    # serio/tensao/ko
        reg[:] = reg * (1 - alpha) + patch * alpha
    arr[by0:by1 + 1, bx0:bx1 + 1] = reg
    # olho apertado/fechado na dor e no K.O.
    if olho and expr in ("dor", "ko"):
        ex0, ey0, ex1, ey1 = olho
        ex0, ey0 = max(0, ex0 - 2), max(0, ey0 - 1)
        ex1 = min(im.width - 1, ex1 + 2)
        ey1 = min(im.height - 1, ey1 + 1)
        sub = arr[ey0:ey1 + 1, ex0:ex1 + 1]
        claro = sub[:, :, :3].min(axis=2) > 140
        sub[claro, :3] = sub[claro, :3] * 0.35 + pele * 0.60
        arr[ey0:ey1 + 1, ex0:ex1 + 1] = sub
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8),
                          "RGBA")
    # Linha da boca em supersample 4x, SUTIL (v2): curta, fina
    # (meio pixel no sprite) e translucida. Sem sobrancelha
    # desenhada, sem arco na dor e sem risco no esforco: rabisco
    # por cima do rosto foi o que o Guigo reclamou.
    SS = 4
    layer = Image.new("RGBA", (im.width * SS, im.height * SS),
                      (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    cor = (96, 58, 44, 150)
    mx0, mx1 = bx0 + w * 0.36, bx1 - w * 0.18
    my = by0 + h * 0.60
    if expr == "serio":
        dr.line([(mx0 * SS, my * SS),
                 ((mx0 + mx1) / 2 * SS, (my - 0.4) * SS),
                 (mx1 * SS, (my + 0.6) * SS)],
                fill=cor, width=SS // 2, joint="curve")
    elif expr in ("tensao", "ko"):
        dr.line([(mx0 * SS, (my + 0.3) * SS),
                 ((mx0 + mx1) / 2 * SS, my * SS),
                 (mx1 * SS, (my + 0.5) * SS)],
                fill=cor, width=SS // 2, joint="curve")
    # esforco/dor: nenhuma linha; os dentes cerrados / a boca
    # entreaberta suave ja dizem a expressao.
    if olho and expr in ("dor", "ko"):
        ex0, ey0, ex1, ey1 = olho
        ey = (ey0 + ey1) / 2
        dr.line([((ex0 - 1) * SS, ey * SS), ((ex1 + 1) * SS,
                                             (ey + 0.5) * SS)],
                fill=(96, 58, 44, 120), width=SS // 2)
    layer = layer.resize(im.size, Image.LANCZOS)
    out.alpha_composite(layer)
    return out


def salvar(im, path):
    info = PngInfo()
    info.add_text("expressoes", MARCADOR)
    im.quantize(colors=256, method=Image.FASTOCTREE).save(
        path, optimize=True, pnginfo=info)


def marcador(path):
    with Image.open(path) as im:
        return im.text.get("expressoes") \
            if hasattr(im, "text") else None


def suavizar_linhas(im, forca=0.5):
    """Tira o contraste das linhas finas e escuras sobre a pele
    (boca/sobrancelha desenhadas na v1) misturando com um blur
    leve so nesses pixels. Contorno, cabelo e barba ficam: la a
    vizinhanca nao e pele. So na regiao da cabeca (y < 185)."""
    im = im.convert("RGBA")
    arr = np.array(im).astype(float)
    blur = np.array(im.filter(ImageFilter.GaussianBlur(1.1))) \
        .astype(float)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], \
        arr[:, :, 3]
    lum = arr[:, :, :3].mean(axis=2)
    pele = (a > 200) & (r > 110) & (r > g + 15) & (g > b + 5)
    viz = np.zeros_like(lum)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            viz += np.roll(np.roll(pele, dy, 0), dx, 1)
    escuro = (a > 200) & (lum < 78) & (viz >= 10)
    escuro[185:, :] = False
    m = np.zeros_like(lum)
    m[escuro] = forca
    arr[:, :, :3] = arr[:, :, :3] * (1 - m[:, :, None]) \
        + blur[:, :, :3] * m[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8),
                           "RGBA")


def suavizar_dor_v1(im, caixa):
    """Apaga o retangulo escuro de dor da v1: inpaint por difusao
    a partir das bordas do rosto (sem emenda de remendo), textura
    leve da bochecha e boca entreaberta pequena e suave."""
    im = im.convert("RGBA").copy()
    arr = np.array(im).astype(float)
    x0, y0, x1, y1 = caixa
    w, h = x1 - x0 + 1, y1 - y0 + 1
    mx0, my0 = max(0, x0 - 4), max(0, y0 - 4)
    mx1 = min(im.width - 1, x1 + 4)
    my1 = min(im.height - 1, y1 + 4)
    reg = arr[my0:my1 + 1, mx0:mx1 + 1].copy()
    H, W = reg.shape[:2]
    mascara = np.zeros((H, W), bool)
    mascara[y0 - my0:y1 - my0 + 1, x0 - mx0:x1 - mx0 + 1] = True
    mascara &= reg[:, :, 3] > 200
    img = reg[:, :, :3].copy()
    img[mascara] = img[~mascara].mean(axis=0)
    for _ in range(400):
        viz = (np.roll(img, 1, 0) + np.roll(img, -1, 0)
               + np.roll(img, 1, 1) + np.roll(img, -1, 1)) / 4
        img[mascara] = viz[mascara]
    if y0 - h - 2 >= 0:                     # textura da bochecha
        t = arr[y0 - 2 - h:y0 - 1, x0:x1 + 1, :3].mean(axis=2) \
            [::-1][:h, :w]
        tex = np.clip(t / max(t.mean(), 1), 0.94, 1.05)
        sub = img[y0 - my0:y1 - my0 + 1, x0 - mx0:x1 - mx0 + 1]
        img[y0 - my0:y1 - my0 + 1,
            x0 - mx0:x1 - mx0 + 1] = sub * (0.5 + 0.5
                                            * tex[:, :, None])
    yy, xx = np.mgrid[0:H, 0:W]             # boca suave, sem arco
    cx, cy = (x0 - mx0) + w * 0.56, (y0 - my0) + h * 0.50
    dd = np.sqrt(((xx - cx) / (w * 0.26)) ** 2
                 + ((yy - cy) / (h * 0.24)) ** 2)
    boca = np.clip((1.12 - dd) / 0.5, 0, 1) ** 1.6 * mascara
    cor = np.array([104., 50., 42.])
    img = img * (1 - boca[:, :, None] * 0.88) \
        + cor * boca[:, :, None] * 0.88
    reg[:, :, :3] = img
    arr[my0:my1 + 1, mx0:mx1 + 1] = reg
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8),
                           "RGBA")


def suavizar_v1(im, ch, pose):
    if (ch, pose) in DOR_V1:
        im = suavizar_dor_v1(im, DOR_V1[(ch, pose)])
    return suavizar_linhas(im)


def aplicar():
    feitos = migrados = pulados = 0
    for ch in CHARS:
        for pose in POSES:
            if pose not in EXPRESSAO:
                continue                    # taunt/vitoria: sorriso
            dentes = olho = None
            for skin in range(1, 6):
                path = os.path.join(SPRITES, ch, "skin%d" % skin,
                                    pose + ".png")
                marca = marcador(path)
                if marca == MARCADOR:
                    pulados += 1
                    continue
                im = Image.open(path)
                if marca == MARCADOR_V1:    # migracao v1 -> v2
                    salvar(suavizar_v1(im, ch, pose), path)
                    migrados += 1
                    continue
                if dentes is None:
                    dentes, olho = caixa_boca(ch, pose)
                if dentes is None:
                    break                   # boca ja certa/coberta
                salvar(editar(im, dentes, EXPRESSAO[pose], ch,
                              olho), path)
                feitos += 1
            print("%s %-10s %-8s boca=%s" % (ch, pose,
                                              EXPRESSAO[pose],
                                              dentes))
    print("editados: %d  migrados v1->v2: %d  ja na v2 "
          "(pulados): %d" % (feitos, migrados, pulados))


def debug():
    fonte = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for ch in CHARS:
        W, H = 210, 210
        folha = Image.new("RGB", (W * 6, (H + 18) * 5), (35, 25, 55))
        d = ImageDraw.Draw(folha)
        for i, pose in enumerate(POSES):
            im = Image.open(os.path.join(SPRITES, ch, "skin1",
                                         pose + ".png")).convert("RGBA")
            esc = min((W - 6) / im.width, (H - 6) / im.height)
            thumb = im.resize((int(im.width * esc),
                               int(im.height * esc)), Image.LANCZOS)
            x, y = (i % 6) * W, (i // 6) * (H + 18)
            ox, oy = x + (W - thumb.width) // 2, \
                y + 18 + (H - thumb.height)
            folha.paste(thumb, (ox, oy), thumb)
            d.text((x + 4, y + 2),
                   "%s %s" % (pose, EXPRESSAO.get(pose, "-")),
                   font=ImageFont.truetype(fonte, 13),
                   fill=(255, 255, 0))
            dentes, olho = caixa_boca(ch, pose)
            if dentes:
                d.rectangle([ox + dentes[0] * esc - 2,
                             oy + dentes[1] * esc - 2,
                             ox + dentes[2] * esc + 2,
                             oy + dentes[3] * esc + 2],
                            outline=(255, 0, 0), width=2)
            if olho:
                d.rectangle([ox + olho[0] * esc - 2,
                             oy + olho[1] * esc - 2,
                             ox + olho[2] * esc + 2,
                             oy + olho[3] * esc + 2],
                            outline=(0, 255, 255), width=2)
        destino = "/tmp/expressoes-debug-%s.png" % ch
        folha.save(destino)
        print(destino)


if __name__ == "__main__":
    if "--debug" in sys.argv:
        debug()
    else:
        aplicar()
