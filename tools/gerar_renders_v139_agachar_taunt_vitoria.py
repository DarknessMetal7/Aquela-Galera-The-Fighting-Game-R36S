#!/usr/bin/env python3
"""Renders-espelho 187-189 (R36S v1.39.0, quadro a quadro 6).

Espelho dos sprites reais (agachar/taunt/vitoria com os
subquadros novos taunt15/vitoria15); nao e captura do R36S.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.39.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F2 = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)


def fonte(s, negrito=True):
    return ImageFont.truetype(F if negrito else F2, s)


def base(titulo, sub, w=1280, h=720):
    im = Image.new('RGBA', (w, h), (22, 16, 36, 255))
    d = ImageDraw.Draw(im)
    chao = h - 120
    d.rectangle([0, chao, w, h], fill=(38, 30, 54, 255))
    d.line([(0, chao), (w, chao)], fill=ROXO, width=3)
    d.text((40, 28), titulo, font=fonte(34 if w > 900 else 27), fill=BRANCO)
    d.text((40, 74), sub, font=fonte(20 if w > 900 else 17, False),
           fill=(200, 190, 230))
    d.text((40, h - 46), 'ESPELHO (não é captura do R36S)',
           font=fonte(19), fill=AMARELO)
    return im, d, chao


def sprite(pers, pose, altura, espelhar=False):
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    w = max(1, int(altura * im.width / im.height))
    im = im.resize((w, altura), Image.LANCZOS)
    return ImageOps.mirror(im) if espelhar else im


def colar(im, sp, cx, chao):
    im.alpha_composite(sp, (int(cx - sp.width / 2), chao - sp.height))


# alturas de exibicao do jogo (POSE_ALT) x escala do render
ALT = {'agachar': 132, 'agachar15': 132, 'agachar2': 142,
       'agachar25': 142, 'taunt': 208, 'taunt15': 208,
       'taunt2': 214, 'vitoria': 222, 'vitoria15': 222,
       'vitoria2': 218, 'idle2': 216, 'idle3': 216}

# 187: agachar respirando em 7 tempos/48f (Darkness)
im, d, chao = base('AGACHAR — respiração em 7 tempos (R36S v1.39.0)',
                   '48f de sempre: fundo → 15 → meio → 25 inclina → '
                   'meio → 15 → fundo · guarda baixa 5 tempos/26f')
SEQ = [('agachar', 10), ('agachar15', 5), ('agachar2', 8),
       ('agachar25', 6), ('agachar2', 5), ('agachar15', 5),
       ('agachar', 9)]
for i, (pose, ticks) in enumerate(SEQ):
    cx = 105 + i * 178
    colar(im, sprite('guigo', pose, int(ALT[pose] * 2.6)), cx, chao)
    d.text((cx, chao + 14), f'{i+1} · {pose} · {ticks}f',
           font=fonte(17), fill=BRANCO, anchor='ma')
im.convert('RGB').save(OUT / '187-agachar-7-tempos-darkness.png')

# 188: taunt 10 tempos/42f + vitoria 12 holds/72f (Darkness)
im, d, chao = base('TAUNT 10 tempos · VITÓRIA 12 holds (R36S v1.39.0)',
                   'Subquadros novos taunt15/vitoria15 (tronco rígido) · '
                   '42f e 72f de sempre, energia do taunt no frame 20')
TAUNT = [('taunt', 5), ('taunt15', 4), ('taunt2', 6), ('taunt15', 3),
         ('taunt', 5), ('idle3', 4), ('taunt15', 3), ('taunt2', 5),
         ('taunt', 4), ('idle2', 3)]
VIT = [('vitoria', 9), ('vitoria15', 5), ('vitoria2', 7),
       ('vitoria15', 4), ('vitoria', 8), ('idle3', 5),
       ('vitoria2', 7), ('vitoria15', 4), ('vitoria', 9),
       ('vitoria2', 6), ('vitoria15', 3), ('idle2', 5)]
for linha, (seq, ychao, rotulo) in enumerate(
        [(TAUNT, 370, 'TAUNT'), (VIT, 630, 'VITÓRIA')]):
    if linha == 0:  # fileira da vitoria se identifica pelas poses
        d.text((40, ychao - 245), rotulo, font=fonte(20), fill=AMARELO)
    passo = 1220 // len(seq)
    for i, (pose, ticks) in enumerate(seq):
        cx = 70 + i * passo
        colar(im, sprite('guigo', pose, int(ALT[pose] * 1.0)), cx, ychao)
        d.text((cx, ychao + 6), f'{pose} {ticks}f', font=fonte(13),
               fill=BRANCO, anchor='ma')
im.convert('RGB').save(OUT / '188-taunt-10-vitoria-12-tempos.png')

# 189: luta em letterbox 720x720 (agachar25 x taunt15 espelhado)
im, d, chao = base('AGACHAR x TAUNT — letterbox 720×720',
                   'Darkness inclinando no agachar25, Alex provocando '
                   'no taunt15', w=720, h=720)
for x0, frac, nome in ((30, 0.82, 'DARKNESS'), (400, 0.64, 'ALEX')):
    d.rectangle([x0, 118, x0 + 290, 136], fill=(60, 20, 30))
    d.rectangle([x0, 118, x0 + 290 * frac, 136], fill=(74, 222, 128))
    d.text((x0, 142), nome, font=fonte(18), fill=BRANCO)
colar(im, sprite('guigo', 'agachar25', int(ALT['agachar25'] * 2.2)),
      200, chao)
colar(im, sprite('alex', 'taunt15', int(ALT['taunt15'] * 1.55),
                 espelhar=True), 530, chao)
im.convert('RGB').save(OUT / '189-agachar-taunt-luta-letterbox-720.png')
print('renders 187-189 gerados')
