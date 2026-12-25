#!/usr/bin/env python3
"""Renders-espelho 370-372 (R36S v2.00.0 CLIPS DO
MUSHI 5: TRANSICOES DELE -- ESQUIVA, DASH TRAS,
FREADA/ARRANQUE/FREIO, VIRAR E POSTURAS, GUARDA
ENTRADA/SAIDA/SEGURADA, AGACHAR/AGACHADO, CAIR/
ROLAMENTO/LEVANTAR/ASSENTA E RECUPERACAO AEREA;
o pouso ja era dele desde a locomocao v1.99.0).
370: tira de filme do sistema: esquiva ukemi
     firme, dash tras baixo, freio plantando
     a base, virar pivotando, agachar
     assentando, guarda segurada plantada,
     cair absorvendo, rolamento, levantar,
     recuperacao aerea, assenta e agachado
     segurado plantado, transformacao de
     cada subquadro lida do main.c.
371: Mushi no meio do giro da esquiva dele
     (CLIP_ESQUIVA_MUSHI subquadro 13, rot
     -180, escY 0,944, escX 0,982)
     atravessando diante do Piu.
372: Mushi na guarda segurada plantada na
     pegada (CLIP_GUARDA_SEG_PE_MUSHI
     subquadro 0, rot -3,61, dx -3,40) diante
     do chute do Piu, em letterbox 720x720
     sem esticar.
Sprites reais aprovados (camiseta vermelha, sem
avental, judo/falante/birrento, magrinho, poses
limpas sem raio azul/roxo -- especial/vitoria
nao entram; escX teto 1,000 so compressao, sem
editar sprite aprovado), transformacao em
torno do centro igual ao jogo; espelho, nao
captura. Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.00.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
_enum = re.search(r'enum \{ (POSE_IDLE.*?POSE_VITORIA25) \};',
                  SRC, re.S).group(1)
_nomes = re.findall(r'POSE_[A-Z0-9]+', _enum)
_arqs = re.findall(r'"([a-z0-9]+)"', re.search(
    r'POSE_NAME\[NPOSE\] = \{(.*?)\};', SRC, re.S).group(1))
_alts = [int(x) for x in re.search(
    r'POSE_ALT\[NPOSE\] = \{([^}]*)\}', SRC).group(1)
    .replace('\n', ' ').split(',') if x.strip()]
assert len(_nomes) == len(_arqs) == len(_alts) == 58
ARQ = dict(zip(_nomes, _arqs))
ALT = dict(zip(_arqs, _alts))


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\s*\{{(.*?)}};", SRC, re.S)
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


ESQUIVA = ler_clip('CLIP_ESQUIVA_MUSHI', 27)
DASHT = ler_clip('CLIP_DASH_TRAS_MUSHI', 13)
FREIO = ler_clip('CLIP_FREIO_MUSHI', 12)
VIRAR = ler_clip('CLIP_VIRAR_MUSHI', 9)
DESCER = ler_clip('CLIP_AGACHAR_DESCER_MUSHI', 8)
SEG = ler_clip('CLIP_GUARDA_SEG_PE_MUSHI', 28)
AGACHADO = ler_clip('CLIP_AGACHADO_MUSHI', 48)
CAIR = ler_clip('CLIP_CAIR_AR_MUSHI', 16)
ROLA = ler_clip('CLIP_ROLAMENTO_MUSHI', 16)
LEVANTA = ler_clip('CLIP_LEVANTAR_MUSHI', 14)
REC = ler_clip('CLIP_REC_AEREA_MUSHI', 18)
ASSENTA = ler_clip('CLIP_ASSENTA_HIT_MUSHI', 6)
assert ESQUIVA[13][4] == -180.0 and ESQUIVA[26][4] == -360.0
assert ESQUIVA[1][4] == -8.64 and ESQUIVA[13][3] == 0.944
assert ESQUIVA[13][2] == 0.982 and ESQUIVA[13][1] == -13.200
assert DASHT[7][4] == -7.60 and FREIO[5][4] == 7.20
assert VIRAR[3][2] == 0.920 and DESCER[4][4] == 3.81
assert SEG[0][4] == -3.61 and SEG[0][6] == -3.40
assert AGACHADO[24][4] == 2.05 and CAIR[11][4] == -15.35
assert ROLA[5][4] == -15.20 and LEVANTA[6][4] == 4.00
assert REC[8][4] == -21.60 and ASSENTA[0][4] == -4.19
assert max(q[2] for c in (ESQUIVA, DASHT, FREIO, VIRAR, DESCER,
    SEG, AGACHADO, CAIR, ROLA, LEVANTA, REC, ASSENTA)
    for q in c) <= 1.000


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


# 355 tira de filme: transicoes do Piu
im, d = fundo()
d.text((320, 64), 'MUSHI: TRANSIÇÕES DELE',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('CHÃO', [(ESQUIVA, 13, 'ESQUIVA'), (DASHT, 7, 'DASH TRAS'),
              (FREIO, 5, 'FREIO'), (VIRAR, 3, 'VIRAR'),
              (DESCER, 4, 'AGACHA'), (SEG, 0, 'GUARDA')]),
    ('QUEDA', [(AGACHADO, 24, 'AGACHADO'), (CAIR, 11, 'CAI'),
               (ROLA, 5, 'ROLA'), (LEVANTA, 6, 'LEVANTA'),
               (REC, 8, 'RECUPERA'), (ASSENTA, 0, 'ASSENTA')]),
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
        poe_clip(im, 'mushi', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '371 SUBQUADROS, 27 CLIPS DO MUSHI',
      'MESMAS POSES SEM RAIO - ESCX TETO 1,000')
salva(im, '370-clips-mushi-transicoes.png')

# 371 Mushi no meio do giro da esquiva x Piu
im, d = fundo()
poe(im, 'piu', 'soco', 450, 398, espelhar=True)
poe_clip(im, 'mushi', ESQUIVA, 13, 225, 398,
         pose_ant=ESQUIVA[12][0])
hud(im, d, 'mushi', 'MUSHI', 0.92, 'piu', 'PIU', 0.78)
d.text((320, 96), 'ESQUIVA!', font=fonte(32),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'ESQUIVA DELE: UKEMI FIRME 0 A -360',
      'SEM QUICAR, CAIXA 72X84 DE SEMPRE')
salva(im, '371-clip-esquiva-mushi-piu.png')

# 372 letterbox: guarda segurada dele diante do Piu
im, d = fundo()
poe(im, 'piu', 'chute', 450, 398, espelhar=True)
poe_clip(im, 'mushi', SEG, 0, 225, 398,
         pose_ant='bloquear25')
hud(im, d, 'mushi', 'MUSHI', 0.95, 'piu', 'PIU', 0.70)
d.text((320, 96), 'GUARDA VIVA!', font=fonte(30),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'GUARDA SEGURADA: ROT -3,61, DX -3,40',
      'PLANTADA NA PEGADA, CAIXA IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '372-clip-guarda-segurada-mushi-letterbox-720.png')
print('renders 370-372 ok')
