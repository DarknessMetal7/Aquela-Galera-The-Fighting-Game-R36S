#!/usr/bin/env python3
"""Renders-espelho 211-213 (R36S v1.46.0 ASSOMBRADO JOGAVEL).

211: selecao com Y alternando a sombra do Darkness (cartao
ASSOMBRADO, grade, rodape Y SOMBRA).
212: luta do Assombrado jogavel (garra do Darkness tingida,
olhos vermelhos, HUD retrato A sombra) contra o Alex.
213: final do Arcade em letterbox 720x720 sem esticar:
jogador sombra contra o chefao com bonus.
Sprites reais aprovados na proporcao do Darkness, tingidos
igual ao jogo (36,30,58); espelho, nao captura do R36S.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.46.0"' in (BASE / 'src/main.c').read_text()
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
    for i, x in enumerate(range(0, 640, 46)):
        h = 70 + (i * 37) % 90
        d.rectangle([x, 392 - h, x + 38, 392], fill=(30, 20, 54, 255))
        for wy in range(392 - h + 10, 384, 16):
            d.rectangle([x + 7, wy, x + 13, wy + 7],
                        fill=(250, 204, 21, 160))
    d.rectangle([0, 392, 640, 480], fill=(26, 16, 44, 255))
    d.line([(0, 392), (640, 392)], fill=ROXO, width=3)
    return im, d


def tinge_sombra(im):
    """Mesmo ColorMod do jogo: (36,30,58) sobre o sprite."""
    r, g, b, a = im.split()
    r = r.point(lambda v: v * 36 // 255)
    g = g.point(lambda v: v * 30 // 255)
    b = b.point(lambda v: v * 58 // 255)
    return Image.merge('RGBA', (r, g, b, a))


def sprite(pers, pose, altura=216, espelhar=False, sombra=False):
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    ref = Image.open(SPR / 'guigo' / 'skin1' / f'{pose}.png').convert('RGBA')
    w = max(1, round(ref.width * altura / ref.height))
    im = im.resize((w, altura), Image.LANCZOS)
    if espelhar:
        im = ImageOps.mirror(im)
    if sombra:
        im = tinge_sombra(im)
    return im


def poe(im, pers, pose, cx, chao, altura=216, espelhar=False,
        sombra=False, olho=(62, 12)):
    sp = sprite(pers, pose, altura, espelhar, sombra)
    x, y = cx - sp.width // 2, chao - altura
    im.alpha_composite(sp, (x, y))
    if sombra:  # olhos vermelhos na cabeca, igual ao jogo
        d = ImageDraw.Draw(im)
        ex = x + sp.width * (100 - olho[0] if espelhar else olho[0]) // 100
        ey = y + altura * olho[1] // 100
        d.rectangle([ex - 9, ey, ex - 4, ey + 4], fill=(255, 30, 30, 255))
        d.rectangle([ex + 4, ey, ex + 9, ey + 4], fill=(255, 30, 30, 255))


def retrato(im, d, pers, x, espelhar=False, sombra=False):
    idle = Image.open(SPR / pers / 'skin1/idle.png').convert('RGBA')
    bb = idle.getbbox()
    cab = idle.crop((bb[0], bb[1], bb[2],
                     bb[1] + (bb[3] - bb[1]) // 4))
    cab = cab.resize((52, 52), Image.LANCZOS)
    if espelhar:
        cab = ImageOps.mirror(cab)
    if sombra:
        cab = tinge_sombra(cab)
    d.rectangle([x, 14, x + 56, 70], fill=(20, 12, 36, 255),
                outline=AMARELO if not espelhar else VERMELHO, width=2)
    im.alpha_composite(cab, (x + 2, 16))
    if sombra:
        ex = x + 34
        d.rectangle([ex - 7, 32, ex - 3, 35], fill=(255, 30, 30, 255))
        d.rectangle([ex + 3, 32, ex + 7, 35], fill=(255, 30, 30, 255))


def hud(im, d, p1, nome1, vida1, p2, nome2, vida2, tempo='47',
        sombra1=False, sombra2=False):
    retrato(im, d, p1, 14, sombra=sombra1)
    retrato(im, d, p2, 570, espelhar=True, sombra=sombra2)
    d.rectangle([76, 18, 286, 34], fill=(60, 20, 30, 255))
    d.rectangle([76, 18, 76 + int(210 * vida1), 34], fill=VERDE)
    d.rectangle([354, 18, 564, 34], fill=(60, 20, 30, 255))
    d.rectangle([564 - int(210 * vida2), 18, 564, 34], fill=VERDE)
    d.text((76, 40), nome1, font=fonte(15), fill=BRANCO)
    d.text((564, 40), nome2, font=fonte(15), fill=BRANCO, anchor='ra')
    d.rectangle([296, 12, 344, 52], outline=AMARELO, width=2)
    d.text((320, 16), tempo, font=fonte(26), fill=BRANCO, anchor='ma')
    for x0 in (76, 380):
        d.rectangle([x0, 446, x0 + 184, 458], fill=(40, 24, 70, 255))
        d.rectangle([x0, 446, x0 + 120, 458], fill=ROXO)


def faixa(d, txt, y=86, cor=AMARELO, s=27):
    d.polygon([(70, y), (570, y), (552, y + 44), (88, y + 44)],
              fill=(24, 10, 40, 235), outline=cor, width=2)
    d.text((321, y + 7), txt, font=fonte(s), fill=(8, 4, 16),
           anchor='ma')
    d.text((320, y + 6), txt, font=fonte(s), fill=cor, anchor='ma')


def salva(im, nome):
    im.convert('RGB').save(OUT / nome)
    print(nome, im.size)


# 211 selecao: Y alterna a sombra
im, d = fundo()
d.rectangle([150, 8, 490, 50], fill=(52, 12, 30, 255),
            outline=AMARELO, width=2)
d.text((320, 16), 'ESCOLHA SEU LUTADOR', font=fonte(24),
       fill=AMARELO, anchor='ma')
poe(im, 'guigo', 'idle', 158, 278, altura=220, sombra=True)
poe(im, 'alex', 'idle', 482, 278, altura=220, espelhar=True)
d.text((320, 158), 'VS', font=fonte(36), fill=BRANCO, anchor='ma')
for x, nome, est, cor in [
        (24, 'ASSOMBRADO', 'SOMBRA DE DARKNESS - MESMOS GOLPES', ROXO),
        (364, 'ALEX FREIRE', 'ESPECIAL: SOME PELAS COSTAS', VERMELHO)]:
    d.rectangle([x, 286, x + 252, 338], fill=(24, 10, 40, 240),
                outline=cor, width=2)
    d.text((x + 126, 294), nome, font=fonte(17), fill=BRANCO,
           anchor='ma')
    d.text((x + 126, 318), est, font=fonte(10), fill=(216, 180, 254),
           anchor='ma')
d.rectangle([60, 344, 580, 382], fill=(24, 10, 40, 235),
            outline=ROXO, width=1)
d.text((320, 350), 'ASSOMBRADO JOGAVEL: MESMOS GOLPES, SEM BONUS '
       'DE CHEFAO', font=fonte(13), fill=VERMELHO, anchor='ma')
nomes = [('guigo', 'ASSOMBRADO', True), ('rodolpho', 'BATUTA', False),
         ('nuscas', 'NUSCAS', False), ('piu', 'PIU', False),
         ('mushi', 'MUSHI', False), ('alex', 'ALEX', False),
         (None, 'SORTEIO', False)]
for i, (pers, nome, som) in enumerate(nomes):
    x = 24 + i * 86
    sel = i == 0
    d.rectangle([x, 388, x + 80, 452],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=2)
    if pers:
        poe(im, pers, 'idle', x + 40, 438, altura=50, sombra=som)
    else:
        d.text((x + 40, 396), '?', font=fonte(30), fill=AMARELO,
               anchor='ma')
    d.text((x + 40, 440), nome, font=fonte(10), fill=BRANCO,
           anchor='ma')
d.text((320, 460), 'ESQ/DIR ESCOLHE  Y SOMBRA  A CONFIRMA  B VOLTA',
       font=fonte(13), fill=BRANCO, anchor='ma')
salva(im, '211-selecao-assombrado-y-sombra.png')

# 212 luta: Assombrado jogavel x Alex
im, d = fundo()
poe(im, 'guigo', 'especial', 210, 398, sombra=True, olho=(54, 17))
poe(im, 'alex', 'hit', 440, 398, espelhar=True)
for r, cor in [(40, AMARELO), (26, BRANCO)]:
    d.arc([356 - r, 262 - r, 356 + r, 262 + r], -80, 80,
          fill=cor, width=6)
hud(im, d, 'guigo', 'ASSOMBRADO', 0.86, 'alex', 'ALEX', 0.72,
    sombra1=True)
faixa(d, 'ASSOMBRADO JOGAVEL!', cor=VERMELHO, s=28)
d.text((320, 140), 'MESMOS GOLPES DO COPIADO - SEM BONUS - '
       'TONTURA 105', font=fonte(14), fill=BRANCO, anchor='ma')
salva(im, '212-assombrado-jogavel-garra-alex.png')

# 213 final do Arcade letterbox 720x720: sombra x chefao
im, d = fundo()
poe(im, 'guigo', 'idle2', 200, 398, sombra=True)
poe(im, 'guigo', 'taunt', 450, 398, espelhar=True, sombra=True)
hud(im, d, 'guigo', 'ASSOMBRADO', 1.0, 'guigo', 'ASSOMBRADO', 1.0,
    tempo='99', sombra1=True, sombra2=True)
faixa(d, 'O ASSOMBRADO APARECEU!', cor=VERMELHO, s=26)
d.text((320, 140), 'ETAPA FINAL - CHEFAO COM BONUS, JOGADOR SEM',
       font=fonte(14), fill=AMARELO, anchor='ma')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '213-final-sombra-chefao-letterbox-720.png')
