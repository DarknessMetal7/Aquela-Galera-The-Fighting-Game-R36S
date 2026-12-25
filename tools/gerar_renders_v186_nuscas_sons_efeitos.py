#!/usr/bin/env python3
"""Renders-espelho 328-330 (R36S v1.86.0 SONS E
EFEITOS DO NUSCAS, fecha o 3o da ordem
um-personagem-por-vez).
328: tira do sistema -- whiff leve do soco/
     chute, Giro Samambaia, provocacao,
     entrada e MAX dele, com a onda do vento/
     folha sintetizado.
329: Giro Samambaia conectando no Alex:
     trilha leve e folhas de samambaia.
330: guarda de folhas defendendo o giro em
     letterbox 720x720 sem esticar.
Efeitos espelham as formulas do FX_FOLHA do
jogo; sprites reais aprovados (sem pose
especial: nada de holograma/janela);
espelho, nao captura. Guardados, nao mostrar
ainda (regra 3 imagens/3h)."""
import math
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.86.0"')
exec(helpers)

FCOR = [(22, 163, 74), (74, 222, 128), (187, 247, 208)]


def folha(d, x, y, tam=10, ang=0.6, escala=1.0):
    """Espelho da folha (FX_FOLHA cor 0)."""
    ux, uy = math.cos(ang), math.sin(ang)
    comp = tam * 1.25 * escala
    larg = tam * 0.42 * escala
    d.polygon([(x + ux * comp, y + uy * comp),
               (x - uy * larg - ux * comp * 0.35,
                y + ux * larg - uy * comp * 0.35),
               (x + uy * larg - ux * comp * 0.35,
                y - ux * larg - uy * comp * 0.35)],
              fill=FCOR[0] + (255,))
    d.line([(x - ux * comp * 0.3, y - uy * comp * 0.3),
            (x + ux * comp * 0.85, y + uy * comp * 0.85)],
           fill=FCOR[2] + (255,), width=2)


def folhas(d, x, y, dir=1, forca=1, escala=1.0):
    """Espelho do fxFolhasNuscas (posicoes fixas)."""
    n = 4 + forca * 2
    for i in range(n):
        lado = 1 if i % 2 else -1
        folha(d, x + lado * (6 + i * 7) * escala,
              y - ((i % 3) - 1) * 16 * escala,
              tam=8 + forca * 2, ang=0.5 + i * 0.9,
              escala=escala)


def trilha(d, x, y, chute=False, tam=54, dir=1, u=0.5,
           escala=1.0):
    """Espelho da trilha leve (FX_FOLHA cor 1)."""
    comp = tam * (0.7 + 0.4 * u) * escala
    alt = tam * 0.8 * escala
    for k, cor in enumerate(FCOR):
        pts = []
        for seg in range(11):
            t = seg / 10.0
            xx = x + dir * comp * (t * 2 - 1) * 0.6
            yy = y + (1 if chute else -1) * alt * (0.5 - t) * escala
            yy += k * 4 * escala
            yy -= math.sin(t * math.pi) * 10 * escala
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((4 - k) * escala)))


def guarda(d, x, y, dir=1, tam=52, u=0.3, escala=1.0):
    """Espelho da guarda de folhas (FX_FOLHA cor 3)."""
    for k, cor in enumerate(FCOR):
        pts = []
        for seg in range(9):
            t = seg / 8.0
            xx = x + dir * (-8 + k * 9 + 12 * math.sin(t * math.pi)
                            * (1 - u * 0.4)) * escala
            yy = y - tam * escala / 2 + tam * escala * t
            pts.append((xx, yy))
        d.line(pts, fill=cor + (255,),
               width=max(1, round((3 - k) * escala)))


