#!/usr/bin/env python3
"""Renders-espelho 433-435 (R36S v2.21.0 DESENHO D DO ALEX).
433: corte pelas costas com arco azul da folha D acertando o
     Mushi (saiu o punho de fogo antigo).
434: assinatura poser apontando diante da guarda de garras
     do Darkness (1/6 e 4/6 na D).
435: guarda nova x Nuscas, letterbox 720x720 sem esticar.
Sprites reais novos; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 22:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.21.0"')
exec(helpers)

# largura de exibicao real do main.c: Alex novo usa ALEXD_W,
# Darkness/Nuscas o canvas D deles
LARG = {('alex', 'especial'): (220, 208),
        ('alex', 'taunt2'): (117, 214),
        ('alex', 'idle'): (107, 216),
        ('guigo', 'idle3'): (168, 216),
        ('mushi', 'hit2'): (140, 212),
        ('nuscas', 'idle'): (97, 216)}


def poe2(im, pers, pose, cx, chao, espelhar=False):
    w, altura = LARG[(pers, pose)]
    sp = Image.open(SPR / pers / 'skin1' /
                    f'{pose}.png').convert('RGBA')
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - w // 2, chao - altura))


# retrato A com o recorte quadrado real do main.c (rosto limpo)
ROSTO = {'alex': (500, 900), 'guigo': (380, 820),
         'mushi': (440, 860), 'nuscas': (430, 840)}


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


# 433 corte pelas costas: arco azul, sem punho de fogo
im, d = fundo()
poe2(im, 'alex', 'especial', 255, 398)
poe2(im, 'mushi', 'hit2', 485, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.88, 'mushi', 'MUSHI', 0.52)
d.text((320, 96), 'CORTE PELAS COSTAS!', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'DESENHO D DO ALEX (4/6)',
      'ARCO AZUL DA FOLHA, SEM PUNHO DE FOGO')
salva(im, '433-desenho-d-corte-alex-mushi.png')

# 434 assinatura poser apontando x guarda de garras (1/6 e 4/6)
im, d = fundo()
poe2(im, 'alex', 'taunt2', 240, 398)
poe2(im, 'guigo', 'idle3', 470, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.94, 'guigo', 'DARKNESS', 0.90)
d.text((320, 96), 'EU SOU O CARA!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'ASSINATURA POSER APONTANDO',
      'BANDANA AZUL, CAMISETA PRETA LISA SEM METAL')
salva(im, '434-desenho-d-assinatura-alex-darkness.png')

# 435 guarda nova, letterbox sem esticar
im, d = fundo()
poe2(im, 'alex', 'idle', 250, 398)
poe2(im, 'nuscas', 'idle', 470, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.85, 'nuscas', 'NUSCAS', 0.79)
d.text((320, 96), 'GUARDA DO POSER', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'LUZ DE BORDA AZUL FRIA, ROSTO LIMPO',
      'CORPO RESTANTE LIMPO DO COLETE E DA GRAVATA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '435-desenho-d-guarda-alex-nuscas-letterbox-720.png')
print('renders 433-435 ok')
