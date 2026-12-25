#!/usr/bin/env python3
"""Renders-espelho 358-360 (R36S v1.96.0 SONS E
EFEITOS DO PIU, fecha o 5o da ordem
um-personagem-por-vez).
358: tira do sistema -- whiff esforcado do
     soco/chute, Soco no Beat fraco e aceso,
     provocacao com quack no fecho e MAX dele,
     com a grade do beat sintetizado.
359: Beat Final da Turma conectando no
     Darkness: aneis bounce azul/branco com
     acento amarelo e trilha dele.
360: guarda bounce defendendo o chute do
     Alex em letterbox 720x720 sem esticar.
Efeitos espelham as formulas do FX_BOUNCE do
jogo; sprites reais aprovados (azul detalhado,
rap/bobo/preguicoso, nao e roqueiro, magrinho,
poses limpas sem nota/teclado, microfone do
taunt intocado); espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import math
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.96.0"')
exec(helpers)

BC = [(56, 189, 248), (255, 255, 255), (250, 204, 21)]


def anel(d, x, y, r, escala=1.0, achatado=0.82):
    """Espelho do anel bounce (FX_BOUNCE cor 0)."""
    pts = []
    for seg in range(17):
        a = seg * 6.28318 / 16
        pts.append((x + math.cos(a) * r * escala,
                    y + math.sin(a) * r * achatado * escala))
    d.line(pts, fill=BC[0] + (255,),
           width=max(1, round(3 * escala)))
    d.rectangle([x - 2, y - 2, x + 2, y + 2],
                fill=BC[1] + (255,))
    ax, ay = x + r * 0.72 * escala, y - r * 0.6 * escala
    d.rectangle([ax - 2, ay - 2, ax + 2, ay + 2],
                fill=BC[2] + (255,))


def bounces(d, x, y, dir=1, forca=1, escala=1.0):
    """Espelho do fxBouncePiu (posicoes fixas)."""
    n = 4 + forca * 2
    for i in range(n):
        lado = 1 if i % 2 else -1
        anel(d, x + lado * (6 + i * 7) * escala,
             y - ((i % 3) - 1) * 16 * escala,
             r=(9 + forca * 2) * 1.25, escala=escala)


def trilha(d, x, y, chute=False, tam=54, dir=1, u=0.5,
           escala=1.0):
    """Espelho da trilha bounce (FX_BOUNCE cor 1)."""
    comp = tam * (0.7 + 0.4 * u) * escala
    alt = tam * 0.8 * escala
    for k, cor in enumerate(BC):
        pts = []
        for seg in range(11):
            t = seg / 10.0
            xx = x + dir * comp * (t * 2 - 1) * 0.6
            yy = y + (1 if chute else -1) * alt * (0.5 - t) * escala
            yy += k * 4 * escala
            yy -= abs(math.sin(t * 6.28318)) * 9 * escala
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((4 - k) * escala)))


def anel_chao(d, x, y, forca=1, escala=1.0, u=0.5):
    """Espelho do anel no chao (FX_BOUNCE cor 2)."""
    r = (30 + forca * 12) * (0.5 + u * 1.5) * escala
    pts = []
    for seg in range(25):
        a = seg * 6.28318 / 24
        pts.append((x + math.cos(a) * r,
                    y + math.sin(a) * r * 0.28))
    d.line(pts, fill=BC[0] + (255,),
           width=max(1, round(3 * escala)))
    for sx in (x + r, x - r):
        d.rectangle([sx - 2, y - 2, sx + 3, y + 2],
                    fill=BC[2] + (255,))


def guarda(d, x, y, dir=1, tam=52, u=0.3, escala=1.0):
    """Espelho da guarda bounce (FX_BOUNCE cor 3)."""
    quique = (u if u < 0.5 else 1 - u) * 10 * escala
    for k, cor in enumerate(BC):
        r = (tam / 2.0) * (0.55 + k * 0.22) * escala
        cx = x + dir * (-6 + k * 9) * escala
        pts = []
        for seg in range(19):
            a = seg * 6.28318 / 18
            pts.append((cx + math.cos(a) * r * 0.55,
                        y - quique + math.sin(a) * r))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((3 - k) * escala)))


def grade_beat(d, x, y, w):
    """Grade do beat dele: bumbo/caixa/chimbal
    em sequencia (atrasos de 60ms) + quack."""
    # bumbo 0/240, caixa 120/360, chimbal 60/180/300
    for atraso, cor, alt in ((0, BC[0], 12), (60, BC[1], 6),
                             (120, BC[2], 10), (180, BC[1], 6),
                             (240, BC[0], 12), (300, BC[1], 7),
                             (360, BC[2], 10)):
        px = x + atraso / 420.0 * w
        d.line([(px, y - alt), (px, y + alt)],
               fill=cor + (255,), width=3)
    d.line([(x, y), (x + w, y)], fill=(120, 130, 160, 255),
           width=1)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 358 tira: sons/efeitos do Piu
im, d = fundo()
d.text((320, 64), 'PIU: SONS E EFEITOS DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
itens = [('soco', 'soco', 'WHIFF ESFORCADO'),
         ('chute', 'chute', 'CHUTE NO BEAT'),
         ('soco25', 'fraco', 'BEAT FRACO'),
         ('soco2', 'aceso', 'BEAT ACESO'),
         ('taunt2', 'quack', 'PROVOCA: QUA!'),
         ('taunt', 'max', 'MAX DELE')]
for col, (pose, efeito, nome) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(40, 110, 170, 255), width=1)
    poe(im, 'piu', pose, cx, chao, altura=110)
    if efeito == 'soco':
        trilha(d, cx + 24, chao - 76, escala=0.62)
    elif efeito == 'chute':
        trilha(d, cx + 24, chao - 58, chute=True, escala=0.62)
    elif efeito == 'fraco':
        bounces(d, cx + 24, chao - 66, forca=0, escala=0.62)
    elif efeito == 'aceso':
        bounces(d, cx + 24, chao - 66, forca=1, escala=0.62)
        trilha(d, cx + 20, chao - 70, chute=True, escala=0.62)
    elif efeito == 'quack':
        bounces(d, cx, chao - 92, forca=0, escala=0.62)
        anel_chao(d, cx, chao - 2, forca=0, escala=0.62)
    else:
        anel_chao(d, cx, chao - 2, forca=1, escala=0.62)
        bounces(d, cx, chao - 56, forca=1, escala=0.62)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(40, 110, 170, 255))
    grade_beat(d, cx - 34, chao + 30, 68)
    d.text((cx, chao + 54), nome,
           font=fonte(8 if len(nome) > 12 else 9),
           fill=BRANCO, anchor='ma')
placa(d, 'BEAT DE RAP SINTETIZADO + QUACK DE PATO',
      'SEM SAMPLE, SEM VOZ IMITADA, SEM NOTA/TECLADO')
salva(im, '358-sons-efeitos-piu.png')

# 359 Beat Final conectando no Darkness
im, d = fundo()
poe(im, 'piu', 'taunt2', 270, 398)
poe(im, 'guigo', 'hit', 450, 398, espelhar=True)
trilha(d, 350, 292, chute=True, tam=64)
bounces(d, 408, 288, forca=2)
anel_chao(d, 270, 396, forca=1)
hud(im, d, 'piu', 'PIU', 0.92, 'guigo', 'DARKNESS', 0.80)
d.text((320, 96), 'BEAT FINAL DA TURMA!', font=fonte(30),
       fill=(56, 189, 248), anchor='ma')
placa(d, 'ANEIS BOUNCE AZUL/BRANCO/AMARELO',
      'SEM NOTA, SEM CHAMA, SEM ROXO, DANO DE SEMPRE')
salva(im, '359-beat-final-piu-darkness.png')

# 360 letterbox: guarda bounce defendendo o chute
im, d = fundo()
poe(im, 'alex', 'chute', 270, 398)
poe(im, 'piu', 'bloquear', 450, 398, espelhar=True)
guarda(d, 398, 282, dir=-1, tam=72, escala=1.3)
bounces(d, 380, 262, dir=-1, forca=0, escala=0.9)
hud(im, d, 'alex', 'ALEX', 0.95, 'piu', 'PIU', 0.90)
d.text((320, 96), 'DEFENDEU NO BOUNCE!', font=fonte(30),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'GUARDA BOUNCE NA DEFESA',
      'CHIP DE SEMPRE, CAIXA ABAFADA DELE')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '360-guarda-bounce-piu-letterbox-720.png')
print('renders 358-360 ok')
