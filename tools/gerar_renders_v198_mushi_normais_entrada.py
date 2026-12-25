#!/usr/bin/env python3
"""Renders-espelho 364-366 (R36S v1.98.0 CLIPS DO MUSHI 2 --
NORMAIS DELE E ENTRADA DO ROUND, continua o 6o e ultimo da
ordem um-personagem-por-vez; Agarrao/Judo v1.97.0).
364: tira de filme dos normais (soco curto/chute/CD) e da
     entrada falante do Mushi, transformacao de cada tick
     lida do main.c.
365: Mushi no snap do Empurrao CD (CLIP_CD_MUSHI tick 14,
     rot +6,2) diante do Piu apanhando.
366: Mushi no gesto falante da entrada (CLIP_ENTRADA_MUSHI
     tick 26, rot -4,2, maos abertas falando) diante do
     Darkness, em letterbox 720x720 sem esticar.
Sprites reais aprovados (camiseta vermelha, sem avental,
magrinho; poses dos normais/entrada limpas, sem raio --
o raio mora so em especial/vitoria), transformacao em
torno do centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.98.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE25': 'idle25', 'POSE_SOC02': 'soco2',
       'POSE_SOCO': 'soco', 'POSE_SOC015': 'soco15',
       'POSE_SOC025': 'soco25', 'POSE_AGACH': 'agachar',
       'POSE_AGACH15': 'agachar15', 'POSE_AGACH25': 'agachar25',
       'POSE_AGACH2': 'agachar2', 'POSE_CHUTE15': 'chute15',
       'POSE_CHUTE2': 'chute2', 'POSE_CHUTE': 'chute',
       'POSE_CHUTE25': 'chute25', 'POSE_TAUNT': 'taunt',
       'POSE_TAUNT15': 'taunt15', 'POSE_TAUNT2': 'taunt2',
       'POSE_TAUNT25': 'taunt25'}
ALT = {'idle2': 216, 'idle3': 216, 'idle25': 216,
       'soco2': 214, 'soco': 202, 'soco15': 214,
       'soco25': 214, 'agachar': 132, 'agachar15': 132,
       'agachar25': 142, 'agachar2': 142, 'chute15': 210,
       'chute2': 210, 'chute': 206, 'chute25': 210,
       'taunt': 208, 'taunt15': 208, 'taunt2': 214,
       'taunt25': 214, 'hit2': 212}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\{{(.*?)\}};", SRC, re.S)
    clip = []
    for q in re.findall(
            r"\{(POSE_\w+)\s*,\s*(-?[\d.]+)f,([\d.]+)f,([\d.]+)f,"
            r"\s*(-?[\d.]+)f,([\d.]+)f,\s*(-?[\d.]+)f\}",
            m.group(1)):
        clip.append((ARQ[q[0]], float(q[1]), float(q[2]),
                     float(q[3]), float(q[4]), float(q[5]),
                     float(q[6])))
    assert len(clip) == n, (nome, len(clip))
    return clip


SOCO = ler_clip('CLIP_SOCO_MUSHI', 19)
SOCO_B = ler_clip('CLIP_SOCO_BAIXO_MUSHI', 19)
CHUTE = ler_clip('CLIP_CHUTE_MUSHI', 30)
RAST = ler_clip('CLIP_CHUTE_BAIXO_MUSHI', 30)
CD = ler_clip('CLIP_CD_MUSHI', 38)
ENT = ler_clip('CLIP_ENTRADA_MUSHI', 60)
assert SOCO[4][4] == -3.40 and SOCO[5][0] == 'soco'
assert SOCO[5][4] == 4.60 and SOCO_B[5][4] == 3.80
assert CHUTE[8][0] == 'chute2' and CHUTE[9][4] == 5.20
assert RAST[9][4] == 4.50
assert CD[13][4] == -4.60 and CD[14][4] == 6.20
assert ENT[26][0] == 'taunt2' and ENT[26][4] == -4.20
assert ENT[33][4] == -4.00
assert all(q[2] <= 1.000
           for c in (SOCO, SOCO_B, CHUTE, RAST, CD, ENT)
           for q in c)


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


# 364 tira de filme: normais + entrada do Mushi
im, d = fundo()
d.text((320, 64), 'MUSHI: NORMAIS E ENTRADA',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('NORMAIS', [(SOCO, 4, 'PLANTA'), (SOCO, 5, 'SOCO!'),
                 (SOCO_B, 5, 'BAIXO!'), (CHUTE, 8, 'RECOLHE'),
                 (CHUTE, 9, 'CHUTE!'), (CD, 14, 'CD!')]),
    ('ENTRADA', [(ENT, 5, 'RECOLHE'), (ENT, 13, 'ABRE'),
                 (ENT, 26, 'FALA!'), (ENT, 33, 'DE NOVO'),
                 (ENT, 44, 'REABRE'), (ENT, 59, 'GUARDA')]),
]
for lin, (rotulo, itens) in enumerate(linhas):
    chao = 216 if lin == 0 else 362
    d.text((14, chao - 118), rotulo, font=fonte(11),
           fill=(110, 220, 255), anchor='la')
    for col, (clip, tick, nome) in enumerate(itens):
        cx = 92 + col * 92
        d.rectangle([cx - 42, chao - 104, cx + 42, chao + 15],
                    outline=(90, 70, 140, 255), width=1)
        # snap startup->ativo e seco no jogo
        snap = (clip, tick) in [(SOCO, 5), (SOCO_B, 5),
                                (CHUTE, 9), (RAST, 9), (CD, 14)]
        ant = None if tick == 0 or snap else clip[tick - 1][0]
        poe_clip(im, 'mushi', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '196 SUBQUADROS, 6 CLIPS DO MUSHI',
      'POSES LIMPAS, SEM RAIO - SEM SPRITE NOVO')
salva(im, '364-clips-mushi-normais-entrada.png')

# 365 Mushi no snap do CD diante do Piu apanhando
im, d = fundo()
poe(im, 'piu', 'hit2', 470, 398, espelhar=True)
poe_clip(im, 'mushi', CD, 14, 215, 398)  # snap seco
hud(im, d, 'mushi', 'MUSHI', 0.88, 'piu', 'PIU', 0.62)
d.text((320, 96), 'EMPURRÃO CD!', font=fonte(30),
       fill=(249, 115, 22), anchor='ma')
placa(d, 'PLANTA ROT -4,6, EMPURRA +6,2',
      '38F - DERRUBA LONGE, CAIXA IGUAL')
salva(im, '365-clip-cd-mushi-piu.png')

# 366 letterbox: gesto falante da entrada diante do Darkness
im, d = fundo()
poe(im, 'guigo', 'idle2', 470, 398, espelhar=True)
poe_clip(im, 'mushi', ENT, 26, 215, 398,
         pose_ant=ENT[25][0])
hud(im, d, 'mushi', 'MUSHI', 1.0, 'guigo', 'DARKNESS', 1.0)
d.text((320, 96), 'ROUND 1!', font=fonte(30),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'ENTRADA FALANTE: ROT -4,2',
      '60F, DUAS FRASES - ASSENTA NA GUARDA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '366-clip-entrada-mushi-letterbox-720.png')
print('renders 364-366 ok')
