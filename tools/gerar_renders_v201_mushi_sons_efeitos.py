#!/usr/bin/env python3
"""Renders-espelho 373-375 (R36S v2.01.0 SONS E
EFEITOS DO MUSHI, fecha o 6o e ultimo da ordem
um-personagem-por-vez).
373: tira do sistema -- whiff de pano do
     soco/chute, Agarrao de Judo, Judo Que
     Joga Longe, provocacao e MAX dele, com
     a grade pegada/baque sintetizada.
374: Judo Que Joga Longe conectando no
     Darkness: pegadas vermelho/branco e
     baque de tatame.
375: guarda de pegada defendendo o chute do
     Piu em letterbox 720x720 sem esticar.
Efeitos espelham as formulas do FX_TATAME do
jogo; sprites reais aprovados (camiseta
vermelha, sem avental, poses limpas sem raio
azul/roxo); espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import math
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.01.0"')
exec(helpers)

TC = [(220, 38, 38), (255, 255, 255), (185, 28, 28)]


def pegada(d, x, y, r, escala=1.0):
    """Espelho da pegada voando (FX_TATAME cor 0)."""
    for k, cor in ((-1, TC[0]), (1, TC[1])):
        pts = []
        for seg in range(9):
            a = seg * 0.4
            rr = r * escala
            pts.append((x + math.cos(a) * rr,
                        y + k * math.sin(a) * rr * 0.7))
        d.line(pts, fill=cor + (255,),
               width=max(1, round(3 * escala)))


def pegadas(d, x, y, dir=1, forca=1, escala=1.0):
    """Espelho do fxPegadasMushi (posicoes fixas)."""
    n = 4 + forca * 2
    for i in range(n):
        lado = 1 if i % 2 else -1
        pegada(d, x + lado * (6 + i * 7) * escala,
               y - ((i % 3) - 1) * 16 * escala,
               r=(10 + forca * 2) * 0.85, escala=escala)


def trilha(d, x, y, chute=False, tam=54, dir=1, u=0.5,
           escala=1.0):
    """Espelho da trilha de pegada (FX_TATAME cor 1)."""
    comp = tam * (0.7 + 0.4 * u) * escala
    alt = tam * 0.8 * escala
    for k, cor in enumerate(TC):
        pts = []
        for seg in range(11):
            t = seg / 10.0
            xx = x + dir * comp * (t * 2 - 1) * 0.6
            yy = y + (1 if chute else -1) * alt * (0.5 - t) * escala
            yy += k * 4 * escala
            yy -= math.sin(t * 3.14159) * 7 * escala
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((4 - k) * escala)))


def baque_chao(d, x, y, forca=1, escala=1.0, u=0.5):
    """Espelho do baque de tatame (FX_TATAME cor 2)."""
    r = (32 + forca * 13) * (0.5 + u * 1.5) * escala
    pts = []
    for seg in range(25):
        a = seg * 6.28318 / 24
        pts.append((x + math.cos(a) * r,
                    y + math.sin(a) * r * 0.28))
    d.line(pts, fill=TC[0] + (255,),
           width=max(1, round(3 * escala)))
    d.line([(x - r * 0.8, y + 3 * escala),
            (x + r * 0.8, y + 3 * escala)],
           fill=TC[1] + (255,), width=max(1, round(2 * escala)))
    d.line([(x - r * 0.5, y - 3 * escala),
            (x + r * 0.5, y - 3 * escala)],
           fill=TC[1] + (255,), width=max(1, round(2 * escala)))


def guarda(d, x, y, dir=1, tam=54, escala=1.0):
    """Espelho da guarda de pegada (FX_TATAME cor 3)."""
    for k, cor in enumerate(TC):
        r = (tam / 2.0) * (0.55 + k * 0.22) * escala
        cx = x + dir * (-6 + k * 9) * escala
        pts = []
        for seg in range(19):
            a = seg * 6.28318 / 18
            pts.append((cx + math.cos(a) * r * 0.55,
                        y + math.sin(a) * r))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((3 - k) * escala)))


def grade_pegada(d, x, y, w):
    """Grade dele: pegada de pano (0/70ms) e
    baques de tatame (90/240/390ms) em sequencia."""
    for atraso, cor, alt in ((0, TC[0], 8), (70, TC[1], 7),
                             (90, TC[0], 13), (240, TC[0], 11),
                             (390, TC[0], 13)):
        px = x + atraso / 460.0 * w
        d.line([(px, y - alt), (px, y + alt)],
               fill=cor + (255,), width=3)
    d.line([(x, y), (x + w, y)], fill=(150, 120, 130, 255),
           width=1)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 373 tira: sons/efeitos do Mushi
im, d = fundo()
d.text((320, 64), 'MUSHI: SONS E EFEITOS DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
itens = [('soco', 'soco', 'WHIFF DE PANO'),
         ('chute', 'chute', 'CHUTE PLANTADO'),
         ('bloquear', 'agarrao', 'AGARRAO DE JUDO'),
         ('bloquear2', 'super', 'JUDO JOGA LONGE'),
         ('taunt2', 'provoca', 'PROVOCA DELE'),
         ('taunt', 'max', 'MAX DELE')]
for col, (pose, efeito, nome) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(170, 50, 50, 255), width=1)
    poe(im, 'mushi', pose, cx, chao, altura=110)
    if efeito == 'soco':
        trilha(d, cx + 24, chao - 76, escala=0.62)
    elif efeito == 'chute':
        trilha(d, cx + 24, chao - 58, chute=True, escala=0.62)
    elif efeito == 'agarrao':
        pegadas(d, cx + 24, chao - 66, forca=1, escala=0.62)
        baque_chao(d, cx, chao - 2, forca=1, escala=0.62)
    elif efeito == 'super':
        pegadas(d, cx + 24, chao - 66, forca=2, escala=0.62)
        baque_chao(d, cx, chao - 2, forca=2, escala=0.62)
    elif efeito == 'provoca':
        pegadas(d, cx, chao - 92, forca=0, escala=0.62)
    else:
        baque_chao(d, cx, chao - 2, forca=1, escala=0.62)
        pegadas(d, cx, chao - 56, forca=1, escala=0.62)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(170, 50, 50, 255))
    grade_pegada(d, cx - 34, chao + 30, 68)
    d.text((cx, chao + 54), nome,
           font=fonte(8 if len(nome) > 12 else 9),
           fill=BRANCO, anchor='ma')
placa(d, 'BAQUE DE TATAME + PEGADA DE PANO',
      'SEM SAMPLE, SEM VOZ IMITADA, SEM RAIO')
salva(im, '373-sons-efeitos-mushi.png')

# 374 Judo Que Joga Longe conectando no Darkness
im, d = fundo()
poe(im, 'mushi', 'bloquear', 270, 398)
poe(im, 'guigo', 'hit2', 450, 398, espelhar=True)
trilha(d, 350, 292, chute=True, tam=64)
pegadas(d, 408, 288, forca=2)
baque_chao(d, 450, 396, forca=2)
hud(im, d, 'mushi', 'MUSHI', 0.92, 'guigo', 'DARKNESS', 0.80)
d.text((320, 96), 'JUDO QUE JOGA LONGE!', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'PEGADAS VERMELHO/BRANCO NO TATAME',
      'SEM RAIO AZUL/ROXO, DANO DE SEMPRE')
salva(im, '374-judo-final-mushi-darkness.png')

# 375 letterbox: guarda de pegada defendendo o chute
im, d = fundo()
poe(im, 'piu', 'chute', 270, 398)
poe(im, 'mushi', 'bloquear', 450, 398, espelhar=True)
guarda(d, 398, 282, dir=-1, tam=72, escala=1.3)
pegadas(d, 380, 262, dir=-1, forca=0, escala=0.9)
hud(im, d, 'piu', 'PIU', 0.95, 'mushi', 'MUSHI', 0.90)
d.text((320, 96), 'DEFENDEU NA PEGADA!', font=fonte(30),
       fill=(255, 170, 160), anchor='ma')
placa(d, 'GUARDA DE PEGADA NA DEFESA',
      'CHIP DE SEMPRE, PANO SEGURANDO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '375-guarda-pegada-mushi-letterbox-720.png')
print('renders 373-375 ok')
