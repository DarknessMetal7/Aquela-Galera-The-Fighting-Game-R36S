#!/usr/bin/env python3
"""Renders-espelho 436-438 (R36S v2.22.0 CPU LE O
RELOGIO DO MAX DO OPONENTE).
436: Nuscas plantado de longe esperando o MAX
     cheio do Alex passar.
437: Piu voltando a entrar no MAX expirando do
     Mushi (ultimos 3s).
438: Darkness (D) x Batuta, MAX expirando,
     letterbox 720x720 sem esticar.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 22:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.22.0"')
exec(helpers)

# largura de exibicao real do main.c nas poses D
LARG = {('nuscas', 'idle3'): (168, 216),
        ('guigo', 'idle3'): (168, 216)}


def poe2(im, pers, pose, cx, chao, espelhar=False):
    w, altura = LARG[(pers, pose)]
    sp = Image.open(SPR / pers / 'skin1' /
                    f'{pose}.png').convert('RGBA')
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


# 436 MAX cheio de longe: espera a janela passar
im, d = fundo()
poe2(im, 'nuscas', 'idle3', 210, 398)
poe(im, 'alex', 'idle2', 480, 398, espelhar=True,
    altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.82, 'alex', 'ALEX', 0.74)
d.text((320, 96), 'MAX CHEIO: ESPERA PASSAR',
       font=fonte(26), fill=(255, 210, 90), anchor='ma')
placa(d, 'DE LONGE PLANTA/RECUA UM FIO',
      'ESPERA 101/400, APROXIMA 400->299')
salva(im, '436-cpu-max-oponente-espera-nuscas-alex.png')

# 437 MAX expirando: respeito cai, ela volta a entrar
im, d = fundo()
poe(im, 'piu', 'idle2', 250, 398, altura=216)
poe(im, 'mushi', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.76, 'mushi', 'MUSHI', 0.68)
d.text((320, 96), 'MAX EXPIRANDO: ENTRA',
       font=fonte(28), fill=(200, 160, 255), anchor='ma')
placa(d, 'ULTIMOS 3S: AMEACA 2->1',
      'PERTO 192->205, ESPECIAL 46->60/400')
salva(im, '437-cpu-max-oponente-expirando-piu-mushi.png')

# 438 MAX-resposta so contra janela cheia, letterbox
im, d = fundo()
poe2(im, 'guigo', 'idle3', 240, 398)
poe(im, 'rodolpho', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'rodolpho', 'BATUTA',
    0.71)
d.text((320, 96), 'RESPOSTA SO NO MAX CHEIO',
       font=fonte(26), fill=(255, 210, 90), anchor='ma')
placa(d, 'EXPIRANDO NAO GASTA 50 A TOA',
      'MAX-RESPOSTA 150->115/400')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '438-cpu-max-oponente-darkness-batuta-letterbox-720.png')
print('renders 436-438 ok')
