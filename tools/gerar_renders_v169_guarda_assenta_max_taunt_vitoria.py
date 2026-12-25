#!/usr/bin/env python3
"""Renders-espelho 277-279 (R36S v1.69.0 GUARDA/
ASSENTA/MAX/TAUNT/VITORIA).

277: tira de filme do sistema: guarda entrada
     em pe/baixa e saida, assenta apanhar/tonto/
     levantar, MAX recolhe/explode, taunt aberto
     nos 2 tempos e vitoria no quique/descida,
     transformacao de cada tick lida do main.c.
278: Darkness explodindo no gesto da ativacao
     do MAX (CLIP_MAX tick 9, taunt15, stretch
     1,028, rot -2,6) diante do Alex.
279: Nuscas comemorando no quique da vitoria
     (CLIP_VITORIA tick 16, vitoria2, rot -4,2)
     diante do Mushi caido, em letterbox 720x720
     sem esticar.
Sprites reais aprovados, transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.69.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE2': 'idle2', 'POSE_IDLE3': 'idle3',
       'POSE_IDLE15': 'idle15', 'POSE_IDLE25': 'idle25',
       'POSE_BLOQ15': 'bloquear15',
       'POSE_BLOQ25': 'bloquear25',
       'POSE_BLOQ2': 'bloquear2',
       'POSE_AGACH': 'agachar', 'POSE_AGACH2': 'agachar2',
       'POSE_AGACH15': 'agachar15',
       'POSE_AGACH25': 'agachar25',
       'POSE_HIT25': 'hit25',
       'POSE_ANDAR3': 'andar3', 'POSE_ANDAR25': 'andar25',
       'POSE_ANDAR2': 'andar2', 'POSE_ANDAR15': 'andar15',
       'POSE_TAUNT': 'taunt', 'POSE_TAUNT2': 'taunt2',
       'POSE_TAUNT15': 'taunt15',
       'POSE_TAUNT25': 'taunt25',
       'POSE_VITORIA': 'vitoria',
       'POSE_VITORIA2': 'vitoria2',
       'POSE_VITORIA15': 'vitoria15',
       'POSE_VITORIA25': 'vitoria25'}
ALT = {'idle2': 216, 'idle3': 216, 'idle15': 216,
       'idle25': 216, 'bloquear15': 200,
       'bloquear25': 200, 'bloquear2': 210,
       'agachar': 132, 'agachar2': 142,
       'agachar15': 132, 'agachar25': 142,
       'hit25': 212, 'andar3': 212, 'andar25': 212,
       'andar2': 212, 'andar15': 212,
       'taunt': 208, 'taunt2': 214, 'taunt15': 208,
       'taunt25': 214, 'vitoria': 222, 'vitoria2': 218,
       'vitoria15': 222, 'vitoria25': 218, 'cair': 46}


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


G_PE = ler_clip('CLIP_GUARDA_ENTRADA_PE', 6)
G_BAIXA = ler_clip('CLIP_GUARDA_ENTRADA_BAIXA', 6)
G_SAIDA = ler_clip('CLIP_GUARDA_SAIDA', 6)
A_GETUP = ler_clip('CLIP_ASSENTA_GETUP', 6)
A_HIT = ler_clip('CLIP_ASSENTA_HIT', 6)
A_TONTO = ler_clip('CLIP_ASSENTA_TONTO', 8)
MAXC = ler_clip('CLIP_MAX', 18)
TAUNT = ler_clip('CLIP_TAUNT', 42)
VIT = ler_clip('CLIP_VITORIA', 72)
assert G_PE[2][0] == 'bloquear25' and G_PE[2][4] == -3.0
assert G_BAIXA[2][3] == 0.988
assert A_HIT[0][4] == -3.2 and A_TONTO[2][4] == -2.4
assert MAXC[2][3] == 0.982 and MAXC[9][4] == -2.6
assert TAUNT[12][0] == 'taunt2' and TAUNT[12][4] == -4.0
assert VIT[16][0] == 'vitoria2' and VIT[16][4] == -4.2


def poe_quadro(im, pers, quadro, cx, chao, escala=1.0,
               espelhar=False, alfa=255, pose_forcada=None):
    """Sprite do subquadro com escX/escY/rot/dx/dy
    do clip, igual ao jogo: escala em torno do
    centro, dx/dy*2/3 px (altura 216) na escala,
    dx com sinal pelo facing."""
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


# 277 tira de filme: guarda/assenta + MAX/taunt/vitoria
im, d = fundo()
d.text((320, 64), 'GUARDA, ASSENTA, MAX, TAUNT, VITORIA',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('GUARDA', [(G_PE, 2, 'ENTRA PE'), (G_BAIXA, 2, 'ENTRA BAIXA'),
                (G_SAIDA, 0, 'SOLTA'), (A_HIT, 0, 'APANHOU'),
                (A_TONTO, 2, 'TONTO'), (A_GETUP, 1, 'LEVANTOU')]),
    ('GESTO', [(MAXC, 2, 'MAX RECOLHE'), (MAXC, 9, 'MAX EXPLODE'),
               (TAUNT, 12, 'TAUNT 1'), (TAUNT, 29, 'TAUNT 2'),
               (VIT, 16, 'VITORIA'), (VIT, 20, 'DESCIDA')]),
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
placa(d, '188 SUBQUADROS, 12 CLIPS NOVOS',
      'MESMAS POSES POR TICK - SEM SPRITE NOVO')
salva(im, '277-clips-guarda-assenta-max-taunt-vitoria.png')

# 278 Darkness explodindo no gesto do MAX diante do Alex
im, d = fundo()
poe(im, 'alex', 'idle2', 450, 398, espelhar=True)
poe_clip(im, 'guigo', MAXC, 9, 225, 398, pose_ant='idle3')
hud(im, d, 'guigo', 'DARKNESS', 0.88, 'alex', 'ALEX', 0.62)
d.text((320, 96), 'MODO MAX!', font=fonte(34),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'MAX: RECOLHE 0,982, EXPLODE 1,030',
      '18 SUBQUADROS SEM TRAVA - CUSTO 50 IGUAL')
salva(im, '278-clip-max-darkness-explode-alex.png')

# 279 letterbox: Nuscas comemorando, Mushi caido
im, d = fundo()
poe_quadro(im, 'mushi', ('cair', 0.0, 1.0, 1.0, 0.0, 0.0, 0.0), 225, 398)
poe_clip(im, 'nuscas', VIT, 16, 430, 398, espelhar=True,
         pose_ant='vitoria15')
hud(im, d, 'mushi', 'MUSHI', 0.0, 'nuscas', 'NUSCAS', 0.64)
d.text((320, 96), 'VITORIA!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'VITORIA: QUIQUE ROT -4,2, SQUASH 0,992',
      'CICLO DE 72F - CAIXA 52X196 IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '279-clip-vitoria-nuscas-letterbox-720.png')
print('renders 277-279 ok')
