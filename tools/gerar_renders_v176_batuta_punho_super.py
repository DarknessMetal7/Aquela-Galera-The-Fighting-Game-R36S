#!/usr/bin/env python3
"""Renders-espelho 298-300 (R36S v1.76.0 CLIPS DO
BATUTA 1: PUNHO SISMICO + ONDA SISMICA GIGANTE).

298: tira de filme do sistema: Punho Sismico
     comprime/snap, chamada do super comprimida,
     super snap e sequencia recomprimindo pro
     proximo impacto, transformacao de cada tick
     lida do main.c.
299: Batuta soltando a onda (CLIP_PUNHO_BATUTA
     tick 18, snap, rot +4,8) diante do Alex,
     onda desenhada igual a do jogo.
300: Batuta no snap da ONDA SISMICA GIGANTE
     (CLIP_SUPER_BATUTA tick 20, rot +5,6) diante
     do Alex apanhando, em letterbox 720x720
     sem esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import math
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.76.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_SOC02': 'soco2',
       'POSE_SOCO': 'soco', 'POSE_SOC015': 'soco15',
       'POSE_SOC025': 'soco25'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'soco2': 214, 'soco': 202, 'soco15': 214,
       'soco25': 214, 'hit2': 212}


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


PUN = ler_clip('CLIP_PUNHO_BATUTA', 46)
CHAM = ler_clip('CLIP_SUPER_BATUTA_CHAMADA', 30)
SUP = ler_clip('CLIP_SUPER_BATUTA', 58)
SEQ = ler_clip('CLIP_SUPER_BATUTA_SEQ', 9)
assert PUN[17][4] == -4.6 and PUN[18][0] == 'soco'
assert PUN[18][4] == 4.8 and CHAM[29][4] == -5.2
assert SUP[19][4] == -6.0 and SUP[20][4] == 5.6
assert SEQ[0][4] == 5.0 and SEQ[8][4] == -5.0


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


def onda(d, x, y, esc=1.0):
    # arcos sismicos igual ao desenhaProjeteis do jogo
    cores = [(220, 38, 38), (249, 115, 22), (250, 204, 21)]
    for k in range(3):
        pts = []
        for seg in range(13):
            t = seg / 12.0
            pts.append((x + esc * (-26 + k * 15 +
                        18 * math.sin(t * math.pi)),
                        y - 26 * esc + 52 * esc * t))
        d.line(pts, fill=cores[k] + (255,),
               width=max(2, round((8 - k) * esc / 1.58)) if esc > 1 else 5 - k)
    d.polygon([(x - 4 * esc, y - 7 * esc),
               (x + 22 * esc, y),
               (x - 4 * esc, y + 7 * esc)],
              fill=(255, 240, 200, 255))
    d.polygon([(x + 2 * esc, y - 4 * esc),
               (x + 16 * esc, y),
               (x + 2 * esc, y + 4 * esc)],
              fill=(249, 115, 22, 255))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 298 tira de filme: Punho Sismico + super do Batuta
im, d = fundo()
d.text((320, 64), 'BATUTA: PUNHO E ONDA GIGANTE',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('PUNHO', [(PUN, 8, 'CARREGA'), (PUN, 17, 'COMPRIME'),
               (PUN, 18, 'SOLTA!'), (PUN, 21, 'ESTRONDO'),
               (PUN, 31, 'RECUA'), (PUN, 45, 'GUARDA')]),
    ('SUPER', [(CHAM, 15, 'CHAMADA'), (CHAM, 29, 'COMPRIMIDO'),
               (SUP, 19, 'PREPARO'), (SUP, 20, 'GIGANTE!'),
               (SEQ, 0, 'IMPACTO 2'), (SEQ, 8, 'RECOMPRIME')]),
]
for lin, (rotulo, itens) in enumerate(linhas):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, (clip, tick, nome) in enumerate(itens):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        # snap startup->lancamento e seco no jogo
        snap = (clip, tick) in [(PUN, 18), (SUP, 20)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'rodolpho', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '143 SUBQUADROS, 4 CLIPS DO BATUTA',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '298-clips-batuta-punho-super.png')

# 299 Batuta soltando a onda diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 470, 398, espelhar=True)
poe_clip(im, 'rodolpho', PUN, 18, 215, 398)  # snap seco
onda(d, 330, 398 - 96)
hud(im, d, 'rodolpho', 'BATUTA', 0.88, 'alex', 'ALEX', 0.72)
d.text((320, 96), 'PUNHO SÍSMICO!', font=fonte(30),
       fill=(249, 115, 22), anchor='ma')
placa(d, 'CARGA ROT -4,6 COM TREMOR, SOLTA +4,8',
      '46F - CUSTO 30 - ARMADURA, CAIXA IGUAL')
salva(im, '299-clip-punho-batuta-alex.png')

# 300 letterbox: snap da Onda Gigante diante do Alex
im, d = fundo()
poe(im, 'alex', 'hit2', 470, 398, espelhar=True)
poe_clip(im, 'rodolpho', SUP, 20, 215, 398)  # snap seco
onda(d, 345, 398 - 96, esc=1.58)
hud(im, d, 'rodolpho', 'BATUTA', 0.74, 'alex', 'ALEX', 0.38)
d.text((320, 96), 'ONDA SÍSMICA GIGANTE!', font=fonte(28),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'SUPER: CHAMADA ROT -5,2, SNAP +5,6',
      'ONDA 5 IMPACTOS - CAIXA 52X196 IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '300-clip-super-batuta-letterbox-720.png')
print('renders 298-300 ok')
