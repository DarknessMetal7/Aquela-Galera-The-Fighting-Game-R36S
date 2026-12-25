#!/usr/bin/env python3
"""Renders-espelho 451-453 (R36S v2.27.0 DESENHO NOVO DE
CORRER/AGACHAR/BLOQUEAR DOS SEIS, folhas corpo geradas).
451: Darkness correndo (voo q3) x Batuta bloqueando (q3).
452: Nuscas agachado ativo (q5) x Alex correndo (voo q3).
453: Piu bloqueando (q3, cordao reto) x Mushi agachado
ativo (q5), letterbox 720x720 sem esticar.
Sprites reais novos; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3 imagens/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.27.0"')
exec(helpers)

# largura de exibicao real do main.c (tabelas *_W 2.27.0 ja
# com a compressao magrinha; altura = POSE_ALT da pose)
LARG = {('guigo', 'correr3'): (181, 208),
        ('rodolpho', 'bloquear'): (111, 200),
        ('nuscas', 'agachar2'): (104, 142),
        ('alex', 'correr3'): (200, 208),
        ('piu', 'bloquear'): (106, 200),
        ('mushi', 'agachar2'): (109, 142)}


def poe2(im, pers, pose, cx, chao, espelhar=False):
    w, altura = LARG[(pers, pose)]
    sp = Image.open(SPR / pers / 'skin1' /
                    f'{pose}.png').convert('RGBA')
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - w // 2, chao - altura))


ROSTO = {'guigo': (380, 820), 'rodolpho': (350, 770),
         'nuscas': (420, 900), 'alex': (500, 900),
         'piu': (500, 950), 'mushi': (350, 770)}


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


# 451 correr x bloquear: corpo novo dos dois
im, d = fundo()
poe2(im, 'guigo', 'correr3', 235, 398)
poe2(im, 'rodolpho', 'bloquear', 475, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.92, 'rodolpho', 'BATUTA', 0.88)
d.text((320, 96), 'CORRER E BLOQUEAR NOVOS!',
       font=fonte(26), fill=(255, 210, 90), anchor='ma')
placa(d, 'CORPO NOVO DOS SEIS',
      'GARRAS SEM PUNHO, GUARDA FECHADA DO BATUTA')
salva(im, '451-corpo-correr-bloquear-darkness-batuta.png')

# 452 agachar x correr: verde do Nuscas, bandana do Alex
im, d = fundo()
poe2(im, 'nuscas', 'agachar2', 235, 398)
poe2(im, 'alex', 'correr3', 475, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.64, 'alex', 'ALEX', 0.38)
d.text((320, 96), 'AGACHAR NOVO!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'VERDE DO NUSCAS, BANDANA DO ALEX',
      'SEM COMPUTADOR, SEM METAL')
salva(im, '452-corpo-agachar-correr-nuscas-alex.png')

# 453 bloquear do Piu x agachar do Mushi, letterbox
im, d = fundo()
poe2(im, 'piu', 'bloquear', 240, 398)
poe2(im, 'mushi', 'agachar2', 470, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.85, 'mushi', 'MUSHI', 0.42)
d.text((320, 96), 'BLOQUEAR NOVO!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'AQUELA GALERA - THE FIGHTING GAME',
      'CORDAO RETO DO PIU, VERMELHA DO MUSHI')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '453-corpo-bloquear-agachar-piu-mushi-letterbox-720.png')
print('renders 451-453 ok')
