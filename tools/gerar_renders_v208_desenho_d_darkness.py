#!/usr/bin/env python3
"""Renders-espelho 394-396 (R36S v2.08.0 DESENHO D DO DARKNESS).
394: assinatura de garras largas (taunt2) diante do Batuta.
395: avanco de garra do especial acertando o Mushi.
396: guarda de garras (idle3) x Alex, letterbox 720x720.
Sprites reais novos do Darkness; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 19:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.08.0"')
exec(helpers)

# largura de exibicao: Darkness novo usa o canvas D dele; os
# outros seguem a proporcao de referencia antiga (DARK_W/H)
REF_ANTIGA = {'idle': (201, 440), 'idle2': (200, 440),
              'bloquear': (171, 244), 'bloquear2': (274, 440),
              'hit2': (290, 440)}


def poe2(im, pers, pose, cx, chao, altura=216, espelhar=False):
    sp = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    if pers == 'guigo':
        w = max(1, round(sp.width * altura / sp.height))
    else:
        rw, rh = REF_ANTIGA[pose]
        w = max(1, round(rw * altura / rh))
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    im.alpha_composite(sp, (cx - w // 2, chao - altura))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 394 assinatura: bracos cruzados abrindo pras garras
im, d = fundo()
poe2(im, 'guigo', 'taunt2', 250, 398)
poe2(im, 'rodolpho', 'bloquear2', 480, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.94, 'rodolpho', 'BATUTA', 0.88)
d.text((320, 96), 'ASSINATURA: GARRAS!', font=fonte(30),
       fill=(200, 150, 255), anchor='ma')
placa(d, 'DESENHO D DO DARKNESS (1/6)',
      'SOMBREADO SUAVE, ROSTO LIMPO, MAOS EM GARRA')
salva(im, '394-desenho-d-assinatura-garras-darkness-batuta.png')

# 395 especial: avanco de garra
im, d = fundo()
poe2(im, 'guigo', 'especial', 270, 398, altura=208)
poe2(im, 'mushi', 'hit2', 500, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.71, 'mushi', 'MUSHI', 0.43)
d.text((320, 96), 'GARRA DO ECLIPSE!', font=fonte(30),
       fill=(200, 150, 255), anchor='ma')
placa(d, 'ESPECIAL DE GARRA, SEM PUNHO FECHADO',
      'SEM BOLA ROXA, SEM PROJETIL: SO A GARRA')
salva(im, '395-desenho-d-especial-garra-darkness-mushi.png')

# 396 guarda de garras, letterbox sem esticar
im, d = fundo()
poe2(im, 'guigo', 'idle3', 240, 398)
poe2(im, 'alex', 'idle2', 470, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.85, 'alex', 'ALEX', 0.79)
d.text((320, 96), 'GUARDA DE GARRAS', font=fonte(30),
       fill=(200, 150, 255), anchor='ma')
placa(d, 'CRUZADOS ABRINDO PRAS GARRAS',
      'QUADROS NOVOS D + INTERMEDIARIOS POR CODIGO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '396-desenho-d-guarda-garras-darkness-alex-letterbox-720.png')
print('renders 394-396 ok')
