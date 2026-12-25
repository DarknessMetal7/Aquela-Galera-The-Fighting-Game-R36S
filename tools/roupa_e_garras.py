#!/usr/bin/env python3
"""v1.6.3 (pedido do Guigo): Alex normal, sem camisa metal; Darkness
de maos em garra, nunca punho fechado.

Alex (todas as poses e skins): a camiseta preta com estampa
caveira/"METAL" vira paleto vinho aberto com camiseta branca lisa
por baixo (visual poser). O desenho e por faixa do tronco: pixel
escuro neutro da camisa vira paleto preservando a luz/sombra, a
faixa central vira camiseta branca e a estampa clara some nela/no
paleto. Pele, bandana, calca e tenis nao sao tocados (a perna
levantada do chute fica fora: por linha, so o maior trecho continuo
de camisa e pintado). O corpo "normal, nao musculoso" vem tambem
do motor: a largura exibida de todos e a do Darkness (1.6.3).

Darkness (todas as skins): nas poses em que a mao era punho fechado
(idle, soco, soco2, correr 1-3, chute, chute2, agachar, vitoria,
hit, vitoria2, bloquear2) desenha a mao aberta em garra por cima do
punho: palma na cor da pele da skin, 4 dedos curvados e afilados
com unha roxa na ponta. As outras poses ja tinham mao aberta/garra
(especial, taunt2, levantar, agachar2, andar, pulo, cair...).

Rodar uma vez sobre os sprites originais; a sonda no inicio impede
aplicar de novo por cima do resultado. Sem raposa, sem bola roxa,
logo intocada.
"""
import math
import os
import statistics

from PIL import Image, ImageDraw

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPRITES = os.path.join(BASE, "gamedata", "sprites")
POSES = ["idle", "idle2", "idle3", "andar", "andar2", "andar3",
         "correr", "correr2", "correr3", "pular", "pular2", "soco2",
         "soco", "chute2", "chute", "especial2", "especial", "hit2",
         "hit", "bloquear", "bloquear2", "agachar", "agachar2",
         "cair", "cair2", "levantar", "taunt", "taunt2", "vitoria",
         "vitoria2"]

# ---------- Alex: paleto vinho + camiseta branca (poser) ----------
# faixa vertical do tronco (fracao da altura do canvas) por pose
BANDA_ALEX = {"vitoria": (0.26, 0.62), "agachar": (0.14, 0.54),
              "agachar2": (0.14, 0.54), "levantar": (0.14, 0.56),
              "bloquear": (0.14, 0.52), "cair2": (0.10, 0.55)}


def _escuro_neutro(p):
    v = max(p[:3])
    return p[3] > 20 and v < 95 and v - min(p[:3]) < 42


def _pinta_tronco(px, pontos):
    """pontos: lista de (x, y) do trecho de camisa numa linha/coluna;
    centro vira camiseta branca, lados paleto vinho, estampa some."""
    if len(pontos) < 8:
        return
    eixo = [p[0] for p in pontos]
    lo, hi = min(eixo), max(eixo)
    centro = (lo + hi) / 2.0
    meia = (hi - lo) * 0.17
    for x, y in pontos:
        r, g, b, a = px[x, y]
        if a <= 20:
            continue
        v = max(r, g, b)
        sat = v - min(r, g, b)
        escuro = v < 95 and sat < 42
        estampa = v >= 95 and sat < 48  # estampa clara neutra
        if not (escuro or estampa):
            continue
        if abs(x - centro) <= meia:  # camiseta branca lisa
            luz = 205 + (v if escuro else 40) * 0.35
            px[x, y] = (int(min(245, luz)), int(min(240, luz - 6)),
                        int(min(235, luz - 14)), a)
        elif escuro:  # paleto vinho, luz/sombra originais
            px[x, y] = (int(min(150, 20 + v * 1.55)),
                        int(10 + v * 0.42), int(16 + v * 0.62), a)
        else:  # resto da estampa some no paleto
            px[x, y] = (72, 26, 38, a)


def alex_roupa(im, pose):
    im = im.convert("RGBA")
    W, H = im.size
    px = im.load()
    if pose == "cair":  # corpo deitado: tronco e faixa de colunas
        for x in range(int(W * 0.12), int(W * 0.48)):
            ys = [y for y in range(H) if _escuro_neutro(px[x, y])]
            # reusa a regra trocando o eixo: centro em y
            if len(ys) < 8:
                continue
            lo, hi = min(ys), max(ys)
            centro, meia = (lo + hi) / 2.0, (hi - lo) * 0.17
            for y in range(lo, hi + 1):
                r, g, b, a = px[x, y]
                if a <= 20:
                    continue
                v = max(r, g, b)
                sat = v - min(r, g, b)
                escuro = v < 95 and sat < 42
                estampa = v >= 95 and sat < 48
                if not (escuro or estampa):
                    continue
                if abs(y - centro) <= meia:
                    luz = 205 + (v if escuro else 40) * 0.35
                    px[x, y] = (int(min(245, luz)),
                                int(min(240, luz - 6)),
                                int(min(235, luz - 14)), a)
                elif escuro:
                    px[x, y] = (int(min(150, 20 + v * 1.55)),
                                int(10 + v * 0.42),
                                int(16 + v * 0.62), a)
                else:
                    px[x, y] = (72, 26, 38, a)
        return im
    a, b = BANDA_ALEX.get(pose, (0.14, 0.47))
    for y in range(int(H * a), int(H * b)):
        xs = [x for x in range(W) if _escuro_neutro(px[x, y])]
        if len(xs) < 8:
            continue
        # maior trecho continuo (falha <= 18px: punho/pele sobre o
        # peito nao quebra; a perna levantada do chute fica fora)
        trechos, ini, ant, conta = [], xs[0], xs[0], 1
        for x in xs[1:]:
            if x - ant > 18:
                trechos.append((conta, ini, ant))
                ini, conta = x, 0
            ant, conta = x, conta + 1
        trechos.append((conta, ini, ant))
        _, lo, hi = max(trechos)
        _pinta_tronco(px, [(x, y) for x in range(lo, hi + 1)])
    return im


