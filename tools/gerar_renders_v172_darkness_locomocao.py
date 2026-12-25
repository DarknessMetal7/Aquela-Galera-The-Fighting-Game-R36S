#!/usr/bin/env python3
"""Renders-espelho 286-288 (R36S v1.72.0 CLIPS DO
DARKNESS 3: LOCOMOCAO DELE -- IDLE/ANDAR/CORRER/
PULO).
286: tira de filme do sistema: idle respirando,
     andar contato/voo, correr contato/voo e o
     pulo subida/apice/descida/pouso,
     transformacao de cada subquadro lida do
     main.c.
287: Darkness no voo da corrida (CLIP_CORRER_DARK
     subquadro 8, dy -4,824, rot +3,8) diante do
     Alex apanhando.
288: Darkness no apice do pulo (CLIP_PULO_DARK
     subquadro 16, rot 0) diante do Alex, em
     letterbox 720x720 sem esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.72.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE': 'idle', 'POSE_IDLE15': 'idle15',
       'POSE_IDLE2': 'idle2', 'POSE_IDLE25': 'idle25',
       'POSE_IDLE3': 'idle3', 'POSE_ANDAR': 'andar',
       'POSE_ANDAR15': 'andar15', 'POSE_ANDAR2': 'andar2',
       'POSE_ANDAR25': 'andar25', 'POSE_ANDAR3': 'andar3',
       'POSE_CORRER': 'correr', 'POSE_CORRER15': 'correr15',
       'POSE_CORRER2': 'correr2', 'POSE_CORRER25': 'correr25',
       'POSE_CORRER3': 'correr3', 'POSE_PULAR': 'pular',
       'POSE_PULAR15': 'pular15', 'POSE_PULAR2': 'pular2',
       'POSE_PULAR25': 'pular25'}
ALT = {'idle': 216, 'idle15': 216, 'idle2': 216,
       'idle25': 216, 'idle3': 216, 'andar': 212,
       'andar15': 212, 'andar2': 212, 'andar25': 212,
       'andar3': 212, 'correr': 198, 'correr15': 208,
       'correr2': 208, 'correr25': 208, 'correr3': 208,
       'pular': 180, 'pular15': 180, 'pular2': 194,
       'pular25': 194, 'hit2': 212}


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


IDLE = ler_clip('CLIP_IDLE_DARK', 72)
ANDAR = ler_clip('CLIP_ANDAR_DARK', 32)
CORRER = ler_clip('CLIP_CORRER_DARK', 32)
PULO = ler_clip('CLIP_PULO_DARK', 33)
assert IDLE[22][0] == 'idle3' and IDLE[22][4] == -1.92
assert ANDAR[0][3] == 0.994 and ANDAR[8][0] == 'andar3'
assert CORRER[0][3] == 0.990 and CORRER[8][1] == -4.824
assert PULO[0][4] == 3.4 and PULO[16][4] == 0.0
assert PULO[32][4] == -3.4 and PULO[32][3] == 0.988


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


# 286 tira de filme: locomocao do Darkness
im, d = fundo()
d.text((320, 64), 'DARKNESS: IDLE, ANDAR, CORRER, PULO',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('CHAO', [(IDLE, 22, 'RESPIRA'), (IDLE, 52, 'EXPIRA'),
              (ANDAR, 0, 'CONTATO'), (ANDAR, 8, 'VOO'),
              (CORRER, 0, 'CONTATO'), (CORRER, 8, 'VOO')]),
    ('PULO', [(PULO, 0, 'SOBE'), (PULO, 8, 'ESTICA'),
              (PULO, 16, 'APICE'), (PULO, 22, 'DESCE'),
              (PULO, 32, 'POUSO'), (IDLE, 0, 'GUARDA')]),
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
        poe_clip(im, 'guigo', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '169 SUBQUADROS, 4 CLIPS DO DARKNESS',
      'MESMAS POSES DE ANTES - SEM SPRITE NOVO')
salva(im, '286-clips-darkness-locomocao.png')

# 287 Darkness no voo da corrida diante do Alex
im, d = fundo()
poe(im, 'alex', 'hit2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', CORRER, 8, 225, 398,
         pose_ant=CORRER[7][0])
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'alex', 'ALEX', 0.60)
d.text((320, 96), 'CORRENDO!', font=fonte(30),
       fill=(192, 132, 252), anchor='ma')
placa(d, 'CORRER: VOO DY -4,8, TRONCO ROT +3,8',
      'PASSADA PELA FASE REAL, PE SEM DESLIZAR')
salva(im, '287-clip-correr-darkness-alex.png')

# 288 letterbox: apice do pulo diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', PULO, 16, 225, 398 - 120,
         pose_ant=PULO[15][0])
hud(im, d, 'guigo', 'DARKNESS', 1.0, 'alex', 'ALEX', 1.0)
d.text((320, 96), 'DARKNESS OF THE MOON', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'PULO: SOBE ROT +3,4, DESCE -3,4',
      '33 SUBQUADROS NAS 11 FAIXAS DO VY, CAIXA IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '288-clip-pulo-darkness-letterbox-720.png')
print('renders 286-288 ok')
