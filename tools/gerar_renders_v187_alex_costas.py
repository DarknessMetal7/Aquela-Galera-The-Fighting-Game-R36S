#!/usr/bin/env python3
"""Renders-espelho 331-333 (R36S v1.87.0 CLIPS DO
ALEX 1: SOME PELAS COSTAS + CORTE PELAS COSTAS).

331: tira de filme do sistema: especial torce/
     volta atras/recolhe/corta/perfil/guarda,
     chamada do super recolhida, super volta
     atras/recolhe/corta e sequencia torcendo
     recolhendo pro proximo corte, transformacao
     de cada tick lida do main.c.
332: Alex no snap do Some Pelas Costas
     (CLIP_COSTAS_ALEX tick 18, rot +5,0) atras
     do Darkness, fumaca roxa + risco da garra
     desenhados igual ao jogo (fxEstilo ch5).
333: Alex no snap do CORTE PELAS COSTAS
     (CLIP_SUPER_ALEX tick 16, rot +5,8) atras
     do Darkness apanhando, em letterbox
     720x720 sem esticar.
Sprites reais aprovados (bandana azul, poser,
magrinho, sem paleto/chapeu/camisa de metal),
transformacao em torno do centro igual ao jogo;
espelho, nao captura. Guardados, nao mostrar
ainda."""
import math
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.87.0"')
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


ESP = ler_clip('CLIP_COSTAS_ALEX', 42)
CHAM = ler_clip('CLIP_SUPER_ALEX_CHAMADA', 30)
SUP = ler_clip('CLIP_SUPER_ALEX', 56)
SEQ = ler_clip('CLIP_SUPER_ALEX_SEQ', 9)
assert ESP[1][4] == -1.6 and ESP[11][2] == 0.936
assert ESP[13][4] == -4.2 and ESP[18][0] == 'soco'
assert ESP[18][4] == 5.0 and ESP[20][2] == 0.962
assert CHAM[29][4] == -5.0
assert SUP[7][2] == 0.920 and SUP[14][4] == -5.6
assert SUP[15][4] == -6.0 and SUP[16][4] == 5.8
assert SEQ[0][4] == 5.6 and SEQ[8][4] == -4.8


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


def fumaca(d, x, y, dir=1, forte=0, esc=1.0):
    # fumaca roxa + risco da garra igual ao fxEstilo ch5
    for k in range(4):
        r = (10 + k * 6 + 8) * esc
        cx = x + (12 if k % 2 else -12) * esc
        cy = y - 38 * esc + k * 22 * esc
        d.rectangle([cx - r / 2, cy - r / 3,
                     cx + r / 2, cy + r / 3],
                    fill=(88, 50, 140, 128))
    if forte:
        for k in (-1, 0, 1):
            d.line([(x - dir * 22 * esc, y + k * 13 * esc - 12 * esc),
                    (x + dir * 26 * esc, y + k * 13 * esc + 10 * esc)],
                   fill=(216, 180, 254, 255),
                   width=max(2, round(3 * esc)))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 331 tira de filme: Some/Corte Pelas Costas do Alex
im, d = fundo()
d.text((320, 64), 'ALEX: SOME PELAS COSTAS', font=fonte(20),
       fill=AMARELO, anchor='ma')
linhas = [
    ('ESP', [(ESP, 1, 'TORCE'), (ESP, 13, 'VOLTA ATRAS'),
             (ESP, 17, 'RECOLHE'), (ESP, 18, 'CORTA!'),
             (ESP, 20, 'PERFIL'), (ESP, 41, 'GUARDA')]),
    ('SUPER', [(CHAM, 15, 'CHAMADA'), (CHAM, 29, 'RECOLHIDO'),
               (SUP, 14, 'VOLTA ATRAS'), (SUP, 15, 'RECOLHE'),
               (SUP, 16, 'CORTE!'), (SEQ, 8, 'RECOLHE')]),
]
for lin, (rotulo, itens) in enumerate(linhas):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, (clip, tick, nome) in enumerate(itens):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        if nome == 'VOLTA ATRAS':
            fumaca(d, cx, chao - 52, forte=1, esc=0.55)
        # snap startup->1o ativo e seco no jogo
        snap = (clip, tick) in [(ESP, 18), (SUP, 16)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'alex', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '137 SUBQUADROS, 4 CLIPS DO ALEX',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '331-clips-alex-costas.png')

# 332 Alex no snap do especial atras do Darkness
im, d = fundo()
poe(im, 'guigo', 'hit2', 300, 398)
fumaca(d, 470, 398 - 110, dir=-1, forte=1, esc=1.2)
poe_clip(im, 'alex', ESP, 18, 470, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.88, 'guigo', 'DARKNESS', 0.72)
d.text((320, 96), 'SOME PELAS COSTAS!', font=fonte(30),
       fill=(216, 180, 254), anchor='ma')
placa(d, 'TORCE ROT -1,6, VOLTA ATRAS, CORTA +5,0',
      '42F - CUSTO 30 - SUMICO E CAIXA DE SEMPRE')
salva(im, '332-clip-costas-alex-darkness.png')

# 333 letterbox: snap do Corte Pelas Costas
im, d = fundo()
poe(im, 'guigo', 'hit2', 300, 398)
fumaca(d, 470, 398 - 110, dir=-1, forte=1, esc=1.5)
poe_clip(im, 'alex', SUP, 16, 470, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.74, 'guigo', 'DARKNESS', 0.38)
d.text((320, 96), 'CORTE PELAS COSTAS!', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'SUPER: CHAMADA ROT -5,0, SNAP +5,8',
      '5 CORTES - CUSTO 70 - CAIXA 52X196 IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '333-clip-super-alex-letterbox-720.png')
print('renders 331-333 ok')