def vento_chao(d, x, y, forca=1, escala=1.0):
    """Espelho do fxVentoChaoNuscas (FX_FOLHA cor 2)."""
    n = 5 + forca * 2
    for i in range(n):
        lado = 1 if i % 2 else -1
        cx = x + lado * (12 + i * 10) * escala
        cy = y - (4 + (i % 3) * 5) * escala
        tam = (7 + forca * 2) * escala
        d.polygon([(cx + lado * tam, cy),
                   (cx - lado * tam * 0.5, cy - tam * 0.45),
                   (cx - lado * tam * 0.5, cy + tam * 0.3)],
                  fill=FCOR[1] + (210,))


def onda_folha(d, x, y, w):
    """Vento/folha (587->1174 + assobio) como onda."""
    for f0, f1, amp, cor in ((587, 1174, 10, FCOR[0]),
                             (880, 1760, 7, FCOR[1]),
                             (1174, 587, 5, FCOR[2])):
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


# 328 tira: sons/efeitos do Nuscas
im, d = fundo()
d.text((320, 64), 'NUSCAS: SONS E EFEITOS DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
itens = [('soco', 'soco', 'WHIFF LEVE'),
         ('chute', 'chute', 'CHUTE LEVE'),
         ('chute2', 'giro', 'GIRO SAMAMBAIA'),
         ('taunt', 'vento', 'PROVOCA'),
         ('vitoria2', 'vento', 'ENTRADA'),
         ('taunt2', 'vento', 'MAX DELE')]
for col, (pose, efeito, nome) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(70, 140, 80, 255), width=1)
    poe(im, 'nuscas', pose, cx, chao, altura=110)
    if efeito == 'soco':
        trilha(d, cx + 24, chao - 76, escala=0.62)
    elif efeito == 'chute':
        trilha(d, cx + 24, chao - 58, chute=True, escala=0.62)
    elif efeito == 'giro':
        trilha(d, cx + 24, chao - 62, chute=True, escala=0.62)
        folhas(d, cx + 26, chao - 66, forca=1, escala=0.62)
    else:
        vento_chao(d, cx, chao + 4, forca=1, escala=0.62)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(70, 140, 80, 255))
    onda_folha(d, cx - 34, chao + 30, 68)
    d.text((cx, chao + 54), nome, font=fonte(9),
           fill=BRANCO, anchor='ma')
placa(d, 'VENTO/FOLHA/GIRO SINTETIZADO',
      'SEM VOZ IMITADA, GIRO X TOTAL DISTINTOS')
salva(im, '328-sons-efeitos-nuscas.png')

# 329 Giro Samambaia conectando no Alex
im, d = fundo()
poe(im, 'alex', 'hit', 470, 398, espelhar=True)
poe(im, 'nuscas', 'chute2', 240, 398)
trilha(d, 352, 292, chute=True, tam=64)
folhas(d, 412, 288, forca=1)
vento_chao(d, 300, 398, forca=1)
hud(im, d, 'nuscas', 'NUSCAS', 0.92, 'alex', 'ALEX', 0.82)
d.text((320, 96), 'GIRO SAMAMBAIA!', font=fonte(32),
       fill=(74, 222, 128), anchor='ma')
placa(d, 'TRILHA LEVE + FOLHAS DE SAMAMBAIA',
      '2 ACERTOS, REARME COM VENTO, DANO DE SEMPRE')
salva(im, '329-giro-nuscas-alex.png')

# 330 letterbox: guarda de folhas defendendo o giro
im, d = fundo()
poe(im, 'nuscas', 'chute', 270, 398)
poe(im, 'alex', 'bloquear', 450, 398, espelhar=True)
guarda(d, 398, 282, dir=1, tam=72, escala=1.3)
folhas(d, 380, 262, forca=0, escala=0.9)
hud(im, d, 'nuscas', 'NUSCAS', 0.95, 'alex', 'ALEX', 0.90)
d.text((320, 96), 'DEFENDEU O GIRO!', font=fonte(32),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'GUARDA DE FOLHAS NA DEFESA',
      'CHIP DE SEMPRE, SOM PROPRIO DELE')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '330-guarda-folhas-nuscas-letterbox-720.png')
print('renders 328-330 ok')
