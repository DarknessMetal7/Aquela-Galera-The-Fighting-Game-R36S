#!/usr/bin/env python3
"""Renders-espelho 439-441 (R36S v2.23.0 DESENHO C DO PIU).
439: golpe ativo com rastro de notas da folha C acertando o
     Mushi (saiu o teclado antigo).
440: assinatura relaxada apontando diante da guarda de
     garras do Darkness (1/6 na D, 5/6 na C).
441: guarda nova x Alex, letterbox 720x720 sem esticar.
Sprites reais novos; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 22:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.23.0"')
exec(helpers)

# largura de exibicao real do main.c: Alex novo usa ALEXD_W,
# Darkness/Nuscas o canvas D deles
LARG = {('piu', 'especial'): (263, 208),
        ('piu', 'taunt2'): (106, 214),
        ('piu', 'idle'): (106, 216),
        ('guigo', 'idle3'): (168, 216),
        ('mushi', 'hit2'): (140, 212),
        ('alex', 'idle'): (107, 216)}


def poe2(im, pers, pose, cx, chao, espelhar=False):
    w, altura = LARG[(pers, pose)]
    sp = Image.open(SPR / pers / 'skin1' /
                    f'{pose}.png').convert('RGBA')
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - w // 2, chao - altura))


# retrato A com o recorte quadrado real do main.c (rosto limpo)
ROSTO = {'piu': (500, 950), 'guigo': (380, 820),
         'mushi': (440, 860), 'alex': (500, 900)}


def retrato(im, d, pers, x, espelhar=False, sombra=False):
    idle = Image.open(SPR / pers / 'skin1/idle.png').convert('RGBA')
    x0, x1 = ROSTO[pers]
    sx = idle.width * x0 // 1000
    lado = idle.width * (x1 - x0) // 1000
    cab = idle.crop((sx, 0, sx + lado, lado)).resize(
        (52, 52), Image.LANCZOS)
    if espelhar:
        cab = ImageOps.mirror(cab)
    d.rectangle([x, 14, x + 56, 70], fill=(20, 12, 36, 255),
                outline=AMARELO, width=2)
    im.alpha_composite(cab, (x + 2, 16))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 439 golpe ativo: rastro de notas, sem teclado
im, d = fundo()
poe2(im, 'piu', 'especial', 255, 398)
poe2(im, 'mushi', 'hit2', 485, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.88, 'mushi', 'MUSHI', 0.52)
d.text((320, 96), 'BEAT FINAL DA TURMA!', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'DESENHO C DO PIU (5/6)',
      'RASTRO DE NOTAS DA FOLHA, SEM TECLADO')
salva(im, '439-desenho-c-beat-piu-mushi.png')

# 440 assinatura apontando x guarda de garras (1/6 D, 5/6 C)
im, d = fundo()
poe2(im, 'piu', 'taunt2', 240, 398)
poe2(im, 'guigo', 'idle3', 470, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.94, 'guigo', 'DARKNESS', 0.90)
d.text((320, 96), 'QUACK! SEGURA O BEAT!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'ASSINATURA RELAXADA APONTANDO',
      'BONE PRA TRAS, CORDAO DOURADO RETO E CENTRADO')
salva(im, '440-desenho-c-assinatura-piu-darkness.png')

# 441 guarda nova, letterbox sem esticar
im, d = fundo()
poe2(im, 'piu', 'idle', 250, 398)
poe2(im, 'alex', 'idle', 470, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.85, 'alex', 'ALEX', 0.79)
d.text((320, 96), 'GUARDA DO PIU', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'SOMBRAS PROFUNDAS DA FOLHA C, ROSTO LIMPO',
      'NOTA SO NO GOLPE, CORPO NA PALETA C')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '441-desenho-c-guarda-piu-alex-letterbox-720.png')
print('renders 439-441 ok')
