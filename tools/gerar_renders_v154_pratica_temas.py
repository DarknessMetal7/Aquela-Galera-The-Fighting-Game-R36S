#!/usr/bin/env python3
"""Renders-espelho 235-237 (R36S v1.54.0 SALA DE PRATICA + TEMAS).
235: luta na Sala de Pratica (Darkness garra x Alex), espelho/
     faixa/sacos/ventilador/tatame com distancias atras.
236: OPCOES 8 itens, CENARIO selecionado em SALA DE PRATICA.
237: Treino na Sala (Piu chute x Mushi guarda), tema por
     palco na placa, letterbox 720x720 sem esticar.
Sprites reais aprovados; espelho, nao captura. Guardados."""
import math
import pathlib
import random
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.54.0"')
exec(helpers)

CAM = 192  # camera no centro do palco, igual a luta comecando


def px(wx, fator):
    return int(wx - CAM * fator)


def fundo_pratica():
    """Espelho PIL do desenhaFundoPratica (camera no centro)."""
    im = Image.new('RGBA', (640, 480), (14, 9, 34, 255))
    d = ImageDraw.Draw(im, 'RGBA')
    rng = random.Random(54)
    for i in range(30):  # parede roxa em degrade
        u = i * 255 // 14 if i < 15 else (29 - i) * 255 // 14
        d.rectangle([0, i * 16, 640, i * 16 + 16],
                    fill=(14 + u // 16, 9 + u // 22, 34 + u // 10, 255))
    for i in range(20):  # grade da parede (0.35)
        x = px(i * 64, 0.35)
        if -4 <= x < 644:
            d.rectangle([x, 0, x + 2, 424], fill=(88, 52, 140, 90))
    for i in range(9):
        d.rectangle([0, 32 + i * 48, 640, 34 + i * 48],
                    fill=(88, 52, 140, 90))
    d.rectangle([0, 420, 640, 423], fill=(168, 85, 247, 60))
    for i in range(3):  # janelas com luar (0.25)
        x = px(120 + i * 330, 0.25)
        if x < -130 or x > 650:
            continue
        d.rectangle([x, 58, x + 118, 186], fill=(10, 10, 34, 255),
                    outline=(52, 36, 88, 255), width=5)
        d.rectangle([x + 56, 58, x + 61, 186], fill=(88, 60, 140, 255))
        d.rectangle([x, 118, x + 118, 123], fill=(88, 60, 140, 255))
        for k in range(9):
            d.rectangle([x + 10 + (k * 37 + i * 13) % 96,
                         68 + (k * 29) % 104,
                         x + 13 + (k * 37 + i * 13) % 96,
                         71 + (k * 29) % 104],
                        fill=(220, 235, 255, 190))
        if i == 1:
            d.ellipse([x + 60, 68, x + 108, 116],
                      fill=(168, 85, 247, 70))
            d.ellipse([x + 67, 75, x + 101, 109],
                      fill=(240, 236, 255, 255))
            d.ellipse([x + 80, 72, x + 108, 100],
                      fill=(10, 10, 34, 255))
    cx = px(406, 0.45)  # faixa da sala
    d.rectangle([cx - 150, 104, cx + 150, 138], fill=(18, 8, 36, 245),
                outline=AMARELO, width=2)
    d.text((cx, 111), 'SALA DE PRATICA', font=fonte(17), fill=BRANCO,
           anchor='ma')
    for i in range(11):
        d.rectangle([cx - 140 + i * 28, 140, cx - 135 + i * 28, 145],
                    fill=AMARELO if i % 3 == 0 else (110, 80, 50, 255))
    cx = px(426, 0.55)  # espelho grande
    d.rectangle([cx - 196, 150, cx + 196, 388], fill=(30, 20, 56, 255))
    d.rectangle([cx - 188, 158, cx + 188, 380], fill=(24, 26, 58, 255),
                outline=(120, 90, 170, 255), width=6)
    camada = Image.new('RGBA', (640, 480), (0, 0, 0, 0))
    dc = ImageDraw.Draw(camada)
    for i in range(5):
        dc.line([(cx - 170 + i * 34, 380), (cx - 40 + i * 34, 158)],
                fill=(150, 180, 255, 34), width=13)
    im.alpha_composite(camada)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([cx - 64, 150, cx - 60, 388], fill=(88, 60, 140, 255))
    d.rectangle([cx + 60, 150, cx + 64, 388], fill=(88, 60, 140, 255))
    for i, wx in enumerate((188, 644)):  # ventiladores (0.50)
        x, y = px(wx, 0.50), 210
        if x < -60 or x > 700:
            continue
        d.ellipse([x - 40, y - 40, x + 40, y + 40],
                  fill=(16, 12, 36, 255), outline=(88, 60, 140, 255),
                  width=3)
        for k in range(3):
            a = 0.9 + k * 2.0944
            d.line([(x, y), (x + math.cos(a) * 29, y + math.sin(a) * 29)],
                   fill=(150, 130, 200, 235), width=9)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=AMARELO)
    for i, wx in enumerate((214, 714)):  # sacos de pancada (0.75)
        bal = int(math.sin(i * 2.6 + 1.2) * 13)
        x = px(wx, 0.75) + bal
        if x < -90 or x > 730:
            continue
        d.line([(px(wx, 0.75), 0), (x, 116)], fill=(10, 8, 24, 255),
               width=4)
        d.rectangle([x - 27, 116, x + 27, 312], fill=(120, 30, 60, 255))
        d.rectangle([x - 27, 116, x - 12, 312], fill=(168, 45, 80, 255))
        d.rectangle([x + 14, 116, x + 27, 312], fill=(84, 18, 44, 255))
        d.rectangle([x - 27, 158, x + 27, 168], fill=AMARELO)
        d.rectangle([x - 27, 262, x + 27, 272], fill=AMARELO)
        d.rectangle([x - 27, 116, x + 27, 128], fill=(18, 8, 36, 255))
        d.text((x, 196), 'AG', font=fonte(17), fill=BRANCO, anchor='ma')
        d.rectangle([x - 16, 282, x + 4, 298], fill=(60, 40, 90, 255),
                    outline=(216, 180, 254, 255), width=2)
        d.ellipse([x - 34, 408, x + 34, 428], fill=(4, 2, 12, 110))
    for i, wx in enumerate((36, 930)):  # estantes de pesos (0.80)
        x = px(wx, 0.80)
        if x < -80 or x > 650:
            continue
        d.rectangle([x, 300, x + 58, 424], fill=(24, 16, 48, 255))
        d.rectangle([x, 300, x + 58, 306], fill=(52, 36, 88, 255))
        for k in range(3):
            y = 332 + k * 34
            d.rectangle([x + 4, y, x + 54, y + 5],
                        fill=(44, 30, 80, 255))
            d.rectangle([x + 8, y - 16, x + 18, y], fill=(16, 12, 30, 255))
            d.rectangle([x + 24, y - 16, x + 34, y],
                        fill=(16, 12, 30, 255))
            d.rectangle([x + 12, y - 9, x + 28, y - 5],
                        fill=(16, 12, 30, 255))
            d.ellipse([x + 37, y - 18, x + 55, y], fill=(16, 12, 30, 255))
            d.ellipse([x + 42, y - 13, x + 50, y - 5],
                      fill=(88, 60, 140, 255))
    x = px(300, 0.62)  # quadro de treino
    if -130 < x < 650:
        d.rectangle([x, 206, x + 104, 324], fill=(14, 26, 30, 255),
                    outline=(88, 60, 40, 255), width=5)
        d.text((x + 52, 214), 'TREINO DA TURMA', font=fonte(10),
               fill=AMARELO, anchor='ma')
        for k in range(5):
            d.rectangle([x + 12, 240 + k * 15,
                         x + 12 + 52 + (k * 29) % 34, 244 + k * 15],
                        fill=(220, 235, 255, 170))
            d.rectangle([x + 86, 238 + k * 15, x + 94, 246 + k * 15],
                        fill=(74, 222, 128, 220))
    for i in range(3):  # lampadas penduradas (0.65)
        wx = 230 + i * 282
        bal = int(math.sin(i * 1.7 + 0.8) * 7)
        x = px(wx, 0.65) + bal
        if x < -90 or x > 730:
            continue
        d.line([(px(wx, 0.65), 0), (x, 64)], fill=(10, 8, 24, 255),
               width=3)
        d.rectangle([x - 20, 64, x + 20, 74], fill=(52, 36, 88, 255))
        d.rectangle([x - 13, 54, x + 13, 64], fill=(52, 36, 88, 255))
        d.ellipse([x - 9, 71, x + 9, 89], fill=(255, 240, 190, 255))
        camada = Image.new('RGBA', (640, 480), (0, 0, 0, 0))
        ImageDraw.Draw(camada).polygon(
            [(x - 58, 96), (x + 58, 96), (x + 30, 330), (x - 30, 330)],
            fill=(250, 220, 140, 22))
        im.alpha_composite(camada)
        d = ImageDraw.Draw(im, 'RGBA')
    for i in range(17):  # tatame com distancias (1.00)
        x = px(i * 64, 1.0)
        if x < -70 or x > 650:
            continue
        d.rectangle([x, 424, x + 64, 480],
                    fill=(34, 24, 74, 255) if i % 2 else (42, 30, 88, 255))
        d.rectangle([x, 424, x + 3, 480], fill=(16, 10, 36, 255))
    d.rectangle([0, 424, 640, 428], fill=(120, 90, 170, 255))
    cx = px(512, 1.0)
    d.rectangle([cx - 2, 424, cx + 2, 480], fill=(250, 204, 21, 200))
    for i in range(17):
        x = px(i * 64, 1.0)
        if x < -20 or x > 660:
            continue
        d.rectangle([x - 1, 432, x + 2, 444], fill=(216, 180, 254, 190))
        d.text((x, 452), str(abs(i - 8)), font=fonte(11),
               fill=(200, 180, 230), anchor='ma')
    for _ in range(22):  # motas de poeira
        x, y = rng.randrange(640), 120 + rng.randrange(270)
        d.rectangle([x, y, x + 3, y + 3], fill=(190, 150, 255, 110))
    return im, d


def placa(d, titulo, sub):
    d.rectangle([108, 404, 532, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO, anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO, anchor='ma')


# 235 luta na Sala de Pratica
im, d = fundo_pratica()
poe(im, 'guigo', 'especial', 240, 398)
poe(im, 'alex', 'hit', 450, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.78, 'alex', 'ALEX', 0.58)
placa(d, 'TERCEIRO CENARIO JOGAVEL',
      'ESPELHO, SACOS E TATAME COM DISTANCIAS')
salva(im, '235-sala-de-pratica-darkness-alex.png')

# 236 OPCOES 8 itens, CENARIO em SALA DE PRATICA
im, d = fundo()
d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 150))
d.rectangle([196, 18, 444, 66], fill=(92, 16, 34, 245),
            outline=AMARELO, width=2)
