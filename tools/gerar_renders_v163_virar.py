#!/usr/bin/env python3
"""Renders-espelho 259-261 (R36S v1.63.0 CLIP VIRAR).

259: tira de filme dos 9 subquadros do virar de
     lado (Darkness, pose+escX+fantasma do lado
     antigo de cada tick do CLIP_VIRAR lido do
     main.c).
260: Darkness no perfil da virada (tick 3, andar,
     escX 0,915, fantasma do lado antigo alfa 34)
     depois que o Alex cruzou pra esquerda dele.
261: Nuscas assentando na guarda (idle25, tick 7,
     escX 0,985) diante do Mushi em letterbox
     720x720 sem esticar.
Sprites reais aprovados, escX em torno do centro
igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.63.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_ANDAR2': 'andar2', 'POSE_ANDAR25': 'andar25',
       'POSE_ANDAR': 'andar', 'POSE_ANDAR15': 'andar15',
       'POSE_IDLE3': 'idle3', 'POSE_IDLE25': 'idle25',
       'POSE_IDLE2': 'idle2'}
ALT = {'andar2': 212, 'andar25': 212, 'andar': 212,
       'andar15': 212, 'idle3': 216, 'idle25': 216,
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


VIRA = ler_clip('CLIP_VIRAR', 9)
assert VIRA[3][2] == 0.915 and VIRA[8][2] == 1.0


def poe_clip(im, pers, clip, tick, cx, chao, escala=1.0,
             espelhar=False, alfa=255):
    """Sprite do tick com escX do clip, igual ao jogo:
    aperta em torno do centro, pes no chao, dx/dy/rot
    neutros no virar."""
    pose, dy, escx, escy, rot, ghost, dx = clip[tick]
    alt = round(ALT[pose] * escala * escy)
    sp = sprite(pers, pose, alt, espelhar)
    if escx != 1.0:
        sp = sp.resize((round(sp.width * escx), sp.height),
                       Image.LANCZOS)
    if alfa < 255:
        a = sp.getchannel('A').point(lambda v: v * alfa // 255)
        sp.putalpha(a)
    im.alpha_composite(sp, (cx - sp.width // 2, chao - alt))


def poe_virando(im, pers, tick, cx, chao, escala=1.0,
                espelhar=False):
    """Corpo novo + fantasma do lado antigo atras, com
    o alfa do ghost do tick (64 -> 0), igual ao jogo."""
    alfa = int(VIRA[tick][5] * 255)
    if alfa > 0:
        poe_clip(im, pers, VIRA, tick, cx, chao, escala,
                 espelhar=not espelhar, alfa=alfa)
    poe_clip(im, pers, VIRA, tick, cx, chao, escala,
             espelhar=espelhar)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 259 tira de filme: virar 9 ticks em 2 fileiras (5+4)
im, d = fundo()
d.text((320, 72), 'VIRAR DE LADO: 9 SUBQUADROS',
       font=fonte(24), fill=AMARELO, anchor='ma')
for tick in range(9):
    col, lin = (tick, 0) if tick < 5 else (tick - 5, 1)
    cx = 76 + col * 122 if lin == 0 else 137 + col * 122
    chao = 218 if lin == 0 else 356
    d.rectangle([cx - 56, chao - 112, cx + 56, chao + 16],
                outline=(90, 70, 140, 255), width=1)
    poe_virando(im, 'guigo', tick, cx, chao, escala=0.50)
for tick in range(9):
    col, lin = (tick, 0) if tick < 5 else (tick - 5, 1)
    cx = 76 + col * 122 if lin == 0 else 137 + col * 122
    chao = 218 if lin == 0 else 356
    d.text((cx, chao + 3),
           f"{tick} escX {VIRA[tick][2]:.3f}".replace('.', ','),
           font=fonte(10), fill=BRANCO, anchor='ma')
placa(d, 'PASSO, PERFIL APERTANDO, GUARDA ASSENTA',
      'MESMAS POSES DE ANTES - SEM SPRITE NOVO')
salva(im, '259-clip-virar-9-subquadros.png')

# 260 Darkness no perfil depois do cruzado do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 205, 398)
poe_virando(im, 'guigo', 3, 425, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.88)
d.text((320, 96), 'VIROU DE LADO!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'PERFIL DA VIRADA: ESCX 0,915 NO CONTATO',
      '9 SUBQUADROS - CAIXA 52X196 IGUAL A DE ANTES')
salva(im, '260-clip-virar-darkness-perfil-alex.png')

# 261 letterbox: Nuscas assentando na guarda diante do Mushi
im, d = fundo()
poe(im, 'mushi', 'idle2', 225, 398)
poe_virando(im, 'nuscas', 7, 420, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.85, 'nuscas', 'NUSCAS', 0.74)
d.text((320, 96), 'GUARDA ASSENTANDO!', font=fonte(30),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'ASSENTA NA GUARDA, ESCX VOLTANDO A 1,000',
      'FANTASMA DO LADO ANTIGO JA SUMIU')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '261-clip-virar-nuscas-assenta-letterbox-720.png')
print('renders 259-261 ok')
