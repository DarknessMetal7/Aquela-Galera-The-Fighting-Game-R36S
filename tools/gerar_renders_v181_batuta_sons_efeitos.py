#!/usr/bin/env python3
"""Renders-espelho 313-315 (R36S v1.81.0 SONS E
EFEITOS DO BATUTA, fecha o 2o da ordem
um-personagem-por-vez).
313: tira do sistema -- whiff pesado do soco/
     chute, carga do Punho Sismico, provocacao,
     entrada e MAX dele, com a onda grave do
     riff death metal/punk sintetizado.
314: Punho Sismico soltando a onda no Alex:
     arcos sismicos, rachadura e poeira no chao.
315: armadura dele absorvendo o soco do Alex
     (placa de armadura) em letterbox 720x720
     sem esticar.
Efeitos espelham as formulas do FX_SISMICO/
FX_ESTILO do jogo; sprites reais aprovados;
espelho, nao captura. Guardados, nao mostrar
ainda (regra 3 imagens/3h)."""
import math
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.81.0"')
exec(helpers)

ACOR = [(220, 38, 38), (249, 115, 22), (250, 204, 21)]


def trilha(d, x, y, chute=False, tam=54, dir=1, u=0.5, escala=1.0):
    """Espelho da trilha pesada (FX_SISMICO cor 3)."""
    comp = tam * (0.7 + 0.4 * u) * escala
    alt = tam * 0.8 * escala
    for k, cor in enumerate(ACOR):
        pts = []
        for seg in range(11):
            t = seg / 10.0
            xx = x + dir * comp * (t * 2 - 1) * 0.6
            yy = y + (1 if chute else -1) * alt * (0.5 - t) * escala
            yy += k * 5 * escala
            yy -= math.sin(t * math.pi) * 8 * escala
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((6 - k * 2) * escala)))


def placa_armadura(d, x, y, dir=1, tam=62, u=0.3, escala=1.0):
    """Espelho da placa (FX_SISMICO cor 1)."""
    for k, cor in enumerate(ACOR):
        pts = []
        for seg in range(9):
            t = seg / 8.0
            xx = x + dir * (-8 + k * 9 + 12 * math.sin(t * math.pi)
                            * (1 - u * 0.4)) * escala
            yy = y - tam * escala / 2 + tam * escala * t
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((4 - k) * escala)))


def rachadura(d, x, y, tam=66, u=0.6, escala=1.0):
    """Espelho da rachadura (FX_SISMICO cor 0)."""
    comp = tam * (0.55 + 0.65 * u) * escala
    for lado in (-1, 1):
        px, py = x, y
        for k in range(1, 5):
            xx = x + lado * comp * k / 4.0
            yy = y + ((3.0 if k % 2 else -1.0) + k * 1.5) * escala
            d.line([(px, py), (xx, yy)], fill=(24, 14, 30, 255),
                   width=max(1, round((3 if k < 3 else 2) * escala)))
            if k == 2:
                d.line([(xx, yy), (xx + lado * 10 * escala,
                                   yy + 6 * escala)],
                       fill=(24, 14, 30, 255), width=2)
            px, py = xx, yy
    d.line([(x - 8 * escala, y + escala), (x + 8 * escala, y + escala)],
           fill=(249, 115, 22, 200), width=2)


def poeira(d, x, y, forca=2, escala=1.0):
    """Espelho da poeira sismica (FX_SISMICO cor 2)."""
    n = 5 + forca * 3
    for i in range(n):
        lado = 1 if i % 2 else -1
        cx = x + lado * (10 + i * 9) * escala
        cy = y - (3 + (i % 3) * 4) * escala
        tam = (7 + forca * 3) * escala
        d.rectangle([cx - tam / 2, cy - tam / 3,
                     cx + tam / 2, cy + tam / 3],
                    fill=(150, 118, 105, 150))
        d.rectangle([cx - tam / 3, cy - tam / 2,
                     cx + tam / 3, cy - tam / 6],
                    fill=(190, 160, 140, 120))


