"""Renders-espelho 367-369 (R36S v1.99.0 CLIPS DO
MUSHI 3+4 -- LOCOMOCAO/CORPO E REACAO/GESTO
DELE, continua o 6o e ultimo da ordem
um-personagem-por-vez; assinatura v1.97.0,
normais/entrada v1.98.0).
367: tira de filme: idle assentado falante,
     correr plantando base, pulo controlado,
     pouso assentando sem quicar, apanhar,
     bloquear baixo, tonto pesado, taunt
     falante, vitoria falando sem raio e MAX,
     transformacao de cada tick lida do main.c.
368: Mushi plantado na guarda baixa
     (CLIP_BLOQUEAR_BAIXO_MUSHI tick 0,
     dx -4,85, rot -4,60) diante do Piu.
369: Mushi na vitoria falando sem raio
     (CLIP_VITORIA_MUSHI tick 16, vitoria2
     limpa, rot -6,00) diante do Darkness, em
     letterbox 720x720 sem esticar.
Sprites reais aprovados (camiseta vermelha sem
avental, falante/birrento, magrinho na proporcao
do Darkness; poses vitoria/vitoria15 com raio
azul/roxo fora, vitoria2/25 limpas, sem editar
sprite aprovado), transformacao em torno do
centro igual ao jogo; espelho, nao captura.
Guardados, nao mostrar ainda."""
import pathlib
import re
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.99.0"')
exec(helpers)

SRC = (BASE / 'src/main.c').read_text()
ARQ = {'POSE_IDLE': 'idle', 'POSE_IDLE15': 'idle15',
       'POSE_IDLE2': 'idle2', 'POSE_IDLE25': 'idle25',
       'POSE_IDLE3': 'idle3', 'POSE_ANDAR': 'andar',
       'POSE_ANDAR15': 'andar15', 'POSE_ANDAR2': 'andar2',
       'POSE_ANDAR25': 'andar25', 'POSE_ANDAR3': 'andar3',
       'POSE_CORRER': 'correr', 'POSE_CORRER15': 'correr15',
       'POSE_CORRER2': 'correr2',
       'POSE_CORRER25': 'correr25', 'POSE_CORRER3': 'correr3',
       'POSE_PULAR': 'pular', 'POSE_PULAR15': 'pular15',
       'POSE_PULAR2': 'pular2', 'POSE_PULAR25': 'pular25',
       'POSE_AGACH': 'agachar', 'POSE_AGACH15': 'agachar15',
       'POSE_AGACH25': 'agachar25', 'POSE_AGACH2': 'agachar2',
       'POSE_HIT': 'hit', 'POSE_HIT2': 'hit2',
       'POSE_HIT15': 'hit15', 'POSE_HIT25': 'hit25',
       'POSE_BLOQ': 'bloquear', 'POSE_BLOQ2': 'bloquear2',
       'POSE_BLOQ15': 'bloquear15',
       'POSE_BLOQ25': 'bloquear25', 'POSE_CAIR2': 'cair2',
       'POSE_TAUNT': 'taunt', 'POSE_TAUNT15': 'taunt15',
       'POSE_TAUNT2': 'taunt2', 'POSE_TAUNT25': 'taunt25',
       'POSE_VITORIA': 'vitoria',
       'POSE_VITORIA15': 'vitoria15',
       'POSE_VITORIA2': 'vitoria2',
       'POSE_VITORIA25': 'vitoria25'}
ALT = {'idle': 216, 'idle15': 216, 'idle2': 216,
       'idle25': 216, 'idle3': 216, 'andar': 212,
       'andar15': 212, 'andar2': 212, 'andar25': 212,
       'andar3': 212, 'correr': 198, 'correr15': 198,
       'correr2': 208, 'correr25': 208, 'correr3': 208,
       'pular': 180, 'pular15': 180, 'pular2': 194,
       'pular25': 194, 'agachar': 132, 'agachar15': 132,
       'agachar25': 142, 'agachar2': 142, 'hit': 208,
       'hit2': 212, 'hit15': 212, 'hit25': 212,
       'bloquear': 200, 'bloquear2': 210,
       'bloquear15': 200, 'bloquear25': 200,
       'cair2': 154, 'taunt': 208, 'taunt15': 208,
       'taunt2': 214, 'taunt25': 214, 'vitoria': 222, 'vitoria15': 222,
       'vitoria2': 218, 'vitoria25': 218,
       'chute': 206}


def ler_clip(nome, n):
    m = re.search(rf"{nome}\[\w+\]=\s*{{(.*?)}};", SRC, re.S)
    clip = []
    for q in re.findall(
            r"\{\s*(POSE_\w+)\s*,\s*(-?[\d.]+)f,([\d.]+)f,([\d.]+)f,"
            r"\s*(-?[\d.]+)f,([\d.]+)f,\s*(-?[\d.]+)f\}",
            m.group(1)):
        # sem raio azul/roxo no punho nas tabelas dele
        assert q[0] not in ('POSE_ESP', 'POSE_ESP2',
                            'POSE_ESP15', 'POSE_ESP25',
                            'POSE_VITORIA',
                            'POSE_VITORIA15'), (nome, q)
        clip.append((ARQ[q[0]], float(q[1]), float(q[2]),
                     float(q[3]), float(q[4]), float(q[5]),
                     float(q[6])))
    assert len(clip) == n, (nome, len(clip))
    return clip


