#!/usr/bin/env python3
"""Renders-espelho 406-408 (R36S v2.12.0 CPU LE A TONTURA).
406: Darkness pressionando o Alex quase tonto pra fechar.
407: Piu quase tonto se cuidando na guarda contra o Mushi.
408: Giro do Nuscas fechando a tontura do Alex, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.12.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 406 pressao pra fechar: oponente quase tonto
im, d = fundo()
poe(im, 'guigo', 'soco2', 250, 398, altura=216)
poe(im, 'alex', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.78, 'alex', 'ALEX', 0.62)
d.text((320, 96), 'CPU LE A TONTURA', font=fonte(30),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'QUASE TONTO: PRESSAO PRA FECHAR',
      'PERTO 249->277/400, MENOS RECUO COLADO')
salva(im, '406-cpu-tontura-pressao-darkness-alex.png')

# 407 cuidado proprio: quase tonta nao pula de graca
im, d = fundo()
poe(im, 'piu', 'bloquear2', 250, 398, altura=216)
poe(im, 'mushi', 'idle2', 490, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.55, 'mushi', 'MUSHI', 0.80)
d.text((320, 96), 'QUASE TONTA SE CUIDA', font=fonte(28),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'MENOS PULO E ESPECIAL PUNIVEL',
      'PULO 96->64/400, POSTURA MAIS CERTA')
salva(im, '407-cpu-tontura-cuidado-piu-mushi.png')

# 408 giro fecha a tontura, letterbox sem esticar
im, d = fundo()
poe(im, 'nuscas', 'chute2', 250, 398, altura=216)
poe(im, 'alex', 'hit2', 470, 398, espelhar=True, altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.84, 'alex', 'ALEX', 0.58)
d.text((320, 96), 'ESPECIAL QUE ENCHE', font=fonte(28),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'GIRO FECHA A TONTURA: 68->95/400',
      'AGARRAO DO MUSHI NAO ENCHE: SEM BONUS')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '408-cpu-tontura-giro-nuscas-alex-letterbox-720.png')
print('renders 406-408 ok')