def arcos_onda(d, x, y, dir=1, escala=1.0, gigante=False):
    """Espelho dos arcos sismicos da onda (FX_ESTILO ch1)."""
    esc = escala * (1.58 if gigante else 1.0)
    for k, cor in enumerate(ACOR):
        pts = []
        for seg in range(13):
            t = seg / 12.0
            xx = x + dir * esc * (-26 + k * 15
                                  + 18 * math.sin(t * math.pi))
            yy = y - 26 * esc + 52 * esc * t
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((5 - k) * escala)))
    d.polygon([(x - dir * 4 * esc, y - 7 * esc),
               (x + dir * 22 * esc, y),
               (x - dir * 4 * esc, y + 7 * esc)],
              fill=(255, 240, 200, 255))


def onda_riff(d, x, y, w):
    """Power chord grave (82/123/164 Hz) como onda."""
    for f0, amp, cor in ((82, 11, (220, 38, 38)),
                         (123, 8, (249, 115, 22)),
                         (164, 6, (250, 204, 21))):
        pts = []
        fase = 0.0
        for i in range(w):
            t = i / w
            fase += f0 / 22050.0 * 30
            a = amp * (1 - t) ** 1.2
            pts.append((x + i, y + math.sin(fase * 6.283) * a))
        d.line(pts, fill=cor + (255,), width=2)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 313 tira: sons/efeitos do Batuta
im, d = fundo()
d.text((320, 64), 'BATUTA: SONS E EFEITOS DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
itens = [('soco', 'soco', 'WHIFF PESADO'),
         ('chute', 'chute', 'CHUTE PESADO'),
         ('especial', 'carga', 'CARGA DO PUNHO'),
         ('taunt', 'riff', 'PROVOCA'),
         ('vitoria2', 'riff', 'ENTRADA'),
         ('especial2', 'riff', 'MAX DELE')]
for col, (pose, efeito, nome) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(140, 70, 70, 255), width=1)
    poe(im, 'rodolpho', pose, cx, chao, altura=110)
    if efeito == 'soco':
        trilha(d, cx + 24, chao - 76, escala=0.62)
    elif efeito == 'chute':
        trilha(d, cx + 24, chao - 58, chute=True, escala=0.62)
    elif efeito == 'carga':
        arcos_onda(d, cx + 26, chao - 72, escala=0.62)
        rachadura(d, cx + 18, chao + 8, tam=44, escala=0.62)
    else:
        poeira(d, cx, chao + 4, forca=1, escala=0.62)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(140, 70, 70, 255))
    onda_riff(d, cx - 34, chao + 30, 68)
    d.text((cx, chao + 54), nome, font=fonte(9),
           fill=BRANCO, anchor='ma')
placa(d, 'RIFF DEATH METAL/PUNK SINTETIZADO',
      'SEM VOZ IMITADA, CARGA X DISPARO DISTINTOS')
salva(im, '313-sons-efeitos-batuta.png')

# 314 Punho Sismico soltando a onda no Alex
im, d = fundo()
poe(im, 'alex', 'hit', 470, 398, espelhar=True)
poe(im, 'rodolpho', 'especial2', 240, 398)
arcos_onda(d, 350, 300, escala=1.45)
arcos_onda(d, 412, 300, escala=1.25)
rachadura(d, 380, 410, tam=96)
poeira(d, 320, 398, forca=2)
hud(im, d, 'rodolpho', 'BATUTA', 0.92, 'alex', 'ALEX', 0.82)
d.text((320, 96), 'PUNHO SISMICO!', font=fonte(32),
       fill=(249, 115, 22), anchor='ma')
placa(d, 'ONDA COM RACHADURA E POEIRA SISMICA',
      'IMPACTO SISMICO, DANO 94 DE SEMPRE')
salva(im, '314-punho-sismico-batuta-alex.png')

# 315 letterbox: armadura absorvendo o soco do Alex
im, d = fundo()
poe(im, 'rodolpho', 'especial', 270, 398)
poe(im, 'alex', 'soco', 450, 398, espelhar=True)
placa_armadura(d, 392, 282, dir=1, tam=84, escala=1.3)
rachadura(d, 330, 410, tam=80)
poeira(d, 300, 400, forca=1)
hud(im, d, 'rodolpho', 'BATUTA', 0.95, 'alex', 'ALEX', 0.90)
d.text((320, 96), 'ARMADURA!', font=fonte(32),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'PLACA ABSORVE SEM INTERROMPER',
      '1/4 DO DANO, A ONDA SAI MESMO ASSIM')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '315-armadura-batuta-letterbox-720.png')
print('renders 313-315 ok')
