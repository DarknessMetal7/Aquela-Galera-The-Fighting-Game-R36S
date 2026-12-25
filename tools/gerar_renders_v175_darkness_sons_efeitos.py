#!/usr/bin/env python3
"""Renders-espelho 295-297 (R36S v1.75.0 SONS E
EFEITOS DO DARKNESS, fora dos clips).
295: tira do sistema -- garra curta em pe/
     baixa/aerea com trilha das 3 garras,
     provocacao, entrada e MAX dele.
296: garra curta do Darkness conectando no
     Alex: trilha no contato e impacto roxo.
297: garra dele defendida pelo Alex em
     letterbox 720x720 sem esticar.
Arcos espelham a formula do FX_GARRA do jogo
(3 arcos, trevas/violeta/lilas); sprites reais
aprovados; espelho, nao captura.
Guardados, nao mostrar ainda."""
import math
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.75.0"')
exec(helpers)


def garras(d, x, y, etapa=1, tam=54, dir=1, u=0.5, escala=1.0):
    """Espelho do FX_GARRA: 3 arcos paralelos."""
    comp = tam * (0.7 + 0.45 * u) * escala
    alt = tam * 0.85 * escala
    sobe = etapa != 1
    cam = [((30, 6, 58), 7), ((124, 58, 237), 4),
           ((216, 180, 254), 2)]
    for g in (-1, 0, 1):
        ox, oy = g * 11 * escala, g * 13 * escala
        for cor, larg in cam:
            pts = []
            for seg in range(11):
                t = seg / 10.0
                xx = x + ox + dir * comp * (t * 2 - 1) * 0.62
                yy = y + oy + (1 if sobe else -1) * alt * (0.5 - t)
                yy -= math.sin(t * math.pi) * (16 if etapa == 3 else 9) * escala
                pts.append((xx, yy))
            d.line(pts, fill=cor + (255,),
                   width=max(1, round(larg * escala)))


def onda(d, x, y, w, f0, f1):
    """Varredura do rasgo (frequencia caindo) como onda."""
    pts = []
    fase = 0.0
    for i in range(w):
        t = i / w
        fase += (f0 + (f1 - f0) * t) / 22050.0 * 6
        amp = 10 * (1 - t) ** 1.5
        pts.append((x + i, y + math.sin(fase * 6.283) * amp))
    d.line(pts, fill=(216, 180, 254, 255), width=2)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 295 tira: sons/efeitos do Darkness
im, d = fundo()
d.text((320, 64), 'DARKNESS: SONS E EFEITOS DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
itens = [('soco', 1, 'GARRA CURTA'), ('agachar2', 2, 'GARRA BAIXA'),
         ('pular2', 1, 'GARRA AEREA'), ('taunt', 0, 'PROVOCA'),
         ('vitoria2', 0, 'ENTRADA'), ('especial', 3, 'MAX DELE')]
for col, (pose, etapa, nome) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(90, 70, 140, 255), width=1)
    poe(im, 'guigo', pose, cx, chao, altura=110)
    if etapa:
        garras(d, cx + 26, chao - 78, etapa=etapa, escala=0.62)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(90, 70, 140, 255))
    onda(d, cx - 34, chao + 30, 68, 1900, 380)
    d.text((cx, chao + 54), nome, font=fonte(9),
           fill=BRANCO, anchor='ma')
placa(d, 'RASGO DE GARRA, SEM VOZ GENERICA',
      'AR, IMPACTO, DEFESA, GESTO E SELECAO DELE')
salva(im, '295-sons-efeitos-darkness.png')

# 296 garra curta conectando no Alex
im, d = fundo()
poe(im, 'alex', 'hit', 450, 398, espelhar=True)
poe(im, 'guigo', 'soco', 270, 398)
garras(d, 398, 272, etapa=1, tam=58)
garras(d, 356, 278, etapa=1, tam=54, u=0.25)
hud(im, d, 'guigo', 'DARKNESS', 0.92, 'alex', 'ALEX', 0.84)
d.text((320, 96), 'GARRA CURTA!', font=fonte(32),
       fill=(216, 180, 254), anchor='ma')
placa(d, 'TRILHA DAS 3 GARRAS + IMPACTO ROXO',
      'RASGO NO AR E NO CONTATO, DANO 46 DE SEMPRE')
salva(im, '296-garra-curta-darkness-alex.png')

# 297 letterbox: garra defendida
im, d = fundo()
poe(im, 'alex', 'bloquear', 450, 398, espelhar=True)
poe(im, 'guigo', 'soco', 270, 398)
garras(d, 398, 272, etapa=1, tam=58)
hud(im, d, 'guigo', 'DARKNESS', 0.95, 'alex', 'ALEX', 0.90)
d.text((320, 96), 'DEFENDEU A GARRA!', font=fonte(30),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'FAISCA DE GARRA NA GUARDA',
      'CHIP DE SEMPRE, SOM PROPRIO DELE')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '297-garra-defendida-darkness-letterbox-720.png')
print('renders 295-297 ok')
