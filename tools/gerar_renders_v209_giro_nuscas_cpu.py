#!/usr/bin/env python3
"""Renders-espelho 397-399 (R36S v2.09.0 GIRO DO NUSCAS CPU).
397: giro contra a defesa do Alex (bonus contido).
398: giro cobrando a recuperacao do Mushi (castigo intacto).
399: Nuscas x Piu, letterbox 720x720, faixa larga.
Sprites reais aprovados; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.09.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 397 giro contra defesa: chama menos, identidade fica
im, d = fundo()
poe(im, 'nuscas', 'especial', 260, 398, altura=208)
poe(im, 'alex', 'bloquear2', 480, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.88, 'alex', 'ALEX', 0.76)
d.text((320, 96), 'GIRO SAMAMBAIA!', font=fonte(30),
       fill=(140, 230, 140), anchor='ma')
placa(d, 'GIRO RECALIBRADO SO NA DECISAO DA CPU',
      'CHANCE -7, DEFESA +3: GOLPE CANONICO INTACTO')
salva(im, '397-giro-nuscas-cpu-defesa-alex.png')

# 398 castigo: recuperacao ainda e cobrada com o giro
im, d = fundo()
poe(im, 'nuscas', 'especial2', 260, 398, altura=208)
poe(im, 'mushi', 'hit2', 490, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.71, 'mushi', 'MUSHI', 0.44)
d.text((320, 96), 'COBROU A RECUPERACAO!', font=fonte(28),
       fill=(140, 230, 140), anchor='ma')
placa(d, 'CASTIGO E OKI INTACTOS',
      'CANCEL DO GIRO MAIS RARO, FRAME DATA IGUAL')
salva(im, '398-giro-nuscas-cpu-castigo-mushi.png')

# 399 faixa larga, letterbox sem esticar
im, d = fundo()
poe(im, 'nuscas', 'idle2', 240, 398)
poe(im, 'piu', 'idle2', 470, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.82, 'piu', 'PIU', 0.79)
d.text((320, 96), 'ELENCO 49,1-51,0%', font=fonte(30),
       fill=(140, 230, 140), anchor='ma')
placa(d, '10800 LUTAS: NUSCAS 53,2% -> 50,0%',
      'GIRO 4,19/LUTA, TIMEOUT 0, SEM APARELHO AINDA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '399-giro-nuscas-cpu-piu-letterbox-720.png')
print('renders 397-399 ok')
