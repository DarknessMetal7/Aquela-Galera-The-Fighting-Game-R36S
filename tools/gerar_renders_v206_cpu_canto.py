#!/usr/bin/env python3
"""Renders-espelho 388-390 (R36S v2.06.0 CPU CANTO).
388: CPU Darkness pressionando o Alex encurralado.
389: CPU Nuscas encurralado fugindo pulando pra frente.
390: CPU Piu plantado no oki do canto, letterbox.
Sprites reais aprovados; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.06.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 388 pressao de canto: Darkness cobra, Alex na parede
im, d = fundo()
poe(im, 'guigo', 'chute', 360, 398)
poe(im, 'alex', 'bloquear', 545, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.72, 'alex', 'ALEX', 0.38)
d.text((320, 96), 'CANTO: NAO DEVOLVE', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'CPU LE O CANTO E PRESSIONA',
      'SEM RECUAR COLADO, SEM CRUZAR POR CIMA')
salva(im, '388-cpu-pressao-canto-darkness-alex.png')

# 389 encurralado: Nuscas pula pra frente pra sair
im, d = fundo()
poe(im, 'nuscas', 'pular2', 150, 330)
poe(im, 'mushi', 'idle', 360, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.31, 'mushi', 'MUSHI', 0.68)
d.text((320, 96), 'ENCURRALADO: SAI PULANDO', font=fonte(28),
       fill=(140, 255, 170), anchor='ma')
placa(d, 'FUGA DE GUARDA BAIXA NO CANTO',
      'PRA FRENTE POR CIMA, NAO PRA PAREDE')
salva(im, '389-cpu-fuga-canto-nuscas-mushi.png')

# 390 oki no canto, letterbox
im, d = fundo()
poe(im, 'piu', 'idle', 400, 398)
poe(im, 'rodolpho', 'cair2', 545, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.58, 'rodolpho', 'BATUTA', 0.44)
d.text((320, 96), 'OKI PLANTADO NO CANTO', font=fonte(28),
       fill=(140, 255, 170), anchor='ma')
placa(d, 'FAIXA MAIS PERTO, SEM DEVOLVER ESPACO',
      'AGARRAO E COSTAS DESCONTAM NO CANTO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '390-cpu-oki-canto-piu-batuta-letterbox-720.png')
print('renders 388-390 ok')
