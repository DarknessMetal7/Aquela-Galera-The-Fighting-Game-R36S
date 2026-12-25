#!/usr/bin/env python3
"""Renders-espelho 427-429 (R36S v2.19.0 DESENHO D DO NUSCAS).
427: giro alto com anel de folhas da folha D acertando o
     Mushi (saiu a janela verde de computador antiga).
428: assinatura relaxada chamando com a mao aberta diante
     da guarda de garras do Darkness (1/6 e 3/6 na D).
429: guarda nova x Alex, letterbox 720x720 sem esticar.
Sprites reais novos; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 22:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.19.0"')
exec(helpers)

# largura de exibicao real do main.c: Nuscas novo usa NUSD_W,
# Darkness usa o canvas D dele, os outros a referencia antiga
LARG = {('nuscas', 'especial'): (220, 208),
        ('nuscas', 'taunt2'): (85, 214),
        ('nuscas', 'idle'): (97, 216),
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
ROSTO = {'nuscas': (430, 840), 'guigo': (380, 820),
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


# 427 giro alto: anel de samambaia, sem janela verde
im, d = fundo()
poe2(im, 'nuscas', 'especial', 255, 398)
poe2(im, 'mushi', 'hit2', 485, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.88, 'mushi', 'MUSHI', 0.52)
d.text((320, 96), 'GIRO SAMAMBAIA TOTAL!', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'DESENHO D DO NUSCAS (3/6)',
      'ANEL DE FOLHAS DA FOLHA, SEM JANELA VERDE')
salva(im, '427-desenho-d-giro-samambaia-nuscas-mushi.png')

# 428 assinatura chamando x guarda de garras (1/6 e 3/6 na D)
im, d = fundo()
poe2(im, 'nuscas', 'taunt2', 240, 398)
poe2(im, 'guigo', 'idle3', 470, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.94, 'guigo', 'DARKNESS', 0.90)
d.text((320, 96), 'VEM, CHAMANDO...', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'ASSINATURA RELAXADA TIPO RAMON',
      'MAO ABERTA, QUADROS D + INTERMEDIARIOS POR CODIGO')
salva(im, '428-desenho-d-assinatura-nuscas-darkness.png')

# 429 guarda nova, letterbox sem esticar
im, d = fundo()
poe2(im, 'nuscas', 'idle', 250, 398)
poe2(im, 'alex', 'bloquear2', 470, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.85, 'alex', 'ALEX', 0.79)
d.text((320, 96), 'GUARDA DO SAMAMBAIA', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'LUZ DE BORDA FRIA AZULADA, ROSTO LIMPO',
      'CORPO RESTANTE HARMONIZADO NA PALETA D')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '429-desenho-d-guarda-nuscas-alex-letterbox-720.png')
print('renders 427-429 ok')
