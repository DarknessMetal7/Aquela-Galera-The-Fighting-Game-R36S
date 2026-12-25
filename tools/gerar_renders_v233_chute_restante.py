#!/usr/bin/env python3
"""Renders-espelho 460-462 (R36S v2.33.0 CHUTE RESTANTE).

460: Darkness chute ativo harmonizado D x Batuta prep do
chute na paleta D (antes clara demais).
461: Piu/Mushi/Alex chute ativo na paleta aprovada de cada
um (Piu sem neon, Mushi luz de borda dourada, Alex jeans azul).
462: sequencia do chute do Darkness recolhe->preparo->ativo->
retorno em letterbox 720x720 sem esticar.
Sprites reais de gamedata/sprites; espelho, nao captura do
R36S. Guardados, nao mostrar (regra 3/3h).
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "2.33.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
ALT = {'idle2': 216, 'chute15': 210, 'chute2': 210, 'chute': 206,
       'chute25': 210}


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
    # 460 Darkness chute x Batuta prep
    im, d = fundo()
    poe(im, 'guigo', 'chute', 190)
    poe(im, 'rodolpho', 'chute2', 470, espelhar=True)
    hud(im, d, [(24, 'DARKNESS'), (466, 'BATUTA')])
    d.text((150, 440), 'CHUTE NA PALETA APROVADA', font=fonte(20),
           fill=AMARELO)
    im.convert('RGB').save(OUT / '460-chute-restante-darkness-batuta.png')

    # 461 Piu/Mushi/Alex chute ativo
    im, d = fundo()
    poe(im, 'piu', 'chute', 130, esc=0.92)
    poe(im, 'mushi', 'chute', 330, esc=0.92)
    poe(im, 'alex', 'chute', 530, esc=0.92)
    hud(im, d, [(24, 'PIU'), (250, 'MUSHI'), (466, 'ALEX')])
    d.text((120, 440), 'CHUTE ATIVO DE CADA UM NA FOLHA DELE',
           font=fonte(19), fill=AMARELO)
    im.convert('RGB').save(OUT / '461-chute-restante-piu-mushi-alex.png')

    # 462 sequencia Darkness em letterbox 720x720
    cena, d = fundo()
    for cx, pose in [(95, 'chute15'), (235, 'chute2'),
                     (395, 'chute'), (545, 'chute25')]:
        poe(cena, 'guigo', pose, cx, esc=0.86)
    hud(cena, d, [(24, 'DARKNESS')])
    d.text((130, 440), 'RECOLHE - PREPARO - ATIVO - RETORNO',
           font=fonte(19), fill=AMARELO)
    tela = Image.new('RGB', (720, 720), (0, 0, 0))
    tela.paste(cena.convert('RGB').resize((720, 540)), (0, 90))
    tela.save(OUT / '462-chute-restante-sequencia-letterbox-720.png')
    print('renders 460-462 guardados em', OUT)


if __name__ == '__main__':
    main()
