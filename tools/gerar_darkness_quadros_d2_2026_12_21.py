#!/usr/bin/env python3
# Aquela Galera - The Fighting Game (R36S/R36H), Darkness, 2026-12-21.
# Segunda rodada direcao D (escolha do Guigo 21:06 -03: sombreado
# aprovado com mais contraste de movimento). Completa os clips do
# Darkness abaixo da meta da auditoria (entrada/cair-KO/idle/MAX
# primeiro, depois esquiva/rolamento/dash/virar/tonto/locomocao/
# pulo/bloquear/apanhar/chute) com quadros distintos novos sobre os
# aprovados, SEM refazer nenhum aprovado:
# - *_b nas bases que ainda nao tinham variante (idle, taunt25,
#   agachar25, cair/cair15/cair25, levantar/15/25, esquiva/esquiva3,
#   dash..dash4, virar/virar2, tonto2, andar/2/3, correr/2/3,
#   pular/15/25, bloquear15/25, hit15/25, chute15/chute2);
# - *_c (segunda variante, semente/troco diferentes) onde o hold ja
#   alternava base/*_b e ainda repetia: idle2, taunt2, esquiva2,
#   agachar, bloquear, correr, dash3.
# Mesmo desenho da rodada 1 (gerar_darkness_quadros_b): cachos do
# cabelao cacheado roxo + dobras da saia do casaco so sobre pixel
# opaco escuro/roxo ja existente; pele (rosto limpo, maos sempre em
# garra, nunca punho) pixel-identica, alfa/silhueta/ancora/proporcao
# intactos, magrinho, uma skin, sem projetil. Depois o passe D
# (gerar_darkness_quadros_d): traco ~1,9x mais marcado e roxo mais
# vivo onde o desenho novo caiu. Regioes conferidas na folha das
# bases (tools/backup-darkness-d2-2026-12-21/folha-bases.png).
# Backup anterior: tools/backup-darkness-d2-2026-12-21/.
import hashlib, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.join(os.path.dirname(__file__), "..", "gamedata",
                    "sprites", "guigo", "skin1")

# (base, sufixo, centro/raio do cabelao, centro/raio da saia, semente)
# fracoes do canvas, conferido na folha das bases
QUADROS = [
    # prioridade: entrada / idle / MAX
    ("idle",      "_b", (.30,.20,.20,.17), (.34,.64,.22,.24), 181),
    ("idle2",     "_c", (.36,.17,.17,.15), (.32,.68,.20,.21), 191),
    ("taunt25",   "_b", (.36,.17,.17,.15), (.30,.68,.20,.21), 193),
    ("taunt2",    "_c", (.38,.17,.17,.15), (.30,.68,.20,.21), 197),
    ("agachar25", "_b", (.68,.22,.28,.20), (.26,.58,.26,.30), 199),
    # prioridade: cair / K.O. / levantar
    ("cair",      "_b", (.18,.38,.16,.30), (.36,.58,.24,.30), 211),
    ("cair15",    "_b", (.24,.24,.18,.20), (.28,.60,.22,.28), 223),
    ("cair25",    "_b", (.24,.72,.18,.20), (.32,.84,.22,.16), 227),
    ("levantar",  "_b", (.40,.24,.26,.26), (.22,.68,.28,.30), 631),
    ("levantar15","_b", (.28,.40,.20,.26), (.34,.72,.24,.24), 233),
    ("levantar25","_b", (.38,.26,.26,.26), (.22,.68,.28,.30), 641),
    # esquiva / rolamento (meta 10/8, tinha 5/5)
    ("esquiva",   "_b", (.62,.24,.26,.20), (.24,.56,.26,.30), 241),
    ("esquiva3",  "_b", (.60,.22,.26,.20), (.26,.58,.24,.30), 251),
    ("esquiva2",  "_c", (.72,.58,.26,.38), (.34,.34,.28,.26), 257),
    # dash frente/tras (meta 7/7, tinha 5/3) e virar (meta 5, tinha 4)
    ("dash",      "_b", (.54,.24,.20,.18), (.20,.56,.22,.26), 263),
    ("dash2",     "_b", (.48,.22,.24,.22), (.16,.54,.26,.30), 643),
    ("dash3",     "_b", (.72,.28,.24,.20), (.26,.60,.24,.28), 271),
    ("dash4",     "_b", (.64,.24,.26,.20), (.24,.58,.26,.30), 277),
    ("dash3",     "_c", (.72,.28,.24,.20), (.26,.60,.24,.28), 281),
    ("virar",     "_b", (.58,.20,.24,.20), (.36,.66,.24,.26), 283),
    ("virar2",    "_b", (.32,.20,.22,.20), (.34,.68,.22,.24), 293),
    # tonto (meta 6, tinha 5), virar agachado/guarda, bloquear baixo
    ("tonto2",    "_b", (.64,.24,.26,.20), (.28,.62,.24,.28), 307),
    ("agachar",   "_c", (.63,.23,.30,.21), (.28,.56,.28,.30), 647),
    ("bloquear",  "_c", (.48,.30,.28,.22), (.30,.68,.24,.26), 313),
    # andar/correr (meta 8/8, tinha 5/5), virar correndo
    ("andar",     "_b", (.42,.20,.20,.18), (.28,.66,.22,.24), 317),
    ("andar2",    "_b", (.44,.20,.20,.18), (.28,.66,.22,.24), 331),
    ("andar3",    "_b", (.44,.20,.20,.18), (.28,.66,.22,.24), 337),
    ("correr",    "_b", (.54,.22,.22,.18), (.22,.58,.24,.26), 347),
    ("correr2",   "_b", (.58,.24,.22,.18), (.22,.60,.24,.26), 349),
    ("correr3",   "_b", (.58,.24,.22,.18), (.22,.60,.24,.26), 353),
    ("correr",    "_c", (.54,.22,.22,.18), (.22,.58,.24,.26), 359),
    # pular (meta 8, tinha 5)
    ("pular",     "_b", (.44,.20,.22,.18), (.28,.64,.22,.24), 367),
    ("pular15",   "_b", (.42,.20,.22,.18), (.28,.64,.22,.24), 373),
    ("pular25",   "_b", (.48,.20,.22,.18), (.28,.66,.22,.24), 379),
    # bloquear pe (holds longos), apanhar, chute
    ("bloquear15","_b", (.38,.24,.24,.20), (.28,.68,.22,.24), 383),
    ("bloquear25","_b", (.46,.26,.24,.20), (.28,.68,.22,.24), 389),
    ("hit15",     "_b", (.34,.20,.22,.18), (.28,.66,.22,.24), 397),
    ("hit25",     "_b", (.66,.24,.26,.20), (.28,.62,.24,.28), 401),
    ("chute15",   "_b", (.36,.24,.22,.20), (.30,.66,.22,.24), 409),
    ("chute2",    "_b", (.40,.24,.22,.20), (.30,.66,.22,.24), 419),
    # especiais/super (meta 12, super tinha 11, garra 8/8/13),
    # esquiva (meta 10) e dash tras (meta 7): segunda variante
    ("especial",  "_c", (.38,.25,.14,.16), (.30,.58,.22,.22), 421),
    ("especial2", "_c", (.38,.17,.17,.15), (.30,.68,.20,.21), 431),
    ("especial15","_c", (.38,.17,.17,.15), (.30,.68,.20,.21), 433),
    ("esquiva",   "_c", (.62,.24,.26,.20), (.24,.56,.26,.30), 439),
    ("dash4",     "_c", (.64,.24,.26,.20), (.24,.58,.26,.30), 443),
]

