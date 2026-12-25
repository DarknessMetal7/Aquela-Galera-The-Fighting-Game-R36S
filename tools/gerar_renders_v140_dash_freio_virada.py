#!/usr/bin/env python3
"""Renders-espelho 190-192 (R36S v1.40.0, quadro a quadro 7).

Espelho dos sprites reais nas sequencias novas de
dash/freio/virada/giro; nao e captura do R36S.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.40.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F2 = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)


def fonte(s, negrito=True):
    return ImageFont.truetype(F if negrito else F2, s)


def base(titulo, sub, w=1280, h=720):
    im = Image.new('RGBA', (w, h), (22, 16, 36, 255))
    d = ImageDraw.Draw(im)
    chao = h - 120
    d.rectangle([0, chao, w, h], fill=(38, 30, 54, 255))
    d.line([(0, chao), (w, chao)], fill=ROXO, width=3)
    d.text((40, 28), titulo, font=fonte(34 if w > 900 else 27), fill=BRANCO)
    d.text((40, 74), sub, font=fonte(20 if w > 900 else 17, False),
           fill=(200, 190, 230))
    d.text((40, h - 46), 'ESPELHO (não é captura do R36S)',
           font=fonte(19), fill=AMARELO)
    return im, d, chao


def sprite(pers, pose, altura, espelhar=False):
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    w = max(1, int(altura * im.width / im.height))
    im = im.resize((w, altura), Image.LANCZOS)
    return ImageOps.mirror(im) if espelhar else im


def colar(im, sp, cx, chao):
    im.alpha_composite(sp, (int(cx - sp.width / 2), chao - sp.height))


# alturas de exibicao do jogo (POSE_ALT)
ALT = {'correr': 198, 'correr15': 198, 'correr2': 208,
       'correr25': 208, 'correr3': 208, 'andar': 212,
       'andar15': 212, 'andar2': 212, 'andar25': 212,
       'andar3': 212, 'idle25': 216, 'idle2': 216,
       'chute': 206, 'chute15': 210, 'chute2': 210,
       'chute25': 210, 'bloquear15': 200, 'bloquear25': 200,
       'bloquear2': 210}


def fileira(im, d, seq, ychao, rotulo, pers='guigo', esc=1.0):
    d.text((40, ychao - int(232 * esc)), rotulo,
           font=fonte(20), fill=AMARELO)
    passo = 1220 // len(seq)
    margem = (1280 - passo * (len(seq) - 1)) // 2
    for i, (pose, ticks) in enumerate(seq):
        cx = margem + i * passo
        colar(im, sprite(pers, pose, int(ALT[pose] * esc)), cx, ychao)
        d.text((cx, ychao + 6), f'{pose} {ticks}f',
               font=fonte(13), fill=BRANCO, anchor='ma')


# 190: dash pra tras 9 tempos/13f + freio 7 tempos/12f
im, d, chao = base('DASH 9 tempos · FREIO 7 tempos (R36S v1.40.0)',
                   'Dash nos mesmos 13f com correr15/25 · skid do '
                   'freio em 12f enquanto a velocidade decai')
DASH = [('correr', 2), ('correr15', 1), ('correr2', 2),
        ('correr25', 1), ('correr3', 2), ('correr25', 1),
        ('correr2', 2), ('correr15', 1), ('andar3', 1)]
FREIO = [('andar3', 3), ('andar25', 2), ('andar2', 2),
         ('andar15', 2), ('andar', 1), ('idle25', 1), ('idle2', 1)]
fileira(im, d, DASH, 355, 'DASH PRA TRÁS')
fileira(im, d, FREIO, 635, 'FREIO (parar de correr)')
im.convert('RGB').save(OUT / '190-dash-9-freio-7-tempos.png')

# 191: virar 5 tempos/9f + giro do Nuscas 4 poses
im, d, chao = base('VIRAR 5 tempos · GIRO DO NUSCAS (R36S v1.40.0)',
                   'Virada com fantasma do lado antigo em 5 degraus · '
                   'giro alterna chute/25/2/15, 1º ativo seco')
VIRA = [('andar2', 2), ('andar25', 2), ('andar15', 2),
        ('idle25', 2), ('idle2', 1)]
GIRO = [('chute', 3), ('chute25', 3), ('chute2', 3), ('chute15', 3)]
fileira(im, d, VIRA, 355, 'VIRAR DE LADO')
fileira(im, d, GIRO, 635, 'GIRO SAMAMBAIA (especial, por ciclo)',
        pers='nuscas')
im.convert('RGB').save(OUT / '191-virar-5-giro-nuscas.png')

# 192: luta em letterbox 720x720 (dash x guarda)
im, d, chao = base('DASH x GUARDA — letterbox 720×720',
                   'Darkness no correr3 do dash, Alex entrando na '
                   'guarda no bloquear25', w=720, h=720)
for x0, frac, nome in ((30, 0.82, 'DARKNESS'), (400, 0.64, 'ALEX')):
    d.rectangle([x0, 118, x0 + 290, 136], fill=(60, 20, 30))
    d.rectangle([x0, 118, x0 + 290 * frac, 136], fill=(74, 222, 128))
    d.text((x0, 142), nome, font=fonte(18), fill=BRANCO)
colar(im, sprite('guigo', 'correr3', int(ALT['correr3'] * 2.0)),
      205, chao)
colar(im, sprite('alex', 'bloquear25', int(ALT['bloquear25'] * 2.0),
                 espelhar=True), 525, chao)
im.convert('RGB').save(OUT / '192-dash-guarda-luta-letterbox-720.png')
print('renders 190-192 gerados')
