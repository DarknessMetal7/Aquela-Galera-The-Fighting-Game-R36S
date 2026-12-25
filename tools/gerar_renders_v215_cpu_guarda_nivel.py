#!/usr/bin/env python3
"""Renders-espelho 415-417 (R36S v2.15.0 CPU LE A GUARDA
POR NIVEL).
415: Darkness pressionando o Alex com a guarda descendo.
416: Piu se cuidando com a propria guarda baixa (Mushi).
417: Nuscas x Batuta, pressao gradual, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.15.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 415 oponente com guarda descendo: pressao crescente
im, d = fundo()
poe(im, 'guigo', 'soco2', 250, 398, altura=216)
poe(im, 'alex', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.72, 'alex', 'ALEX', 0.58)
d.text((320, 96), 'CPU LE A GUARDA: NIVEL', font=fonte(27),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'GUARDA DESCENDO: PRESSAO CRESCENTE',
      'PERTO 242->246/256/266 (GUARDA 60/45/31)')
salva(im, '415-cpu-guarda-nivel-pressao-darkness-alex.png')

# 416 propria guarda baixa: cuidado crescente
im, d = fundo()
poe(im, 'piu', 'bloquear2', 250, 398, altura=216)
poe(im, 'mushi', 'soco2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.64, 'mushi', 'MUSHI', 0.70)
d.text((320, 96), 'GUARDA BAIXA: CUIDADO', font=fonte(27),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'MENOS PULO E ESPECIAL PUNIVEL',
      'PERTO 244->219, PULO 79->57/400')
salva(im, '416-cpu-guarda-nivel-cuidado-piu-mushi.png')

# 417 pressao gradual sem penhasco, letterbox sem esticar
im, d = fundo()
poe(im, 'nuscas', 'correr2', 230, 398, altura=216)
poe(im, 'rodolpho', 'bloquear2', 480, 398, espelhar=True,
    altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.68, 'rodolpho', 'BATUTA',
    0.61)
d.text((320, 96), 'SEM PENHASCO NO 30', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'CORRE PRA FECHAR ANTES DA QUEBRA',
      'CORRE/PULA 115->139, ESPECIAL 95->109/400')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '417-cpu-guarda-nivel-nuscas-batuta-letterbox-720.png')
print('renders 415-417 ok')
