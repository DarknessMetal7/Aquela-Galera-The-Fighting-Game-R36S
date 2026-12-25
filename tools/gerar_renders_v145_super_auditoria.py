#!/usr/bin/env python3
"""Renders-espelho 208-210 (R36S v1.45.0).

208: super canonico do Batuta (ONDA SÍSMICA GIGANTE) na
congelada, com os danos totais medidos dos 6.
209: PRIMEIRO GOLPE do Darkness (garra, +300 no Arcade).
210: super do Mushi (JUDÔ QUE JOGA LONGE) em letterbox
720x720 sem esticar. Sprites reais na proporcao do Darkness,
HUD retrato Opcao A; espelho, nao captura do R36S.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.45.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
VERDE, VERMELHO = (74, 222, 128), (255, 80, 60)


def fonte(s):
    return ImageFont.truetype(F, s)


def fundo():
    im = Image.new('RGBA', (640, 480), (16, 10, 30, 255))
    d = ImageDraw.Draw(im)
    for y in range(480):
        t = y / 480
        d.line([(0, y), (640, y)],
               fill=(int(16 + 22 * t), int(10 + 6 * t),
                     int(30 + 26 * t), 255))
    # predios + chao da Usina (simplificado)
    for i, x in enumerate(range(0, 640, 46)):
        h = 70 + (i * 37) % 90
        d.rectangle([x, 392 - h, x + 38, 392], fill=(30, 20, 54, 255))
        for wy in range(392 - h + 10, 384, 16):
            d.rectangle([x + 7, wy, x + 13, wy + 7],
                        fill=(250, 204, 21, 160))
    d.rectangle([0, 392, 640, 480], fill=(26, 16, 44, 255))
    d.line([(0, 392), (640, 392)], fill=ROXO, width=3)
    return im, d


def sprite(pers, pose, altura=216, espelhar=False):
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    ref = Image.open(SPR / 'guigo' / 'skin1' / f'{pose}.png').convert('RGBA')
    # largura da pose do Darkness (proporcao magrinha pra todos)
    w = max(1, round(ref.width * altura / ref.height))
    im = im.resize((w, altura), Image.LANCZOS)
    if espelhar:
        im = ImageOps.mirror(im)
    return im


def poe(im, pers, pose, cx, chao, altura=216, espelhar=False):
    sp = sprite(pers, pose, altura, espelhar)
    im.alpha_composite(sp, (cx - sp.width // 2, chao - altura))


def retrato(im, d, pers, x, espelhar=False):
    idle = Image.open(SPR / pers / 'skin1/idle.png').convert('RGBA')
    bb = idle.getbbox()
    cab = idle.crop((bb[0], bb[1], bb[2],
                     bb[1] + (bb[3] - bb[1]) // 4))
    cab = cab.resize((52, 52), Image.LANCZOS)
    if espelhar:
        cab = ImageOps.mirror(cab)
    d.rectangle([x, 14, x + 56, 70], fill=(20, 12, 36, 255),
                outline=AMARELO, width=2)
    im.alpha_composite(cab, (x + 2, 16))


def hud(im, d, p1, nome1, vida1, p2, nome2, vida2, tempo='47'):
    retrato(im, d, p1, 14)
    retrato(im, d, p2, 570, espelhar=True)
    d.rectangle([76, 18, 286, 34], fill=(60, 20, 30, 255))
    d.rectangle([76, 18, 76 + int(210 * vida1), 34], fill=VERDE)
    d.rectangle([354, 18, 564, 34], fill=(60, 20, 30, 255))
    d.rectangle([564 - int(210 * vida2), 18, 564, 34], fill=VERDE)
    d.text((76, 40), nome1, font=fonte(15), fill=BRANCO)
    d.text((564, 40), nome2, font=fonte(15), fill=BRANCO, anchor='ra')
    d.rectangle([296, 12, 344, 52], outline=AMARELO, width=2)
    d.text((320, 16), tempo, font=fonte(26), fill=BRANCO, anchor='ma')
    # energia com marca dos 70 do super
    for x0 in (76, 380):
        d.rectangle([x0, 446, x0 + 184, 458], fill=(40, 24, 70, 255))
        d.rectangle([x0, 446, x0 + 147, 458], fill=ROXO)
        mx = x0 + int(184 * 0.70)
        d.line([(mx, 443), (mx, 461)], fill=AMARELO, width=3)
    d.text((320, 444), 'SUPER PRONTO', font=fonte(12),
           fill=AMARELO, anchor='ma')


def faixa(d, txt, y=86, cor=AMARELO, s=27):
    d.polygon([(70, y), (570, y), (552, y + 44), (88, y + 44)],
              fill=(24, 10, 40, 235), outline=cor, width=2)
    d.text((321, y + 7), txt, font=fonte(s), fill=(8, 4, 16),
           anchor='ma')
    d.text((320, y + 6), txt, font=fonte(s), fill=cor, anchor='ma')


def salva(im, nome):
    im.convert('RGB').save(OUT / nome)
    print(nome, im.size)


# 208 super canonico Batuta + danos medidos
im, d = fundo()
poe(im, 'rodolpho', 'especial', 190, 398)
poe(im, 'mushi', 'bloquear', 470, 398, espelhar=True)
# onda gigante entre os dois (arcos sismicos, sem cobrir rosto)
for r, cor in [(64, (125, 211, 252)), (48, BRANCO), (32, AMARELO)]:
    d.arc([352 - r, 300 - r, 352 + r, 300 + r], -70, 70,
          fill=cor, width=7)
hud(im, d, 'rodolpho', 'BATUTA', 0.82, 'mushi', 'MUSHI', 0.55)
faixa(d, 'ONDA SÍSMICA GIGANTE!')
d.rectangle([58, 140, 582, 168], fill=(16, 8, 30, 220),
            outline=ROXO, width=1)
d.text((320, 145), 'SUPER 70 - CONGELADA 30F - DANO TOTAL MEDIDO: '
       '241/246/227/245/245/223', font=fonte(13), fill=BRANCO,
       anchor='ma')
salva(im, '208-super-canonico-onda-sismica-batuta.png')

# 209 primeiro golpe Darkness
im, d = fundo()
poe(im, 'guigo', 'especial', 210, 398)
poe(im, 'alex', 'hit', 440, 398, espelhar=True)
for r, cor in [(40, AMARELO), (26, BRANCO)]:
    d.arc([356 - r, 262 - r, 356 + r, 262 + r], -80, 80,
          fill=cor, width=6)
hud(im, d, 'guigo', 'DARKNESS', 1.0, 'alex', 'ALEX', 0.91,
    tempo='59')
faixa(d, 'PRIMEIRO GOLPE!')
d.text((320, 140), '+300 PONTOS NO ARCADE', font=fonte(16),
       fill=VERDE, anchor='ma')
salva(im, '209-primeiro-golpe-darkness-alex.png')

# 210 super Mushi letterbox 720x720
im, d = fundo()
poe(im, 'mushi', 'especial', 220, 398)
poe(im, 'nuscas', 'hit', 470, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.24, 'nuscas', 'NUSCAS', 0.48)
faixa(d, 'SDM: JUDÔ QUE JOGA LONGE!', cor=VERMELHO, s=25)
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '210-super-judo-mushi-letterbox-720.png')
