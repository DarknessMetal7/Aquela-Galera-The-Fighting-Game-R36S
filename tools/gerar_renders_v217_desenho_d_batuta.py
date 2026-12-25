#!/usr/bin/env python3
"""Renders-espelho 421-423 (R36S v2.17.0 DESENHO D DO BATUTA).
421: Punho Sismico estendido com rachadura/poeira da folha D
     acertando o Mushi (saiu a espiral rosa antiga).
422: carga agachada dele diante da guarda de garras do
     Darkness (os dois na direcao D, 1/6 e 2/6).
423: guarda nova x Alex, letterbox 720x720 sem esticar.
Sprites reais novos; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 22:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.17.0"')
exec(helpers)

# largura de exibicao real do main.c: Batuta novo usa BATD_W,
# Darkness usa o canvas D dele, os outros a referencia antiga
LARG = {('rodolpho', 'especial'): (221, 208),
        ('rodolpho', 'soco2'): (179, 214),
        ('rodolpho', 'idle'): (111, 216),
        ('guigo', 'idle3'): (168, 216),
        ('mushi', 'hit2'): (140, 212),
        ('alex', 'bloquear2'): (131, 210)}


def poe2(im, pers, pose, cx, chao, espelhar=False):
    w, altura = LARG[(pers, pose)]
    sp = Image.open(SPR / pers / 'skin1' /
                    f'{pose}.png').convert('RGBA')
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - w // 2, chao - altura))


# retrato A com o recorte quadrado real do main.c (rosto limpo)
ROSTO = {'rodolpho': (380, 870), 'guigo': (380, 820),
         'mushi': (440, 860), 'alex': (480, 920)}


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


# 421 punho estendido: rachadura e poeira, sem espiral rosa
im, d = fundo()
poe2(im, 'rodolpho', 'especial', 255, 398)
poe2(im, 'mushi', 'hit2', 485, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.88, 'mushi', 'MUSHI', 0.52)
d.text((320, 96), 'PUNHO SÍSMICO!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'DESENHO D DO BATUTA (2/6)',
      'RACHADURA E POEIRA DA FOLHA, SEM ESPIRAL ROSA')
salva(im, '421-desenho-d-punho-sismico-batuta-mushi.png')

# 422 carga agachada x guarda de garras (1/6 e 2/6 na D)
im, d = fundo()
poe2(im, 'rodolpho', 'soco2', 240, 398)
poe2(im, 'guigo', 'idle3', 470, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.94, 'guigo', 'DARKNESS', 0.90)
d.text((320, 96), 'CARGA SÍSMICA!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'GUARDA, PREPARACAO, CARGA, PUNHO, RETORNO',
      'QUADROS NOVOS D + INTERMEDIARIOS POR CODIGO')
salva(im, '422-desenho-d-carga-batuta-darkness.png')

# 423 guarda nova, letterbox sem esticar
im, d = fundo()
poe2(im, 'rodolpho', 'idle', 250, 398)
poe2(im, 'alex', 'bloquear2', 470, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.85, 'alex', 'ALEX', 0.79)
d.text((320, 96), 'GUARDA DO BARBUDO', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'SOMBREADO SUAVE, ROSTO LIMPO, MAGRINHO',
      'CORPO RESTANTE HARMONIZADO NA PALETA D')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '423-desenho-d-guarda-batuta-alex-letterbox-720.png')
print('renders 421-423 ok')
