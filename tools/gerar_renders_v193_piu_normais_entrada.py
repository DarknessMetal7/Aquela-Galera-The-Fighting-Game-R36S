#!/usr/bin/env python3
"""Renders-espelho 349-351 (R36S v1.93.0 CLIPS DO PIU 2 --
NORMAIS DELE E ENTRADA DO ROUND, continua o 5o da ordem
um-personagem-por-vez; Soco no Beat/Beat Final v1.92.0).
349: tira de filme dos normais (soco curto/chute/CD) e da
     entrada do Piu, transformacao de cada tick lida do
     main.c.
350: Piu no snap do Empurrao CD (CLIP_CD_PIU tick 14,
     rot +6,4) diante do Mushi apanhando.
351: Piu no gesto da entrada (CLIP_ENTRADA_PIU tick 26,
     rot -4,6, gesto de rap apontando) diante do
     Darkness, em letterbox 720x720 sem esticar.
Sprites reais aprovados (azul detalhado, rap/bobo/
preguicoso, magrinho, nao e roqueiro; preparo do chute
le pular limpo, sem as notas do canvas chute2 e sem
teclado), transformacao em torno do centro igual ao
jogo; espelho, nao captura. Guardados, nao mostrar
ainda."""
import math
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.93.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_SOC02': 'soco2',
       'POSE_SOCO': 'soco', 'POSE_SOC015': 'soco15',
       'POSE_SOC025': 'soco25', 'POSE_AGACH': 'agachar',
       'POSE_AGACH15': 'agachar15', 'POSE_AGACH25': 'agachar25',
       'POSE_AGACH2': 'agachar2', 'POSE_PULAR15': 'pular15',
       'POSE_PULAR': 'pular', 'POSE_CHUTE': 'chute',
       'POSE_PULAR25': 'pular25', 'POSE_TAUNT': 'taunt',
       'POSE_TAUNT15': 'taunt15', 'POSE_TAUNT2': 'taunt2',
       'POSE_TAUNT25': 'taunt25'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'soco2': 214, 'soco': 202, 'soco15': 214,
       'soco25': 214, 'agachar': 132, 'agachar15': 132,
       'agachar25': 142, 'agachar2': 142, 'pular15': 180,
       'pular': 180, 'chute': 206, 'pular25': 194,
       'taunt': 208, 'taunt15': 208, 'taunt2': 214,
       'taunt25': 214, 'hit2': 212}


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


SOCO = ler_clip('CLIP_SOCO_PIU', 19)
SOCO_B = ler_clip('CLIP_SOCO_BAIXO_PIU', 19)
CHUTE = ler_clip('CLIP_CHUTE_PIU', 30)
RAST = ler_clip('CLIP_CHUTE_BAIXO_PIU', 30)
CD = ler_clip('CLIP_CD_PIU', 38)
ENT = ler_clip('CLIP_ENTRADA_PIU', 60)
assert SOCO[4][4] == -3.60 and SOCO[5][0] == 'soco'
assert SOCO[5][4] == 4.80 and SOCO_B[5][4] == 3.90
assert CHUTE[8][0] == 'pular' and CHUTE[9][4] == 5.40
assert RAST[9][4] == 4.70
assert CD[13][4] == -4.80 and CD[14][4] == 6.40
assert ENT[26][0] == 'taunt2' and ENT[26][4] == -4.60
assert all(q[2] <= 1.000
           for c in (SOCO, SOCO_B, CHUTE, RAST, CD, ENT)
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


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 349 tira de filme: normais + entrada do Piu
im, d = fundo()
d.text((320, 64), 'PIU: NORMAIS E ENTRADA',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('NORMAIS', [(SOCO, 4, 'MOLE'), (SOCO, 5, 'SOCO!'),
                 (SOCO_B, 5, 'BAIXO!'), (CHUTE, 8, 'JOELHO'),
                 (CHUTE, 9, 'CHUTE!'), (CD, 14, 'CD!')]),
    ('ENTRADA', [(ENT, 5, 'MOLE'), (ENT, 13, 'MIC'),
                 (ENT, 26, 'RAP!'), (ENT, 41, 'FECHA'),
                 (ENT, 47, 'REABRE'), (ENT, 59, 'GUARDA')]),
]
for lin, (rotulo, itens) in enumerate(linhas):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, (clip, tick, nome) in enumerate(itens):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        # snap startup->ativo e seco no jogo
        snap = (clip, tick) in [(SOCO, 5), (SOCO_B, 5),
                                (CHUTE, 9), (RAST, 9), (CD, 14)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'piu', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '196 SUBQUADROS, 6 CLIPS DO PIU',
      'PREPARO DO CHUTE LIMPO, SEM NOTAS/TECLADO')
salva(im, '349-clips-piu-normais-entrada.png')

# 350 Piu no snap do CD diante do Mushi apanhando
im, d = fundo()
poe(im, 'mushi', 'hit2', 470, 398, espelhar=True)
poe_clip(im, 'piu', CD, 14, 215, 398)  # snap seco
hud(im, d, 'piu', 'PIU', 0.88, 'mushi', 'MUSHI', 0.62)
d.text((320, 96), 'EMPURRÃO CD!', font=fonte(30),
       fill=(249, 115, 22), anchor='ma')
placa(d, 'RECOLHE MOLE ROT -4,8, EMPURRA +6,4',
      '38F - DERRUBA LONGE, CAIXA IGUAL')
salva(im, '350-clip-cd-piu-mushi.png')

# 351 letterbox: gesto da entrada diante do Darkness
im, d = fundo()
poe(im, 'guigo', 'idle2', 470, 398, espelhar=True)
poe_clip(im, 'piu', ENT, 26, 215, 398,
         pose_ant=ENT[25][0])
hud(im, d, 'piu', 'PIU', 1.0, 'guigo', 'DARKNESS', 1.0)
d.text((320, 96), 'ROUND 1!', font=fonte(30),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'ENTRADA: RAP ROT -4,6',
      '60F DE GESTO - ASSENTA NA GUARDA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '351-clip-entrada-piu-letterbox-720.png')
print('renders 349-351 ok')
