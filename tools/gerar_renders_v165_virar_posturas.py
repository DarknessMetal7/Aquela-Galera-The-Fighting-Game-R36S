#!/usr/bin/env python3
"""Renders-espelho 265-267 (R36S v1.65.0 VIRAR POSTURAS).

265: tira de filme dos 9+9+9 subquadros do virar
     agachado/defendendo/correndo (Darkness, escX/
     rot+fantasma do lado antigo de cada tick dos
     clips lidos do main.c; pose de referencia da
     postura -- no jogo a pose viva da respiracao/
     ciclo continua por baixo da transformacao).
266: Darkness agachado no perfil da virada (tick 3,
     pose viva agachar25, escX 0,905, rot +2,2,
     fantasma do lado antigo alfa 34) depois que o
     Alex cruzou pra esquerda dele.
267: Nuscas correndo no perfil da virada (tick 3,
     pose viva correr2, escX 0,895, rot +3,0)
     diante do Mushi em letterbox 720x720 sem
     esticar.
Sprites reais aprovados, escX/rot em torno do centro
igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.65.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_AGACH': 'agachar', 'POSE_BLOQ': 'bloquear',
       'POSE_CORRER': 'correr'}
ALT = {'agachar': 132, 'agachar25': 142, 'bloquear': 200,
       'correr': 198, 'correr2': 208}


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


AGACHADO = ler_clip('CLIP_VIRAR_AGACHADO', 9)
GUARDA = ler_clip('CLIP_VIRAR_GUARDA', 9)
CORRER = ler_clip('CLIP_VIRAR_CORRER', 9)
assert AGACHADO[3][2] == 0.905 and AGACHADO[3][4] == 2.2
assert GUARDA[3][2] == 0.925 and GUARDA[3][4] == -1.6
assert CORRER[3][2] == 0.895 and CORRER[3][4] == 3.0
assert AGACHADO[8][2] == GUARDA[8][2] == CORRER[8][2] == 1.0


def poe_quadro(im, pers, quadro, cx, chao, escala=1.0,
               espelhar=False, alfa=255, pose_forcada=None):
    """Sprite com escX/rot do clip, igual ao jogo:
    aperta/inclina em torno do centro, pes no chao,
    dx/dy/escY neutros no virar nas posturas."""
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
    im.alpha_composite(sp, (cx - sp.width // 2, chao - alt))


def poe_virando(im, pers, clip, tick, cx, chao, escala=1.0,
                espelhar=False, pose_viva=None):
    """Corpo novo + fantasma do lado antigo atras, com
    o alfa do ghost do tick (64 -> 0), igual ao jogo.
    pose_viva = pose da respiracao/ciclo que continua
    por baixo da transformacao."""
    alfa = int(clip[tick][5] * 255)
    if alfa > 0:
        poe_quadro(im, pers, clip[tick], cx, chao, escala,
                   espelhar=not espelhar, alfa=alfa,
                   pose_forcada=pose_viva)
    poe_quadro(im, pers, clip[tick], cx, chao, escala,
               espelhar=espelhar, pose_forcada=pose_viva)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 265 tira de filme: 3 posturas x 9 ticks
im, d = fundo()
d.text((320, 58), 'VIRAR NAS POSTURAS: 9+9+9 SUBQUADROS',
       font=fonte(21), fill=AMARELO, anchor='ma')
d.rectangle([4, 84, 636, 398], fill=(6, 3, 14, 215))
for lin, (clip, rotulo) in enumerate(
        [(AGACHADO, 'AGACHADO'), (GUARDA, 'GUARDA'),
         (CORRER, 'CORRER')]):
    chao = 160 + lin * 104
    d.text((10, chao - 62), rotulo, font=fonte(10),
           fill=(110, 220, 255), anchor='la')
    for tick in range(9):
        cx = 92 + tick * 60
        d.rectangle([cx - 28, chao - 72, cx + 28, chao + 13],
                    outline=(90, 70, 140, 255), width=1)
        poe_virando(im, 'guigo', clip, tick, cx, chao,
                    escala=0.34)
    for tick in range(9):
        cx = 92 + tick * 60
        d.text((cx, chao + 15),
               f"{tick} {clip[tick][2]:.3f}".replace('.', ','),
               font=fonte(8), fill=BRANCO, anchor='ma')
d.text((320, 452), 'POSE VIVA CONTINUA - SO ESCX/ROT + FANTASMA',
       font=fonte(12), fill=BRANCO, anchor='ma')
salva(im, '265-clips-virar-posturas-9-mais-9-mais-9.png')

# 266 Darkness agachado no perfil, Alex cruzou
im, d = fundo()
poe(im, 'alex', 'pular2', 178, 322)
poe_virando(im, 'guigo', AGACHADO, 3, 420, 398,
            espelhar=True, pose_viva='agachar25')
hud(im, d, 'alex', 'ALEX', 0.88, 'guigo', 'DARKNESS', 0.82)
d.text((392, 84), 'CRUZOU! VIROU AGACHADO', font=fonte(26),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'PERFIL AGACHADO: ESCX 0,905, TRONCO +2,2',
      'POSE VIVA CONTINUA - CAIXA BAIXA 56X124 IGUAL')
salva(im, '266-clip-virar-agachado-darkness-perfil-alex.png')

# 267 letterbox: Nuscas correndo no perfil diante do Mushi
im, d = fundo()
poe(im, 'mushi', 'idle2', 225, 398)
poe_virando(im, 'nuscas', CORRER, 3, 430, 398,
            espelhar=True, pose_viva='correr2')
hud(im, d, 'mushi', 'MUSHI', 0.85, 'nuscas', 'NUSCAS', 0.74)
d.text((320, 96), 'VIROU CORRENDO!', font=fonte(34),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'PERFIL CORRENDO: ESCX 0,895, INCLINA +3,0',
      'CICLO CONTINUA - CAIXA 52X196 IGUAL A DE ANTES')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '267-clip-virar-correndo-nuscas-letterbox-720.png')
print('renders 265-267 ok')
