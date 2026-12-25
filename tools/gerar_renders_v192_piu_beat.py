#!/usr/bin/env python3
"""Renders-espelho 346-348 (R36S v1.92.0 CLIPS DO
PIU 1: SOCO NO BEAT + BEAT FINAL DA TURMA).

346: tira de filme do sistema: beat fraco
     recolhe mole/dispara/passa do ponto/
     tropeca/guarda, beat aceso recolhe/
     acende/passa, chamada do super recolhida,
     snap do super e sequencia recolhendo
     balancando pro proximo golpe, transformacao
     de cada tick lida do main.c.
347: Piu no snap do beat ACESO (CLIP_BEAT_ACESO_PIU
     tick 11, rot +5,6) acertando o Darkness,
     chama do aceso desenhada igual ao jogo
     (fxEstilo ch3 forte).
348: Piu no snap do BEAT FINAL DA TURMA
     (CLIP_SUPER_PIU tick 12, rot +5,4) diante
     do Darkness apanhando, em letterbox
     720x720 sem esticar.
Sprites reais aprovados (azul detalhado, magrinho,
rap/bobo/preguicoso, nao e roqueiro),
transformacao em torno do centro igual ao jogo;
espelho, nao captura. Guardados, nao mostrar
ainda."""
import math
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.92.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_SOC02': 'soco2',
       'POSE_SOC015': 'soco15', 'POSE_SOC025': 'soco25',
       'POSE_SOCO': 'soco'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'soco2': 214, 'soco15': 214, 'soco25': 214,
       'soco': 202, 'hit2': 212}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\{{(.*?)\}};", SRC, re.S)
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


ESP = ler_clip('CLIP_BEAT_PIU', 36)
ACESO = ler_clip('CLIP_BEAT_ACESO_PIU', 30)
CHAM = ler_clip('CLIP_SUPER_PIU_CHAMADA', 30)
SUP = ler_clip('CLIP_SUPER_PIU', 58)
SEQ = ler_clip('CLIP_SUPER_PIU_SEQ', 9)
assert ESP[10][4] == -4.0 and ESP[11][0] == 'soco'
assert ESP[11][4] == 4.8 and ESP[13][4] == 5.4
assert ESP[26][4] == -1.4 and ESP[35][4] == 0.0
assert ACESO[10][4] == -4.4 and ACESO[11][4] == 5.6
assert ACESO[13][4] == 6.0 and ACESO[29][4] == 0.0
assert CHAM[29][4] == -4.6
assert SUP[0][4] == -4.52 and SUP[11][4] == -5.2
assert SUP[12][4] == 5.4 and SUP[57][4] == 0.0
assert SEQ[0][4] == 5.2 and SEQ[8][4] == -3.6
assert all(q[2] <= 1.000 for c in (ESP, ACESO, CHAM, SUP, SEQ)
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


def nota_beat(d, x, y, dir=1, forte=0, esc=1.0):
    # nota do beat / chama do aceso igual ao fxEstilo ch3
    if forte:
        d.polygon([(x - dir * 26 * esc, y + 16 * esc),
                   (x, y - 34 * esc),
                   (x + dir * 32 * esc, y + 6 * esc)],
                  fill=(249, 115, 22, 255))
        d.polygon([(x - dir * 15 * esc, y + 12 * esc),
                   (x + dir * 6 * esc, y - 18 * esc),
                   (x + dir * 20 * esc, y + 4 * esc)],
                  fill=(250, 204, 21, 255))
    else:
        d.rectangle([x - 9 * esc, y - 3 * esc,
                     x + 8 * esc, y + 9 * esc],
                    fill=(250, 204, 21, 255))
        d.line([(x + dir * 7 * esc, y + 3 * esc),
                (x + dir * 7 * esc, y - 20 * esc)],
               fill=(56, 189, 248, 255),
               width=max(2, round(3 * esc)))
        d.line([(x + dir * 7 * esc, y - 20 * esc),
                (x + dir * 19 * esc, y - 14 * esc)],
               fill=(56, 189, 248, 255),
               width=max(2, round(3 * esc)))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 346 tira de filme: Soco no Beat / Beat Final do Piu
im, d = fundo()
d.text((320, 64), 'PIU: SOCO NO BEAT', font=fonte(20),
       fill=AMARELO, anchor='ma')
linhas = [
    ('BEAT', [(ESP, 5, 'MOLE'), (ESP, 10, 'RECOLHE'),
              (ESP, 11, 'BEAT!'), (ESP, 13, 'PASSA'),
              (ESP, 26, 'TROPECA'), (ESP, 35, 'GUARDA')]),
    ('ACESO+', [(ACESO, 10, 'RECOLHE'), (ACESO, 11, 'ACENDE!'),
                (ACESO, 13, 'PASSA'), (CHAM, 29, 'CHAMADA'),
                (SUP, 12, 'FINAL!'), (SEQ, 8, 'RECOLHE')]),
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
        snap = (clip, tick) in [(ESP, 11), (ACESO, 11),
                                (SUP, 12)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'piu', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '163 SUBQUADROS, 5 CLIPS DO PIU',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '346-clips-piu-beat.png')

# 347 Piu no snap do beat aceso acertando o Darkness
im, d = fundo()
poe(im, 'guigo', 'hit2', 430, 398, espelhar=True)
nota_beat(d, 330, 398 - 132, dir=1, forte=1, esc=1.4)
poe_clip(im, 'piu', ACESO, 11, 250, 398)
hud(im, d, 'piu', 'PIU', 0.88, 'guigo', 'DARKNESS', 0.72)
d.text((320, 96), 'SOCO NO BEAT ACESO!', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'RECOLHE MOLE ROT -4,4, ACENDE +5,6',
      '30F - CUSTO 30 - 3O USO DERRUBA, CAIXA IGUAL')
salva(im, '347-clip-beat-aceso-piu-darkness.png')

# 348 letterbox: snap do Beat Final da Turma
im, d = fundo()
poe(im, 'guigo', 'hit2', 430, 398, espelhar=True)
nota_beat(d, 330, 398 - 132, dir=1, forte=1, esc=1.7)
poe_clip(im, 'piu', SUP, 12, 250, 398)
hud(im, d, 'piu', 'PIU', 0.74, 'guigo', 'DARKNESS', 0.38)
d.text((320, 96), 'BEAT FINAL DA TURMA!', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'SUPER: CHAMADA ROT -4,6, SNAP +5,4',
      '5 GOLPES NO BEAT - CUSTO 70 - CAIXA 52X196 IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '348-clip-super-piu-letterbox-720.png')
print('renders 346-348 ok')
