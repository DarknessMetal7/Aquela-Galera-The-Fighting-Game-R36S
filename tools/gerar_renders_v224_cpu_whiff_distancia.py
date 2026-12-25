#!/usr/bin/env python3
"""Renders-espelho 442-444 (R36S v2.24.0 CPU LE A
DISTANCIA DO WHIFF).
442: Nuscas punindo com chute o agarrao errado do
     Mushi na borda do alcance (118px).
443: Piu dashando pra dentro do costas errado do
     Alex (150px, conta de frames fechando).
444: Darkness punindo o chute errado do Batuta,
     letterbox 720x720 sem esticar.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.24.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 442 chute na borda do alcance pune o agarrao errado
im, d = fundo()
poe(im, 'nuscas', 'chute', 250, 398, altura=216)
poe(im, 'mushi', 'especial25', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.80, 'mushi', 'MUSHI', 0.72)
d.text((320, 96), 'ERROU? CHUTE NA BORDA!',
       font=fonte(27), fill=(255, 210, 90), anchor='ma')
placa(d, 'A 118PX: CHUTE 0->188/400',
      'DEFESA DO VAZIO 280->147')

salva(im, '442-cpu-whiff-chute-nuscas-mushi.png')

# 443 dash pra dentro quando a conta fecha
im, d = fundo()
poe(im, 'piu', 'correr', 230, 398, altura=216)
poe(im, 'alex', 'especial25', 480, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.76, 'alex', 'ALEX', 0.68)
d.text((320, 96), 'DASH NO WHIFF!',
       font=fonte(30), fill=(200, 160, 255), anchor='ma')
placa(d, 'A 150PX: DASH 166/400',
      'SO SE VIAGEM+STARTUP CABE NA RECUPERACAO')
salva(im, '443-cpu-whiff-dash-piu-alex.png')

# 444 longe avanca em vez de defender o vazio, letterbox
im, d = fundo()
poe(im, 'guigo', 'chute', 240, 398, altura=216)
poe(im, 'rodolpho', 'chute25', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'rodolpho', 'BATUTA',
    0.71)
d.text((320, 96), 'NAO DEFENDE O VAZIO!',
       font=fonte(27), fill=(255, 210, 90), anchor='ma')
placa(d, 'DE LONGE AVANCA 120->225/400',
      'CHANCE POR DIFICULDADE, NUNCA SEMPRE')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '444-cpu-whiff-darkness-batuta-letterbox-720.png')
