#!/usr/bin/env python3
"""Renders-espelho 448-450 (R36S v2.26.0 DESENHO NOVO DE
ANDAR/PULAR/APANHAR/CAIR DOS SEIS, folhas corpo geradas).
448: Darkness andando (q3) x Batuta pulando (subida q2).
449: Nuscas apanhando (recuo q4) x Alex caindo (q2 espelhado).
450: Piu andando (cordao reto) x Mushi levantando (q6),
letterbox 720x720 sem esticar.
Sprites reais novos; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3 imagens/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.26.0"')
exec(helpers)

# largura de exibicao real do main.c (tabelas *_W 2.26.0 ja
# com a compressao magrinha; altura = POSE_ALT da pose)
LARG = {('guigo', 'andar2'): (125, 212),
        ('rodolpho', 'pular2'): (95, 194),
        ('nuscas', 'hit'): (172, 208),
        ('alex', 'cair15'): (218, 154),
        ('piu', 'andar3'): (114, 212),
        ('mushi', 'levantar'): (115, 120)}


def poe2(im, pers, pose, cx, chao, espelhar=False):
    w, altura = LARG[(pers, pose)]
    sp = Image.open(SPR / pers / 'skin1' /
                    f'{pose}.png').convert('RGBA')
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - w // 2, chao - altura))


# retrato A com o recorte quadrado real do main.c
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


# 448 andar x pular: corpo novo dos dois
im, d = fundo()
poe2(im, 'guigo', 'andar2', 240, 398)
poe2(im, 'rodolpho', 'pular2', 470, 300, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.92, 'rodolpho', 'BATUTA', 0.88)
d.text((320, 96), 'ANDAR E PULAR NOVOS!', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'CORPO NOVO DOS SEIS',
      'GARRAS SEM PUNHO, BARBA E TATUAGEM DO BATUTA')
salva(im, '448-corpo-andar-pular-darkness-batuta.png')

# 449 apanhar x cair: recuo do Nuscas, queda do Alex espelhada
im, d = fundo()
poe2(im, 'nuscas', 'hit', 235, 398)
poe2(im, 'alex', 'cair15', 475, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.64, 'alex', 'ALEX', 0.38)
d.text((320, 96), 'APANHAR E CAIR NOVOS!', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'VERDE DO NUSCAS, BANDANA DO ALEX',
      'CAIR INVERTIDO ESPELHADO, SEM COMPUTADOR')
salva(im, '449-corpo-apanhar-cair-nuscas-alex.png')

# 450 andar do Piu x levantar do Mushi, letterbox sem esticar
im, d = fundo()
poe2(im, 'piu', 'andar3', 240, 398)
poe2(im, 'mushi', 'levantar', 470, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.85, 'mushi', 'MUSHI', 0.42)
d.text((320, 96), 'LEVANTAR NOVO!', font=fonte(30),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'AQUELA GALERA - THE FIGHTING GAME',
      'CORDAO RETO DO PIU, VERMELHA DO MUSHI')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '450-corpo-andar-levantar-piu-mushi-letterbox-720.png')
print('renders 448-450 ok')
