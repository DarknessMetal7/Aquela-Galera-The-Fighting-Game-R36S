#!/usr/bin/env python3
"""Renders-espelho 253-255 (R36S v1.60.0 CLIP HIT AEREO).

253: tira de filme dos 17 subquadros do hit aereo
     (Darkness, pose+dx/dy+inclinacao de cada tick do
     CLIP_APANHAR_AEREO lido do main.c).
254: Darkness tombando pra tras no ar (tick 9, rot
     -15,9) depois do anti-aereo do Alex, aviso
     HIT AEREO!.
255: Mushi abrindo em pose aerea (pular2, tick 14)
     diante do Batuta em letterbox 720x720 sem
     esticar.
Sprites reais aprovados, inclinacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.60.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_HIT2': 'hit2', 'POSE_CAIR2': 'cair2',
       'POSE_PULAR2': 'pular2'}
ALT = {'hit2': 212, 'cair2': 154, 'pular2': 194}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\{{(.*?)\}};", SRC, re.S)
    clip = []
    for q in re.findall(
            r"\{(POSE_\w+),\s*(-?[\d.]+)f,([\d.]+)f,([\d.]+)f,"
            r"\s*(-?[\d.]+)f,([\d.]+)f,(-?[\d.]+)f\}",
            m.group(1)):
        clip.append((ARQ[q[0]], float(q[1]), float(q[2]),
                     float(q[3]), float(q[4]), float(q[6])))
    assert len(clip) == n, (nome, len(clip))
    return clip


HITA = ler_clip('CLIP_APANHAR_AEREO', 17)


def poe_clip(im, pers, clip, tick, cx, chao, escala=1.0,
             espelhar=False, alfa=255):
    """Sprite do tick com dx/dy/esc/inclinacao do clip,
    igual ao jogo: angulo de tela = rot*facing (horario
    positivo; PIL gira anti-horario, dai o sinal) e dx
    de recuo contra o facing."""
    pose, dy, escx, escy, rot, dx = clip[tick]
    alt = round(ALT[pose] * escala * escy)
    sp = sprite(pers, pose, alt, espelhar)
    if escx != 1.0:
        sp = sp.resize((round(sp.width * escx), sp.height),
                       Image.LANCZOS)
    if alfa < 255:
        a = sp.getchannel('A').point(lambda v: v * alfa // 255)
        sp.putalpha(a)
    facing = -1 if espelhar else 1
    ang = rot * facing
    gir = sp.rotate(-ang, expand=True, resample=Image.BICUBIC)
    cy = chao - alt // 2 + round(dy * 2 / 3 * escala)
    cx += round(facing * dx * 2 / 3 * escala)
    im.alpha_composite(gir, (cx - gir.width // 2,
                             cy - gir.height // 2))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 253 tira de filme: hit aereo 17 ticks em 2 fileiras (9+8)
im, d = fundo()
d.text((320, 78), 'HIT AEREO: 17 SUBQUADROS',
       font=fonte(24), fill=AMARELO, anchor='ma')
for tick in range(17):
    col, lin = (tick, 0) if tick < 9 else (tick - 9, 1)
    cx = 48 + col * 68 if lin == 0 else 90 + col * 68
    chao = 230 if lin == 0 else 352
    d.rectangle([cx - 33, chao - 98, cx + 33, chao + 16],
                outline=(90, 70, 140, 255), width=1)
    poe_clip(im, 'guigo', HITA, tick, cx, chao, escala=0.36)
    d.text((cx, chao + 17), str(tick), font=fonte(9),
           fill=BRANCO, anchor='ma')
placa(d, 'SNAP, TOMBA PRA TRAS, ABRE NO AR',
      'MESMO PROGRESSO DA REACAO - SEM SPRITE NOVO')
salva(im, '253-clip-hit-aereo-17-subquadros.png')

# 254 Darkness tombando no ar depois do anti-aereo do Alex
im, d = fundo()
poe_clip(im, 'guigo', HITA, 6, 332, 284, alfa=40)
poe_clip(im, 'guigo', HITA, 9, 300, 300)
poe(im, 'alex', 'chute', 470, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.74, 'alex', 'ALEX', 0.88)
d.text((320, 96), 'HIT AEREO!', font=fonte(34),
       fill=(74, 222, 128), anchor='ma')
placa(d, 'TOMBA PRA TRAS: ROT -15,9, DY -10',
      '17 SUBQUADROS - CAIXA 52X196 IGUAL A DE ANTES')
salva(im, '254-clip-hit-aereo-darkness-tomba-alex.png')

# 255 letterbox: Mushi abrindo em pose aerea diante do Batuta
im, d = fundo()
poe_clip(im, 'mushi', HITA, 11, 402, 252, espelhar=True,
         alfa=40)
poe_clip(im, 'mushi', HITA, 14, 330, 292, espelhar=True)
poe(im, 'rodolpho', 'soco', 175, 398)
hud(im, d, 'mushi', 'MUSHI', 0.62, 'rodolpho', 'BATUTA', 0.85)
d.text((215, 96), 'JUGGLE!', font=fonte(34),
       fill=(74, 222, 128), anchor='ma')
placa(d, 'ABRE EM POSE AEREA, AINDA INCLINADO',
      'SEM GUARDA EM PE NO AR - EMENDA NO PULO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '255-clip-hit-aereo-mushi-abre-letterbox-720.png')
print('renders 253-255 ok')
