#!/usr/bin/env python3
"""Renders-espelho 220-222 (R36S v1.49.0 SUPER MULTI-HIT).

220: GARRAS DO ECLIPSE do Darkness, golpe 3 da sequencia
     cinematografica de 5 no Alex (contador 3 ACERTOS).
221: ONDA SISMICA GIGANTE do Batuta, impacto 4 de 5 no
     Nuscas (a onda vira 5 impactos, mesmo dano total).
222: JUDO QUE JOGA LONGE do Mushi, golpe final lancando o
     Piu, em letterbox 720x720 sem esticar.
Sprites reais aprovados na proporcao do Darkness (Darkness
so garra, sem bola roxa/raposa); espelho, nao captura do
R36S. Guardados, nao mostrar ainda.
"""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v148_treino_pro.py').read_text()
helpers = src.split('def placa_treino')[0].replace(
    '"1.48.0"', '"1.49.0"')
exec(helpers)


def faixa_super(d, nome, linha2):
    d.polygon([(60, 84), (580, 84), (560, 138), (80, 138)],
              fill=(24, 10, 40, 238), outline=AMARELO, width=2)
    d.text((321, 91), nome, font=fonte(27), fill=(8, 4, 16),
           anchor='ma')
    d.text((320, 90), nome, font=fonte(27), fill=AMARELO,
           anchor='ma')
    d.text((320, 120), linha2, font=fonte(12),
           fill=(216, 180, 254), anchor='ma')


def pips(d, feitos, rotulo):
    # 5 golpes da sequencia: 15/15/20/20/30% do total
    pesos = ['15%', '15%', '20%', '20%', '30%']
    x = 320 - 5 * 34
    d.text((320, 396), rotulo + ' - ' + '/'.join(pesos),
           font=fonte(12), fill=BRANCO, anchor='ma')
    for i, peso in enumerate(pesos):
        cor = AMARELO if i < feitos else (70, 54, 110)
        d.ellipse([x + i * 68, 414, x + i * 68 + 26, 440],
                  fill=(24, 10, 40, 255), outline=cor, width=3)
        d.text((x + i * 68 + 13, 419), str(i + 1),
               font=fonte(14), fill=cor, anchor='ma')


def impacto(d, x, y, r=34):
    for rr, cor in [(r, AMARELO), (r * 2 // 3, BRANCO),
                    (r // 3, (255, 150, 80))]:
        d.ellipse([x - rr, y - rr, x + rr, y + rr],
                  outline=cor, width=4)
    for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1),
                   (0, -1), (0, 1)]:
        d.line([(x + dx * r // 2, y + dy * r // 2),
                (x + dx * (r + 16), y + dy * (r + 16))],
               fill=AMARELO, width=4)


# 220 Darkness: golpe 3 das Garras do Eclipse
im, d = fundo()
poe(im, 'guigo', 'especial', 250, 398)
poe(im, 'alex', 'hit', 440, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.55)
faixa_super(d, 'GARRAS DO ECLIPSE',
            'SUPER: 5 GOLPES NO CHAO - MESMO DANO TOTAL 241')
impacto(d, 392, 282, 36)
d.text((96, 168), '3 ACERTOS!', font=fonte(24), fill=AMARELO)
pips(d, 3, 'SEQUENCIA CINEMATOGRAFICA (GAP 9F)')
salva(im, '220-super-multihit-garras-darkness-alex.png')

# 221 Batuta: impacto 4 da onda gigante
im, d = fundo()
poe(im, 'rodolpho', 'soco', 170, 398)
poe(im, 'nuscas', 'hit', 470, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.9, 'nuscas', 'NUSCAS', 0.48)
faixa_super(d, 'ONDA SISMICA GIGANTE',
            'SUPER: 5 IMPACTOS NO CHAO - MESMO DANO TOTAL 246')
for i, x in enumerate([300, 356, 412]):
    d.ellipse([x - 26, 268, x + 26, 320],
              outline=(125, 211, 252), width=4 - i)
impacto(d, 428, 294, 42)
d.text((96, 168), '4 ACERTOS!', font=fonte(24), fill=AMARELO)
pips(d, 4, 'A ONDA ACERTA LIMPO E VIRA SEQUENCIA')
salva(im, '221-super-multihit-onda-batuta-nuscas.png')

# 222 Mushi: golpe final joga longe, letterbox 720x720
im, d = fundo()
poe(im, 'mushi', 'bloquear', 240, 398)
poe(im, 'piu', 'hit', 470, 348, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.76, 'piu', 'PIU', 0.38)
faixa_super(d, 'JUDO QUE JOGA LONGE',
            '5o GOLPE: LANCA E DERRUBA - TOTAL 245')
impacto(d, 372, 272, 40)
d.text((96, 168), '5 ACERTOS!', font=fonte(24), fill=AMARELO)
pips(d, 5, 'DEFENDIDO/NO AR/WHIFF: GOLPE UNICO DE SEMPRE')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '222-super-multihit-judo-mushi-letterbox-720.png')
