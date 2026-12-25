#!/usr/bin/env python3
"""Renders-espelho 463-465 (R36S v2.34.0 PARIDADE TAUNT/VITORIA).

463: Piu taunt + Alex vitoria normalizados em 440px.
464: Darkness vitoria + Sombra taunt D em 440px.
465: sequencia taunt->taunt2 do Nuscas em letterbox 720x720.
Sprites reais de gamedata/sprites; espelho, nao captura do
R36S. Guardados, nao mostrar (regra 3/3h).
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "2.34.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
ALT = {'taunt': 208, 'taunt15': 208, 'taunt2': 214, 'taunt25': 214,
       'vitoria': 222, 'vitoria15': 222, 'vitoria2': 218,
       'vitoria25': 218}


def fonte(s):
    return ImageFont.truetype(F, s)


def fundo(w=640, h=480, chao=424):
    im = Image.new('RGBA', (w, h), (16, 10, 30, 255))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)],
               fill=(int(16 + 22 * t), int(10 + 6 * t),
                     int(30 + 26 * t), 255))
    d.rectangle([0, chao, w, h], fill=(26, 16, 44, 255))
    d.line([(0, chao), (w, chao)], fill=ROXO, width=3)
    d.rectangle([0, 0, w, 3], fill=AMARELO)
    d.rectangle([0, h - 3, w, h], fill=AMARELO)
    return im, d


def poe(im, pers, pose, cx, chao=424, espelhar=False, esc=1.0):
    sp = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    alt = int(ALT.get(pose, 216) * esc)
    w = max(1, round(sp.width * alt / sp.height * 0.72))
    sp = sp.resize((w, alt), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - sp.width // 2, chao - alt))


def hud(im, d, nomes):
    for x, nome in nomes:
        d.rectangle([x, 14, x + 150, 30], fill=(26, 12, 48, 255),
                    outline=AMARELO, width=2)
        d.text((x + 8, 17), nome, font=fonte(13), fill=BRANCO)


def main():
    im, d = fundo()
    poe(im, 'piu', 'taunt', 190)
    poe(im, 'alex', 'vitoria', 470, espelhar=True)
    hud(im, d, [(24, 'PIU'), (466, 'ALEX')])
    d.text((120, 440), 'TAUNT/VITORIA EM 440PX', font=fonte(20),
           fill=AMARELO)
    im.convert('RGB').save(OUT / '463-paridade-piu-alex.png')

    im, d = fundo()
    poe(im, 'guigo', 'vitoria', 190)
    poe(im, 'sombra', 'taunt', 470, espelhar=True)
    hud(im, d, [(24, 'DARKNESS'), (466, 'SOMBRA')])
    d.text((105, 440), 'VITORIA E TAUNT NA MESMA NITIDEZ',
           font=fonte(19), fill=AMARELO)
    im.convert('RGB').save(OUT / '464-paridade-darkness-sombra.png')

    cena, d = fundo()
    for cx, pose in [(95, 'taunt'), (235, 'taunt15'),
                     (395, 'taunt2'), (545, 'taunt25')]:
        poe(cena, 'nuscas', pose, cx, esc=0.92)
    hud(cena, d, [(24, 'NUSCAS')])
    d.text((95, 440), 'PROVOCACAO SEM QUEBRA DE NITIDEZ',
           font=fonte(19), fill=AMARELO)
    tela = Image.new('RGB', (720, 720), (0, 0, 0))
    tela.paste(cena.convert('RGB').resize((720, 540)), (0, 90))
    tela.save(OUT / '465-paridade-nuscas-letterbox-720.png')
    print('renders 463-465 guardados em', OUT)


if __name__ == '__main__':
    main()
