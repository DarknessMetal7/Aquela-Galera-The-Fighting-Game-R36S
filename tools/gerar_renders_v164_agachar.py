#!/usr/bin/env python3
"""Renders-espelho 262-264 (R36S v1.64.0 CLIPS AGACHAR).

262: tira de filme dos 8+8 subquadros de descer e
     subir do agacho (Darkness, pose+escX/escY/rot
     +fantasma do inbetween de cada tick dos clips
     lidos do main.c).
263: Darkness no fundo da descida (tick 4,
     agachar25, escY 0,968, rot +3,4) diante do Alex.
264: Nuscas subindo do agacho (tick 4, idle25,
     escY 1,035) diante do Mushi em letterbox
     720x720 sem esticar.
Sprites reais aprovados, transformacao em torno do
centro com pe plantado igual ao jogo; espelho, nao
captura. Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.64.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_AGACH': 'agachar', 'POSE_AGACH15': 'agachar15',
       'POSE_AGACH25': 'agachar25', 'POSE_AGACH2': 'agachar2',
       'POSE_IDLE25': 'idle25', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE2': 'idle2'}
ALT = {'agachar': 132, 'agachar15': 132, 'agachar25': 142,
       'agachar2': 142, 'idle25': 216, 'idle3': 216,
       'idle2': 216}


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


DESCER = ler_clip('CLIP_AGACHAR_DESCER', 8)
SUBIR = ler_clip('CLIP_AGACHAR_SUBIR', 8)
assert DESCER[4][0] == 'agachar25' and DESCER[4][3] == 0.968
assert SUBIR[4][0] == 'idle25' and SUBIR[4][3] == 1.035
assert DESCER[7][3] == 1.0 and SUBIR[7][3] == 1.0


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
    tick) + corpo do subquadro, igual ao jogo."""
    alfa = int(clip[tick][5] * 255)
    if alfa > 0 and pose_ant:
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


# 262 tira de filme: descer (fileira 1) + subir (2)
im, d = fundo()
d.text((320, 64), 'AGACHAR E LEVANTAR: 8+8 SUBQUADROS',
       font=fonte(22), fill=AMARELO, anchor='ma')
for lin, (clip, rotulo, ant0) in enumerate(
        [(DESCER, 'DESCER', 'idle2'), (SUBIR, 'SUBIR', 'agachar2')]):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for tick in range(8):
        cx = 62 + tick * 74
        d.rectangle([cx - 34, chao - 104, cx + 34, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        ant = ant0 if tick == 0 else clip[tick - 1][0]
        poe_clip(im, 'guigo', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
    for tick in range(8):
        cx = 62 + tick * 74
        d.text((cx, chao + 17),
               f"{tick} {clip[tick][3]:.3f}".replace('.', ','),
               font=fonte(9), fill=BRANCO, anchor='ma')
placa(d, 'SQUASH DESCENDO, STRETCH SUBINDO',
      'PE PLANTADO - MESMAS POSES, SEM SPRITE NOVO')
salva(im, '262-clips-agachar-descer-subir-8-mais-8.png')

# 263 Darkness no fundo da descida diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', DESCER, 4, 225, 398, pose_ant='agachar15')
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.88)
d.text((320, 96), 'AGACHOU!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'FUNDO DA DESCIDA: ESCY 0,968, TRONCO +3,4',
      '8 SUBQUADROS - CAIXA BAIXA 56X124 IGUAL A DE ANTES')
salva(im, '263-clip-agachar-darkness-fundo-alex.png')

# 264 letterbox: Nuscas subindo diante do Mushi
im, d = fundo()
poe(im, 'mushi', 'idle2', 225, 398)
poe_clip(im, 'nuscas', SUBIR, 4, 420, 398, espelhar=True,
         pose_ant='agachar15')
hud(im, d, 'mushi', 'MUSHI', 0.85, 'nuscas', 'NUSCAS', 0.74)
d.text((320, 96), 'LEVANTOU!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'SUBINDO: STRETCH ESCY 1,035 ASSENTANDO',
      'PE PLANTADO - CAIXA EM PE 52X196 IGUAL A DE ANTES')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '264-clip-agachar-nuscas-subindo-letterbox-720.png')
print('renders 262-264 ok')
