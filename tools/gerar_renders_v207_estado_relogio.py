#!/usr/bin/env python3
"""Renders-espelho 391-393 (R36S v2.07.0 ESTADO/RELOGIO).
391: pausa sem entrada velha (Darkness x Batuta).
392: attract/retrato completo (Nuscas x Piu).
393: relogio da luta, letterbox (Mushi x Alex).
Sprites reais aprovados; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.07.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 391 pausa: entrada pendente limpa
im, d = fundo()
poe(im, 'guigo', 'idle', 240, 398)
poe(im, 'rodolpho', 'idle2', 470, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'rodolpho', 'BATUTA', 0.77)
d.text((320, 96), 'PAUSADO', font=fonte(32),
       fill=(140, 255, 170), anchor='ma')
placa(d, 'PAUSA SEM ENTRADA VELHA',
      'BUFFER, SUPER E DASH NAO ATRAVESSAM A PAUSA')
salva(im, '391-pausa-sem-entrada-velha-darkness-batuta.png')

# 392 attract: retrato completo, demo nao vaza
im, d = fundo()
poe(im, 'nuscas', 'especial', 250, 398)
poe(im, 'piu', 'idle2', 460, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.69, 'piu', 'PIU', 0.58)
d.text((320, 96), 'DEMONSTRACAO CPU X CPU', font=fonte(26),
       fill=(140, 255, 170), anchor='ma')
placa(d, 'RETRATO COMPLETO DO ATTRACT',
      'ESQUIVA, KIT E CASTIGO VOLTAM COMO ESTAVAM')
salva(im, '392-attract-retrato-nuscas-piu.png')

# 393 relogio da luta, letterbox
im, d = fundo()
poe(im, 'mushi', 'idle', 260, 398)
poe(im, 'alex', 'idle2', 460, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.74, 'alex', 'ALEX', 0.66)
d.text((320, 96), 'RELOGIO DA LUTA', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'TIMERS SO ANDAM COM A LUTA',
      'PAUSA, VS E HITSTOP NAO VENCEM DECISAO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '393-relogio-luta-mushi-alex-letterbox-720.png')
print('renders 391-393 ok')
