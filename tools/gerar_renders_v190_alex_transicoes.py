#!/usr/bin/env python3
"""Renders-espelho 340-342 (R36S v1.90.0 CLIPS DO
ALEX 5: TRANSICOES DELE -- ESQUIVA, DASH TRAS,
FREADA/ARRANQUE/FREIO, VIRAR E POSTURAS, GUARDA
ENTRADA/SAIDA/SEGURADA, AGACHAR/AGACHADO, CAIR/
ROLAMENTO/LEVANTAR/ASSENTA E RECUPERACAO AEREA;
o pouso ja era dele desde a locomocao v1.89.0).
340: tira de filme do sistema: esquiva rapida
     rente travando preciso, dash tras baixo,
     freio, virar de perfil, agachar
     comprimindo, guarda segurada, cair
     tombando, rolamento, levantar,
     recuperacao aerea, assenta e agachado
     segurado, transformacao de cada subquadro
     lida do main.c.
341: Alex no meio do giro da esquiva dele
     (CLIP_ESQUIVA_ALEX subquadro 13, rot -180,
     escY 0,945, escX 0,974 de perfil)
     atravessando diante do Nuscas.
342: Alex na guarda segurada respirando
     cedendo baixo (CLIP_GUARDA_SEG_PE_ALEX
     subquadro 0, rot -3,50, dx -2,60) diante
     do chute do Nuscas, em letterbox 720x720
     sem esticar.
Sprites reais aprovados (bandana azul, poser do
rock, dramatico, magrinho, sem paleto/chapeu/
camisa de metal; escX teto 1,000 so compressao
de perfil contorna a pendencia de arte do
desenho atual, sem editar sprite aprovado),
transformacao em torno do centro igual ao jogo;
espelho, nao captura. Guardados, nao mostrar
ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.90.0"')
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


ESQUIVA = ler_clip('CLIP_ESQUIVA_ALEX', 27)
DASHT = ler_clip('CLIP_DASH_TRAS_ALEX', 13)
FREIO = ler_clip('CLIP_FREIO_ALEX', 12)
VIRAR = ler_clip('CLIP_VIRAR_ALEX', 9)
DESCER = ler_clip('CLIP_AGACHAR_DESCER_ALEX', 8)
SEG = ler_clip('CLIP_GUARDA_SEG_PE_ALEX', 28)
AGACHADO = ler_clip('CLIP_AGACHADO_ALEX', 48)
CAIR = ler_clip('CLIP_CAIR_AR_ALEX', 16)
ROLA = ler_clip('CLIP_ROLAMENTO_ALEX', 16)
LEVANTA = ler_clip('CLIP_LEVANTAR_ALEX', 14)
REC = ler_clip('CLIP_REC_AEREA_ALEX', 18)
ASSENTA = ler_clip('CLIP_ASSENTA_HIT_ALEX', 6)
assert ESQUIVA[13][4] == -180.0 and ESQUIVA[26][4] == -360.0
assert ESQUIVA[1][4] == -20.36 and ESQUIVA[13][3] == 0.945
assert ESQUIVA[13][2] == 0.974 and ESQUIVA[13][1] == -12.404
assert DASHT[7][4] == -11.20 and FREIO[5][4] == 10.56
assert VIRAR[3][2] == 0.900 and DESCER[4][4] == 4.83
assert SEG[0][4] == -3.50 and SEG[0][6] == -2.60
assert AGACHADO[24][4] == 2.74 and CAIR[11][4] == -22.11
assert ROLA[5][4] == -22.40 and LEVANTA[6][4] == 5.11
assert REC[8][4] == -27.84 and ASSENTA[0][4] == -4.54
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


# 340 tira de filme: transicoes do Alex
im, d = fundo()
d.text((320, 64), 'ALEX: TRANSIÇÕES DELE',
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
        poe_clip(im, 'alex', clip, tick, cx, chao,
                 escala=0.44, pose_ant=ant)
        d.text((cx, chao + 17), nome, font=fonte(9),
               fill=BRANCO, anchor='ma')
placa(d, '371 SUBQUADROS, 27 CLIPS DO ALEX',
      'MESMAS POSES - ESCX TETO 1,000')
salva(im, '340-clips-alex-transicoes.png')

# 341 Alex no meio do giro da esquiva x Nuscas
im, d = fundo()
poe(im, 'nuscas', 'soco', 450, 398, espelhar=True)
poe_clip(im, 'alex', ESQUIVA, 13, 225, 398,
         pose_ant=ESQUIVA[12][0])
hud(im, d, 'alex', 'ALEX', 0.92, 'nuscas', 'NUSCAS', 0.78)
d.text((320, 96), 'ESQUIVA!', font=fonte(32),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'ESQUIVA DELE: GIRO RAPIDO 0 A -360',
      'RENTE AO CHAO, CAIXA 72X84 DE SEMPRE')
salva(im, '341-clip-esquiva-alex-nuscas.png')

# 342 letterbox: guarda segurada dele diante do Nuscas
im, d = fundo()
poe(im, 'nuscas', 'chute', 450, 398, espelhar=True)
poe_clip(im, 'alex', SEG, 0, 225, 398,
         pose_ant='bloquear25')
hud(im, d, 'alex', 'ALEX', 0.95, 'nuscas', 'NUSCAS', 0.70)
d.text((320, 96), 'GUARDA VIVA!', font=fonte(30),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'GUARDA SEGURADA: ROT -3,50, DX -2,60',
      'CEDE BAIXO RESPIRANDO, CAIXA IGUAL')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '342-clip-guarda-segurada-alex-letterbox-720.png')
print('renders 340-342 ok')
