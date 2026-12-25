#!/usr/bin/env python3
"""Renders-espelho 307-309 (R36S v1.79.0 CLIPS DO
BATUTA 4: REACAO E GESTO DELE -- APANHAR/
BLOQUEAR/TONTO/TAUNT/VITORIA/MAX, continua o
2o da ordem um-personagem-por-vez; Punho/Onda
v1.76.0, normais/entrada v1.77.0, locomocao
v1.78.0).
307: tira de filme do sistema: apanhar fundo e
     voltando cruzado, bloquear em pe/baixo,
     aereo tombando, tonto, taunt, MAX, vitoria
     e apanhar baixo, transformacao de cada
     subquadro lida do main.c.
308: Batuta segurando na guarda baixa
     (CLIP_BLOQUEAR_BAIXO_BATUTA subquadro 0,
     dx -5,5, rot -3,91) diante da rasteira do Alex.
309: Batuta explodindo no MAX
     (CLIP_MAX_BATUTA subquadro 10, stretch 1,028,
     rot -3,78) diante do Alex, em letterbox
     720x720 sem esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.79.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE': 'idle', 'POSE_IDLE15': 'idle15',
       'POSE_IDLE2': 'idle2', 'POSE_IDLE25': 'idle25',
       'POSE_IDLE3': 'idle3', 'POSE_HIT': 'hit',
       'POSE_HIT2': 'hit2', 'POSE_HIT15': 'hit15',
       'POSE_HIT25': 'hit25', 'POSE_BLOQ': 'bloquear',
       'POSE_BLOQ2': 'bloquear2',
       'POSE_BLOQ15': 'bloquear15',
       'POSE_BLOQ25': 'bloquear25',
       'POSE_AGACH': 'agachar', 'POSE_AGACH2': 'agachar2',
       'POSE_AGACH15': 'agachar15',
       'POSE_AGACH25': 'agachar25', 'POSE_CAIR2': 'cair2',
       'POSE_PULAR2': 'pular2', 'POSE_TAUNT': 'taunt',
       'POSE_TAUNT2': 'taunt2', 'POSE_TAUNT15': 'taunt15',
       'POSE_TAUNT25': 'taunt25',
       'POSE_VITORIA': 'vitoria',
       'POSE_VITORIA2': 'vitoria2',
       'POSE_VITORIA15': 'vitoria15',
       'POSE_VITORIA25': 'vitoria25'}
ALT = {'idle': 216, 'idle15': 216, 'idle2': 216,
       'idle25': 216, 'idle3': 216, 'hit': 208,
       'hit2': 212, 'hit15': 212, 'hit25': 212,
       'bloquear': 200, 'bloquear2': 210,
       'bloquear15': 200, 'bloquear25': 200,
       'agachar': 132, 'agachar2': 142,
       'agachar15': 132, 'agachar25': 142,
       'cair2': 154, 'pular2': 194, 'taunt': 208,
       'taunt2': 214, 'taunt15': 208, 'taunt25': 214,
       'vitoria': 222, 'vitoria2': 218,
       'vitoria15': 222, 'vitoria25': 218, 'chute': 206}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\s*\{{(.*?)}};", SRC, re.S)
    clip = []
    for q in re.findall(
            r"\{(POSE_\w+),\s*(-?[\d.]+)f,([\d.]+)f,([\d.]+)f,"
            r"\s*(-?[\d.]+)f,([\d.]+)f,\s*(-?[\d.]+)f\}",
            m.group(1)):
        clip.append((ARQ[q[0]], float(q[1]), float(q[2]),
                     float(q[3]), float(q[4]), float(q[5]),
                     float(q[6])))
    assert len(clip) == n, (nome, len(clip))
    return clip


APANHAR = ler_clip('CLIP_APANHAR_BATUTA', 32)
APANHAR_B = ler_clip('CLIP_APANHAR_BAIXO_BATUTA', 32)
AEREO = ler_clip('CLIP_APANHAR_AEREO_BATUTA', 34)
BLOQ = ler_clip('CLIP_BLOQUEAR_BATUTA', 32)
BLOQ_B = ler_clip('CLIP_BLOQUEAR_BAIXO_BATUTA', 26)
TONTO = ler_clip('CLIP_TONTO_BATUTA', 36)
TAUNT = ler_clip('CLIP_TAUNT_BATUTA', 42)
VITORIA = ler_clip('CLIP_VITORIA_BATUTA', 72)
MAXC = ler_clip('CLIP_MAX_BATUTA', 18)
assert APANHAR[10][4] == -5.28 and APANHAR[31][0] == 'idle3'
assert AEREO[19][4] == -15.54 and BLOQ_B[0][6] == -5.5
assert TAUNT[12][4] == -4.2 and VITORIA[16][4] == -4.19
assert MAXC[10][3] == 1.028 and MAXC[17][0] == 'idle2'


def poe_quadro(im, pers, quadro, cx, chao, escala=1.0,
               espelhar=False, alfa=255, pose_forcada=None):
    pose, dy, escx, escy, rot, ghost, dx = quadro
    if pose_forcada:
        pose = pose_forcada
    alt = round(ALT[pose] * escala * escy)
    sp = sprite(pers, pose, alt, espelhar)
    if escx != 1.0:
        sp = sp.resize((round(sp.width * escx), sp.height),
                       Image.LANCZOS)
    ang = rot * (-1 if espelhar else 1)
    if ang:
        sp = sp.rotate(-ang, resample=Image.BICUBIC,
                       expand=True)
    if alfa < 255:
        a = sp.getchannel('A').point(lambda v: v * alfa // 255)
        sp.putalpha(a)
    sinal = -1 if espelhar else 1
    im.alpha_composite(
        sp, (cx - sp.width // 2 +
             round(sinal * dx * 0.667 * escala),
             chao - alt + round(dy * 0.667 * escala)
             - (sp.height - alt) // 2))


def poe_clip(im, pers, clip, tick, cx, chao, escala=1.0,
             espelhar=False, pose_ant=None):
    alfa = int(clip[tick][5] * 255)
    if alfa > 0 and pose_ant and pose_ant != clip[tick][0]:
        poe_quadro(im, pers, clip[tick], cx, chao, escala,
                   espelhar=espelhar, alfa=alfa,
                   pose_forcada=pose_ant)
    poe_quadro(im, pers, clip[tick], cx, chao, escala,
               espelhar=espelhar)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 307 tira de filme: reacao e gesto do Batuta
im, d = fundo()
d.text((320, 64), 'BATUTA: REACAO E GESTO DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('REACAO', [(APANHAR, 10, 'APANHA'), (APANHAR, 31, 'ASSENTA'),
                (BLOQ, 10, 'BLOQUEIA'), (BLOQ_B, 0, 'GUARDA BAIXA'),
                (AEREO, 19, 'TOMBA'), (TONTO, 20, 'TONTO')]),
    ('GESTO', [(TAUNT, 12, 'TAUNT'), (TAUNT, 41, 'FECHA'),
               (MAXC, 10, 'MAX'), (VITORIA, 16, 'VITORIA'),
               (VITORIA, 71, 'ASSENTA'), (APANHAR_B, 10, 'BAIXO')]),
]
for lin, (rotulo, itens) in enumerate(linhas):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, (clip, tick, nome) in enumerate(itens):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        ant = None if tick == 0 else clip[tick - 1][0]
        poe_clip(im, 'rodolpho', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '324 SUBQUADROS, 9 CLIPS DO BATUTA',
      'MESMAS POSES DE ANTES - SEM SPRITE NOVO')
salva(im, '307-clips-batuta-reacao.png')

# 308 Batuta segurando na guarda baixa x Alex
im, d = fundo()
poe(im, 'alex', 'agachar2', 450, 398, altura=142, espelhar=True)
poe_clip(im, 'rodolpho', BLOQ_B, 0, 225, 398,
         pose_ant='agachar2')
hud(im, d, 'rodolpho', 'BATUTA', 0.88, 'alex', 'ALEX', 0.72)
d.text((320, 96), 'SEGURA, TANK!', font=fonte(30),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'BLOQUEAR BAIXO: DX -5,5, ROT -3,91',
      'MIXUP TROCA DE POSTURA NO MESMO PROGRESSO')
salva(im, '308-clip-bloquear-baixo-batuta-alex.png')

# 309 letterbox: MAX do Batuta diante do Alex
im, d = fundo()
poe(im, 'alex', 'hit2', 450, 398, espelhar=True)
poe_clip(im, 'rodolpho', MAXC, 10, 225, 398,
         pose_ant=MAXC[9][0])
hud(im, d, 'rodolpho', 'BATUTA', 1.0, 'alex', 'ALEX', 0.60)
d.text((320, 96), 'MODO MAX!', font=fonte(32),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'MAX: GESTO DE BARBUDO, STRETCH 1,028',
      'RECOLHE PLANTADO E EXPLODE, CAIXA IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '309-clip-max-batuta-letterbox-720.png')
print('renders 307-309 ok')
