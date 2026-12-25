#!/usr/bin/env python3
"""Renders-espelho 445-447 (R36S v2.25.0 DESENHO E DO MUSHI
6/6 + nome Aquela Galera - The Fighting Game).
445: empurrao de palma da folha E acertando o Piu
     (saiu o raio azul antigo).
446: assinatura de pegada diante da guarda de garras do
     Darkness (1/6 na D, 6/6 na E: elenco fechado).
447: guarda de pegada x Alex, letterbox 720x720 sem esticar.
Sprites reais novos; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3 imagens/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.25.0"')
exec(helpers)

# largura de exibicao real do main.c (MUSHIE_W/DARKD_W/PIUC_W/
# ALEXD_W ja com a compressao magrinha)
LARG = {('mushi', 'especial'): (228, 208),
        ('mushi', 'taunt2'): (113, 214),
        ('mushi', 'idle'): (110, 216),
        ('guigo', 'idle3'): (168, 216),
        ('piu', 'hit2'): (139, 212),
        ('alex', 'idle'): (107, 216)}


def poe2(im, pers, pose, cx, chao, espelhar=False):
    w, altura = LARG[(pers, pose)]
    sp = Image.open(SPR / pers / 'skin1' /
                    f'{pose}.png').convert('RGBA')
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - w // 2, chao - altura))


# retrato A com o recorte quadrado real do main.c (rosto E)
ROSTO = {'mushi': (350, 770), 'guigo': (380, 820),
         'piu': (500, 950), 'alex': (500, 900)}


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


# 445 empurrao de palma: sem raio azul, sem avental
im, d = fundo()
poe2(im, 'mushi', 'especial', 255, 398)
poe2(im, 'piu', 'hit2', 485, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.88, 'piu', 'PIU', 0.52)
d.text((320, 96), 'JUDO QUE JOGA LONGE!', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'DESENHO E DO MUSHI (6/6)',
      'EMPURRAO DE PALMA DA FOLHA, SEM RAIO AZUL')
salva(im, '445-desenho-e-judo-mushi-piu.png')

# 446 assinatura de pegada x guarda de garras (elenco fechado)
im, d = fundo()
poe2(im, 'mushi', 'taunt2', 240, 398)
poe2(im, 'guigo', 'idle3', 470, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.94, 'guigo', 'DARKNESS', 0.90)
d.text((320, 96), 'VEM PRA PEGADA!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'ASSINATURA DE PEGADA DO JUDO',
      'BORDA DOURADA QUENTE, CAMISETA VERMELHA LISA')
salva(im, '446-desenho-e-assinatura-mushi-darkness.png')

# 447 guarda de pegada, letterbox sem esticar
im, d = fundo()
poe2(im, 'mushi', 'idle', 250, 398)
poe2(im, 'alex', 'idle', 470, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.85, 'alex', 'ALEX', 0.79)
d.text((320, 96), 'GUARDA DO MUSHI', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'AQUELA GALERA - THE FIGHTING GAME',
      'ELENCO 6/6 REDESENHADO, ROSTO LIMPO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '447-desenho-e-guarda-mushi-alex-letterbox-720.png')
print('renders 445-447 ok')
