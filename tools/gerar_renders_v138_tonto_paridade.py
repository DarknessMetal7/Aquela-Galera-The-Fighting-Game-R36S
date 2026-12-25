#!/usr/bin/env python3
"""Renders-espelho 184-186 (R36S v1.38.0, leva 19:04).

GUARDADOS pra leva das 21:04 -- nao mostrar ainda.
Espelho dos sprites reais; nao e captura do R36S.
"""
import math, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.38.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F2 = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
CHAO = 600

def fonte(s, negrito=True):
    return ImageFont.truetype(F if negrito else F2, s)

def base(titulo, sub, w=1280, h=720):
    im = Image.new('RGBA', (w, h), (22, 16, 36, 255))
    d = ImageDraw.Draw(im)
    chao = h - 120
    d.rectangle([0, chao, w, h], fill=(38, 30, 54, 255))
    d.line([(0, chao), (w, chao)], fill=ROXO, width=3)
    d.text((40, 28), titulo, font=fonte(36), fill=BRANCO)
    d.text((40, 76), sub, font=fonte(21, False), fill=(200, 190, 230))
    d.text((40, h - 48), 'ESPELHO (não é captura) · GUARDADO '
           'pra leva das 21:04', font=fonte(20), fill=AMARELO)
    return im, d, chao

def sprite(pers, pose, altura, espelhar=False):
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    w = max(1, int(altura * im.width / im.height))
    im = im.resize((w, altura), Image.LANCZOS)
    return ImageOps.mirror(im) if espelhar else im

def colar(im, sp, cx, chao):
    im.alpha_composite(sp, (int(cx - sp.width / 2), chao - sp.height))

def estrelas(d, cx, cy, fase=0.0):
    for k in range(3):
        a = fase + k * 2.094
        ex, ey = cx + math.cos(a) * 48, cy + math.sin(a) * 13
        r = 12 + 4 * math.sin(a)
        pts = [(ex + math.cos(-math.pi/2 + i*math.pi/5) *
                (r if i % 2 == 0 else r*0.45),
                ey + math.sin(-math.pi/2 + i*math.pi/5) *
                (r if i % 2 == 0 else r*0.45)) for i in range(10)]
        d.polygon(pts, fill=AMARELO)

TEMPOS = [('hit2', 5), ('hit15', 4), ('hit', 5), ('hit25', 4),
          ('idle3', 5), ('hit15', 4), ('hit', 5), ('idle25', 4)]

im, d, chao = base('TONTO — ciclo canônico de 36 ticks (R36S v1.38.0)',
                   '8 tempos da 1.37.0 com holds 5/4/5/4/5/4/5/4, '
                   'igual Mobile/3DS')
for i, (pose, ticks) in enumerate(TEMPOS):
    cx = 95 + i * 156
    colar(im, sprite('guigo', pose, 300), cx, chao)
    estrelas(d, cx, chao - 330, fase=i * 0.8)
    d.text((cx, chao + 14), f'{i+1} · {pose} · {ticks}t',
           font=fonte(18), fill=BRANCO, anchor='ma')
im.convert('RGB').save(OUT / '184-tonto-ciclo-36-ticks-darkness.png')

im, d, chao = base('PARIDADE DA TONTURA — valores canônicos',
                   'Mash da CPU e armadura do Batuta alinhados nas 3 versões')
colar(im, sprite('rodolpho', 'hit2', 340), 240, chao)
estrelas(d, 240, chao - 375, fase=0.6)
linhas = [('MASH DA CPU: 18f Fácil · 12f Normal', BRANCO),
          ('8f Difícil · 8f Chefão → acorda 116/112/104f', BRANCO),
          ('antes aqui: tabela 18/14/11/9/7/6/5', AMARELO), ('', BRANCO),
          ('ARMADURA DO BATUTA agora ENCHE a tontura', ROXO),
          ('pelo dano aplicado (dmg/4), sem contra-ataque', BRANCO),
          ('soco na armadura +3 · pode disparar a tontura', (74, 222, 128))]
y = 170
for txt, cor in linhas:
    if txt:
        d.text((470, y), txt, font=fonte(26), fill=cor)
    y += 44
im.convert('RGB').save(OUT / '185-paridade-tontura-mash-armadura.png')

im, d, chao = base('TONTURA! — balanço na luta',
                   'Alex tonto, estrelas girando, barrinha cheia',
                   w=720, h=720)
colar(im, sprite('guigo', 'idle2', 330), 190, chao)
colar(im, sprite('alex', 'hit', 330, espelhar=True), 540, chao)
estrelas(d, 540, chao - 360, fase=1.2)
d.text((360, 150), 'TONTURA!', font=fonte(46), fill=AMARELO, anchor='ma')
for x0, frac in ((30, 0.25), (400, 1.0)):
    d.rectangle([x0, 110, x0 + 290, 120], fill=(60, 50, 20))
    d.rectangle([x0, 110, x0 + 290 * frac, 120], fill=AMARELO)
im.convert('RGB').save(OUT / '186-tontura-luta-letterbox-720.png')
print('renders 184-186 guardados')
