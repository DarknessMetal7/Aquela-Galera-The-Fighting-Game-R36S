#!/usr/bin/env python3
"""Renders-espelho 271-273 (R36S v1.67.0 DASH FRENTE/FREADA).

271: tira de filme dos 11 subquadros do arranque
     do dash pra frente (Darkness, pose de
     referencia+rot/dy/ghost de cada tick do clip
     lido do main.c; no jogo a pose e a do ciclo
     vivo da corrida, a transformacao e esta).
272: Darkness no disparo do arranque (tick 4,
     correr2, rot +9) diante do Alex.
273: Nuscas freando pra guarda (CLIP_FREIO
     tick 4 sobre a pose viva bloquear) diante
     do Mushi em letterbox 720x720 sem esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.67.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_ANDAR3': 'andar3',
       'POSE_ANDAR25': 'andar25', 'POSE_ANDAR2': 'andar2',
       'POSE_ANDAR15': 'andar15', 'POSE_ANDAR': 'andar',
       'POSE_IDLE25': 'idle25', 'POSE_CORRER': 'correr',
       'POSE_CORRER2': 'correr2', 'POSE_CORRER3': 'correr3'}
ALT = {'idle2': 216, 'idle25': 216, 'andar': 212,
       'andar15': 212, 'andar2': 212, 'andar25': 212,
       'andar3': 212, 'correr': 198, 'correr2': 208,
       'correr3': 208, 'bloquear': 200}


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


DASH = ler_clip('CLIP_DASH_FRENTE', 11)
FREIO = ler_clip('CLIP_FREIO', 12)
assert DASH[4][0] == 'correr2' and DASH[4][4] == 9.0
assert DASH[5][1] == -9.0 and DASH[10][4] == 0.8
assert FREIO[4][4] == 8.0 and FREIO[11][4] == 0.0


def poe_quadro(im, pers, quadro, cx, chao, escala=1.0,
               espelhar=False, alfa=255, pose_forcada=None):
    """Sprite do subquadro com escX/escY/rot/dy do
    clip, igual ao jogo: escala em torno do
    centro, dy*2/3 px (altura 216) na escala."""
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
    im.alpha_composite(
        sp, (cx - sp.width // 2,
             chao - alt + round(dy * 0.667 * escala)))


def poe_clip(im, pers, clip, tick, cx, chao, escala=1.0,
             espelhar=False, pose_ant=None,
             pose_forcada=None):
    """Fantasma do inbetween atras (teto ghost do
    tick) + corpo do subquadro, igual ao jogo."""
    alfa = int(clip[tick][5] * 255)
    if alfa > 0 and pose_ant and pose_ant != (
            pose_forcada or clip[tick][0]):
        poe_quadro(im, pers, clip[tick], cx, chao, escala,
                   espelhar=espelhar, alfa=alfa,
                   pose_forcada=pose_ant)
    poe_quadro(im, pers, clip[tick], cx, chao, escala,
               espelhar=espelhar, pose_forcada=pose_forcada)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 271 tira de filme: impulso/disparo (0-5) + emenda (6-10)
im, d = fundo()
d.text((320, 64), 'DASH PRA FRENTE: 11 SUBQUADROS',
       font=fonte(22), fill=AMARELO, anchor='ma')
for lin, (ticks, rotulo) in enumerate(
        [(range(0, 6), 'IMPULSO'), (range(6, 11), 'EMENDA')]):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, tick in enumerate(ticks):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        ant = None if tick == 0 else DASH[tick - 1][0]
        poe_clip(im, 'guigo', DASH, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
    for col, tick in enumerate(ticks):
        cx = 92 + col * 92
        d.text((cx, chao + 17),
               f"{tick} +{DASH[tick][4]:.1f}".replace('.', ','),
               font=fonte(9), fill=BRANCO, anchor='ma')
placa(d, 'ARRANQUE: GUARDA, IMPULSO, DISPARO +9',
      'SOBRE O CICLO VIVO - SEM SPRITE NOVO')
salva(im, '271-clip-dash-frente-11-subquadros.png')

# 272 Darkness no disparo do arranque diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', DASH, 4, 225, 398, pose_ant='correr3')
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.88)
d.text((320, 96), 'DASH PRA FRENTE!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'DISPARO DO ARRANQUE: TRONCO +9, VOO',
      '11 SUBQUADROS - CAIXA 52X196 IGUAL A DE ANTES')
salva(im, '272-clip-dash-frente-darkness-disparo-alex.png')

# 273 letterbox: Nuscas freando pra guarda diante do Mushi
im, d = fundo()
poe(im, 'mushi', 'idle2', 225, 398)
poe_clip(im, 'nuscas', FREIO, 4, 420, 398, espelhar=True,
         pose_ant='correr3', pose_forcada='bloquear')
hud(im, d, 'mushi', 'MUSHI', 0.85, 'nuscas', 'NUSCAS', 0.74)
d.text((320, 96), 'FREADA PRA GUARDA!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'FREADA NAS SAIDAS: GUARDA/ANDAR/RECUAR',
      'CLIP DO FREIO SOBRE A POSE VIVA DA SAIDA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '273-clip-freada-nuscas-guarda-letterbox-720.png')
print('renders 271-273 ok')
