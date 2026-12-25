#!/usr/bin/env python3
"""Renders-espelho 316-318 (R36S v1.82.0 CLIPS DO
NUSCAS 1: GIRO SAMAMBAIA + GIRO SAMAMBAIA TOTAL).

316: tira de filme do sistema: Giro Samambaia
     recolhe/snap/perfil/rearme, chamada do
     super recolhida, super snap e sequencia
     girando recolhendo pro proximo impacto,
     transformacao de cada tick lida do main.c.
317: Nuscas no snap do Giro Samambaia
     (CLIP_GIRO_NUSCAS tick 10, rot +4,6)
     diante do Alex, arco verde do giro
     desenhado igual ao do jogo.
318: Nuscas no snap do GIRO SAMAMBAIA TOTAL
     (CLIP_SUPER_NUSCAS tick 12, rot +5,4)
     diante do Alex apanhando, em letterbox
     720x720 sem esticar.
Sprites reais aprovados (camiseta verde/oliva,
sem casaco/touca), transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import math
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.82.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_ESP2': 'especial2',
       'POSE_ESP15': 'especial15', 'POSE_ESP25': 'especial25',
       'POSE_CHUTE': 'chute', 'POSE_CHUTE2': 'chute2',
       'POSE_CHUTE15': 'chute15', 'POSE_CHUTE25': 'chute25'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'especial2': 214, 'especial15': 214, 'especial25': 214,
       'chute': 206, 'chute2': 210, 'chute15': 210,
       'chute25': 210, 'hit2': 212}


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


GIRO = ler_clip('CLIP_GIRO_NUSCAS', 38)
CHAM = ler_clip('CLIP_SUPER_NUSCAS_CHAMADA', 30)
SUP = ler_clip('CLIP_SUPER_NUSCAS', 64)
SEQ = ler_clip('CLIP_SUPER_NUSCAS_SEQ', 9)
assert GIRO[9][4] == -3.8 and GIRO[10][0] == 'chute'
assert GIRO[10][4] == 4.6 and GIRO[13][2] == 0.952
assert CHAM[29][4] == -4.6
assert SUP[11][4] == -5.0 and SUP[12][4] == 5.4
assert SEQ[0][4] == 5.2 and SEQ[8][4] == -4.4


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


def arco_giro(d, x, y, esc=1.0):
    # arco verde do giro igual ao fxEstilo ch2 do jogo
    for k in range(10):
        a1 = k * 0.42
        a2 = a1 + 0.42
        r = 44 * esc
        d.line([(x + math.cos(a1) * r, y + math.sin(a1) * r * 0.8),
                (x + math.cos(a2) * r, y + math.sin(a2) * r * 0.8)],
               fill=(74, 222, 128, 255 - k * 18),
               width=max(2, round(4 * esc)))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 316 tira de filme: Giro Samambaia + super do Nuscas
im, d = fundo()
d.text((320, 64), 'NUSCAS: GIRO SAMAMBAIA', font=fonte(20),
       fill=AMARELO, anchor='ma')
linhas = [
    ('GIRO', [(GIRO, 5, 'RECOLHE'), (GIRO, 9, 'GIRA TRAS'),
              (GIRO, 10, 'GIRA!'), (GIRO, 13, 'PERFIL'),
              (GIRO, 17, '2O ACERTO'), (GIRO, 37, 'GUARDA')]),
    ('SUPER', [(CHAM, 15, 'CHAMADA'), (CHAM, 29, 'RECOLHIDO'),
               (SUP, 11, 'PREPARO'), (SUP, 12, 'TOTAL!'),
               (SEQ, 0, 'IMPACTO 2'), (SEQ, 8, 'RECOLHE')]),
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
        snap = (clip, tick) in [(GIRO, 10), (SUP, 12)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'nuscas', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '141 SUBQUADROS, 4 CLIPS DO NUSCAS',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '316-clips-nuscas-giro-super.png')

# 317 Nuscas no snap do giro diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 470, 398, espelhar=True)
poe_clip(im, 'nuscas', GIRO, 10, 215, 398)  # snap seco
arco_giro(d, 300, 398 - 120)
hud(im, d, 'nuscas', 'NUSCAS', 0.88, 'alex', 'ALEX', 0.72)
d.text((320, 96), 'GIRO SAMAMBAIA!', font=fonte(30),
       fill=(74, 222, 128), anchor='ma')
placa(d, 'RECOLHE ROT -3,8, GIRA +4,6 PERFIL 0,952',
      '38F - CUSTO 30 - 2 ACERTOS, CAIXA IGUAL')
salva(im, '317-clip-giro-nuscas-alex.png')

# 318 letterbox: snap do Giro Total diante do Alex
im, d = fundo()
poe(im, 'alex', 'hit2', 470, 398, espelhar=True)
poe_clip(im, 'nuscas', SUP, 12, 215, 398)  # snap seco
arco_giro(d, 310, 398 - 124, esc=1.45)
hud(im, d, 'nuscas', 'NUSCAS', 0.74, 'alex', 'ALEX', 0.38)
d.text((320, 96), 'GIRO SAMAMBAIA TOTAL!', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'SUPER: CHAMADA ROT -4,6, SNAP +5,4',
      'GIRO 5 ACERTOS - CAIXA 52X196 IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '318-clip-super-nuscas-letterbox-720.png')
print('renders 316-318 ok')
