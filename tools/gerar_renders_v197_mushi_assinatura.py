#!/usr/bin/env python3
"""Renders-espelho 361-363 (R36S v1.97.0 CLIPS DO
MUSHI 1: AGARRAO DE JUDO + JUDO QUE JOGA LONGE).

361: tira de filme do sistema: agarrao planta/
     recolhe/pega/projeta/recomprime/guarda,
     chamada do super recolhida, snap do
     super e sequencia empurrando/recomprimindo
     pro proximo judo, transformacao de cada
     tick lida do main.c.
362: Mushi no snap do Agarrao de Judo
     (CLIP_AGARRAO_MUSHI tick 9, rot +5,2)
     agarrando o Darkness, arcos da pegada
     desenhados igual ao jogo (fxEstilo ch4).
363: Mushi no snap do JUDO QUE JOGA LONGE
     (CLIP_SUPER_MUSHI tick 11, rot +5,8)
     diante do Darkness apanhando, em
     letterbox 720x720 sem esticar.
Sprites reais aprovados (camiseta vermelha, sem
avental de tatuador, magrinho), transformacao em
torno do centro igual ao jogo; espelho, nao
captura. Guardados, nao mostrar ainda."""
import math
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.97.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_BLOQ': 'bloquear',
       'POSE_BLOQ2': 'bloquear2',
       'POSE_BLOQ15': 'bloquear15',
       'POSE_BLOQ25': 'bloquear25'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'bloquear': 200, 'bloquear2': 210,
       'bloquear15': 200, 'bloquear25': 200,
       'hit2': 212}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\{{(.*?)\}};", SRC, re.S)
    clip = []
    for q in re.findall(
            r"\{(POSE_\w+)\s*,\s*(-?[\d.]+)f,([\d.]+)f,([\d.]+)f,"
            r"\s*(-?[\d.]+)f,([\d.]+)f,\s*(-?[\d.]+)f\}",
            m.group(1)):
        clip.append((ARQ[q[0]], float(q[1]), float(q[2]),
                     float(q[3]), float(q[4]), float(q[5]),
                     float(q[6])))
    assert len(clip) == n, (nome, len(clip))
    return clip


ESP = ler_clip('CLIP_AGARRAO_MUSHI', 36)
CHAM = ler_clip('CLIP_SUPER_MUSHI_CHAMADA', 30)
SUP = ler_clip('CLIP_SUPER_MUSHI', 52)
SEQ = ler_clip('CLIP_SUPER_MUSHI_SEQ', 9)
assert ESP[8][4] == -3.8 and ESP[9][0] == 'bloquear'
assert ESP[9][4] == 5.2 and ESP[13][4] == 6.0
assert ESP[27][4] == -0.8 and ESP[35][4] == 0.0
assert CHAM[29][4] == -4.8
assert SUP[0][4] == -4.62 and SUP[10][4] == -5.4
assert SUP[11][4] == 5.8 and SUP[51][4] == 0.0
assert SEQ[0][4] == 5.6 and SEQ[8][4] == -3.4
assert all(q[2] <= 1.000 for c in (ESP, CHAM, SUP, SEQ)
           for q in c)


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


def pegada_judo(d, x, y, esc=1.0):
    # pegada do judo igual ao fxEstilo ch4: dois
    # arcos ciano fechando
    for k in (-1, 1):
        pts = []
        for seg in range(9):
            a = seg * 0.4
            r = 34 * esc
            pts.append((x + math.cos(a) * r,
                        y + k * math.sin(a) * r * 0.7))
        d.line(pts, fill=(110, 225, 255, 255),
               width=max(2, round(3 * esc)))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 361 tira de filme: Agarrao / Judo Que Joga Longe
im, d = fundo()
d.text((320, 64), 'MUSHI: AGARRAO DE JUDO', font=fonte(20),
       fill=AMARELO, anchor='ma')
linhas = [
    ('AGARRAO', [(ESP, 4, 'PLANTA'), (ESP, 8, 'RECOLHE'),
              (ESP, 9, 'PEGOU!'), (ESP, 13, 'PROJETA'),
              (ESP, 19, 'RECOMPRIME'), (ESP, 35, 'GUARDA')]),
    ('SUPER', [(CHAM, 29, 'CHAMADA'), (SUP, 10, 'RECOLHE'),
                (SUP, 11, 'JUDO!'), (SUP, 14, 'SEGURA'),
                (SEQ, 0, 'EMPURRA'), (SEQ, 8, 'RECOMPRIME')]),
]
for lin, (rotulo, itens) in enumerate(linhas):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, (clip, tick, nome) in enumerate(itens):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        # snap startup->1o ativo e seco no jogo
        snap = (clip, tick) in [(ESP, 9), (SUP, 11)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'mushi', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '127 SUBQUADROS, 4 CLIPS DO MUSHI',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '361-clips-mushi-agarrao.png')

# 362 Mushi no snap do agarrao pegando o Darkness
im, d = fundo()
poe(im, 'guigo', 'hit2', 430, 398, espelhar=True)
pegada_judo(d, 335, 398 - 120, esc=1.3)
poe_clip(im, 'mushi', ESP, 9, 250, 398)
hud(im, d, 'mushi', 'MUSHI', 0.88, 'guigo', 'DARKNESS', 0.72)
d.text((320, 96), 'AGARRAO DE JUDO!', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'PLANTA ROT -3,8, PEGOU +5,2',
      '36F - CUSTO 30 - NAO DEFENDE, JOGA PRA TRAS')
salva(im, '362-clip-agarrao-mushi-darkness.png')

# 363 letterbox: snap do Judo Que Joga Longe
im, d = fundo()
poe(im, 'guigo', 'hit2', 430, 398, espelhar=True)
pegada_judo(d, 335, 398 - 120, esc=1.6)
poe_clip(im, 'mushi', SUP, 11, 250, 398)
hud(im, d, 'mushi', 'MUSHI', 0.74, 'guigo', 'DARKNESS', 0.38)
d.text((320, 96), 'JUDO QUE JOGA LONGE!', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'SUPER: CHAMADA ROT -4,8, SNAP +5,8',
      '5 JUDOS, JOGA LONGE - CUSTO 70 - CAIXA IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '363-clip-super-mushi-letterbox-720.png')
print('renders 361-363 ok')
