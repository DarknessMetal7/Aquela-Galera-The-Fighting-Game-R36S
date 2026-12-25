#!/usr/bin/env python3
"""Renders-espelho 382-384 (R36S v2.04.0 CPU CASTIGO/OKI).
382: CPU cobra o tonto com chute (janela lida na hora).
383: CPU plantada no oki a ~92px de quem caiu.
384: CPU Mushi agarra a guarda quebrada, letterbox 720x720.
Sprites reais aprovados; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.04.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 382 castigo no tonto
im, d = fundo()
poe(im, 'guigo', 'chute', 270, 398)
poe(im, 'alex', 'hit', 450, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'alex', 'ALEX', 0.34)
d.text((320, 96), 'TONTO! A CPU COBRA', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'CPU LE A JANELA DO CASTIGO',
      'PLANO INTERROMPIDO, DECISAO COM TETO')
salva(im, '382-cpu-castigo-tonto-darkness-alex.png')

# 383 oki plantado
im, d = fundo()
poe(im, 'nuscas', 'idle', 330, 398)
poe(im, 'piu', 'cair2', 445, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.76, 'piu', 'PIU', 0.52)
d.text((320, 96), 'OKI PLANTADO', font=fonte(30),
       fill=(140, 255, 170), anchor='ma')
placa(d, 'CPU ESPERA A 92PX DE QUEM CAIU',
      'SEGUE O ROLAMENTO, SEM ATACAR NO VAZIO')
salva(im, '383-cpu-oki-plantado-nuscas-piu.png')

# 384 letterbox agarrao na guarda quebrada
im, d = fundo()
poe(im, 'mushi', 'especial', 270, 398)
poe(im, 'rodolpho', 'hit2', 450, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.92, 'rodolpho', 'BATUTA', 0.41)
d.text((320, 96), 'GUARDA QUEBRADA!', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'CPU MUSHI COBRA COM O AGARRAO',
      'FERRAMENTA DO KIT, SO DECISAO DA CPU')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '384-cpu-agarrao-guarda-quebrada-letterbox-720.png')
print('renders 382-384 ok')
