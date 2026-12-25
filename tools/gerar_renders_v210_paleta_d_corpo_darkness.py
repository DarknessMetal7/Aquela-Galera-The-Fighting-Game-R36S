#!/usr/bin/env python3
"""Renders-espelho 400-402 (R36S v2.10.0 PALETA D DO CORPO).
400: Darkness correndo (pose harmonizada) contra o Batuta.
401: Darkness apanhando/caindo harmonizado contra o Mushi.
402: Darkness andando x Alex, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.10.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 400 correr harmonizado: cabelo roxo sem neon, garras
im, d = fundo()
poe(im, 'guigo', 'correr2', 250, 398, altura=216)
poe(im, 'rodolpho', 'bloquear2', 490, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.92, 'rodolpho', 'BATUTA', 0.85)
d.text((320, 96), 'CORPO NA PALETA D', font=fonte(30),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'CORRER/ANDAR/PULAR SEM ROXO NEON',
      'MESMA POSE APROVADA, MESMA COR DO IDLE D')
salva(im, '400-paleta-d-correr-darkness-batuta.png')

# 401 apanhar/cair harmonizado contra o Mushi
im, d = fundo()
poe(im, 'mushi', 'soco2', 230, 398, altura=216)
poe(im, 'guigo', 'hit2', 470, 398, espelhar=True, altura=216)
hud(im, d, 'mushi', 'MUSHI', 0.88, 'guigo', 'DARKNESS', 0.57)
d.text((320, 96), 'APANHAR SEM ESTOURAR DE COR',
       font=fonte(26), fill=(200, 160, 255), anchor='ma')
placa(d, '33 POSES HARMONIZADAS, QUADROS D INTACTOS',
      'ALFA/SILHUETA/ROSTO IGUAIS, CABELO ROXO FICA')
salva(im, '401-paleta-d-hit-darkness-mushi.png')

# 402 andar harmonizado, letterbox sem esticar
im, d = fundo()
poe(im, 'guigo', 'andar2', 240, 398, altura=216)
poe(im, 'alex', 'idle2', 470, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.95, 'alex', 'ALEX', 0.95)
d.text((320, 96), 'ANDAR NA MESMA PALETA',
       font=fonte(28), fill=(200, 160, 255), anchor='ma')
placa(d, 'SATURACAO ROXO 0,83 -> 0,40 (D: 0,23-0,36)',
      'SEM DESENHO NOVO: FOLHA NOVA DEPENDE DO GUIGO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '402-paleta-d-andar-darkness-alex-letterbox-720.png')
print('renders 400-402 ok')
