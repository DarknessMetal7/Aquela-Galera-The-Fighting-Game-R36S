#!/usr/bin/env python3
"""Renders-espelho 424-426 (R36S v2.18.0 CPU LE A PROPRIA
VIDA).
424: Nuscas em vida de chip cuidando (guarda) x Alex.
425: Piu a caminho do SDM chamando o super x Mushi.
426: Darkness x Batuta (os dois desenho D), os dois em
     chip e o fechamento mandando, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 22:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.18.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 424 vida de chip: cuidado gradual, nao pula de graca
im, d = fundo()
poe(im, 'nuscas', 'bloquear2', 250, 398, altura=216)
poe(im, 'alex', 'soco2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.06, 'alex', 'ALEX', 0.58)
d.text((320, 96), 'CPU LE A PROPRIA VIDA', font=fonte(27),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'VIDA DE CHIP: CUIDADO GRADUAL',
      'PERTO 188->163, PULO 77->55/400')
salva(im, '424-cpu-vida-propria-chip-nuscas-alex.png')

# 425 a caminho do SDM o super ja chama um fio
im, d = fundo()
poe(im, 'piu', 'idle2', 250, 398, altura=216)
poe(im, 'mushi', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.32, 'mushi', 'MUSHI', 0.64)
d.text((320, 96), 'QUASE SDM: SUPER CHAMA', font=fonte(27),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'PENHASCO DO SDM VIRA DEGRAU',
      'SUPER 102->117->149, MAX 111->152/400')
salva(im, '425-cpu-vida-propria-sdm-piu-mushi.png')

# 426 os dois em chip: fechamento manda, letterbox
im, d = fundo()
poe(im, 'guigo', 'idle3', 230, 398, altura=216)
poe(im, 'rodolpho', 'bloquear2', 480, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.07, 'rodolpho', 'BATUTA',
    0.06)
d.text((320, 96), 'OS DOIS EM CHIP: FECHA', font=fonte(27),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'FECHAMENTO MANDA NO CUIDADO',
      'PERTO 163->219, ESPECIAL 70->47/400')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '426-cpu-vida-propria-darkness-batuta-letterbox-720.png')
print('renders 424-426 ok')
