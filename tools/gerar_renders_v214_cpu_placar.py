#!/usr/bin/env python3
"""Renders-espelho 412-414 (R36S v2.14.0 CPU LE O PLACAR).
412: Darkness no match point pressionando o Batuta.
413: Piu no match point contra correndo pra nao cair (Mushi).
414: Nuscas x Alex no round decisivo, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.14.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 412 match point proprio: fecha sem devolver espaco
im, d = fundo()
poe(im, 'guigo', 'soco2', 250, 398, altura=216)
poe(im, 'rodolpho', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.68, 'rodolpho', 'BATUTA', 0.55)
d.text((320, 96), 'CPU LE O PLACAR: 1-0', font=fonte(27),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'MATCH POINT: FECHA SEM DEVOLVER ESPACO',
      'PERTO 229->243/400, RECUO 166->140')
salva(im, '412-cpu-placar-match-point-darkness-batuta.png')

# 413 match point contra: solta o jogo pra nao cair
im, d = fundo()
poe(im, 'piu', 'correr2', 230, 398, altura=216)
poe(im, 'mushi', 'bloquear2', 480, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.62, 'mushi', 'MUSHI', 0.70)
d.text((320, 96), 'MATCH POINT CONTRA: 0-1', font=fonte(27),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'SOLTA O JOGO PRA NAO SER ELIMINADO',
      'CORRE/PULA 127->144, SUPER 146->167/400')
salva(im, '413-cpu-placar-contra-piu-mushi.png')

# 414 round decisivo: os dois apertam, letterbox sem esticar
im, d = fundo()
poe(im, 'nuscas', 'soco2', 250, 398, altura=216)
poe(im, 'alex', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.74, 'alex', 'ALEX', 0.74)
d.text((320, 96), 'ROUND DECISIVO: 1-1', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'OS DOIS LADOS APERTAM UM FIO',
      'PERTO 229->238/400, EQUIPE NEUTRA: 229')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '414-cpu-placar-decisivo-nuscas-alex-letterbox-720.png')
print('renders 412-414 ok')
