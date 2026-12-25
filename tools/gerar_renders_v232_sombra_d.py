#!/usr/bin/env python3
"""Renders-espelho 457-459 (R36S v2.32.0 SOMBRA DESENHO D).

457: luta Darkness x Sombra corpo D (idle proprio, retrato
HUD rosto D, nome SOMBRA).
458: troca de estilo com clip de transicao (ghost roxo,
corpo apertando) + aviso SOMBRA COPIA: BATUTA! e o
especial na silhueta tingida do copiado.
459: corpo inteiro D (andar/correr/pular/apanhar/cair/
assinatura) em letterbox 720x720 sem esticar.
Sprites reais novos de sprites/sombra/skin1; espelho, nao
captura do R36S. Guardados, nao mostrar (regra 3/3h).
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "2.32.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
VERMELHO = (255, 80, 60)
# altura de exibicao por pose (POSE_ALT do main.c)
ALT = {'idle': 216, 'andar2': 212, 'correr3': 208, 'pular': 180,
       'hit': 208, 'cair': 56, 'taunt2': 214, 'especial': 208}


def fonte(s):
    return ImageFont.truetype(F, s)


def fundo(w=640, h=480, chao=392):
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


def tinge(im):
    r, g, b, a = im.split()
    return Image.merge('RGBA', (r.point(lambda v: v * 36 // 255),
                                g.point(lambda v: v * 30 // 255),
                                b.point(lambda v: v * 58 // 255), a))


def poe(im, pers, pose, cx, chao, espelhar=False, tingir=False,
        escx=1.0, alfa=255, roxo=False):
    sp = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    alt = ALT.get(pose, 216)
    w = max(1, round(sp.width * alt / sp.height * 0.64 * escx))
    sp = sp.resize((w, alt), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    if tingir:
        sp = tinge(sp)
    if roxo:
        r, g, b, a = sp.split()
        sp = Image.merge('RGBA', (r.point(lambda v: v * 150 // 255),
                                  g.point(lambda v: v * 80 // 255),
                                  b, a))
    if alfa < 255:
        sp.putalpha(sp.getchannel('A').point(lambda v: v * alfa // 255))
    im.alpha_composite(sp, (cx - sp.width // 2, chao - alt))
    return sp.width


def hud(im, d):
    for x, nome, cor in ((24, 'DARKNESS', AMARELO),
                         (564, 'SOMBRA', VERMELHO)):
        d.rectangle([x, 14, x + 52, 66], fill=(26, 12, 48, 255),
                    outline=cor, width=3)
    # retratos: rosto do idle (Sombra = rosto D dela)
    for x, pers, esp in ((24, 'guigo', False), (564, 'sombra', True)):
        sp = Image.open(SPR / pers / 'skin1/idle.png').convert('RGBA')
        x0 = int(sp.width * 0.40) if pers == 'sombra' else int(sp.width * 0.38)
        x1 = int(sp.width * 0.82)
        rosto = sp.crop((x0, 0, x1, x1 - x0)).resize((52, 52),
                                                      Image.LANCZOS)
        if esp:
            rosto = ImageOps.mirror(rosto)
        im.alpha_composite(rosto, (x, 14))
    d.rectangle([84, 22, 300, 38], fill=(60, 20, 30, 255),
                outline=BRANCO, width=2)
    d.rectangle([84, 22, 276, 38], fill=(74, 222, 128, 255))
    d.rectangle([340, 22, 556, 38], fill=(60, 20, 30, 255),
                outline=BRANCO, width=2)
    d.rectangle([364, 22, 556, 38], fill=(74, 222, 128, 255))
    d.text((84, 44), 'DARKNESS', font=fonte(15), fill=BRANCO)
    d.text((556, 44), 'SOMBRA', font=fonte(15), fill=BRANCO, anchor='ra')
    d.text((320, 16), '99', font=fonte(26), fill=AMARELO, anchor='ma')


def r457():
    im, d = fundo()
    hud(im, d)
    poe(im, 'guigo', 'idle', 190, 392)
    poe(im, 'sombra', 'idle', 450, 392, espelhar=True)
    d.text((320, 430), 'SOMBRA DESENHO D - CORPO PROPRIO',
           font=fonte(17), fill=(216, 180, 254), anchor='ma')
    im.convert('RGB').save(OUT / '457-sombra-desenho-d-luta.png')


def r458():
    im, d = fundo()
    hud(im, d)
    poe(im, 'guigo', 'idle', 150, 392)
    # clip de transicao: ghost roxo + corpo apertando
    poe(im, 'sombra', 'idle', 360, 392, espelhar=True, escx=0.72,
        alfa=110, roxo=True)
    poe(im, 'sombra', 'idle', 374, 392, espelhar=True, escx=0.72,
        alfa=110, roxo=True)
    poe(im, 'sombra', 'idle', 367, 392, espelhar=True, escx=0.72)
    # especial do estilo copiado: silhueta tingida do Batuta
    poe(im, 'rodolpho', 'especial', 520, 392, espelhar=True,
        tingir=True)
    d.text((320, 96), 'SOMBRA COPIA: BATUTA!', font=fonte(24),
           fill=(216, 180, 254), anchor='ma')
    d.text((320, 430), 'TROCA DE ESTILO COM CLIP - GOLPE DO COPIADO',
           font=fonte(15), fill=(216, 180, 254), anchor='ma')
    im.convert('RGB').save(OUT / '458-sombra-d-troca-estilo-clip.png')


def r459():
    im, d = fundo(720, 720, 560)
    poses = [('andar2', 'ANDAR'), ('correr3', 'CORRER'),
             ('pular', 'PULAR'), ('hit', 'APANHAR'),
             ('cair', 'CAIR'), ('taunt2', 'ASSINATURA')]
    for i, (pose, nome) in enumerate(poses):
        cx = 70 + (i % 3) * 240
        chao = 330 if i < 3 else 560
        poe(im, 'sombra', pose, cx, chao)
        d.text((cx, chao + 12), nome, font=fonte(16),
               fill=(216, 180, 254), anchor='ma')
    d.text((360, 40), 'SOMBRA D - CORPO INTEIRO', font=fonte(24),
           fill=AMARELO, anchor='ma')
    d.text((360, 660), 'LETTERBOX 720x720 SEM ESTICAR',
           font=fonte(16), fill=(216, 180, 254), anchor='ma')
    im.convert('RGB').save(OUT / '459-sombra-d-corpo-inteiro-720.png')


if __name__ == '__main__':
    r457(); r458(); r459()
    print('renders 457-459 guardados')
