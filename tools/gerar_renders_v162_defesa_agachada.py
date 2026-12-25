#!/usr/bin/env python3
"""Renders-espelho 256-258 (R36S v1.62.0 CLIP DEFESA
AGACHADA).
256: tira de filme dos 13 subquadros da defesa
     agachada (Darkness, pose+dx/dy+inclinacao de
     cada tick do CLIP_BLOQUEAR_AGACHADO lido do
     main.c).
257: Darkness recebendo fundo (tick 0, dx -6,
     rot -4) o chute baixo do Alex, aviso
     DEFESA BAIXA!.
258: Nuscas assentando na guarda baixa (agachar2,
     tick 12) diante do Mushi em letterbox 720x720
     sem esticar.
Sprites reais aprovados, inclinacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.62.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_AGACH': 'agachar', 'POSE_AGACH2': 'agachar2'}
ALT = {'agachar': 132, 'agachar2': 142}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\{{(.*?)\}};", SRC, re.S)
    clip = []
    for q in re.findall(
            r"\{(POSE_\w+),\s*(-?[\d.]+)f,([\d.]+)f,([\d.]+)f,"
            r"\s*(-?[\d.]+)f,([\d.]+)f,\s*(-?[\d.]+)f\}",
            m.group(1)):
        clip.append((ARQ[q[0]], float(q[1]), float(q[2]),
                     float(q[3]), float(q[4]), float(q[6])))
    assert len(clip) == n, (nome, len(clip))
    return clip


BLOQ = ler_clip('CLIP_BLOQUEAR_AGACHADO', 13)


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


# 256 tira de filme: defesa agachada 13 ticks em 2 fileiras (7+6)
im, d = fundo()
d.text((320, 78), 'DEFESA AGACHADA: 13 SUBQUADROS',
       font=fonte(24), fill=AMARELO, anchor='ma')
for tick in range(13):
    col, lin = (tick, 0) if tick < 7 else (tick - 7, 1)
    cx = 62 + col * 86 if lin == 0 else 105 + col * 86
    chao = 218 if lin == 0 else 340
    d.rectangle([cx - 41, chao - 98, cx + 41, chao + 16],
                outline=(90, 70, 140, 255), width=1)
    poe_clip(im, 'guigo', BLOQ, tick, cx, chao, escala=0.62)
for tick in range(13):
    col, lin = (tick, 0) if tick < 7 else (tick - 7, 1)
    cx = 62 + col * 86 if lin == 0 else 105 + col * 86
    chao = 218 if lin == 0 else 340
    d.text((cx, chao + 3), str(tick), font=fonte(10),
           fill=BRANCO, anchor='ma')
placa(d, 'RECEBE FUNDO, CEDE, ASSENTA NA GUARDA BAIXA',
      'MESMO PROGRESSO DA REACAO - SEM SPRITE NOVO')
salva(im, '256-clip-defesa-agachada-13-subquadros.png')

# 257 Darkness recebendo fundo o chute baixo do Alex
im, d = fundo()
poe_clip(im, 'guigo', BLOQ, 0, 295, 398)
poe(im, 'alex', 'chute', 435, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.88)
d.text((320, 96), 'DEFESA BAIXA!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'RECEBE FUNDO: DX -6, ROT -4, DY +2',
      '13 SUBQUADROS - CAIXA 56X124 IGUAL A DE ANTES')
salva(im, '257-clip-defesa-agachada-darkness-fundo-alex.png')

# 258 letterbox: Nuscas assentando na guarda baixa diante do Mushi
im, d = fundo()
poe_clip(im, 'nuscas', BLOQ, 12, 410, 398, espelhar=True)
poe(im, 'mushi', 'soco', 225, 398)
hud(im, d, 'mushi', 'MUSHI', 0.85, 'nuscas', 'NUSCAS', 0.74)
d.text((320, 96), 'GUARDA BAIXA!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'ASSENTA NA GUARDA BAIXA, DX/ROT/DY ZERO',
      'PRONTO PRO MIXUP - SEM LEVANTAR NO BLOCKSTUN')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '258-clip-defesa-agachada-nuscas-assenta-letterbox-720.png')
print('renders 256-258 ok')
