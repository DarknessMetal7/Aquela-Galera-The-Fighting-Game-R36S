#!/usr/bin/env python3
"""Renders-espelho 403-405 (R36S v2.11.0 CPU LE A AMEACA).
403: Darkness de guarda respeitando o super pronto do Batuta.
404: Piu pressionando o fechamento (chip) contra o Mushi.
405: Alex respeitando o MAX ativo do Nuscas, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.11.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 403 guarda respeitando super pronto: sem pulo de graca
im, d = fundo()
poe(im, 'guigo', 'bloquear2', 250, 398, altura=216)
poe(im, 'rodolpho', 'idle2', 490, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.80, 'rodolpho', 'BATUTA', 0.85)
d.text((320, 96), 'CPU LE A AMEACA', font=fonte(30),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'SUPER PRONTO: MENOS PULO E ESPECIAL PUNIVEL',
      'PULO 92->12/400, GIRO 66->13/400 NA DECISAO')
salva(im, '403-cpu-ameaca-guarda-darkness-batuta.png')

# 404 fechamento manda: chip pressiona mesmo com ameaca
im, d = fundo()
poe(im, 'piu', 'soco2', 250, 398, altura=216)
poe(im, 'mushi', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.70, 'mushi', 'MUSHI', 0.08)
d.text((320, 96), 'FECHAMENTO MANDA', font=fonte(28),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'VIDA DE CHIP: PRESSAO CONTINUA',
      'CASTIGO E OKI TAMBEM NAO RESPEITAM A AMEACA')
salva(im, '404-cpu-ameaca-fechamento-piu-mushi.png')

# 405 MAX ativo respeitado, letterbox sem esticar
im, d = fundo()
poe(im, 'nuscas', 'idle2', 240, 398, altura=216)
poe(im, 'alex', 'bloquear2', 470, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.88, 'alex', 'ALEX', 0.82)
d.text((320, 96), 'MAX ATIVO RESPEITADO', font=fonte(28),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'MAX RESPONDE MAX, POSTURA MAIS CERTA',
      'SO DECISAO: FRAME DATA E SUPER 70 INTACTOS')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '405-cpu-ameaca-max-nuscas-alex-letterbox-720.png')
print('renders 403-405 ok')
