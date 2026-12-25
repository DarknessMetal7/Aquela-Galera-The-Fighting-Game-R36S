#!/usr/bin/env python3
"""Renders-espelho 280-282 (R36S v1.70.0 CLIPS DO
DARKNESS: GARRAS DAS TREVAS + GARRAS DO ECLIPSE).

280: tira de filme do sistema: garra E1 recolhe/
     snap, E2 baixa snap, E3 snap, chamada do
     super recolhida, super snap e sequencia
     recolhendo pro proximo golpe, transformacao
     de cada tick lida do main.c.
281: Darkness rasgando a E3 (CLIP_GARRA_DARK3
     tick 10, especial, rot +4,75) diante do Alex.
282: Darkness no snap do GARRAS DO ECLIPSE
     (CLIP_SUPER_DARK tick 12, rot +5,13) diante
     do Alex apanhando, em letterbox 720x720
     sem esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.70.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_ESP2': 'especial2',
       'POSE_ESP': 'especial', 'POSE_ESP15': 'especial15',
       'POSE_ESP25': 'especial25', 'POSE_SOCO': 'soco'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'especial2': 214, 'especial': 208,
       'especial15': 214, 'especial25': 214, 'soco': 202,
       'hit2': 212}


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


G1 = ler_clip('CLIP_GARRA_DARK1', 26)
G2 = ler_clip('CLIP_GARRA_DARK2', 25)
G3 = ler_clip('CLIP_GARRA_DARK3', 36)
CHAM = ler_clip('CLIP_SUPER_DARK_CHAMADA', 30)
SUP = ler_clip('CLIP_SUPER_DARK', 62)
SEQ = ler_clip('CLIP_SUPER_DARK_SEQ', 9)
assert G1[7][4] == -3.2 and G1[8][0] == 'especial'
assert G2[7][0] == 'soco' and G3[10][4] == 4.75
assert CHAM[29][0] == 'especial2' and CHAM[29][4] == -4.2
assert SUP[12][4] == 5.13 and SEQ[8][4] == -4.2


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


# 280 tira de filme: rekka + super do Darkness
im, d = fundo()
d.text((320, 64), 'DARKNESS: GARRAS E ECLIPSE',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('GARRA', [(G1, 7, 'E1 RECOLHE'), (G1, 8, 'E1 RASGA'),
               (G2, 6, 'E2 RECOLHE'), (G2, 7, 'E2 BAIXA'),
               (G3, 9, 'E3 RECOLHE'), (G3, 10, 'E3 DERRUBA')]),
    ('SUPER', [(CHAM, 15, 'CHAMADA'), (CHAM, 29, 'RECOLHIDO'),
               (SUP, 11, 'PREPARO'), (SUP, 12, 'ECLIPSE!'),
               (SEQ, 0, 'GOLPE 2'), (SEQ, 8, 'RECOLHE')]),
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
        snap = (clip, tick) in [(G1, 8), (G2, 7), (G3, 10),
                                (SUP, 12)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'guigo', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '188 SUBQUADROS, 6 CLIPS DO DARKNESS',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '280-clips-darkness-garras-super.png')

# 281 Darkness rasgando a E3 diante do Alex
im, d = fundo()
poe(im, 'alex', 'hit2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', G3, 10, 225, 398)  # snap seco
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'alex', 'ALEX', 0.62)
d.text((320, 96), 'GARRAS DAS TREVAS!', font=fonte(30),
       fill=(192, 132, 252), anchor='ma')
placa(d, 'E3: RECOLHE ROT -4,0, RASGA +4,8',
      '36F - CUSTO 16 - DERRUBA, CAIXA IGUAL')
salva(im, '281-clip-garra-e3-darkness-alex.png')

# 282 letterbox: snap do super diante do Alex
im, d = fundo()
poe(im, 'alex', 'hit2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', SUP, 12, 225, 398)  # snap seco
hud(im, d, 'guigo', 'DARKNESS', 0.74, 'alex', 'ALEX', 0.38)
d.text((320, 96), 'GARRAS DO ECLIPSE!', font=fonte(30),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'SUPER: CHAMADA ROT -4,2, SNAP +5,1',
      '5 GARRAS NO CHAO - CAIXA 52X196 IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '282-clip-super-darkness-letterbox-720.png')
print('renders 280-282 ok')