d.text((320, 29), 'OPCOES', font=fonte(30), fill=AMARELO, anchor='ma')
itens = ['TEMPO DO ROUND: < 60 >', 'DIFICULDADE CPU: < NORMAL >',
         'CENARIO: < SALA DE PRATICA >', 'MUSICA: < LIGADA >',
         'EFEITOS: < LIGADOS >', 'CONTROLES >', 'ACESSIBILIDADE >',
         'VOLTAR']
for i, nome in enumerate(itens):
    y = 78 + i * 36
    sel = i == 2
    x = 118 if sel else 130
    d.rectangle([x, y, x + 392, y + 30],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=2)
    d.text((x + 196, y + 7), nome, font=fonte(15), fill=BRANCO,
           anchor='ma')
d.text((320, 368), 'CENARIO VALE VS, EQUIPE E TREINO - ARCADE E '
       'SOBREVIVENCIA GIRAM', font=fonte(11),
       fill=(200, 180, 230), anchor='ma')
d.text((320, 384), 'CONTROLES E ACESSIBILIDADE: SALVOS NO CARTAO',
       font=fonte(11), fill=(216, 180, 254), anchor='ma')
d.rectangle([170, 400, 470, 434], fill=(24, 10, 40, 240),
            outline=ROXO, width=1)
d.text((320, 408), 'ESQ/DIR MUDA   B VOLTA', font=fonte(15),
       fill=BRANCO, anchor='ma')
salva(im, '236-opcoes-cenario-pratica.png')

# 237 Treino na Sala, tema por palco, letterbox 720x720
im, d = fundo_pratica()
poe(im, 'piu', 'chute', 240, 398)
poe(im, 'mushi', 'bloquear', 450, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.86, 'mushi', 'MUSHI', 0.72)
placa(d, 'TEMA MUSICAL POR PALCO',
      'USINA MI MENOR, PRACA RE MENOR, PRATICA LA MENOR')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS), (0, 90))
salva(tela, '237-pratica-temas-letterbox-720.png')
print('renders 235-237 ok')
