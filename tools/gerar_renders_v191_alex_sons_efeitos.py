#!/usr/bin/env python3
"""Renders-espelho 343-345 (R36S v1.91.0 SONS E
EFEITOS DO ALEX, fecha o 4o da ordem
um-personagem-por-vez).
343: tira do sistema -- whiff seco do soco/
     chute, Some Pelas Costas, provocacao,
     entrada e MAX dele, com a onda do corte
     seco azul/branco sintetizado.
344: Some Pelas Costas conectando pelas
     costas do Nuscas: sumico/volta azuis,
     trilha seca e cortes.
345: guarda azul defendendo o corte em
     letterbox 720x720 sem esticar.
Efeitos espelham as formulas do FX_CORTE do
jogo; sprites reais aprovados (bandana azul,
poser, magrinho; pendencia de arte do desenho
atual nao redesenhada); espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import math
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.91.0"')
exec(helpers)

ACOR = [(37, 99, 235), (96, 165, 250), (255, 255, 255)]


def corte(d, x, y, tam=10, dir=1, escala=1.0):
    """Espelho do corte (FX_CORTE cor 0)."""
    comp = tam * 1.35 * escala
    larg = tam * 0.34 * escala
    d.polygon([(x + dir * comp, y),
               (x - dir * comp * 0.4, y - larg),
               (x - dir * comp * 0.4, y + larg)],
              fill=ACOR[0] + (255,))
    d.line([(x - dir * comp * 0.3, y),
            (x + dir * comp * 0.85, y)],
           fill=ACOR[2] + (255,), width=2)


def cortes(d, x, y, dir=1, forca=1, escala=1.0):
    """Espelho do fxCortesAlex (posicoes fixas)."""
    n = 4 + forca * 2
    for i in range(n):
        lado = 1 if i % 2 else -1
        corte(d, x + lado * (6 + i * 7) * escala,
              y - ((i % 3) - 1) * 16 * escala,
              tam=8 + forca * 2, dir=dir, escala=escala)


def trilha(d, x, y, chute=False, tam=54, dir=1, u=0.5,
           escala=1.0):
    """Espelho da trilha seca (FX_CORTE cor 1)."""
    comp = tam * (0.7 + 0.4 * u) * escala
    alt = tam * 0.8 * escala
    for k, cor in enumerate(ACOR):
        pts = []
        for seg in range(11):
            t = seg / 10.0
            xx = x + dir * comp * (t * 2 - 1) * 0.6
            yy = y + (1 if chute else -1) * alt * (0.5 - t) * escala
            yy += k * 4 * escala
            yy -= math.sin(t * math.pi) * 6 * escala
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((4 - k) * escala)))


def some(d, x, y, volta=True, escala=1.0):
    """Espelho do sumico/volta (FX_CORTE cor 2)."""
    abre = 12 * escala if volta else 4 * escala
    for k in (-1, 1):
        d.line([(x + k * (10 * escala + abre), y - 52 * escala),
                (x - k * (10 * escala + abre), y + 52 * escala)],
               fill=ACOR[0] + (255,),
               width=max(1, round(4 * escala)))
        d.line([(x + k * (4 * escala + abre), y - 44 * escala),
                (x - k * (4 * escala + abre), y + 44 * escala)],
               fill=ACOR[1] + (255,),
               width=max(1, round(2 * escala)))
    d.line([(x, y - 58 * escala), (x, y + 58 * escala)],
           fill=ACOR[2] + (255,), width=max(1, round(2 * escala)))


def guarda(d, x, y, dir=1, tam=52, u=0.3, escala=1.0):
    """Espelho da guarda azul (FX_CORTE cor 3)."""
    for k, cor in enumerate(ACOR):
        pts = []
        for seg in range(9):
            t = seg / 8.0
            xx = x + dir * (-8 + k * 9 + 12 * math.sin(t * math.pi)
                            * (1 - u * 0.4)) * escala
            yy = y - tam * escala / 2 + tam * escala * t
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((3 - k) * escala)))


def onda_corte(d, x, y, w):
    """Corte seco (2637->880 + fio 1318->1975) como onda."""
    for f0, f1, amp, cor in ((2637, 880, 10, ACOR[0]),
                             (1318, 1975, 7, ACOR[1]),
                             (1975, 988, 5, ACOR[2])):
        pts = []
        fase = 0.0
        for i in range(w):
            t = i / w
            fase += (f0 + (f1 - f0) * t) / 22050.0 * 30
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


# 343 tira: sons/efeitos do Alex
im, d = fundo()
d.text((320, 64), 'ALEX: SONS E EFEITOS DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
itens = [('soco', 'soco', 'WHIFF SECO'),
         ('chute', 'chute', 'CHUTE SECO'),
         ('especial2', 'some', 'SOME PELAS COSTAS'),
         ('taunt', 'corte', 'PROVOCA'),
         ('vitoria2', 'corte', 'ENTRADA'),
         ('taunt2', 'corte', 'MAX DELE')]
for col, (pose, efeito, nome) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(60, 100, 190, 255), width=1)
    poe(im, 'alex', pose, cx, chao, altura=110)
    if efeito == 'soco':
        trilha(d, cx + 24, chao - 76, escala=0.62)
    elif efeito == 'chute':
        trilha(d, cx + 24, chao - 58, chute=True, escala=0.62)
    elif efeito == 'some':
        some(d, cx + 26, chao - 66, volta=True, escala=0.62)
        cortes(d, cx + 26, chao - 66, forca=0, escala=0.62)
    else:
        cortes(d, cx, chao - 56, forca=0, escala=0.62)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(60, 100, 190, 255))
    onda_corte(d, cx - 34, chao + 30, 68)
    d.text((cx, chao + 54), nome,
           font=fonte(8 if len(nome) > 12 else 9),
           fill=BRANCO, anchor='ma')
placa(d, 'CORTE SECO AZUL/BRANCO SINTETIZADO',
      'SEM VOZ IMITADA, SOME X VOLTA X TOTAL DISTINTOS')
salva(im, '343-sons-efeitos-alex.png')

# 344 Some Pelas Costas conectando pelas costas do Nuscas
im, d = fundo()
poe(im, 'nuscas', 'hit', 330, 398, espelhar=True)
poe(im, 'alex', 'especial2', 480, 398, espelhar=True)
some(d, 180, 288, volta=False)
some(d, 470, 288, volta=True)
trilha(d, 420, 292, chute=True, tam=64, dir=-1)
cortes(d, 392, 288, dir=-1, forca=1)
hud(im, d, 'alex', 'ALEX', 0.92, 'nuscas', 'NUSCAS', 0.82)
d.text((320, 96), 'SOME PELAS COSTAS!', font=fonte(32),
       fill=(96, 165, 250), anchor='ma')
placa(d, 'SUMICO/VOLTA AZUIS + TRILHA SECA',
      'SEM FUMACA ROXA, DANO DE SEMPRE')
salva(im, '344-some-costas-alex-nuscas.png')

# 345 letterbox: guarda azul defendendo o corte
im, d = fundo()
poe(im, 'alex', 'chute', 270, 398)
poe(im, 'nuscas', 'bloquear', 450, 398, espelhar=True)
guarda(d, 398, 282, dir=1, tam=72, escala=1.3)
cortes(d, 380, 262, forca=0, escala=0.9)
hud(im, d, 'alex', 'ALEX', 0.95, 'nuscas', 'NUSCAS', 0.90)
d.text((320, 96), 'DEFENDEU O CORTE!', font=fonte(32),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'GUARDA AZUL NA DEFESA',
      'CHIP DE SEMPRE, SOM PROPRIO DELE')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '345-guarda-azul-alex-letterbox-720.png')
print('renders 343-345 ok')
