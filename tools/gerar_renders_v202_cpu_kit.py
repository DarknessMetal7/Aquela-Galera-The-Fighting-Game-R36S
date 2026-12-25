#!/usr/bin/env python3
"""Renders-espelho 376-378 (R36S v2.02.0 CPU DO KIT).
376: tira dos 6 kits decidindo (garra lendo contato,
     onda de longe, giro na defesa, beat aceso, agarrao
     na defesa, sumico nas costas).
377: CPU Mushi agarrando o Darkness defendendo (fura).
378: CPU Alex reaparecendo nas costas do Piu em
     letterbox 720x720 sem esticar.
Sprites reais aprovados; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.02.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 376 tira: CPU do kit dos 6
im, d = fundo()
d.text((320, 64), 'CPU DO KIT DE CADA UM', font=fonte(20),
       fill=AMARELO, anchor='ma')
itens = [('guigo', 'especial', 'DARKNESS', 'EMENDA LENDO'),
         ('rodolpho', 'especial', 'BATUTA', 'ONDA DE LONGE'),
         ('nuscas', 'chute', 'NUSCAS', 'GIRO NA DEFESA'),
         ('piu', 'soco', 'PIU', 'BEAT ACESO'),
         ('mushi', 'bloquear', 'MUSHI', 'AGARRA DEFESA'),
         ('alex', 'especial', 'ALEX', 'SOME NAS COSTAS')]
for col, (ch, pose, nome, decisao) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(170, 50, 50, 255), width=1)
    poe(im, ch, pose, cx, chao, altura=110)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(170, 50, 50, 255))
    d.text((cx, chao + 24), nome, font=fonte(10),
           fill=AMARELO, anchor='ma')
    d.text((cx, chao + 46), decisao,
           font=fonte(8 if len(decisao) > 12 else 9),
           fill=BRANCO, anchor='ma')
placa(d, 'CADA CPU JOGA O KIT DELE',
      'VETO NO VAZIO, BONUS NA JANELA, NUNCA SEMPRE')
salva(im, '376-cpu-kit-elenco.png')

# 377 CPU Mushi agarrando quem defende
im, d = fundo()
poe(im, 'mushi', 'bloquear', 270, 398)
poe(im, 'guigo', 'bloquear2', 450, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.92, 'guigo', 'DARKNESS', 0.80)
d.text((320, 96), 'DEFENDENDO? AGARRAO!', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'CPU MUSHI LE A DEFESA',
      'NO AR OU CAIDO ELE NAO GASTA O AGARRAO')
salva(im, '377-cpu-mushi-agarra-defesa-darkness.png')

# 378 letterbox: CPU Alex nas costas do Piu
im, d = fundo()
poe(im, 'piu', 'bloquear', 270, 398)
poe(im, 'alex', 'especial', 450, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.95, 'alex', 'ALEX', 0.90)
d.text((320, 96), 'SUMIU NAS COSTAS!', font=fonte(30),
       fill=(140, 190, 255), anchor='ma')
placa(d, 'CPU ALEX LE DEFESA E RECUPERACAO',
      'COSTAS NA PAREDE ELE PENSA DUAS VEZES')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '378-cpu-alex-costas-piu-letterbox-720.png')
print('renders 376-378 ok')