# ---------- Darkness: mao em garra, nunca punho ----------
# (x, y, direcao em graus) do centro de cada punho, medido no sprite
MAOS_DARKNESS = {
    "idle": [(82, 132, 180), (168, 132, 0)],
    "soco": [(300, 60, 0), (55, 100, 170)],
    "soco2": [(294, 185, 20), (100, 140, 90)],
    "correr": [(245, 140, 10), (60, 140, 90)],
    "correr2": [(340, 180, 10), (130, 180, 90)],
    "correr3": [(380, 140, 10), (145, 140, 90)],
    "chute": [(215, 55, 0), (25, 140, 110)],
    "chute2": [(220, 150, 40), (55, 215, 90)],
    "agachar": [(138, 86, 30), (148, 106, 55)],
    "vitoria": [(20, 15, -110), (162, 18, -70)],
    "hit": [(105, 150, 180), (208, 150, 0)],
    "vitoria2": [(70, 135, 180), (162, 135, 0)],
    "bloquear2": [(160, 72, 0)],
}


def darkness_garra(im, pose):
    maos = MAOS_DARKNESS.get(pose)
    if not maos:
        return im.convert("RGBA")
    im = im.convert("RGBA")
    W, H = im.size
    S = 3  # supersampling: dedo suave, sem serrilha
    esc = max(H / 440.0, 0.62)
    ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    px = im.load()
    for cx, cy, ang in maos:
        comp = 34 * esc
        cores = [px[x, y][:3]
                 for x in range(max(0, cx - 16), min(W, cx + 17))
                 for y in range(max(0, cy - 16), min(H, cy + 17))
                 if px[x, y][3] > 20 and sum(px[x, y][:3]) > 240]
        pele = tuple(int(statistics.median(c[i] for c in cores))
                     if cores else 200 for i in range(3))
        r = comp * 0.46  # palma cobre o punho fechado
        d.ellipse([(cx - r) * S, (cy - r * 0.85) * S,
                   (cx + r) * S, (cy + r * 0.85) * S],
                  fill=pele + (255,), outline=(25, 12, 20, 255),
                  width=int(2 * S))
        for desvio in (-36, -12, 12, 36):  # 4 dedos em leque
            a = math.radians(ang + desvio)
            ln = comp * (1.05 - abs(desvio) / 220.0)
            pts, x, y, aa = [], cx + math.cos(a) * r * 0.4, \
                cy + math.sin(a) * r * 0.4, a
            for _ in range(4):  # dedo curvando pra dentro (garra)
                pts.append((x, y))
                passo = ln / 3.4
                x += math.cos(aa) * passo
                y += math.sin(aa) * passo
                aa += math.radians(10 if desvio > 0 else -10)
            for seg in range(3):  # afilando; ponta = unha roxa
                larg = comp * 0.30 * (1 - seg * 0.30)
                d.line([pts[seg][0] * S, pts[seg][1] * S,
                        pts[seg + 1][0] * S, pts[seg + 1][1] * S],
                       fill=(25, 12, 20, 255),
                       width=int((larg + 3) * S))
                cor = pele if seg < 2 else (96, 36, 140)
                d.line([pts[seg][0] * S, pts[seg][1] * S,
                        pts[seg + 1][0] * S, pts[seg + 1][1] * S],
                       fill=cor + (255,), width=int(larg * S))
    ov = ov.resize((W, H), Image.LANCZOS)
    im.alpha_composite(ov)
    return im


def main():
    # sonda: paleto ja aplicado? (pixel do tronco do Alex idle)
    sonda = Image.open(os.path.join(
        SPRITES, "alex", "skin1", "idle.png")).convert("RGBA")
    r, g, b, _ = sonda.getpixel((105, 120))
    if r > 60 and r > g + 25 and r > b + 15:
        print("roupa do Alex ja aplicada; nada a fazer")
        return
    n = 0
    for skin in range(1, 6):
        for pose in POSES:
            p = os.path.join(SPRITES, "alex", f"skin{skin}",
                             pose + ".png")
            alex_roupa(Image.open(p), pose).save(p)
            n += 1
        for pose in MAOS_DARKNESS:
            p = os.path.join(SPRITES, "guigo", f"skin{skin}",
                             pose + ".png")
            darkness_garra(Image.open(p), pose).save(p)
            n += 1
    print(f"{n} sprites atualizados (Alex 150 + Darkness "
          f"{5 * len(MAOS_DARKNESS)})")


if __name__ == "__main__":
    main()
