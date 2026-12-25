#!/usr/bin/env python3
"""Renders-espelho 268-270 (R36S v1.66.0 CLIP POUSO).

268: tira de filme dos 11 subquadros do pouso
     (Darkness, pose+escX/escY/rot+fantasma do
     inbetween de cada tick do clip lido do
     main.c; tick 1 sem fantasma, mesma pose do
     tick 0, igual ao jogo).
269: Darkness no fundo do pouso (tick 1,
     agachar2, escY 0,968, rot +3,6) diante do
     Alex.
270: Nuscas no rebote do pouso (tick 7, idle3,
     escY 1,022) diante do Mushi em letterbox
     720x720 sem esticar.
Sprites reais aprovados, transformacao em torno do
centro com pe plantado igual ao jogo; espelho, nao
captura. Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.66.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_AGACH': 'agachar', 'POSE_AGACH15': 'agachar15',
       'POSE_AGACH25': 'agachar25', 'POSE_AGACH2': 'agachar2',
       'POSE_IDLE15': 'idle15', 'POSE_IDLE25': 'idle25',
       'POSE_IDLE3': 'idle3', 'POSE_IDLE2': 'idle2'}
ALT = {'agachar': 132, 'agachar15': 132, 'agachar25': 142,
       'agachar2': 142, 'idle15': 216, 'idle25': 216,
       'idle3': 216, 'idle2': 216, 'pular2': 194}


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


POUSO = ler_clip('CLIP_POUSO', 11)
assert POUSO[1][0] == 'agachar2' and POUSO[1][3] == 0.968
assert POUSO[1][4] == 3.6 and POUSO[7][0] == 'idle3'
assert POUSO[7][3] == 1.022 and POUSO[10][3] == 1.0
assert POUSO[10][0] == 'idle2'


def poe_quadro(im, pers, quadro, cx, chao, escala=1.0,
               espelhar=False, alfa=255, pose_forcada=None):
    """Sprite do subquadro com escX/escY/rot do clip,
    igual ao jogo: escala em torno do centro, dy
    compensando pra o pe ficar plantado no chao."""
    pose, dy, escx, escy, rot, ghost, dx = quadro
    if pose_forcada:
        pose = pose_forcada
    alt = round(ALT[pose] * escala * escy)
    sp = sprite(pers, pose, alt, espelhar)
    if escx != 1.0:
        sp = sp.resize((round(sp.width * escx), sp.height),
                       Image.LANCZOS)
    ang = rot * (-1 if espelhar else 1)  # topo pra frente
    if ang:
        sp = sp.rotate(-ang, resample=Image.BICUBIC)
    if alfa < 255:
        a = sp.getchannel('A').point(lambda v: v * alfa // 255)
        sp.putalpha(a)
    im.alpha_composite(sp, (cx - sp.width // 2, chao - alt))


def poe_clip(im, pers, clip, tick, cx, chao, escala=1.0,
             espelhar=False, pose_ant=None):
    """Fantasma do inbetween atras (teto ghost do
    tick) + corpo do subquadro, igual ao jogo.
    Mesma pose do tick anterior: sem fantasma."""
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


# 268 tira de filme: impacto/absorve (0-5) + rebote/guarda (6-10)
im, d = fundo()
d.text((320, 64), 'POUSO: 11 SUBQUADROS EM 11 TICKS',
       font=fonte(22), fill=AMARELO, anchor='ma')
for lin, (ticks, rotulo) in enumerate(
        [(range(0, 6), 'IMPACTO'), (range(6, 11), 'REBOTE')]):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, tick in enumerate(ticks):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        ant = 'pular2' if tick == 0 else POUSO[tick - 1][0]
        poe_clip(im, 'guigo', POUSO, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
    for col, tick in enumerate(ticks):
        cx = 92 + col * 92
        d.text((cx, chao + 17),
               f"{tick} {POUSO[tick][3]:.3f}".replace('.', ','),
               font=fonte(9), fill=BRANCO, anchor='ma')
placa(d, 'SQUASH NO IMPACTO, STRETCH NO REBOTE',
      'PE PLANTADO - MESMAS POSES, SEM SPRITE NOVO')
salva(im, '268-clip-pouso-11-subquadros.png')

# 269 Darkness no fundo do pouso diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', POUSO, 1, 225, 398, pose_ant='agachar2')
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.88)
d.text((320, 96), 'POUSOU!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'FUNDO DO POUSO: ESCY 0,968, TRONCO +3,6',
      '11 SUBQUADROS - CAIXA 52X196 IGUAL A DE ANTES')
salva(im, '269-clip-pouso-darkness-fundo-alex.png')

# 270 letterbox: Nuscas no rebote diante do Mushi
im, d = fundo()
poe(im, 'mushi', 'idle2', 225, 398)
poe_clip(im, 'nuscas', POUSO, 7, 420, 398, espelhar=True,
         pose_ant='agachar15')
hud(im, d, 'mushi', 'MUSHI', 0.85, 'nuscas', 'NUSCAS', 0.74)
d.text((320, 96), 'REBOTE DO POUSO!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'REBOTE: STRETCH ESCY 1,022 ASSENTANDO',
      'PE PLANTADO - CAIXA 52X196 IGUAL A DE ANTES')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '270-clip-pouso-nuscas-rebote-letterbox-720.png')
print('renders 268-270 ok')
