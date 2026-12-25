#!/usr/bin/env python3
"""Renders-espelho 418-420 (R36S v2.16.0 CPU LE A ENERGIA
POR NIVEL).
418: Nuscas segurando o gasto com o super pronto (Alex).
419: Piu respeitando o SDM do Mushi (vida baixa, +35%).
420: Darkness x Batuta, respeito gradual, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.16.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 418 super pronto nao se gasta a toa
im, d = fundo()
poe(im, 'nuscas', 'idle2', 250, 398, altura=216)
poe(im, 'alex', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.66, 'alex', 'ALEX', 0.58)
d.text((320, 96), 'CPU LE A ENERGIA: NIVEL', font=fonte(27),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'SUPER PRONTO NAO SE GASTA A TOA',
      'ESPECIAL 116->93, MAX 197->159/400')
salva(im, '418-cpu-energia-nivel-super-nuscas-alex.png')

# 419 SDM do oponente chama respeito maior
im, d = fundo()
poe(im, 'piu', 'bloquear2', 250, 398, altura=216)
poe(im, 'mushi', 'soco2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.64, 'mushi', 'MUSHI', 0.20)
d.text((320, 96), 'SDM A VISTA: RESPEITO', font=fonte(27),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'SUPER +35% NAO SE TROCA DE GRACA',
      'PERTO 291->287, QUASE-SUPER 302->296/400')
salva(im, '419-cpu-energia-nivel-sdm-piu-mushi.png')

# 420 respeito gradual sem penhasco, letterbox sem esticar
im, d = fundo()
poe(im, 'guigo', 'correr2', 230, 398, altura=216)
poe(im, 'rodolpho', 'bloquear2', 480, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.68, 'rodolpho', 'BATUTA',
    0.61)
d.text((320, 96), 'SEM PENHASCO NO 70', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, '100-30 MANTEM O SUPER: GASTA',
      'CANCEL 23->19, FECHAMENTO MANDA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '420-cpu-energia-nivel-darkness-batuta-letterbox-720.png')
print('renders 418-420 ok')
