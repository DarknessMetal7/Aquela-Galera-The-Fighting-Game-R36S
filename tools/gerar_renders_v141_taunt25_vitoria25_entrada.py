#!/usr/bin/env python3
"""Renders-espelho 193-195 (R36S v1.41.0, quadro a quadro 8).

Espelho dos sprites reais nas sequencias novas de
taunt/vitoria (com taunt25/vitoria25) e do gesto de
entrada do round; nao e captura do R36S.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.41.0"' in (BASE / 'src/main.c').read_text()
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


# alturas de exibicao do jogo (POSE_ALT)
ALT = {'taunt': 208, 'taunt15': 208, 'taunt2': 214, 'taunt25': 214,
       'vitoria': 222, 'vitoria15': 222, 'vitoria2': 218,
       'vitoria25': 218, 'idle2': 216, 'idle3': 216, 'idle25': 216}


def fileira(im, d, seq, ychao, rotulo, pers='guigo', esc=1.0,
            espelhar=False):
    passo = 1220 // len(seq)
    margem = (1280 - passo * (len(seq) - 1)) // 2
    for i, (pose, ticks) in enumerate(seq):
        cx = margem + i * passo
        colar(im, sprite(pers, pose, int(ALT[pose] * esc),
                         espelhar=espelhar), cx, ychao)
        curto = pose.replace('vitoria', 'vit').replace('idle', 'idl')
        d.text((cx, ychao + 6), f'{curto} {ticks}f',
               font=fonte(13 if len(seq) <= 14 else 12),
               fill=BRANCO, anchor='ma')
    d.text((40, ychao - int(232 * esc)), rotulo,
           font=fonte(20), fill=AMARELO)


# 193: taunt 14 tempos/42f + vitoria 16 holds/72f (Darkness)
im, d, chao = base('TAUNT 14 tempos · VITÓRIA 16 holds (R36S v1.41.0)',
                   'Subquadros novos taunt25/vitoria25 (volta do gesto, '
                   'tronco rígido) · 42f e 72f de sempre, energia no frame 20')
TAUNT = [('taunt', 5), ('taunt15', 3), ('taunt2', 5), ('taunt25', 3),
         ('taunt15', 2), ('taunt', 4), ('idle3', 2), ('taunt15', 2),
         ('taunt2', 4), ('taunt25', 3), ('taunt15', 2), ('taunt', 3),
         ('idle25', 2), ('idle2', 2)]
VIT = [('vitoria', 7), ('vitoria15', 4), ('vitoria2', 6),
       ('vitoria25', 4), ('vitoria15', 3), ('vitoria', 6),
       ('idle3', 4), ('vitoria15', 3), ('vitoria2', 6),
       ('vitoria25', 4), ('vitoria', 6), ('vitoria2', 5),
       ('vitoria25', 3), ('vitoria15', 3), ('idle25', 3),
       ('idle2', 5)]
assert sum(t for _, t in TAUNT) == 42
assert sum(t for _, t in VIT) == 72
fileira(im, d, TAUNT, 355, 'TAUNT')
fileira(im, d, VIT, 635, 'VITÓRIA')
im.convert('RGB').save(OUT / '193-taunt-14-vitoria-16-tempos.png')

# 194: entrada do round, gesto de 60f na intro de 80f
im, d, chao = base('ENTRADA DO ROUND — gesto de assinatura (v1.41.0)',
                   'Intro de 80f: recolhe → taunt → 15 → gesto aberto → '
                   '25 fecha → assenta na guarda · P2 entra 6f depois')
ENTRADA = [('idle3', 6), ('taunt', 8), ('taunt15', 6), ('taunt2', 14),
           ('taunt25', 8), ('taunt15', 6), ('idle25', 6), ('idle2', 6)]
assert sum(t for _, t in ENTRADA) == 60
fileira(im, d, ENTRADA, 355, 'DARKNESS (P1, faseT 0–59)')
fileira(im, d, ENTRADA, 635, 'ALEX (P2, faseT 6–65, espelhado)',
        pers='alex', espelhar=True)
im.convert('RGB').save(OUT / '194-entrada-round-gesto-assinatura.png')

# 195: entrada em letterbox 720x720 (taunt2 x taunt25 espelhado)
im, d, chao = base('ENTRADA — letterbox 720×720',
                   'Darkness no taunt2, Alex fechando no taunt25',
                   w=720, h=720)
for x0, frac, nome in ((30, 1.0, 'DARKNESS'), (400, 1.0, 'ALEX')):
    d.rectangle([x0, 118, x0 + 290, 136], fill=(60, 20, 30))
    d.rectangle([x0, 118, x0 + 290 * frac, 136], fill=(74, 222, 128))
    d.text((x0, 142), nome, font=fonte(18), fill=BRANCO)
colar(im, sprite('guigo', 'taunt2', int(ALT['taunt2'] * 2.0)), 200, chao)
colar(im, sprite('alex', 'taunt25', int(ALT['taunt25'] * 2.0),
                 espelhar=True), 530, chao)
im.convert('RGB').save(OUT / '195-entrada-round-letterbox-720.png')
print('renders 193-195 gerados')
