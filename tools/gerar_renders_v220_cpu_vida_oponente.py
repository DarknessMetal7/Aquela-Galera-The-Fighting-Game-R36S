#!/usr/bin/env python3
"""Renders-espelho 430-432 (R36S v2.20.0 CPU LE A VIDA
DO OPONENTE POR NIVEL).
430: Nuscas (desenho D) girando pra fechar o Alex a 20%.
431: Piu diante do Mushi em chip: guarda super/MAX.
432: Darkness (D) x Batuta a 25%, faixa que mata,
     letterbox 720x720 sem esticar.
Sprites reais do projeto; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h, proxima 22:04)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.20.0"')
exec(helpers)

# largura de exibicao real do main.c nas poses D
LARG = {('nuscas', 'especial'): (220, 208),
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


# 430 oponente a 20%: pressao gradual, sem penhasco
im, d = fundo()
poe2(im, 'nuscas', 'especial', 255, 398)
poe(im, 'alex', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'nuscas', 'NUSCAS', 0.82, 'alex', 'ALEX', 0.20)
d.text((320, 96), 'CPU LE A VIDA DO OPONENTE',
       font=fonte(26), fill=(255, 210, 90), anchor='ma')
placa(d, 'PRESSAO GRADUAL 35/25/CHIP',
      'PERTO 221/229/249/267, ESPECIAL 68/76/95/108')
salva(im, '430-cpu-vida-oponente-pressao-nuscas-alex.png')

# 431 chip: nao gasta super/MAX em quem cai num poke
im, d = fundo()
poe(im, 'piu', 'idle2', 250, 398, altura=216)
poe(im, 'mushi', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'piu', 'PIU', 0.76, 'mushi', 'MUSHI', 0.06)
d.text((320, 96), 'CHIP: GUARDA O SUPER',
       font=fonte(28), fill=(200, 160, 255), anchor='ma')
placa(d, 'OVERKILL NAO: ENERGIA ATRAVESSA O ROUND',
      'SUPER 122->91, MAX 117->93/400 NO CHIP')
salva(im, '431-cpu-vida-oponente-chip-piu-mushi.png')

# 432 faixa que mata: super chama, letterbox sem esticar
im, d = fundo()
poe2(im, 'guigo', 'idle3', 240, 398)
poe(im, 'rodolpho', 'bloquear2', 470, 398, espelhar=True,
    altura=216)
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'rodolpho', 'BATUTA',
    0.24)
d.text((320, 96), 'FAIXA QUE MATA: SUPER CHAMA',
       font=fonte(26), fill=(255, 210, 90), anchor='ma')
placa(d, 'OPONENTE A 25%: SUPER MATA',
      'SUPER 106/110/122, CORRIDA 34/39/44/52/400')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '432-cpu-vida-oponente-darkness-batuta-letterbox-720.png')
print('renders 430-432 ok')