def curva(d, p0, p1, p2, cor, largura):
    pts = []
    for i in range(25):
        t = i / 24.0
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        pts.append((x, y))
    d.line(pts, fill=cor, width=largura, joint="curve")

def gera(nome, sufixo, cabelo, casaco, semente):
    im = Image.open(os.path.join(BASE, nome + ".png")).convert("RGBA")
    w, h = im.size
    a = np.array(im).astype(int)
    opaco = a[:, :, 3] > 160
    escuro = opaco & (a[:, :, :3].max(2) < 125)
    pele = opaco & (a[:, :, 0] > 105) & (a[:, :, 0] > a[:, :, 1] + 22) \
        & (a[:, :, 1] > a[:, :, 2] + 8)
    pele_img = Image.fromarray((pele * 255).astype("uint8"))
    pele_dil = np.array(pele_img.filter(ImageFilter.MaxFilter(31))) > 0
    mascara = escuro & ~pele_dil
    roxo = opaco & (a[:, :, 2] >= a[:, :, 0] - 4) & \
        (a[:, :, 2] > a[:, :, 1] + 5) & (a[:, :, :3].max(2) < 145)
    mascara_cabelo = roxo & ~pele_dil
    limite_x = int((casaco[0] + casaco[2] * 0.35) * w)
    mascara_casaco = mascara.copy(); mascara_casaco[:, limite_x:] = False

    sobre = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sobre)
    sobre_casaco = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(sobre_casaco)
    rng = random.Random(semente)
    escala = max(3, round(min(w, h) / 62))

    cx, cy, rx, ry = cabelo[0]*w, cabelo[1]*h, cabelo[2]*w, cabelo[3]*h
    for i in range(6):
        ang = rng.uniform(0.5, 2.6)
        x0 = cx + math.cos(ang) * rx * rng.uniform(.35, .8)
        y0 = cy + math.sin(ang) * ry * rng.uniform(.1, .7)
        comp = rng.uniform(.55, 1.0)
        x2 = x0 - rx * comp * rng.uniform(.5, .9)
        y2 = y0 + ry * comp * rng.uniform(.7, 1.2)
        xm = (x0 + x2) / 2 - rx * .45
        ym = (y0 + y2) / 2 + ry * .1
        curva(d, (x0+escala, y0), (xm+escala, ym), (x2+escala, y2),
              (20, 8, 28, 150), escala)
        curva(d, (x0, y0), (xm, ym), (x2, y2),
              (96, 52, 112, 150), max(2, escala - 1))

    cx, cy, rx, ry = casaco[0]*w, casaco[1]*h, casaco[2]*w, casaco[3]*h
    for i in range(5):
        x0 = cx + rng.uniform(-.75, .55) * rx
        y0 = cy - ry * rng.uniform(.25, .6)
        x2 = x0 - rx * rng.uniform(.25, .7)
        y2 = cy + ry * rng.uniform(.35, .8)
        xm = (x0 + x2) / 2 + rx * rng.uniform(.18, .38)
        ym = (y0 + y2) / 2
        curva(d2, (x0+escala, y0), (xm+escala, ym), (x2+escala, y2),
              (8, 8, 12, 150), escala)
        curva(d2, (x0, y0), (xm, ym), (x2, y2),
              (72, 66, 80, 135), max(2, escala - 1))

    s = np.array(sobre); s[~mascara_cabelo] = 0
    s2 = np.array(sobre_casaco); s2[~mascara_casaco] = 0
    sobre = Image.alpha_composite(Image.fromarray(s2),
                                  Image.fromarray(s))
    saida = Image.alpha_composite(im, sobre)
    saida.putalpha(im.getchannel("A"))
    destino = os.path.join(BASE, nome + sufixo + ".png")
    saida.save(destino)
    b = np.array(saida).astype(int)
    assert (a[pele] == b[pele]).all(), nome + sufixo + ": pele mudou"
    assert (a[:, :, 3] == b[:, :, 3]).all(), nome + sufixo + ": alfa"
    return destino

