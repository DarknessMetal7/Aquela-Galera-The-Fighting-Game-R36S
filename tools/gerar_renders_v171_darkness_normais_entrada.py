#!/usr/bin/env python3
"""Renders-espelho 283-285 (R36S v1.71.0 CLIPS DO
DARKNESS 2: NORMAIS DELE + ENTRADA DO ROUND).

283: tira de filme do sistema: garra curta
     recolhe/snap, garra baixa snap, chute alto
     recolhe/snap, rasteira snap e a entrada
     assinatura (recolhe/empurra/gesto/fecha/
     reabre/guarda), transformacao de cada tick
     lida do main.c.
284: Darkness no snap do empurrao CD
     (CLIP_CD_DARK tick 14, rot +4,9) diante do
     Alex apanhando.
285: Darkness no gesto aberto da entrada do
     round (CLIP_ENTRADA_DARK tick 26, rot -4,2)
     diante do Alex, em letterbox 720x720 sem
     esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.71.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_SOCO': 'soco',
       'POSE_SOC02': 'soco2', 'POSE_SOC015': 'soco15',
       'POSE_SOC025': 'soco25', 'POSE_CHUTE': 'chute',
       'POSE_CHUTE2': 'chute2', 'POSE_CHUTE15': 'chute15',
       'POSE_CHUTE25': 'chute25', 'POSE_AGACH': 'agachar',
       'POSE_AGACH2': 'agachar2', 'POSE_AGACH15': 'agachar15',
       'POSE_AGACH25': 'agachar25', 'POSE_TAUNT': 'taunt',
       'POSE_TAUNT2': 'taunt2', 'POSE_TAUNT15': 'taunt15',
       'POSE_TAUNT25': 'taunt25'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'soco': 202, 'soco2': 214, 'soco15': 214,
       'soco25': 214, 'chute': 206, 'chute2': 210,
       'chute15': 210, 'chute25': 210, 'agachar': 132,
       'agachar2': 142, 'agachar15': 132,
       'agachar25': 142, 'taunt': 208, 'taunt2': 214,
       'taunt15': 208, 'taunt25': 214, 'hit2': 212}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\s*\{{(.*?)\}};", SRC, re.S)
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


SOCO = ler_clip('CLIP_SOCO_DARK', 19)
SOCO_B = ler_clip('CLIP_SOCO_BAIXO_DARK', 19)
CHUTE = ler_clip('CLIP_CHUTE_DARK', 30)
CHUTE_B = ler_clip('CLIP_CHUTE_BAIXO_DARK', 30)
CD = ler_clip('CLIP_CD_DARK', 38)
ENT = ler_clip('CLIP_ENTRADA_DARK', 60)
assert SOCO[4][4] == -2.6 and SOCO[5][0] == 'soco'
assert SOCO_B[5][0] == 'agachar2' and CHUTE[9][4] == 4.2
assert CHUTE_B[9][4] == 3.6 and CD[14][4] == 4.9
assert ENT[26][0] == 'taunt2' and ENT[26][4] == -4.2
assert ENT[59][0] == 'idle2' and ENT[59][4] == 0.0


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


# 283 tira de filme: normais + entrada do Darkness
im, d = fundo()
d.text((320, 64), 'DARKNESS: NORMAIS E ENTRADA',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('NORMAIS', [(SOCO, 4, 'RECOLHE'), (SOCO, 5, 'GARRA!'),
                 (SOCO_B, 5, 'BAIXA!'), (CHUTE, 8, 'RECOLHE'),
                 (CHUTE, 9, 'CHUTE!'), (CHUTE_B, 9, 'RASTEIRA!')]),
    ('ENTRADA', [(ENT, 5, 'RECOLHE'), (ENT, 13, 'EMPURRA'),
                 (ENT, 26, 'ASSINATURA'), (ENT, 41, 'FECHA'),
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
        # snap startup->ativo e seco no jogo (alfa 0):
        # sem fantasma nos ticks do rasgo
        snap = (clip, tick) in [(SOCO, 5), (SOCO_B, 5),
                                (CHUTE, 9), (CHUTE_B, 9)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'guigo', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '196 SUBQUADROS, 6 CLIPS DO DARKNESS',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '283-clips-darkness-normais-entrada.png')

# 284 Darkness no snap do CD diante do Alex
im, d = fundo()
poe(im, 'alex', 'hit2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', CD, 14, 225, 398)  # snap seco
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'alex', 'ALEX', 0.60)
d.text((320, 96), 'EMPURRAO!', font=fonte(30),
       fill=(192, 132, 252), anchor='ma')
placa(d, 'CD: RECOLHE ROT -3,8, RASGA +4,9',
      '38F - DERRUBA E VOA LONGE, CAIXA IGUAL')
salva(im, '284-clip-cd-darkness-alex.png')

# 285 letterbox: gesto da entrada diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', ENT, 26, 225, 398)
hud(im, d, 'guigo', 'DARKNESS', 1.0, 'alex', 'ALEX', 1.0)
d.text((320, 96), 'DARKNESS OF THE MOON', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'ENTRADA: GESTO ROT -4,2, 60F',
      'ASSINATURA ANTES DO LUTEM, CAIXA IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '285-clip-entrada-darkness-letterbox-720.png')
print('renders 283-285 ok')