IDLE = ler_clip('CLIP_IDLE_MUSHI', 72)
ANDAR = ler_clip('CLIP_ANDAR_MUSHI', 32)
CORRER = ler_clip('CLIP_CORRER_MUSHI', 32)
PULO = ler_clip('CLIP_PULO_MUSHI', 33)
POUSO = ler_clip('CLIP_POUSO_MUSHI', 11)
APANHAR = ler_clip('CLIP_APANHAR_MUSHI', 32)
BLOQ_B = ler_clip('CLIP_BLOQUEAR_BAIXO_MUSHI', 26)
TONTO = ler_clip('CLIP_TONTO_MUSHI', 36)
TAUNT = ler_clip('CLIP_TAUNT_MUSHI', 42)
VITORIA = ler_clip('CLIP_VITORIA_MUSHI', 72)
MAXC = ler_clip('CLIP_MAX_MUSHI', 18)
assert IDLE[22][4] == -1.55 and IDLE[49][4] == 1.05
assert CORRER[8][1] == -0.146 and PULO[0][4] == 3.20
assert POUSO[1][3] == 0.958 and POUSO[1][2] == 0.988
assert all(POUSO[i][3] <= 1.000 for i in range(11))
assert all(POUSO[i][3] >= POUSO[i-1][3]
           for i in range(2, 11))  # sem quicar
assert APANHAR[10][4] == -6.40 and BLOQ_B[0][6] == -4.85
assert TONTO[10][4] == -7.40 and TAUNT[12][4] == -6.20
assert VITORIA[16][0] == 'vitoria2'
assert VITORIA[16][4] == -6.00 and MAXC[10][3] == 1.034
assert max(q[2] for c in (IDLE, ANDAR, CORRER, PULO, POUSO,
    APANHAR, BLOQ_B, TONTO, TAUNT, VITORIA, MAXC)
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


# 367 tira de filme: locomocao + reacao do Mushi
im, d = fundo()
d.text((320, 64), 'MUSHI: CORPO E REAÇÃO',
       font=fonte(20), fill=AMARELO, anchor='ma')
linhas = [
    ('LOCO', [(IDLE, 22, 'ASSENTADO'), (CORRER, 8, 'PLANTADO'),
              (PULO, 0, 'CONTROLADO'), (POUSO, 1, 'FUNDO'),
              (POUSO, 7, 'SEM QUICAR'), (ANDAR, 8, 'ANDAR')]),
    ('REAÇÃO', [(APANHAR, 10, 'APANHA'), (BLOQ_B, 0, 'DEF.BAIXA'),
                (TONTO, 10, 'TONTO'), (TAUNT, 12, 'TAUNT'),
                (VITORIA, 16, 'VITÓRIA'), (MAXC, 10, 'MAX!')]),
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
placa(d, '504 SUBQUADROS, 14 CLIPS DO MUSHI',
      'MESMAS POSES POR TICK - ESCX TETO 1,000')
salva(im, '367-clips-mushi-locomocao-reacao.png')

# 368 Mushi na guarda baixa diante do Piu
im, d = fundo()
poe(im, 'piu', 'chute', 470, 398, espelhar=True)
poe_clip(im, 'mushi', BLOQ_B, 0, 215, 398)
hud(im, d, 'mushi', 'MUSHI', 0.92, 'piu', 'PIU', 0.88)
d.text((320, 96), 'DEFESA BAIXA!', font=fonte(30),
       fill=(110, 220, 255), anchor='ma')
placa(d, 'PLANTADO: DX -4,85, ROT -4,60',
      'MIXUP NO MESMO PROGRESSO - CAIXA IGUAL')
salva(im, '368-clip-bloquear-baixo-mushi-piu.png')

# 369 letterbox: vitoria diante do Darkness
im, d = fundo()
poe(im, 'guigo', 'cair2', 470, 398, espelhar=True)
poe_clip(im, 'mushi', VITORIA, 16, 215, 398,
         pose_ant=VITORIA[15][0])
hud(im, d, 'mushi', 'MUSHI', 0.35, 'guigo', 'DARKNESS', 0.0)
d.text((320, 96), 'MUSHI VENCE!', font=fonte(30),
       fill=(250, 204, 21), anchor='ma')
placa(d, 'FALANDO SEM RAIO: ROT -6,00',
      'VITORIA2/25 LIMPAS TICK A TICK - 72F')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '369-clip-vitoria-mushi-letterbox-720.png')
print('renders 367-369 ok')