def passe_d(nome, sufixo):
    base = np.array(Image.open(os.path.join(BASE, nome + ".png"))
                    .convert("RGBA")).astype(int)
    novo = np.array(Image.open(os.path.join(BASE, nome + sufixo + ".png"))
                    .convert("RGBA")).astype(int)
    dif = novo[:, :, :3] - base[:, :, :3]
    tocado = np.abs(dif).max(2) > 4
    saida = base.copy()
    saida[:, :, :3] = np.clip(base[:, :, :3] + dif * 1.9, 0, 255)
    roxo = tocado & (base[:, :, 2] > base[:, :, 1] + 4)
    s = saida[:, :, :3].astype(float)
    s[roxo, 2] = np.clip(s[roxo, 2] * 1.22 + 6, 0, 255)
    s[roxo, 0] = np.clip(s[roxo, 0] * 1.10, 0, 255)
    saida[:, :, :3] = s.astype(int)
    saida[~tocado] = base[~tocado]
    saida[:, :, 3] = base[:, :, 3]
    pele = (base[:, :, 3] > 160) & (base[:, :, 0] > 105) & \
        (base[:, :, 0] > base[:, :, 1] + 22) & \
        (base[:, :, 1] > base[:, :, 2] + 8)
    assert (saida[pele] == base[pele]).all(), nome + sufixo + ": pele"
    destino = os.path.join(BASE, nome + sufixo + ".png")
    Image.fromarray(saida.astype("uint8")).save(destino)
    editados = int((np.abs(saida[:, :, :3] - base[:, :, :3])
                    .max(2) > 12).sum())
    opaco = int((base[:, :, 3] > 160).sum())
    h = hashlib.sha256(open(destino, "rb").read()).hexdigest()[:10]
    print(f"{nome}{sufixo} D pixels_editados={editados} "
          f"({100.0*editados/max(1,opaco):.1f}% do sprite) hash={h}")
    assert editados > 60  # cair e 185x78: 83px = 1,1%, nome + sufixo + ": traco fraco demais"
    return h

if __name__ == "__main__":
    hashes = []
    for nome, sufixo, cabelo, casaco, semente in QUADROS:
        gera(nome, sufixo, cabelo, casaco, semente)
        hashes.append(passe_d(nome, sufixo))
    assert len(set(hashes)) == len(hashes) == len(QUADROS) == 45
    # distinto tambem de todos os quadros que ja existiam
    todos = {}
    for arq in sorted(os.listdir(BASE)):
        if arq.endswith(".png"):
            hh = hashlib.sha256(
                open(os.path.join(BASE, arq), "rb").read()).hexdigest()
            todos.setdefault(hh, []).append(arq)
    dup = [v for v in todos.values() if len(v) > 1]
    print(f"arquivos={sum(len(v) for v in todos.values())} "
          f"hashes_distintos={len(todos)} duplicatas={dup}")
    print("OK 45 quadros novos direcao D (33 *_b + 12 *_c)")
