#!/usr/bin/env python3
"""Renders-espelho 274-276 (R36S v1.68.0 CAIR/LEVANTAR).

274: tira de filme do sistema: cair no ar
     (ticks 0/4/8/11/13/15 do CLIP_CAIR_AR) e
     chao/rolamento/levantar (CLIP_CAIR_CHAO
     1/7/19, CLIP_ROLAMENTO 5, CLIP_LEVANTAR
     6/13), transformacao de cada tick lida do
     main.c.
275: Darkness tombando no ar (CLIP_CAIR_AR
     tick 11, cair25, rot -16,5) diante do Alex.
276: Nuscas no balanco do rolamento de
     recuperacao (CLIP_ROLAMENTO tick 5, rot -16,
     escX 0,940) diante do Mushi em letterbox
     720x720 sem esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.68.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_CAIR': 'cair', 'POSE_CAIR2': 'cair2',
       'POSE_CAIR15': 'cair15', 'POSE_CAIR25': 'cair25',
       'POSE_LEVANTAR': 'levantar',
       'POSE_LEVANTAR15': 'levantar15',
       'POSE_LEVANTAR25': 'levantar25',
       'POSE_AGACH2': 'agachar2', 'POSE_AGACH25': 'agachar25',
       'POSE_AGACH15': 'agachar15', 'POSE_AGACH': 'agachar',
       'POSE_IDLE3': 'idle3'}
ALT = {'cair': 46, 'cair2': 154, 'cair15': 154,
       'cair25': 154, 'levantar': 120,
       'levantar15': 120, 'levantar25': 120,
       'agachar2': 142, 'agachar25': 142, 'agachar15': 132,
       'agachar': 132, 'idle3': 216, 'idle2': 216}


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


AR = ler_clip('CLIP_CAIR_AR', 16)
CHAO = ler_clip('CLIP_CAIR_CHAO', 34)
ROL = ler_clip('CLIP_ROLAMENTO', 16)
LEV = ler_clip('CLIP_LEVANTAR', 14)
assert AR[11][0] == 'cair25' and AR[11][4] == -16.5
assert AR[15][0] == 'cair' and AR[15][4] == -4.0
assert CHAO[1][3] == 0.955 and CHAO[33][0] == 'levantar'
assert ROL[5][4] == -16.0 and ROL[5][2] == 0.940
assert LEV[6][4] == 3.6 and LEV[13][0] == 'idle3'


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
    ang = rot * (-1 if espelhar else 1)
    if ang:
        sp = sp.rotate(-ang, resample=Image.BICUBIC,
                       expand=True)
    if alfa < 255:
        a = sp.getchannel('A').point(lambda v: v * alfa // 255)
        sp.putalpha(a)
    im.alpha_composite(
        sp, (cx - sp.width // 2,
             chao - alt + round(dy * 0.667 * escala)
             - (sp.height - alt) // 2))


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


# 274 tira de filme: cair no ar + chao/rolar/levantar
im, d = fundo()
d.text((320, 64), 'CAIR E LEVANTAR: 4 CLIPS', font=fonte(22),
       fill=AMARELO, anchor='ma')
linhas = [
    ('AR', [(AR, t, f'AR {t}') for t in (0, 4, 8, 11, 13, 15)]),
    ('CHAO', [(CHAO, 1, 'IMPACTO'), (CHAO, 7, 'DEITADO'),
              (CHAO, 19, 'SENTA'), (ROL, 5, 'ROLA'),
              (LEV, 6, 'APOIA'), (LEV, 13, 'GUARDA')]),
]
for lin, (rotulo, itens) in enumerate(linhas):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, (clip, tick, nome) in enumerate(itens):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        ant = None if tick == 0 else clip[tick - 1][0]
        poe_clip(im, 'guigo', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, 'TOMBA, BATE, ROLA E LEVANTA',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '274-clips-cair-levantar-sistema.png')

# 275 Darkness tombando no ar diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', AR, 11, 225, 268, pose_ant='cair15')
hud(im, d, 'guigo', 'DARKNESS', 0.62, 'alex', 'ALEX', 0.88)
d.text((320, 96), 'DERRUBADO!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'CAIR NO AR: TOMBO ATE -16,5, ACHATA -4',
      '16 SUBQUADROS PELO VY - CAIXA 52X196 IGUAL')
salva(im, '275-clip-cair-ar-darkness-tomba-alex.png')

# 276 letterbox: Nuscas rolando pra longe do Mushi
im, d = fundo()
poe(im, 'mushi', 'idle2', 225, 398)
poe_clip(im, 'nuscas', ROL, 5, 430, 398, espelhar=True,
         pose_ant='cair')
hud(im, d, 'mushi', 'MUSHI', 0.85, 'nuscas', 'NUSCAS', 0.64)
d.text((320, 96), 'ROLAMENTO!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'ROLAMENTO: BALANCO -16, PERFIL 0,940',
      'GIRO PELO RUMO DO ROLO - CAIXA 112X38 IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '276-clip-rolamento-nuscas-letterbox-720.png')
print('renders 274-276 ok')
