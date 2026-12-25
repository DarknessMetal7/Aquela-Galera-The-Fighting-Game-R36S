#!/usr/bin/env python3
"""Renders-espelho 409-411 (R36S v2.13.0 CPU LE O RECURSO PROPRIO).
409: Darkness com MAX expirando pressionando o Alex.
410: Nuscas quase-super segurando o gasto contra o Mushi.
411: Alex com MAX ativo fechando no Piu, letterbox 720x720.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.13.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 409 MAX expirando: pressao pra usar a janela
im, d = fundo()
poe(im, 'guigo', 'soco2', 250, 398, altura=216)
poe(im, 'alex', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.72, 'alex', 'ALEX', 0.58)
d.text((320, 96), 'CPU LE O RECURSO PROPRIO', font=fonte(27),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'MAX EXPIRANDO: PRESSAO PRA USAR A JANELA',
      'PERTO 239->262/400, RECUO 70->47')
salva(im, '409-cpu-max-expirando-darkness-alex.png')

# 410 quase-super: nao gasta 30 a 5 do super
im, d = fundo()
poe(im, 'nuscas', 'bloquear2', 250, 398, altura=216)
poe(im, 'mushi', 'idle2', 490, 398, espelhar=True)
hud(im, d, 'nuscas', 'NUSCAS', 0.66, 'mushi', 'MUSHI', 0.74)
d.text((320, 96), 'QUASE-SUPER SEGURA O GASTO', font=fonte(27),
       fill=(200, 160, 255), anchor='ma')
placa(d, 'ENERGIA 65: GIRO ESPERA O SUPER',
      'GIRO 75->44/400, FECHAMENTO GASTA: 112')
salva(im, '410-cpu-quase-super-nuscas-mushi.png')

# 411 MAX ativo corre pra fechar, letterbox sem esticar
im, d = fundo()
poe(im, 'alex', 'correr2', 230, 398, altura=216)
poe(im, 'piu', 'bloquear2', 480, 398, espelhar=True,
    altura=216)
hud(im, d, 'alex', 'ALEX', 0.80, 'piu', 'PIU', 0.52)
d.text((320, 96), 'MAX ATIVO FECHA O ESPACO', font=fonte(28),
       fill=(255, 210, 90), anchor='ma')
placa(d, 'CORRE/PULA PRA FECHAR COM MAX',
      '119->155/400, MAX A 65 SEGURA: 230->181')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '411-cpu-max-fechamento-alex-piu-letterbox-720.png')
print('renders 409-411 ok')
