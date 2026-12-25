#!/usr/bin/env python3
"""Renders-espelho 250-252 (R36S v1.59.0 CLIPS DASH/FREIO).

250: tira de filme dos 13 subquadros do dash tras
     (Darkness, pose+dy+inclinacao de cada tick do
     CLIP_DASH_TRAS lido do main.c).
251: Darkness no topo do salto fugindo do soco do
     Alex, aviso DASH TRAS!.
252: Batuta freando (skid) contra o Mushi em
     letterbox 720x720 sem esticar.
Sprites reais aprovados, inclinacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.59.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_AGACH2': 'agachar2',
       'POSE_LEVANTAR': 'levantar', 'POSE_CAIR2': 'cair2',
       'POSE_PULAR2': 'pular2', 'POSE_ANDAR3': 'andar3',
       'POSE_ANDAR25': 'andar25', 'POSE_ANDAR2': 'andar2',
       'POSE_ANDAR15': 'andar15', 'POSE_ANDAR': 'andar',
       'POSE_IDLE25': 'idle25'}
ALT = {'idle2': 216, 'agachar2': 142, 'levantar': 120,
       'cair2': 154, 'pular2': 194, 'andar3': 212,
       'andar25': 212, 'andar2': 212, 'andar15': 212,
       'andar': 212, 'idle25': 216}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\{{(.*?)\}};", SRC, re.S)
    clip = []
    for q in re.findall(
            r"\{(POSE_\w+),\s*(-?[\d.]+)f,([\d.]+)f,([\d.]+)f,"
            r"\s*(-?[\d.]+)f,([\d.]+)f\}", m.group(1)):
        clip.append((ARQ[q[0]], float(q[1]), float(q[2]),
                     float(q[3]), float(q[4])))
    assert len(clip) == n, (nome, len(clip))
    return clip


DASH = ler_clip('CLIP_DASH_TRAS', 13)
FREIO = ler_clip('CLIP_FREIO', 12)


def poe_clip(im, pers, clip, tick, cx, chao, escala=1.0,
             espelhar=False, alfa=255):
    """Sprite do tick com dy/esc/inclinacao do clip, igual
    ao jogo: angulo de tela = rot*facing (horario
    positivo; PIL gira anti-horario, dai o sinal)."""
    pose, dy, escx, escy, rot = clip[tick]
    alt = round(ALT[pose] * escala * escy)
    sp = sprite(pers, pose, alt, espelhar)
    if escx != 1.0:
        sp = sp.resize((round(sp.width * escx), sp.height),
                       Image.LANCZOS)
    if alfa < 255:
        a = sp.getchannel('A').point(lambda v: v * alfa // 255)
        sp.putalpha(a)
    ang = rot * (-1 if espelhar else 1)
    gir = sp.rotate(-ang, expand=True, resample=Image.BICUBIC)
    cy = chao - alt // 2 + round(dy * 2 / 3 * escala)
    im.alpha_composite(gir, (cx - gir.width // 2,
                             cy - gir.height // 2))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 250 tira de filme: dash 13 ticks em 2 fileiras (7+6)
im, d = fundo()
d.text((320, 78), 'DASH TRAS: 13 SUBQUADROS',
       font=fonte(24), fill=AMARELO, anchor='ma')
for tick in range(13):
    col, lin = (tick, 0) if tick < 7 else (tick - 7, 1)
    cx = 52 + col * 88 if lin == 0 else 96 + col * 88
    chao = 232 if lin == 0 else 356
    d.rectangle([cx - 42, chao - 96, cx + 42, chao + 16],
                outline=(90, 70, 140, 255), width=1)
    poe_clip(im, 'guigo', DASH, tick, cx, chao, escala=0.42)
    d.text((cx, chao + 4), str(tick), font=fonte(10),
           fill=BRANCO, anchor='ma')
placa(d, 'SALTO EVASIVO INCLINADO',
      'NAO E CORRIDA DE COSTAS - 1 POR TICK')
salva(im, '250-clip-dash-tras-13-subquadros.png')

# 251 Darkness no topo do salto fugindo do Alex
im, d = fundo()
poe_clip(im, 'guigo', DASH, 5, 262, 398, alfa=90)
poe_clip(im, 'guigo', DASH, 7, 300, 398)
poe(im, 'alex', 'soco', 470, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.66)
d.text((320, 96), 'DASH TRAS!', font=fonte(34),
       fill=(74, 222, 128), anchor='ma')
placa(d, 'TOPO DO SALTO: DY -16, INCLINADO PRA TRAS',
      '13F DE SEMPRE - CAIXA 52X196 IGUAL A DE ANTES')
salva(im, '251-clip-dash-tras-darkness-salto-alex.png')

# 252 letterbox: Batuta freando (skid) diante do Mushi
im, d = fundo()
poe_clip(im, 'rodolpho', FREIO, 4, 250, 398)
poe(im, 'mushi', 'idle2', 450, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.78, 'mushi', 'MUSHI', 0.70)
d.text((320, 96), 'FREIO!', font=fonte(34),
       fill=(74, 222, 128), anchor='ma')
placa(d, 'SKID: TRONCO PRA FRENTE FREANDO',
      '12 SUBQUADROS - MESMAS POSES, ASSENTA NA GUARDA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '252-clip-freio-batuta-skid-letterbox-720.png')
print('renders 250-252 ok')
