#!/usr/bin/env python3
"""Renders-espelho (PIL) do port R36S: menu, selecao, luta com
impacto no contato, treino com caixas e letterbox 720x720.
NAO sao captura do aparelho: espelham a geometria do motor SDL2
(escala/ancora por pose, hitbox/hurtbox/pushbox, impacto arcade)
com os sprites/logo reais do projeto.
v1.3.0: renders 08-12 (menu com EQUIPE 3V3, luta de equipe com
barra fantasma/reflexo, Usina viva, selecao do time e K.O. com
proximo lutador). v1.4.0: renders NOVOS 13-26, cenas ineditas do
mixup baixo/alto (soco baixo e rasteira acertando/defendidos,
chute alto e golpe no ar, medio, CPU variando, treino com caixas
da rasteira, inbetween fundido, tela de comandos e chefao).
Rodar sem argumento gera SO os novos 13-26, sem sobrescrever os
ja mostrados; "1.3" regenera os 08-12; "antigos" os 01-06;
"expressoes" gera os 27-32 (expressoes por acao: idle serio,
golpe com esforco, hit de dor, bloqueio tenso, sorriso so no
taunt/vitoria e K.O. de olho fechado). v1.5.0: renders NOVOS 33-38
das Garras das Trevas do Darkness (etapas 1/2/3 com trilhas de 3
garras, treino com a hitbox da etapa 2, comandos da pausa e CPU
emendando a sequencia). A expressao vem gravada no sprite
(tools/expressoes.py v2, sutil por pose); sem overlay por cima.
Rodar sem argumento gera SO os novos 33-38; "1.4" regenera 13-26.
v1.6.0: renders 39-46 do estilo de cada um no X. v1.6.1: renders
NOVOS 47-48 do Punho Sísmico do Batuta (a onda de volta, unico
projetil do jogo: viajando contra a defesa do Darkness e treino
com a hitbox 58x56 da onda). Rodar sem argumento gera SO os novos
47-48, sem sobrescrever os ja mostrados; "1.6" regenera os 39-46;
"1.5" os 33-38. v1.6.2: renders NOVOS 49-50 (chute do Piu com
rastro afilado do pe, sem anel/meio circulo, contra o Mushi;
elenco na mesma linha medindo as alturas: selecao 168 e luta
216, iguais pra todos). v1.6.3: renders NOVOS 51-54 (elenco
inteiro na MESMA proporcao do Darkness, 216x98/168x76; Alex
normal de paleto vinho + camiseta branca poser contra a garra
do Darkness; maos em garra do Darkness nas poses que eram
punho; Punho Sismico preservado em 720x720 com letterbox).
v1.6.4: renders NOVOS 55-58 do retrato Opcao A no HUD (foto fixa
52x52 abaixo da ponta externa da barra, nome ao lado, moldura
amarela/vermelha: luta Darkness x Batuta com combo, Assombrado em
silhueta de olho vermelho, Equipe 3v3 com time ao lado e
720x720 letterbox sem esticar).
v1.7.0: renders 59-64 (bocas originais, Alex paleto mafia,
OPCOES/tempo infinito). v1.7.1: renders NOVOS 65-70 da SKIN
UNICA (elenco inteiro na roupa de cada um, selecao sem troca de
skin, Alex mafioso x Mushi tatuador, Nuscas casaco+touca x Piu
detalhado, Assombrado de olhos vermelhos e 720x720 letterbox).
v1.7.2: renders NOVOS 71-77 da REVERSAO ao visual de antes das
repinturas (Alex de bandana sem mafioso/paleto/fedora, Nuscas de
camiseta verde sem casaco/touca, Mushi de camiseta vermelha sem
tatuador/avental; Darkness garra, Batuta e Piu azul detalhado
mantidos, skin unica, proporcao do Darkness, HUD retrato Opcao A,
Assombrado olhos vermelhos, letterbox e zoom da boca/pescoco).
Sem argumento gera SO os 71-77; "1.7.1" os 65-70; "1.7" os 59-64.
v1.7.3: renders NOVOS 78-84 da auditoria (OPCOES completas com
dificuldade da CPU + efeitos + ajustes salvos, CPU no Dificil
defendendo baixo, provocacao que nao defende mais, pausa dos
dois jogadores, Treino com energia cheia, Equipe no Assombrado
e OPCOES em 720x720 letterbox). Sem argumento gera SO os 78-84,
sem sobrescrever os ja mostrados; "1.7.2" regenera os 71-77.
v1.20.0: renders NOVOS 128-130 da QUEBRA DE GUARDA (tonto com
estrelas e barra voltando a 55, guarda baixa vermelha na onda
do Batuta, CPU fugindo em 720x720 letterbox). Rodar com "1.20"
gera SO os 128-130. v1.20.1: renders NOVOS 131-132 da auditoria
da travessia (selecao da Equipe no 3o lutador com o cursor
andando, final do Arcade em 720x720 letterbox). Rodar com
"1.20.1" gera SO os 131-132. v1.21.0: renders NOVOS 133-135
do MODO MAX (aura dourada/vermelha atras do corpo sem cobrir
o rosto, HUD MAX+tempo junto da energia sem cobrir retrato/
nome, aviso MODO MAX!; CPU com a onda e os dois jogadores
em 720x720 letterbox). Rodar com "1.21" gera SO os 133-135.
v1.22.0: render NOVO 136 do DARKNESS PENULTIMO do Arcade
(penultima luta anunciada, ETAPA 5 DE 6, escada amigos ->
Darkness penultimo -> Assombrado chefao). Rodar com "1.22"
gera SO o 136. v1.23.0: renders NOVOS 137-139
do EMPURRAO CD (Darkness mandando o Alex voar com aviso
EMPURRAO!, CD do Batuta defendido pelo Nuscas deslizando
com a guarda drenada, CPU Mushi no Piu encurralado de
guarda baixa em 720x720 letterbox). Rodar com "1.23" gera
SO os 137-139. v1.24.0: renders NOVOS 140-142 da ANIMACAO
QUADRO A QUADRO (tiras de quadros: idle 8 tempos com o fantasma
do inbetween dentro do ciclo, andar/correr 8 tempos contato/
passagem/voo, soco 6 tempos com o snap seco no ativo). Rodar
com "1.24" gera SO os 140-142. v1.34.0: renders NOVOS
172-174 da ANIMACAO QUADRO A QUADRO 2 (transicoes levantar/
virar/agachar/guarda/freio, soco em 7 tempos com smear atras
e snap seco, luta em letterbox 720x720). Rodar com "1.34"
gera SO os 172-174. v1.35.0: renders NOVOS 175-177 dos
SUBQUADROS NOVOS (idle 12 tempos com idle15/idle25, andar/correr
com andar15/25 e correr15/25 marcados, luta em letterbox
720x720 com subquadro e Assombrado). Rodar com "1.35" gera SO
os 175-177. v1.36.0: renders NOVOS 178-180 dos GOLPES/PULO
(soco e chute em 10 tempos com soco15/25 e chute15/25, pulo em
11 degraus + pouso com pular15/25 e agachar25, luta em letterbox
720x720 com especial25). Rodar com "1.36" gera SO os 178-180.
v1.37.0: renders NOVOS 181-183 da REACAO/QUEDA (apanhar e
bloquear em 8 subtempos com hit15/25 e bloquear25, cair/
rolar/levantar com cair15/25 e levantar15/25, luta em
letterbox 720x720). Rodar com "1.37" gera SO os 181-183.
v1.25.0: renders NOVOS 143-145
da USINA DO METAL VIVA 2 (plateia em 3 fileiras com onda/
headbang/estilos, radiacao trevo de verdade com luzes de aviso,
barris estampados com vazamento, guindaste com luzes perseguindo/
contrapeso/cabo duplo, cones redondos + equalizador LED de 8
barras, faiscas de solda e reflexo das luzes no chao; fundo
espelho com cenario125=True, renders antigos intactos).
Rodar com "1.25" gera SO os 143-145. v1.26.0: renders NOVOS
146-148 da INTRO E TELAS FINAIS (praca do show com POW! e
balao "Alex, calma!", titulo/VS/menu/vitoria em paineis
diagonais roxo/vermelho, final do Arcade em 720x720
letterbox). v1.27.0: renders NOVOS 149-152 de SONS+ATTRACT+SELECAO
(selecao frente a frente com aleatorio, selecao da Equipe
montando o time, demonstracao CPU x CPU do attract e selecao
do Arcade em letterbox 720x720). Rodar com "1.27" gera SO os
149-152. Rodar com "1.26" gera SO os 146-148. v1.28.0:
renders NOVOS 153-156 dos FINAIS DO ARCADE EM CUTSCENE
(Assombrado se desfazendo em fatias na Usina, turma na
praca com balao de reacao, comemoracao com confete atras
dos sprites e lua/logo em letterbox 720x720). Rodar com
"1.28" gera SO os 153-156. v1.29.0: renders NOVOS 157-159
do BALANCEAMENTO MEDIDO (cruzado da CPU Alex x Mushi, Piu
beat aceso derrubando o Darkness e chefao Assombrado x
Alex em letterbox 720x720). Rodar com "1.29" gera SO os
157-159; sem argumento tambem."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(BASE, "gamedata")
OUT = os.path.join(BASE, "renders")
os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CHARS = ["guigo", "rodolpho", "nuscas", "piu", "mushi", "alex"]
NAMES = ["DARKNESS", "BATUTA", "NUSCAS", "PIU", "MUSHI", "ALEX"]
FLOOR = 424
# mesmas tabelas do src/main.c (POSE_ALT / POSE_ANC)
POSE_ALT = {"idle": 216, "idle2": 216, "idle3": 216, "andar": 212,
            "andar2": 212, "andar3": 212, "correr": 198, "correr2": 208,
            "correr3": 208, "pular": 180, "pular2": 194, "soco2": 214,
            "soco": 202, "chute2": 210, "chute": 206, "especial2": 214,
            "especial": 208, "hit2": 212, "hit": 208, "bloquear": 200,
            "bloquear2": 210, "agachar": 132, "agachar2": 142,
            "cair": 46, "cair2": 154, "levantar": 120, "taunt": 208,
            "taunt2": 214, "vitoria": 222, "vitoria2": 218,
            "idle15": 216, "idle25": 216, "andar15": 212,
            "andar25": 212, "correr15": 198, "correr25": 208,
            "agachar15": 132, "bloquear15": 200,
            "soco15": 214, "soco25": 214, "chute15": 210,
            "chute25": 210, "especial15": 214, "especial25": 214,
            "pular15": 180, "pular25": 194, "agachar25": 142,
            "hit15": 212, "hit25": 212, "bloquear25": 200,
            "cair15": 154, "cair25": 154, "levantar15": 120,
            "levantar25": 120}
# canvas do Darkness por pose: proporcao de referencia de todos
# (1.6.3, mesma tabela DARK_W/H do src/main.c)
DARK = {"idle": (201, 440), "idle2": (200, 440), "idle3": (199, 440),
        "andar": (234, 422), "andar2": (289, 440), "andar3": (283, 440),
        "correr": (258, 360), "correr2": (366, 440),
        "correr3": (404, 440), "pular": (207, 307), "pular2": (287, 380),
        "soco2": (350, 440), "soco": (325, 381), "chute2": (243, 440),
        "chute": (303, 383), "especial2": (376, 440),
        "especial": (370, 418), "hit2": (290, 440), "hit": (297, 480),
        "bloquear": (171, 244), "bloquear2": (274, 440),
        "agachar": (170, 204), "agachar2": (327, 360),
        "cair": (281, 78), "cair2": (320, 300), "levantar": (181, 171),
        "taunt": (143, 247), "taunt2": (304, 440),
        "vitoria": (170, 261), "vitoria2": (204, 440),
        "idle15": (201, 440), "idle25": (199, 440),
        "andar15": (234, 422), "andar25": (289, 440),
        "correr15": (258, 360), "correr25": (366, 440),
        "agachar15": (170, 204), "bloquear15": (171, 244),
        "soco15": (350, 440), "soco25": (350, 440),
        "chute15": (243, 440), "chute25": (243, 440),
        "especial15": (376, 440), "especial25": (376, 440),
        "pular15": (207, 307), "pular25": (287, 380),
        "agachar25": (327, 360), "hit15": (290, 440),
        "hit25": (290, 440), "bloquear25": (171, 244),
        "cair15": (320, 300), "cair25": (320, 300),
        "levantar15": (181, 171), "levantar25": (181, 171)}


def largura_pose(pose, dh):
    """Largura exibida = a do Darkness na pose, pra qualquer um."""
    w, h = DARK[pose]
    return w * dh // h


POSE_ANC = {"idle": 50, "idle2": 50, "idle3": 50, "andar": 48,
            "andar2": 48, "andar3": 48, "correr": 48, "correr2": 48,
            "correr3": 48, "pular": 44, "pular2": 46, "soco2": 50,
            "soco": 43, "chute2": 44, "chute": 37, "especial2": 46,
            "especial": 41, "hit2": 50, "hit": 50, "bloquear": 48,
            "bloquear2": 48, "agachar": 48, "agachar2": 47, "cair": 48,
            "cair2": 52, "levantar": 50, "taunt": 45, "taunt2": 47,
            "vitoria": 46, "vitoria2": 50, "idle15": 50, "idle25": 50,
            "andar15": 48, "andar25": 48, "correr15": 48,
            "correr25": 48, "agachar15": 48, "bloquear15": 48,
            "soco15": 50, "soco25": 50, "chute15": 44,
            "chute25": 44, "especial15": 46, "especial25": 46,
            "pular15": 44, "pular25": 46, "agachar25": 47,
            "hit15": 50, "hit25": 50, "bloquear25": 48,
            "cair15": 52, "cair25": 52, "levantar15": 50,
            "levantar25": 50}


def trevo_radiacao(d, cx, cy, r, rot=0.35, cor=(250, 204, 21)):
    """Espelho do simboloRadiacao do motor: disco + 3 setores."""
    d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3],
              fill=(10, 8, 16))
    passo = 2
    for dy in range(-r, r + 1, passo):
        for dx in range(-r, r + 1, passo):
            dist = math.hypot(dx, dy)
            if dist < r * 0.16:
                d.rectangle([cx + dx, cy + dy, cx + dx + passo,
                             cy + dy + passo], fill=cor)
                continue
            if dist < r * 0.44 or dist > r:
                continue
            a = (math.atan2(dy, dx) - rot + math.pi / 2) % (2 * math.pi)
            if a % (2 * math.pi / 3) < math.pi / 3:
                d.rectangle([cx + dx, cy + dy, cx + dx + passo,
                             cy + dy + passo], fill=cor)


def barril(d, x, base, w, h, tipo):
    """Espelho do desenhaBarril do motor."""
    corpo = [(16, 88, 82), (70, 30, 100), (122, 58, 26)][tipo % 3]
    claro = [(34, 140, 128), (118, 58, 160), (178, 96, 44)][tipo % 3]
    topo = base - h
    d.rectangle([x - 3, base - 3, x + w + 3, base + 2], fill=(4, 2, 10))
    d.rectangle([x + 2, topo, x + w - 2, base], fill=corpo)
    d.rectangle([x, topo + 6, x + w, base - 6], fill=corpo)
    d.rectangle([x + 3, topo - 3, x + w - 3, topo + 2], fill=claro)
    d.rectangle([x + 2, topo + 2, x + w - 2, topo + 5], fill=(10, 6, 20))
    for i in range(3):
        y = topo + 11 + i * (h - 22) // 2
        d.rectangle([x, y, x + w, y + 3], fill=(8, 5, 16))
        d.rectangle([x, y + 3, x + w, y + 5], fill=claro)
    for i in range(4):
        d.rectangle([x + 2 + i * (w - 4) // 4, base - 11,
                     x + 2 + (i + 1) * (w - 4) // 4, base - 5],
                    fill=(14, 10, 22) if i % 2 else (250, 204, 21))
    trevo_radiacao(d, x + w // 2, topo + h // 2 - 4, w // 4, rot=0)
    if tipo % 3 == 0:  # vazamento verde
        d.rectangle([x + w - 7, topo + 16, x + w - 4, topo + 34],
                    fill=(74, 222, 128))
    if tipo % 3 == 2:  # luzinha de aviso
        d.rectangle([x + w // 2 - 3, topo - 9, x + w // 2 + 3, topo - 3],
                    fill=(255, 60, 60))


def fundo(d, cenario125=False):
    for i in range(30):
        u = i * 255 // 29
        d.rectangle([0, i * 16, 640, i * 16 + 16],
                    fill=(8 + u // 10, 3 + u // 24, 24 + u // 7))
    rng = random.Random(7)
    for _ in range(70):
        x, y = rng.randrange(640), rng.randrange(200)
        d.rectangle([x, y, x + 2, y + 2], fill=(220, 210, 255))
    d.ellipse([474, 34, 526, 86], fill=(216, 180, 254))        # lua roxa
    d.ellipse([492, 30, 536, 74], fill=(16, 7, 36))
    for x, alt in [(20, 150), (96, 190), (470, 170), (552, 140)]:
        d.rectangle([x, 330 - alt, x + 64, 394], fill=(18, 10, 36))
        for k in range(7):
            d.rectangle([x + 8 + (k * 17) % 44, 338 - alt + (k * 29) % max(20, alt - 30),
                         x + 12 + (k * 17) % 44, 343 - alt + (k * 29) % max(20, alt - 30)],
                        fill=(250, 204, 21))
    # guindaste com caixote balancando (1.3.0)
    d.rectangle([0, 58, 640, 64], fill=(14, 8, 28))
    d.rectangle([0, 72, 640, 76], fill=(14, 8, 28))
    for i in range(14):
        d.line([i * 48, 72, i * 48 + 24, 58], fill=(14, 8, 28), width=3)
        d.line([i * 48 + 24, 58, i * 48 + 48, 72], fill=(14, 8, 28), width=3)
    d.rectangle([115, 58, 125, 294], fill=(14, 8, 28))
    if cenario125:  # luzes perseguindo + contrapeso (1.25.0)
        for i in range(8):
            acesa = i % 4 == 1
            d.rectangle([30 + i * 82, 61, 36 + i * 82, 65],
                        fill=(251, 191, 36) if acesa else (90, 70, 30))
        d.rectangle([74, 86, 104, 126], fill=(20, 12, 38))
        d.rectangle([74, 86, 104, 92], fill=(44, 28, 68))
        d.line([89, 86, 89, 64], fill=(14, 8, 28), width=3)
    d.rectangle([372, 74, 398, 88], fill=(20, 12, 38))
    d.rectangle([382, 66, 388, 72], fill=(255, 60, 60))
    if cenario125:  # cabo duplo + bloco do gancho + listras
        d.line([380, 88, 390, 154], fill=(10, 6, 20), width=2)
        d.line([390, 88, 398, 154], fill=(10, 6, 20), width=2)
        d.rectangle([386, 154, 402, 164], fill=(52, 36, 78))
        d.rectangle([386, 158, 402, 161], fill=(250, 204, 21))
    else:
        d.line([385, 88, 394, 168], fill=(10, 6, 20), width=3)
    d.rectangle([375, 168, 413, 198], fill=(26, 16, 44),
                outline=(44, 28, 68), width=3)
    d.line([375, 174, 413, 198], fill=(44, 28, 68), width=3)
    d.line([413, 174, 375, 198], fill=(44, 28, 68), width=3)
    if cenario125:
        for i in range(3):
            d.rectangle([375 + i * 13, 192, 388 + i * 13, 198],
                        fill=(14, 10, 22) if i % 2 else (250, 204, 21))
    d.rectangle([0, 286, 640, 394], fill=(24, 14, 42))          # fabrica
    for i in range(12):
        x = 6 + i * 54
        d.rectangle([x, 304, x + 30, 338], fill=(249, 170, 60))
        d.rectangle([x + 13, 304, x + 17, 338], fill=(12, 7, 24))
        d.rectangle([x, 319, x + 30, 323], fill=(12, 7, 24))
    # grafite + ventiladores + caixas de som pulsando (1.3.0)
    d.rectangle([219, 287, 401, 304], fill=(8, 4, 18))
    d.text((224, 296), "AQUELA GALERA!", font=ImageFont.truetype(F, 15),
           fill=(196, 141, 255))
    for cx in (194, 454):
        d.rectangle([cx - 27, 299, cx + 27, 353], fill=(10, 6, 20),
                    outline=(52, 36, 78), width=3)
        for k in range(3):
            ang = 0.7 + k * 2.094
            x2, y2 = cx + math.cos(ang) * 21, 326 + math.sin(ang) * 21
            d.line([cx, 326, x2, y2], fill=(96, 70, 140), width=9)
            d.rectangle([x2 - 5, y2 - 5, x2 + 5, y2 + 5], fill=(96, 70, 140))
        for k in range(-2, 3):
            d.rectangle([cx + k * 11 - 1, 299, cx + k * 11 + 1, 353],
                        fill=(8, 5, 16))
    for x in (31, 581):
        d.rectangle([x, 286, x + 58, 394], fill=(12, 8, 24),
                    outline=(88, 28, 140), width=3)
        for cy in (312, 360):
            d.ellipse([x + 6, cy - 23, x + 52, cy + 23], fill=(58, 38, 88))
            d.ellipse([x + 17, cy - 12, x + 41, cy + 12], fill=(16, 10, 30))
            d.rectangle([x + 25, cy - 4, x + 33, cy + 4],
                        fill=(216, 180, 254))
        if cenario125:  # equalizador LED 8 barras + pico (1.25.0)
            for k in range(8):
                alt = [18, 24, 12, 27, 20, 25, 15, 22][k]
                bx = x + 3 + k * 7
                for seg in range(alt // 5 + 1):
                    cor_seg = ((74, 222, 128) if seg < 3 else
                               (251, 191, 36) if seg < 5 else
                               (255, 60, 60))
                    d.rectangle([bx, 279 - seg * 5, bx + 5,
                                 282 - seg * 5], fill=cor_seg)
                d.rectangle([bx, 278 - alt, bx + 5, 280 - alt],
                            fill=(255, 255, 255))
            for cy in (312, 360):  # parafusos dos cones
                for px_, py_ in [(5, -21), (50, -21), (5, 18), (50, 18)]:
                    d.rectangle([x + px_, cy + py_, x + px_ + 3,
                                 cy + py_ + 3], fill=(120, 90, 170))
        else:
            for k in range(6):
                alt = 6 + (k * 7) % 15
                d.rectangle([x + 5 + k * 9, 284 - alt, x + 11 + k * 9, 284],
                            fill=(74, 222, 128) if k < 4 else (220, 38, 38))
    # correntes com gancho (1.3.0)
    for x in (125, 595):
        for seg in range(9):
            xx = x + seg // 2
            d.rectangle([xx - 3, seg * 16, xx + 3, seg * 16 + 9],
                        fill=(30, 20, 48))
        d.line([x + 4, 144, x + 4, 162], fill=(52, 36, 78), width=5)
        d.line([x + 4, 162, x + 16, 172], fill=(52, 36, 78), width=5)
        d.line([x + 16, 172, x + 16, 156], fill=(52, 36, 78), width=5)
    d.rectangle([184, 80, 456, 130], fill=(18, 6, 32),
                outline=(168, 85, 247), width=3)                # neon
    d.text((320, 105), "USINA DO METAL",
           font=ImageFont.truetype(F, 24), fill=(250, 204, 21), anchor="mm")
    if cenario125:  # radiacao trevo + luzes de aviso (1.25.0)
        trevo_radiacao(d, 320, 188, 30, rot=0.5, cor=(110, 86, 14))
        trevo_radiacao(d, 320, 188, 27, rot=0.5)
        for k, cor_luz in enumerate([(255, 60, 60), (251, 191, 36),
                                     (74, 222, 128)]):
            d.rectangle([262 + k * 8, 185, 268 + k * 8, 191], fill=cor_luz)
            d.rectangle([364 + k * 8, 185, 370 + k * 8, 191], fill=cor_luz)
        # faiscas de solda (fonte esquerda, rajada)
        sx, sy = 154, 334
        d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9],
                  fill=(28, 54, 84))
        d.rectangle([sx - 3, sy - 3, sx + 3, sy + 3],
                    fill=(220, 245, 255))
        rng_s = random.Random(25)
        for _ in range(16):
            vx, vy, t = rng_s.randint(-6, 6), rng_s.randint(-6, 0), \
                rng_s.randint(4, 24)
            fx, fy = sx + vx * t // 3, sy + vy * t // 3 + t * t // 16
            d.line([fx, fy, fx - vx // 2, fy - 3],
                   fill=(255, 200, 60), width=2)
            d.rectangle([fx, fy, fx + 2, fy + 2], fill=(255, 220, 120))
    filas = ([(366, 9), (386, 12), (404, 15)] if cenario125
             else [(372, 11), (398, 15)])
    for fila, (base, esc) in enumerate(filas):  # plateia
        for i in range(24):
            x = 2 + i * 27 + (fila * 13 if not cenario125 else
                              [0, 13, 5][fila])
            onda = 0
            if cenario125:  # crista da onda viajando
                v = math.sin(2.2 - i * 0.52 - fila * 0.9)
                onda = int((v - 0.70) * 19) if v > 0.70 else 0
            pulo = (i * 7 + fila * 3) % 5 + onda
            topo = base - esc - 18 - pulo
            camisa = [(40, 22, 66), (66, 24, 40), (24, 40, 66),
                      (52, 40, 20), (30, 56, 44), (58, 30, 84)][
                          (i + fila * 2) % (6 if cenario125 else 3)]
            if cenario125 and fila == 0:  # silhueta do fundo
                d.rectangle([x, topo + esc, x + esc + 5, base + 8],
                            fill=(18, 11, 34))
                d.rectangle([x + 2, topo, x + 2 + esc, topo + esc],
                            fill=(18, 11, 34))
                if i % 4 == 0:
                    d.rectangle([x + esc // 2 - 2, topo - 7,
                                 x + esc // 2 + 3, topo],
                                fill=(18, 11, 34))
                continue
            pele = [(198, 150, 112), (168, 116, 82), (128, 84, 58),
                    (92, 58, 40), (222, 178, 140)][(i * 3 + fila) % 5] \
                if cenario125 else (198, 150, 112)
            d.rectangle([x, topo + esc, x + esc + 5, base + 8], fill=camisa)
            if cenario125 and i % 3 == 0:
                d.rectangle([x + 2, topo + esc + 6, x + esc + 3,
                             topo + esc + 9], fill=(230, 220, 240))
            d.rectangle([x + 2, topo, x + 2 + esc, topo + esc], fill=pele)
            if cenario125:  # cabelos variados
                cab = [(14, 9, 24), (44, 26, 14), (96, 64, 30),
                       (120, 40, 120)][(i + fila) % 4]
                if i % 7 == 0:  # bone
                    d.rectangle([x + 1, topo - 3, x + esc + 3, topo + 2],
                                fill=cab)
                    d.rectangle([x + esc + 1, topo - 1, x + esc + 7,
                                 topo + 2], fill=cab)
                elif i % 7 != 1:  # 1 = careca
                    d.rectangle([x + 1, topo - 3, x + esc + 3, topo + 2],
                                fill=cab)
                    if i % 5 == 0:
                        d.rectangle([x + esc // 2 - 2, topo - 10,
                                     x + esc // 2 + 3, topo - 2], fill=cab)
                    if i % 4 == 2:  # cabelao
                        d.rectangle([x, topo, x + 3, topo + esc + 7],
                                    fill=cab)
                        d.rectangle([x + esc + 2, topo, x + esc + 5,
                                     topo + esc + 7], fill=cab)
            d.rectangle([x - 4, topo - 6, x + 1, topo + esc], fill=camisa)
            d.rectangle([x + esc + 4, topo - 6, x + esc + 9, topo + esc],
                        fill=camisa)
            if cenario125 and (onda > 1 or i % 3 == 0):  # maos/chifrinho
                d.rectangle([x - 5, topo - 11, x - 2, topo - 5], fill=pele)
                d.rectangle([x - 1, topo - 11, x + 2, topo - 5], fill=pele)
                d.rectangle([x + esc + 4, topo - 11, x + esc + 7,
                             topo - 5], fill=pele)
                d.rectangle([x + esc + 8, topo - 11, x + esc + 11,
                             topo - 5], fill=pele)
            if cenario125 and i % 11 == 0:  # luzinha de celular
                d.rectangle([x + esc + 7, topo - 14, x + esc + 11,
                             topo - 8], fill=(220, 240, 255))
    for i in range(8):                                          # chao
        d.rectangle([0, FLOOR - 30 + i * 11, 640, FLOOR - 19 + i * 11],
                    fill=(26 + i * 5, 12 + i * 3, 44 + i * 6))
    d.rectangle([0, FLOOR - 30, 640, FLOOR - 27], fill=(168, 85, 247))
    for a in range(36):                                         # brasao
        ang = a * math.pi / 18
        x, y = 320 + math.cos(ang) * 148, 440 + math.sin(ang) * 24
        d.rectangle([x - 4, y - 2, x + 4, y + 2], fill=(168, 85, 247))
    if cenario125:  # reflexo das luzes + pocas + barris (1.25.0)
        camada = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
        dc = ImageDraw.Draw(camada)
        for lx, cor_luz, larg0 in [(320, (168, 85, 247), 34),
                                   (320, (250, 204, 21), 26),
                                   (60, (216, 180, 254), 22),
                                   (610, (216, 180, 254), 22),
                                   (73, (74, 222, 128), 20)]:
            for seg in range(6):
                larg = larg0 - seg * 3
                dc.rectangle([lx - larg // 2, 430 + seg * 8,
                              lx + larg // 2, 433 + seg * 8],
                             fill=cor_luz + (86 - seg * 12,))
        for i in range(4):  # pocas com ondinhas
            x, y = 170 + i * 230 - 90, 452 + (i % 2) * 12
            dc.rectangle([x - 30, y, x + 30, y + 4],
                         fill=(150, 85, 247, 80))
            dc.rectangle([x - 14, y - 2, x + 14, y], fill=(220, 240, 255, 110))
        d._image.alpha_composite(camada)
        for cx_, tipos in [(73, (1, 0, 2)), (573, (2, 1, 0))]:
            barril(d, cx_ + 16, 424, 30, 50, tipos[0])
            barril(d, cx_ - 14, 432, 34, 58, tipos[1])
            barril(d, cx_ + 22, 432, 34, 58, tipos[2])


def sombra(img, cx, ch, alt=0):
    """Sombra suave em degrade, encolhe com a altura do pulo."""
    esc = max(0.42, 1.0 - alt / 340.0)
    larg = int(76 * esc)  # 1.2.0 Batuta = Mushi
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    for i in range(4, -1, -1):
        w, h = larg * (55 + i * 13) // 100, 5 + i * 2
        d.ellipse([cx - w // 2, FLOOR + 3, cx + w // 2, FLOOR + 3 + h],
                  fill=(2, 0, 8, int((120 * esc + 18) / (1 + i))))
    img.alpha_composite(camada)


def sprite(img, ch, skin, pose, cx, altura=216, flip=False, flash=None,
           dy=0, alfa=255, reflexo=True, escurecer=False):
    """Mesma escala/ancora do motor: altura por pose, ancora no corpo,
    pes no chao (FLOOR). 1.6.3: largura exibida e a do Darkness na
    pose pra todos (mesmo tamanho/proporcao)."""
    dh = POSE_ALT[pose] * altura // 216
    p = os.path.join(DATA, "sprites", ch, f"skin{skin}", pose + ".png")
    im = Image.open(p).convert("RGBA")
    dw = largura_pose(pose, dh)
    im = im.resize((dw, dh), Image.LANCZOS)
    if escurecer:  # Assombrado: silhueta escura do proprio lutador
        r, g, b, a = im.split()
        im = Image.merge("RGBA", (r.point(lambda v: v * 20 // 100),
                                  g.point(lambda v: v * 16 // 100),
                                  b.point(lambda v: v * 32 // 100), a))
    if flash:  # flash de 1 frame: tinge por cima, corpo continua visivel
        ting = Image.new("RGBA", im.size, flash + (255,))
        mascara = im.split()[3].point(lambda a: a * 80 // 255)
        im.paste(ting, (0, 0), mascara)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    anc = POSE_ANC[pose]
    if ch == "piu" and pose in ("chute2", "chute15", "chute25"):
        anc = 24  # 1.6.2: corpo nos 246px da esquerda do canvas 516
    dx = cx - dw * (100 - anc) // 100 if flip else cx - dw * anc // 100
    if alfa < 255:  # fantasma do inbetween (1.4.0)
        im.putalpha(im.split()[3].point(lambda a: a * alfa // 255))
    if reflexo:
        # reflexo no chao de metal (1.3.0): espelhado e transparente
        refl = im.transpose(Image.FLIP_TOP_BOTTOM).resize(
            (dw, max(8, dh // 3)), Image.LANCZOS)
        refl.putalpha(refl.split()[3].point(lambda a: a * 70 // 255))
        img.alpha_composite(refl, (dx, FLOOR + 3))
    img.alpha_composite(im, (dx, FLOOR - dh + dy))
    return dw, dh


def impacto(d, x, y, direcao=1, cor=(255, 214, 80), forca=0,
            sem_anel=False):
    """Impacto arcade igual ao motor: nucleo alongado na direcao do
    golpe, lascas triangulares, anel de choque fino, speedlines curtas.
    Nada de sol/alvo cartoon."""
    rng = random.Random(42 + forca)
    comp = (38 + forca * 13) * 1.1
    alt = comp * 0.30
    d.polygon([(x - direcao * comp * .35, y),
               (x + direcao * comp * .18, y - alt),
               (x + direcao * comp, y)], fill=cor)
    d.polygon([(x - direcao * comp * .35, y),
               (x + direcao * comp * .18, y + alt),
               (x + direcao * comp, y)], fill=cor)
    d.polygon([(x - direcao * comp * .18, y),
               (x + direcao * comp * .16, y - alt * .52),
               (x + direcao * comp * .72, y)], fill=(255, 255, 255))
    d.polygon([(x - direcao * comp * .18, y),
               (x + direcao * comp * .16, y + alt * .52),
               (x + direcao * comp * .72, y)], fill=(255, 255, 255))
    if not sem_anel:  # 1.6.2: chute nao tem anel/meio circulo
        r = 20 + forca * 7
        d.ellipse([x - r, y - r * .82, x + r, y + r * .82],
                  outline=cor, width=3)
    for _ in range(9 + forca * 5):  # lascas no cone do golpe
        ang = math.radians(rng.randint(-60, 60)) + (0 if direcao > 0 else math.pi)
        dist = rng.randint(24, 66 + forca * 16)
        px, py = x + math.cos(ang) * dist, y + math.sin(ang) * dist - 6
        tam = rng.randint(7, 13 + forca * 2)
        ux, uy = math.cos(ang), math.sin(ang)
        d.polygon([(px + ux * tam, py + uy * tam),
                   (px - uy * tam * .34 - ux * tam * .4,
                    py + ux * tam * .34 - uy * tam * .4),
                   (px + uy * tam * .34 - ux * tam * .4,
                    py - ux * tam * .34 - uy * tam * .4)], fill=cor)
    for _ in range(5 + forca * 2):  # speedlines curtas
        oy = rng.randint(-22, 22)
        sx = x - direcao * rng.randint(6, 26)
        d.line([sx, y + oy, sx - direcao * rng.randint(20, 38), y + oy],
               fill=(255, 255, 255), width=2)


# retrato do HUD Opcao A (1.6.4): mesmas fracoes de recorte do
# src/main.c (ROSTO_X0/X1) e do gerador Mobile aprovado
ROSTO = {"guigo": (0.32, 0.76), "rodolpho": (0.50, 0.88),
         "nuscas": (0.42, 0.82), "piu": (0.42, 0.90),
         "mushi": (0.44, 0.86), "alex": (0.48, 0.92)}
RETRATO_OLHO = {"guigo": (63, 37), "rodolpho": (58, 34),
                "nuscas": (65, 38), "piu": (60, 42),
                "mushi": (62, 38), "alex": (59, 37)}


def retrato(img, ch, skin, esp, assombrado=False):
    """Foto fixa 52x52 abaixo da ponta externa da barra (x=24 ou
    564, y=46), fundo roxo escuro, moldura amarela/vermelha.
    Recorte quadrado do idle: sem esticar, sem animar."""
    x = 564 if esp else 24
    im = Image.open(os.path.join(DATA, "sprites", ch,
                                 f"skin{skin}", "idle.png")).convert("RGBA")
    x0, x1 = ROSTO[ch]
    cx0, cx1 = int(im.width * x0), int(im.width * x1)
    corte = im.crop((cx0, 0, cx1, cx1 - cx0)).resize((52, 52),
                                                      Image.LANCZOS)
    if assombrado:  # silhueta escura, igual ao corpo (36,30,58)
        r, g, b, a = corte.split()
        corte = Image.merge("RGBA", (r.point(lambda v: v * 36 // 255),
                                     g.point(lambda v: v * 30 // 255),
                                     b.point(lambda v: v * 58 // 255), a))
    if esp:
        corte = corte.transpose(Image.FLIP_LEFT_RIGHT)
    fundo_r = Image.new("RGBA", (52, 52), (26, 12, 48, 255))
    fundo_r.alpha_composite(corte)
    img.alpha_composite(fundo_r, (x, 46))
    d = ImageDraw.Draw(img)
    if assombrado:
        ox, oy = RETRATO_OLHO[ch]
        ex = x + (52 - 52 * ox // 100 if esp else 52 * ox // 100)
        ey = 46 + 52 * oy // 100
        d.rectangle([ex - 3, ey - 2, ex + 2, ey + 1], fill=(255, 30, 30))
        d.rectangle([ex - 1, ey - 1, ex, ey], fill=(255, 120, 120))
    d.rectangle([x - 3, 43, x + 54, 100],
                outline=(248, 113, 113) if esp else (250, 204, 21),
                width=3)
    d.rectangle([x, 46, x + 51, 97], outline=(10, 5, 24), width=1)


def hud(d, vida=(0.82, 0.57), nomes=("DARKNESS", "BATUTA"),
        fantasma=None, equipe=None, chars=None, skins=(1, 1),
        wins=(0, 0), timer="47", guarda=(100, 100),
        guarda_quebrada=(False, False), energia=(0.59, 0.59),
        max_tempo=(None, None), tontura=(0.0, 0.0),
        tonto=(False, False)):
    img = d._image  # o retrato e sprite: compoe na imagem do desenho
    if chars is None:  # deriva do nome; ASSOMBRADO copia o outro lado
        chars = []
        for nome in nomes:
            base = nome.replace(" (CPU)", "")
            chars.append(CHARS[NAMES.index(base)] if base in NAMES
                         else None)
        for i in (0, 1):
            if chars[i] is None:
                chars[i] = chars[1 - i] or "guigo"
    for idx, (x, u, nome, esp) in enumerate(
            [(24, vida[0], nomes[0], False), (356, vida[1], nomes[1], True)]):
        d.rectangle([x, 20, x + 260, 38], fill=(60, 20, 30),
                    outline=(250, 204, 21), width=2)
        if fantasma:  # barra fantasma drenando (1.3.0)
            gw = int(260 * fantasma[idx])
            d.rectangle([x + 260 - gw if esp else x, 20,
                         x + 260 if esp else x + gw, 38],
                        fill=(255, 240, 200))
        fw = int(260 * u)
        cor_vida = (60, 220, 60) if u > 0.5 else (249, 180, 60)
        d.rectangle([x + 260 - fw if esp else x, 20,
                     x + 260 if esp else x + fw, 38], fill=cor_vida)
        # retrato Opcao A (1.6.4) + nome ao lado, vitorias/time sob
        # o nome: mesma geometria do desenhaHUD do motor
        retrato(img, chars[idx], skins[idx], esp,
                assombrado=(nome == "ASSOMBRADO"))
        nome_x = 556 if esp else 84
        # placa escura atras do nome (a lua apagava a leitura)
        placa_w = int(ImageDraw.Draw(img).textlength(
            nome, font=ImageFont.truetype(F, 17))) + 12
        if equipe:
            placa_w = max(placa_w, 157)
        placa = Image.new("RGBA", (placa_w, 58), (8, 4, 16, 150))
        img.alpha_composite(placa, (nome_x + 4 - placa_w if esp
                                    else nome_x - 4, 43))
        d = ImageDraw.Draw(img)
        d.text((nome_x, 56), nome,
               font=ImageFont.truetype(F, 17), fill=(255, 255, 255),
               anchor="rm" if esp else "lm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        # 1.20.0 barra fina de guarda sob a vida (84..284 /
        # 356..556, y41): depois do retrato, acima do nome
        gx = 356 if esp else 84
        gw = 200
        fw_g = int(gw * max(0, min(100, guarda[idx])) / 100)
        d.rectangle([gx - 1, 40, gx + gw, 46], fill=(10, 6, 20))
        d.rectangle([gx, 41, gx + gw - 1, 45], fill=(38, 26, 54))
        if guarda[idx] < 30 or guarda_quebrada[idx]:
            cor_g = (255, 60, 60)
        elif guarda[idx] < 55:
            cor_g = (251, 191, 36)
        else:
            cor_g = (96, 200, 250)
        if fw_g:
            x0 = gx + gw - fw_g if esp else gx
            d.rectangle([x0, 41, x0 + fw_g - 1, 45], fill=cor_g)
            d.rectangle([x0, 41, x0 + fw_g - 1, 41],
                        fill=(255, 255, 255))
        # 1.31.0 barrinha amarela fina de tontura (y47, 3px)
        # colada sob a guarda, mesma largura/x do motor: acima
        # do nome (y50), longe do retrato; cheia pisca no tonto
        fw_t = int(gw * max(0.0, min(1.0, tontura[idx])))
        d.rectangle([gx - 1, 47, gx + gw, 49], fill=(10, 6, 20))
        d.rectangle([gx, 47, gx + gw - 1, 49], fill=(38, 26, 54))
        if fw_t:
            x0 = gx + gw - fw_t if esp else gx
            d.rectangle([x0, 47, x0 + fw_t - 1, 49],
                        fill=(255, 255, 255) if tonto[idx]
                        else (250, 204, 21))
        for w in range(min(wins[idx], 3)):
            qx = nome_x - 12 - w * 18 if esp else nome_x + w * 18
            d.rectangle([qx, 68, qx + 11, 79], fill=(250, 204, 21))
        if equipe:  # pips do time + proximo, ao lado do retrato
            atual, prox = equipe[idx]
            for t in range(3):
                qx = nome_x - 14 - t * 20 if esp else nome_x + t * 20
                d.rectangle([qx, 84, qx + 13, 97],
                            fill=(168, 85, 247) if t >= atual else (40, 30, 60))
                if t == atual:
                    d.rectangle([qx - 2, 82, qx + 15, 99],
                                outline=(255, 255, 255), width=2)
            d.text((nome_x - 62 if esp else nome_x + 62, 91), prox,
                   font=ImageFont.truetype(F, 12), fill=(200, 180, 230),
                   anchor="rm" if esp else "lm")
        d.rectangle([x, 448, x + 220, 460], fill=(60, 20, 30),
                    outline=(250, 204, 21), width=2)
        fw_e = int(220 * max(0.0, min(1.0, energia[idx])))
        if fw_e:
            ex0 = x + 220 - fw_e if esp else x
            d.rectangle([ex0, 448, ex0 + fw_e - 1, 460],
                        fill=(168, 85, 247))
        if max_tempo[idx] is not None:
            # 1.21.0 HUD do MODO MAX igual ao motor: MAX+tempo
            # na linha do ENERGIA (y432), barrinha fina y441 e
            # moldura dourada na energia; retrato/nome livres
            d.text((x + 220 if esp else x, 436), "ENERGIA",
                   font=ImageFont.truetype(F, 11),
                   fill=(216, 180, 254),
                   anchor="rm" if esp else "lm",
                   stroke_width=2, stroke_fill=(8, 4, 16))
            rotulo = "MAX %.1fS" % max_tempo[idx]
            rotulo = rotulo.replace(".", ",")
            d.text((x if esp else x + 220, 436), rotulo,
                   font=ImageFont.truetype(F, 11),
                   fill=(250, 204, 21),
                   anchor="lm" if esp else "rm",
                   stroke_width=2, stroke_fill=(8, 4, 16))
            fw_m = int(220 * max_tempo[idx] / 8.0)
            d.rectangle([x - 1, 440, x + 221, 446],
                        fill=(10, 6, 20))
            d.rectangle([x, 441, x + 219, 445], fill=(38, 26, 54))
            mx0 = x + 220 - fw_m if esp else x
            d.rectangle([mx0, 441, mx0 + fw_m - 1, 445],
                        fill=(255, 60, 40))
            d.rectangle([mx0, 441, mx0 + fw_m - 1, 442],
                        fill=(250, 204, 21))
            d.rectangle([x - 3, 445, x + 223, 463],
                        outline=(250, 204, 21), width=2)
    if timer == "TREINO":  # treino infinito: sem caixa/contagem
        d.text((320, 32), "TREINO", font=ImageFont.truetype(F, 20),
               fill=(216, 180, 254), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        return
    d.rectangle([296, 14, 344, 54], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    if timer == "inf":  # simbolo desenhado, igual ao motor
        for cx in (311, 329):
            d.ellipse([cx - 9, 26, cx + 9, 42],
                      outline=(255, 255, 255), width=3)
    else:
        d.text((320, 34), timer, font=ImageFont.truetype(F, 30),
               fill=(255, 255, 255), anchor="mm")


def menu():
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    logo = Image.open(os.path.join(DATA, "logo.png")).convert("RGBA")
    logo = logo.resize((430, logo.height * 430 // logo.width), Image.LANCZOS)
    img.alpha_composite(logo, (105, 8))
    for i, t in enumerate(["ARCADE", "VS CPU", "VS 2 JOGADORES",
                           "TREINO", "CREDITOS"]):
        y, sel = 252 + i * 40, i == 0
        d.rectangle([190, y, 450, y + 32],
                    fill=(88, 28, 140) if sel else (24, 12, 44),
                    outline=(250, 204, 21) if sel else (120, 90, 180),
                    width=3 if sel else 2)
        d.text((320, y + 16), t, font=ImageFont.truetype(F, 19),
               fill=(255, 255, 255), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "01-menu.png"))


def selecao():
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 120))
    d.text((320, 36), "ESCOLHA SEU LUTADOR",
           font=ImageFont.truetype(F, 26), fill=(250, 204, 21), anchor="mm")
    for i, ch in enumerate(CHARS):
        x, sel = 28 + i * 102, i == 0
        d.rectangle([x, 84, x + 94, 274],
                    fill=(70, 26, 110) if sel else (22, 12, 40),
                    outline=(250, 204, 21) if sel else (110, 80, 170),
                    width=4 if sel else 2)
        # idle na caixa, mesma ancora/escala (altura 168), pes em 274
        dh = POSE_ALT["idle"] * 168 // 216
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        dw = largura_pose("idle", dh)
        im = im.resize((dw, dh), Image.LANCZOS)
        img.alpha_composite(im, (x + 47 - dw * POSE_ANC["idle"] // 100,
                                 274 - dh))
        d.text((x + 47, 292), NAMES[i], font=ImageFont.truetype(F, 13),
               fill=(255, 255, 255), anchor="mm")
    d.text((320, 332), "DARKNESS OF THE MOON",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254), anchor="mm")
    d.text((320, 368), "ROUPA UNICA DE CADA UM", font=ImageFont.truetype(F, 19),
           fill=(255, 255, 255), anchor="mm")
    d.text((320, 404), "A CONFIRMA   B VOLTA",
           font=ImageFont.truetype(F, 19), fill=(200, 180, 230), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "02-selecao.png"))


def luta_impacto():
    """Soco do Darkness conectando no Batuta: impacto no centro da
    sobreposicao hitbox (281..355) x hurtbox (351..409) = (353,285)."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    sombra(img, 265, "guigo")
    sombra(img, 380, "rodolpho")
    sprite(img, "rodolpho", 1, "hit2", 380, flip=True,
           flash=(255, 205, 90))
    sprite(img, "guigo", 1, "soco", 265)
    d = ImageDraw.Draw(img)
    impacto(d, 353, 285, direcao=1, cor=(255, 214, 80), forca=0)
    hud(d)
    d.text((140, 118), "3 HITS!", font=ImageFont.truetype(F, 26),
           fill=(250, 204, 21), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "03-luta-impacto.png"))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))  # letterbox sem esticar
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS), (0, 90))
    quad.save(os.path.join(OUT, "05-luta-720x720-letterbox.png"))


def caixa(d, x, y, w, h, cor):
    camada = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    ImageDraw.Draw(camada).rectangle([x, y, x + w, y + h],
                                     fill=cor + (52,))
    return camada


def treino():
    """Treino com caixas: chute ativo do Darkness, Alex parado.
    Azul = hurtbox, verde = pushbox, vermelha = hitbox do pe."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    sombra(img, 240, "guigo")
    sombra(img, 430, "alex")
    sprite(img, "alex", 1, "idle", 430, flip=True)
    sprite(img, "guigo", 1, "chute", 240)
    # caixas nas coordenadas exatas do motor
    for (x, y, w, h, cor) in [
            (240 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),   # hurt P1
            (430 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),   # hurt P2
            (240 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),    # push P1
            (430 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),    # push P2
            (240 + 20, FLOOR - 188, 82, 64, (255, 60, 60))]:    # hit chute
        img.alpha_composite(caixa(d, x, y, w, h, cor))
    d = ImageDraw.Draw(img)
    for (x, y, w, h, cor) in [
            (240 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
            (430 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
            (240 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
            (430 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
            (240 + 20, FLOOR - 188, 82, 64, (255, 60, 60))]:
        d.rectangle([x, y, x + w, y + h], outline=cor, width=2)
    hud(d, vida=(1.0, 1.0), nomes=("DARKNESS", "ALEX"))
    d.rectangle([110, 66, 530, 96], fill=(10, 6, 20),
                outline=(216, 180, 254), width=2)
    d.text((320, 81), "TREINO: AZUL CORPO - VERDE TRONCO - VERMELHO GOLPE",
           font=ImageFont.truetype(F, 13), fill=(255, 255, 255), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "04-treino-hitbox.png"))


def batuta_mushi():
    """1.2.0: Batuta x Mushi frente a frente, mesma altura (216),
    Batuta menos musculoso. Linha guia na altura da cabeca."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    sombra(img, 215, "rodolpho")
    sombra(img, 425, "mushi")
    sprite(img, "rodolpho", 1, "idle", 215)
    sprite(img, "mushi", 1, "idle", 425, flip=True)
    d = ImageDraw.Draw(img)
    topo = FLOOR - POSE_ALT["idle"]
    for x in range(110, 540, 22):
        d.line([x, topo, x + 13, topo], fill=(250, 204, 21), width=3)
    hud(d, vida=(1.0, 1.0), nomes=("BATUTA", "MUSHI"))
    img.convert("RGB").save(os.path.join(OUT, "06-batuta-mushi.png"))


def garra(d, x, y, direcao=1):
    """Chama/garra de trevas do Darkness (alongada, sem bola roxa)."""
    for o, ponta in [(-15, 31), (0, 42), (15, 31)]:
        for larg, cor, recuo in [(11, (22, 4, 42), 19), (8, (109, 40, 217), 15),
                                 (4, (196, 141, 255), 25)]:
            d.line([x - direcao * (46 - recuo), y + o,
                    x + direcao * (ponta - recuo // 2), y + o // 3],
                   fill=cor, width=larg)
    d.line([x - direcao * 16, y + 2, x + direcao * 30, y + 2],
           fill=(245, 240, 255), width=3)


def nota(d, x, y, direcao=1):
    d.ellipse([x - 13, y - 4, x + 9, y + 11], fill=(250, 204, 21))
    d.line([x + direcao * 8, y + 2, x + direcao * 8, y - 24],
           fill=(56, 189, 248), width=3)
    d.polygon([(x + direcao * 8, y - 24), (x + direcao * 22, y - 17),
               (x + direcao * 8, y - 11)], fill=(56, 189, 248))


def janela(d, x, y):
    d.rectangle([x - 24, y - 18, x + 24, y + 18], fill=(8, 32, 20),
                outline=(74, 222, 128), width=2)
    d.rectangle([x - 24, y - 18, x + 24, y - 9], fill=(22, 101, 52))
    d.rectangle([x - 19, y - 15, x - 14, y - 10], fill=(220, 38, 38))
    d.rectangle([x - 11, y - 15, x - 6, y - 10], fill=(250, 204, 21))
    for dy, larg in [(-4, 26), (3, 32), (10, 20)]:
        d.rectangle([x - 18, y + dy, x - 18 + larg, y + dy + 3],
                    fill=(134, 239, 172))
    d.rectangle([x + 2, y + 6, x + 22, y + 18], fill=(220, 38, 38))


def menu_equipe():
    """08: menu v1.3.0 com EQUIPE 3V3 selecionado."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    logo = Image.open(os.path.join(DATA, "logo.png")).convert("RGBA")
    logo = logo.resize((430, logo.height * 430 // logo.width), Image.LANCZOS)
    img.alpha_composite(logo, (105, 8))
    d = ImageDraw.Draw(img)
    itens = ["ARCADE", "VS CPU", "VS 2 JOGADORES", "EQUIPE 3V3",
             "TREINO", "CREDITOS"]
    for i, t in enumerate(itens):
        y, sel = 222 + i * 37, i == 3
        d.rectangle([190, y, 450, y + 31],
                    fill=(88, 28, 140) if sel else (24, 12, 44),
                    outline=(250, 204, 21) if sel else (120, 90, 180),
                    width=3 if sel else 2)
        d.text((320, y + 16), t, font=ImageFont.truetype(F, 19),
               fill=(255, 255, 255), anchor="mm")
        if sel:
            d.rectangle([168, y + 9, 180, y + 21], fill=(250, 204, 21))
            d.rectangle([460, y + 9, 472, y + 21], fill=(250, 204, 21))
    d.rectangle([84, 452, 556, 473], fill=(4, 2, 10))
    d.text((320, 466), "A CONFIRMA  Y MUSICA LIGADA  SELECT+START SAI  V1.3.0",
           font=ImageFont.truetype(F, 13), fill=(200, 180, 230), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "08-menu-equipe-3v3.png"))


def equipe_luta():
    """09: Equipe 3v3 - chute do Darkness no Mushi, barra fantasma
    drenando, pips dos times e proximo de cada lado."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    sombra(img, 250, "guigo")
    sombra(img, 390, "mushi")
    sprite(img, "mushi", 1, "hit", 390, flip=True, flash=(255, 140, 60))
    sprite(img, "guigo", 1, "chute", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 368, 252, direcao=1, cor=(255, 138, 44), forca=1)
    hud(d, vida=(0.86, 0.38), nomes=("DARKNESS", "MUSHI"),
        fantasma=(0.86, 0.57),
        equipe=[(0, "PROX: BATUTA"), (1, "PROX: ALEX")])
    d.text((140, 156), "4 HITS!", font=ImageFont.truetype(F, 30),
           fill=(250, 204, 21), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "09-equipe-3v3-luta.png"))


def usina_viva():
    """10: Usina viva - garra do Darkness cruzando com a nota do
    Piu, guindaste, caixas de som, ventiladores e reflexo."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    sombra(img, 185, "guigo")
    sombra(img, 465, "piu")
    sprite(img, "piu", 1, "bloquear", 465, flip=True)
    sprite(img, "guigo", 1, "especial", 185)
    d = ImageDraw.Draw(img)
    garra(d, 300, 280, direcao=1)
    nota(d, 408, 272, direcao=-1)
    hud(d, vida=(0.92, 0.74), nomes=("DARKNESS", "PIU"),
        fantasma=(0.92, 0.74))
    img.convert("RGB").save(os.path.join(OUT, "10-usina-viva.png"))


def selecao_equipe():
    """11: escolhendo o 2o do time - Darkness ja marcado NO TIME."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 120))
    d.text((320, 36), "EQUIPE: ESCOLHA O 2O DE 3",
           font=ImageFont.truetype(F, 26), fill=(250, 204, 21), anchor="mm")
    for i, ch in enumerate(CHARS):
        x, sel = 28 + i * 102, i == 1
        d.rectangle([x, 84, x + 94, 274],
                    fill=(70, 26, 110) if sel else (22, 12, 40),
                    outline=(250, 204, 21) if sel else (110, 80, 170),
                    width=4 if sel else 2)
        dh = POSE_ALT["idle"] * 168 // 216
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        dw = largura_pose("idle", dh)
        im = im.resize((dw, dh), Image.LANCZOS)
        img.alpha_composite(im, (x + 47 - dw * POSE_ANC["idle"] // 100,
                                 274 - dh))
        d = ImageDraw.Draw(img)
        d.text((x + 47, 292), NAMES[i], font=ImageFont.truetype(F, 13),
               fill=(255, 255, 255), anchor="mm")
        if i == 0:
            camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(camada).rectangle([x, 84, x + 94, 274],
                                             fill=(4, 2, 10, 150))
            img.alpha_composite(camada)
            d = ImageDraw.Draw(img)
            d.rectangle([x, 84, x + 94, 274], outline=(110, 80, 170),
                        width=2)
            d.text((x + 47, 292), NAMES[i], font=ImageFont.truetype(F, 13),
                   fill=(255, 255, 255), anchor="mm")
            d.rectangle([x + 8, 92, x + 28, 112], fill=(250, 204, 21))
            d.text((x + 18, 102), "1", font=ImageFont.truetype(F, 16),
                   fill=(20, 12, 30), anchor="mm")
            d.text((x + 47, 256), "NO TIME", font=ImageFont.truetype(F, 12),
                   fill=(250, 204, 21), anchor="mm")
    d.text((320, 332), "BATUTA, O BARBUDO",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254), anchor="mm")
    d.text((320, 368), "ROUPA UNICA DE CADA UM", font=ImageFont.truetype(F, 19),
           fill=(255, 255, 255), anchor="mm")
    d.text((320, 404), "A CONFIRMA   B VOLTA",
           font=ImageFont.truetype(F, 19), fill=(200, 180, 230), anchor="mm")
    d.text((320, 436), "SEU TIME: DARKNESS + ??? + ???",
           font=ImageFont.truetype(F, 14), fill=(249, 150, 80), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "11-selecao-equipe.png"))


def ko_proximo():
    """12: K.O. na equipe - Alex caiu, entra o Piu; Darkness fica
    com a vida que sobrou mais o respiro."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    d = ImageDraw.Draw(img)
    fundo(d)
    sombra(img, 220, "guigo")
    sombra(img, 440, "alex")
    sprite(img, "alex", 1, "cair2", 440, flip=True)
    sprite(img, "guigo", 1, "vitoria", 220)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.58, 0.0), nomes=("DARKNESS", "ALEX"),
        fantasma=(0.58, 0.16),
        equipe=[(0, "PROX: BATUTA"), (1, "PROX: PIU")])
    d.text((322, 196), "K.O.!", font=ImageFont.truetype(F, 64),
           fill=(20, 10, 30), anchor="mm")
    d.text((320, 193), "K.O.!", font=ImageFont.truetype(F, 64),
           fill=(250, 204, 21), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "12-equipe-ko-proximo.png"))



# ---------- v1.4.0: cenas novas 13-26 (mixup baixo/alto) ----------

def faixa(d, texto, cor=(250, 204, 21)):
    """Legenda da cena (spoiler): faixa no topo, abaixo do HUD."""
    d.rectangle([58, 100, 582, 130], fill=(10, 6, 20),
                outline=cor, width=2)
    d.text((320, 115), texto, font=ImageFont.truetype(F, 15),
           fill=(255, 255, 255), anchor="mm")


def cena_base():
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    fundo(ImageDraw.Draw(img))
    return img


def menu_v140():
    """13: menu v1.4.0, VS CPU selecionado, rodape do mixup."""
    img = cena_base()
    logo = Image.open(os.path.join(DATA, "logo.png")).convert("RGBA")
    logo = logo.resize((430, logo.height * 430 // logo.width), Image.LANCZOS)
    img.alpha_composite(logo, (105, 8))
    d = ImageDraw.Draw(img)
    itens = ["ARCADE", "VS CPU", "VS 2 JOGADORES", "EQUIPE 3V3",
             "TREINO", "CREDITOS"]
    for i, t in enumerate(itens):
        y, sel = 222 + i * 37, i == 1
        d.rectangle([190, y, 450, y + 31],
                    fill=(88, 28, 140) if sel else (24, 12, 44),
                    outline=(250, 204, 21) if sel else (120, 90, 180),
                    width=3 if sel else 2)
        d.text((320, y + 16), t, font=ImageFont.truetype(F, 19),
               fill=(255, 255, 255), anchor="mm")
        if sel:
            d.rectangle([168, y + 9, 180, y + 21], fill=(250, 204, 21))
            d.rectangle([460, y + 9, 472, y + 21], fill=(250, 204, 21))
    d.rectangle([52, 452, 588, 473], fill=(4, 2, 10))
    d.text((320, 466), "V1.4.0  MIXUP BAIXO/ALTO  A CONFIRMA  SELECT+START SAI",
           font=ImageFont.truetype(F, 13), fill=(200, 180, 230), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "13-menu-v140.png"))


def soco_baixo_acerta():
    """14: baixo+soco do Darkness fura a defesa em pe do Batuta."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 390, "rodolpho")
    sprite(img, "rodolpho", 1, "bloquear", 390, flip=True,
           flash=(255, 205, 90))
    sprite(img, "guigo", 1, "agachar2", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 352, 352, direcao=1, cor=(255, 214, 80), forca=0)
    hud(d, vida=(0.95, 0.74), nomes=("DARKNESS", "BATUTA"))
    faixa(d, "BAIXO+SOCO: DEFESA EM PE NAO SEGURA!")
    img.convert("RGB").save(os.path.join(OUT, "14-soco-baixo-acerta.png"))


def soco_baixo_defendido():
    """15: o mesmo soco baixo, agora segurado com baixo+tras."""
    img = cena_base()
    sombra(img, 255, "guigo"); sombra(img, 395, "mushi")
    sprite(img, "mushi", 1, "agachar", 395, flip=True)
    sprite(img, "guigo", 1, "agachar2", 255)
    d = ImageDraw.Draw(img)
    impacto(d, 358, 356, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.95, 0.92), nomes=("DARKNESS", "MUSHI"))
    faixa(d, "BAIXO+TRAS SEGURA O SOCO BAIXO", cor=(110, 225, 255))
    img.convert("RGB").save(os.path.join(OUT, "15-soco-baixo-defendido.png"))


def rasteira_derruba():
    """16: rasteira derruba o Alex que defendia em pe."""
    img = cena_base()
    sombra(img, 245, "guigo"); sombra(img, 425, "alex")
    sprite(img, "alex", 1, "cair2", 425, flip=True, flash=(255, 140, 60))
    sprite(img, "guigo", 1, "agachar2", 245)
    d = ImageDraw.Draw(img)
    for x, y, r in [(352, 416, 16), (382, 420, 12), (330, 420, 10)]:
        d.ellipse([x - r, y - 5, x + r, y + 5], fill=(150, 130, 170))
    impacto(d, 362, 388, direcao=1, cor=(255, 138, 44), forca=1)
    hud(d, vida=(0.9, 0.66), nomes=("DARKNESS", "ALEX"))
    faixa(d, "RASTEIRA (BAIXO+CHUTE): DEFESA EM PE CAI!")
    img.convert("RGB").save(os.path.join(OUT, "16-rasteira-derruba.png"))


def rasteira_defendida():
    """17: rasteira do Nuscas segurada pelo Piu agachado."""
    img = cena_base()
    sombra(img, 250, "nuscas"); sombra(img, 400, "piu")
    sprite(img, "piu", 1, "agachar", 400, flip=True)
    sprite(img, "nuscas", 1, "agachar2", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 360, 392, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.88, 0.9), nomes=("NUSCAS", "PIU"))
    faixa(d, "BAIXO+TRAS SEGURA A RASTEIRA", cor=(110, 225, 255))
    img.convert("RGB").save(os.path.join(OUT, "17-rasteira-defendida.png"))


def chute_alto_acerta():
    """18: chute em pe (alto) acerta o Nuscas agachado."""
    img = cena_base()
    sombra(img, 245, "guigo"); sombra(img, 388, "nuscas")
    sprite(img, "nuscas", 1, "agachar2", 388, flip=True,
           flash=(255, 140, 60))
    sprite(img, "guigo", 1, "chute", 245)
    d = ImageDraw.Draw(img)
    impacto(d, 356, 302, direcao=1, cor=(255, 138, 44), forca=1)
    hud(d, vida=(0.93, 0.7), nomes=("DARKNESS", "NUSCAS"))
    faixa(d, "CHUTE EM PE E ALTO: AGACHADO APANHA!")
    img.convert("RGB").save(os.path.join(OUT, "18-chute-alto-acerta.png"))


def chute_alto_defendido():
    """19: chute alto do Alex segurado pelo Mushi em pe."""
    img = cena_base()
    sombra(img, 240, "alex"); sombra(img, 405, "mushi")
    sprite(img, "mushi", 1, "bloquear", 405, flip=True)
    sprite(img, "alex", 1, "chute", 240)
    d = ImageDraw.Draw(img)
    impacto(d, 368, 268, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.9, 0.91), nomes=("ALEX", "MUSHI"))
    faixa(d, "DEFESA EM PE SEGURA O CHUTE ALTO", cor=(110, 225, 255))
    img.convert("RGB").save(os.path.join(OUT, "19-chute-alto-defendido.png"))


def soco_medio_defesa_baixa():
    """20: soco em pe (medio) tambem defende agachado."""
    img = cena_base()
    sombra(img, 245, "piu"); sombra(img, 400, "guigo")
    sprite(img, "guigo", 1, "agachar", 400, flip=True)
    sprite(img, "piu", 1, "soco", 245)
    d = ImageDraw.Draw(img)
    impacto(d, 360, 318, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.92, 0.94), nomes=("PIU", "DARKNESS"))
    faixa(d, "SOCO EM PE E MEDIO: DEFENDE DOS DOIS JEITOS",
          cor=(110, 225, 255))
    img.convert("RGB").save(os.path.join(OUT, "20-soco-medio-defesa-baixa.png"))


def cpu_mixup():
    """21: a CPU (Mushi) variando: soco baixo na defesa em pe."""
    img = cena_base()
    sombra(img, 255, "guigo"); sombra(img, 405, "mushi")
    sprite(img, "guigo", 1, "bloquear", 255, flash=(255, 205, 90))
    sprite(img, "mushi", 1, "agachar2", 405, flip=True)
    d = ImageDraw.Draw(img)
    impacto(d, 322, 352, direcao=-1, cor=(255, 214, 80), forca=0)
    hud(d, vida=(0.68, 0.9), nomes=("DARKNESS", "MUSHI (CPU)"))
    faixa(d, "CPU VARIA: SOCO BAIXO, RASTEIRA E CHUTE ALTO")
    img.convert("RGB").save(os.path.join(OUT, "21-cpu-mixup.png"))


def pulo_alto():
    """22: chute no ar (alto) segurado pela defesa em pe."""
    img = cena_base()
    sombra(img, 262, "guigo", alt=72); sombra(img, 410, "rodolpho")
    sprite(img, "rodolpho", 1, "bloquear", 410, flip=True)
    sprite(img, "guigo", 1, "chute", 262, dy=-72)
    d = ImageDraw.Draw(img)
    impacto(d, 380, 238, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.9, 0.92), nomes=("DARKNESS", "BATUTA"))
    faixa(d, "GOLPE NO AR E ALTO: DEFENDA EM PE", cor=(110, 225, 255))
    img.convert("RGB").save(os.path.join(OUT, "22-pulo-alto.png"))


def treino_mixup():
    """23: Treino com as caixas da rasteira (hitbox rente ao chao)."""
    img = cena_base()
    sombra(img, 240, "guigo"); sombra(img, 430, "alex")
    sprite(img, "alex", 1, "idle", 430, flip=True)
    sprite(img, "guigo", 1, "agachar2", 240)
    caixas = [(240 - 28, FLOOR - 124, 56, 124, (70, 140, 255)),
              (430 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
              (240 - 22, FLOOR - 110, 46, 110, (60, 255, 90)),
              (430 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
              (240 + 18, FLOOR - 64, 74, 64, (255, 60, 60))]
    for (x, y, w, h, cor) in caixas:
        img.alpha_composite(caixa(ImageDraw.Draw(img), x, y, w, h, cor))
    d = ImageDraw.Draw(img)
    for (x, y, w, h, cor) in caixas:
        d.rectangle([x, y, x + w, y + h], outline=cor, width=2)
    d.rectangle([252, 330, 322, 352], fill=(10, 6, 20),
                outline=(255, 60, 60), width=2)
    d.text((287, 341), "BAIXO", font=ImageFont.truetype(F, 14),
           fill=(255, 120, 120), anchor="mm")
    hud(d, vida=(1.0, 1.0), nomes=("DARKNESS", "ALEX"))
    faixa(d, "TREINO: CAIXA DA RASTEIRA RENTE AO CHAO")
    img.convert("RGB").save(os.path.join(OUT, "23-treino-mixup.png"))


def inbetween():
    """24: inbetween fundido - pose anterior some nos mesmos pes."""
    img = cena_base()
    sombra(img, 300, "guigo"); sombra(img, 478, "mushi")
    sprite(img, "mushi", 1, "idle3", 478, flip=True)
    sprite(img, "guigo", 1, "agachar2", 300, alfa=150, reflexo=False,
           flash=(168, 85, 247))
    sprite(img, "guigo", 1, "idle", 300)
    d = ImageDraw.Draw(img)
    for x in range(196, 410, 18):  # linha dos pes: nao desliza
        d.line([x, FLOOR + 2, x + 10, FLOOR + 2], fill=(250, 204, 21),
               width=3)
    d.rectangle([196, 330, 262, 352], fill=(10, 6, 20))
    d.text((229, 341), "ANTES", font=ImageFont.truetype(F, 13),
           fill=(216, 180, 254), anchor="mm")
    d.text((356, 250), "AGORA", font=ImageFont.truetype(F, 13),
           fill=(255, 255, 255), anchor="mm")
    hud(d, vida=(1.0, 1.0), nomes=("DARKNESS", "MUSHI"))
    faixa(d, "INBETWEEN: POSE ANTERIOR FUNDE SEM DESLIZAR")
    img.convert("RGB").save(os.path.join(OUT, "24-inbetween.png"))


def comandos_mixup():
    """25: resumo dos comandos do mixup (tela de pausa)."""
    img = cena_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 165))
    d.rectangle([52, 44, 588, 436], fill=(12, 7, 24),
                outline=(168, 85, 247), width=3)
    d.text((320, 76), "COMANDOS - MIXUP BAIXO/ALTO",
           font=ImageFont.truetype(F, 23), fill=(250, 204, 21), anchor="mm")
    linhas = [
        ("BAIXO+A", "SOCO BAIXO", "DEFENDA BAIXO+TRAS", (110, 225, 255)),
        ("BAIXO+B", "RASTEIRA (DERRUBA)", "DEFENDA BAIXO+TRAS",
         (110, 225, 255)),
        ("B EM PE", "CHUTE ALTO", "DEFENDA EM PE", (255, 170, 80)),
        ("A/B NO AR", "GOLPE ALTO", "DEFENDA EM PE", (255, 170, 80)),
        ("A EM PE", "SOCO MEDIO", "DEFENDE DOS DOIS JEITOS",
         (196, 141, 255)),
        ("X", "ESPECIAL MEDIO", "DEFENDE DOS DOIS JEITOS",
         (196, 141, 255)),
    ]
    for i, (cmd, golpe, defesa, cor) in enumerate(linhas):
        y = 116 + i * 44
        d.rectangle([72, y, 196, y + 34], fill=(24, 12, 44),
                    outline=cor, width=2)
        d.text((134, y + 17), cmd, font=ImageFont.truetype(F, 15),
               fill=(255, 255, 255), anchor="mm")
        d.text((212, y + 17), golpe, font=ImageFont.truetype(F, 15),
               fill=cor, anchor="lm")
        d.text((568, y + 17), defesa, font=ImageFont.truetype(F, 13),
               fill=(220, 210, 240), anchor="rm")
    d.text((320, 408), "POSTURA ERRADA = DANO CHEIO  -  START PAUSA MOSTRA ISTO",
           font=ImageFont.truetype(F, 13), fill=(249, 150, 80), anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "25-comandos-mixup.png"))


def chefao_mixup():
    """26: rasteira no Assombrado, que tambem le as alturas."""
    img = cena_base()
    sombra(img, 242, "guigo"); sombra(img, 420, "guigo")
    sprite(img, "guigo", 1, "idle", 420, flip=True, escurecer=True)
    sprite(img, "guigo", 1, "agachar2", 242)
    d = ImageDraw.Draw(img)
    d.rectangle([402, 232, 409, 237], fill=(255, 30, 30))  # olhos
    d.rectangle([416, 232, 423, 237], fill=(255, 30, 30))
    impacto(d, 358, 390, direcao=1, cor=(255, 138, 44), forca=1)
    hud(d, vida=(0.62, 0.84), nomes=("DARKNESS", "ASSOMBRADO"))
    faixa(d, "O ASSOMBRADO TAMBEM LE AS ALTURAS...")
    img.convert("RGB").save(os.path.join(OUT, "26-chefao-mixup.png"))


def renders_v140():
    menu_v140(); soco_baixo_acerta(); soco_baixo_defendido()
    rasteira_derruba(); rasteira_defendida(); chute_alto_acerta()
    chute_alto_defendido(); soco_medio_defesa_baixa(); cpu_mixup()
    pulo_alto(); treino_mixup(); inbetween(); comandos_mixup()
    chefao_mixup()


# ---------- expressoes por acao: cenas novas 27-32 ----------

def expr_idle_serio():
    """27: Piu x Alex em idle, serios/concentrados (sem sorriso)."""
    img = cena_base()
    sombra(img, 225, "piu"); sombra(img, 420, "alex")
    sprite(img, "alex", 1, "idle", 420, flip=True)
    sprite(img, "piu", 1, "idle", 225)
    d = ImageDraw.Draw(img)
    hud(d, vida=(1.0, 1.0), nomes=("PIU", "ALEX"))
    faixa(d, "IDLE SERIO: CONCENTRADO, SEM SORRISO")
    img.convert("RGB").save(os.path.join(OUT, "27-expr-idle-serio.png"))


def expr_golpe_esforco():
    """28: chute do Mushi com esforco/raiva no Batuta bloqueando."""
    img = cena_base()
    sombra(img, 240, "mushi"); sombra(img, 420, "rodolpho")
    sprite(img, "rodolpho", 1, "bloquear", 420, flip=True)
    sprite(img, "mushi", 1, "chute", 240)
    d = ImageDraw.Draw(img)
    impacto(d, 372, 262, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.9, 0.91), nomes=("MUSHI", "BATUTA"))
    faixa(d, "GOLPE E ESFORCO/RAIVA, DEFESA E TENSAO",
          cor=(110, 225, 255))
    img.convert("RGB").save(
        os.path.join(OUT, "28-expr-golpe-esforco.png"))


def expr_hit_dor():
    """29: soco do Darkness conectando: Piu com cara de dor."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 395, "piu")
    sprite(img, "piu", 1, "hit", 395, flip=True)
    sprite(img, "guigo", 1, "soco", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 358, 278, direcao=1, cor=(255, 214, 80), forca=0)
    hud(d, vida=(0.95, 0.72), nomes=("DARKNESS", "PIU"))
    faixa(d, "APANHOU: CARA DE DOR, NADA DE SORRISO")
    img.convert("RGB").save(os.path.join(OUT, "29-expr-hit-dor.png"))


def expr_bloqueio_tensao():
    """30: Alex agachado tenso segurando o golpe baixo do Mushi."""
    img = cena_base()
    sombra(img, 250, "mushi"); sombra(img, 405, "alex")
    sprite(img, "alex", 1, "agachar", 405, flip=True)
    sprite(img, "mushi", 1, "agachar2", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 358, 356, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.9, 0.92), nomes=("MUSHI", "ALEX"))
    faixa(d, "BLOQUEIO TENSO, DENTES CERRADOS SEM SORRIR",
          cor=(110, 225, 255))
    img.convert("RGB").save(
        os.path.join(OUT, "30-expr-bloqueio-tensao.png"))


def expr_taunt_vitoria():
    """31: sorriso liberado so no taunt (Piu) e na vitoria (Alex)."""
    img = cena_base()
    sombra(img, 225, "piu"); sombra(img, 425, "alex")
    sprite(img, "alex", 1, "vitoria2", 425, flip=True)
    sprite(img, "piu", 1, "taunt2", 225)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.8, 0.65), nomes=("PIU", "ALEX"))
    faixa(d, "SORRISO SO NO TAUNT E NA VITORIA",
          cor=(74, 222, 128))
    img.convert("RGB").save(
        os.path.join(OUT, "31-expr-taunt-vitoria.png"))


def expr_ko():
    """32: K.O. -- Piu caido de olho fechado, Mushi comemora."""
    img = cena_base()
    sombra(img, 220, "mushi"); sombra(img, 440, "piu")
    sprite(img, "piu", 1, "cair2", 440, flip=True)
    sprite(img, "mushi", 1, "vitoria2", 220)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.58, 0.0), nomes=("MUSHI", "PIU"))
    d.text((322, 196), "K.O.!", font=ImageFont.truetype(F, 64),
           fill=(20, 10, 30), anchor="mm")
    d.text((320, 193), "K.O.!", font=ImageFont.truetype(F, 64),
           fill=(250, 204, 21), anchor="mm")
    faixa(d, "K.O.: OLHO FECHADO, SEM SORRISO")
    img.convert("RGB").save(os.path.join(OUT, "32-expr-ko.png"))


def renders_expressoes():
    expr_idle_serio(); expr_golpe_esforco(); expr_hit_dor()
    expr_bloqueio_tensao(); expr_taunt_vitoria(); expr_ko()


# ---------- v1.5.0: Garras das Trevas, cenas novas 33-38 ----------

def trilhas_garras(d, x, y, direcao=1, etapa=1):
    """3 garras: arcos paralelos escuros/violetas/lilas varrendo na
    direcao do rasgo (1 desce, 2 sobe por baixo, 3 sobe rasgando),
    igual ao FX_GARRA do motor. Nada de bola roxa."""
    comp = {1: 54, 2: 58, 3: 78}[etapa]
    alt = comp * 0.85
    sobe = etapa != 1
    for g in (-1, 0, 1):
        ox, oy = g * 11, g * 13
        for cor, larg in [((30, 6, 58), 7), ((124, 58, 237), 4),
                          ((216, 180, 254), 2)]:
            pts = []
            for seg in range(11):
                t = seg / 10.0
                xx = x + ox + direcao * comp * (t * 2 - 1) * 0.62
                yy = y + oy + (1 if sobe else -1) * alt * (0.5 - t)
                yy -= math.sin(t * math.pi) * (16 if etapa == 3 else 9)
                pts.append((xx, yy))
            d.line(pts, fill=cor, width=larg, joint="curve")


def garra_etapa1():
    """33: etapa 1 (media) avancando e rasgando o Alex."""
    img = cena_base()
    sombra(img, 255, "guigo"); sombra(img, 430, "alex")
    sprite(img, "alex", 1, "hit", 430, flip=True, flash=(215, 150, 255))
    sprite(img, "guigo", 1, "especial", 255)
    d = ImageDraw.Draw(img)
    trilhas_garras(d, 255 + 64, FLOOR - 136, 1, 1)
    impacto(d, 402, 292, direcao=1, cor=(205, 130, 255), forca=1)
    hud(d, vida=(0.95, 0.88), nomes=("DARKNESS", "ALEX"))
    faixa(d, "GARRAS DAS TREVAS: X = ETAPA 1 (MEDIA)")
    img.convert("RGB").save(os.path.join(OUT, "33-garra-etapa1.png"))


def garra_etapa2_baixa():
    """34: etapa 2 e BAIXA - fura a defesa em pe do Mushi."""
    img = cena_base()
    sombra(img, 260, "guigo"); sombra(img, 415, "mushi")
    sprite(img, "mushi", 1, "bloquear", 415, flip=True,
           flash=(215, 150, 255))
    sprite(img, "guigo", 1, "soco", 260)
    d = ImageDraw.Draw(img)
    trilhas_garras(d, 260 + 64, FLOOR - 74, 1, 2)
    impacto(d, 392, 356, direcao=1, cor=(205, 130, 255), forca=1)
    hud(d, vida=(0.9, 0.72), nomes=("DARKNESS", "MUSHI"))
    faixa(d, "X DE NOVO: ETAPA 2 BAIXA - DEFENDA BAIXO+TRAS!")
    img.convert("RGB").save(os.path.join(OUT, "34-garra-etapa2-baixa.png"))


def garra_etapa3_derruba():
    """35: etapa 3 finaliza e derruba o Batuta (combo de 3)."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 445, "rodolpho")
    sprite(img, "rodolpho", 1, "cair2", 445, flip=True,
           flash=(215, 150, 255))
    sprite(img, "guigo", 1, "especial", 250)
    d = ImageDraw.Draw(img)
    trilhas_garras(d, 250 + 64, FLOOR - 142, 1, 3)
    impacto(d, 398, 300, direcao=1, cor=(205, 130, 255), forca=2)
    hud(d, vida=(0.9, 0.55), nomes=("DARKNESS", "BATUTA"))
    d.text((140, 148), "3 HITS!", font=ImageFont.truetype(F, 26),
           fill=(250, 204, 21), anchor="mm")
    faixa(d, "X, X, X: ETAPA 3 DERRUBA! (10 DE ENERGIA CADA)")
    img.convert("RGB").save(os.path.join(OUT, "35-garra-etapa3-derruba.png"))


def garra_treino_hitbox():
    """36: Treino com as caixas da etapa 2 (hitbox baixa exata do
    motor: x+18..x+108, topo FLOOR-104, altura 60)."""
    img = cena_base()
    sombra(img, 240, "guigo"); sombra(img, 430, "alex")
    sprite(img, "alex", 1, "idle", 430, flip=True)
    sprite(img, "guigo", 1, "soco", 240)
    caixas = [(240 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
              (430 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
              (240 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
              (430 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
              (240 + 18, FLOOR - 104, 90, 60, (255, 60, 60))]
    for (x, y, w, h, cor) in caixas:
        img.alpha_composite(caixa(None, x, y, w, h, cor))
    d = ImageDraw.Draw(img)
    trilhas_garras(d, 240 + 64, FLOOR - 74, 1, 2)
    for (x, y, w, h, cor) in caixas:
        d.rectangle([x, y, x + w, y + h], outline=cor, width=2)
    hud(d, vida=(1.0, 1.0), nomes=("DARKNESS", "ALEX"))
    faixa(d, "TREINO: HITBOX DA GARRA 2 (BAIXA)",
          cor=(255, 60, 60))
    img.convert("RGB").save(os.path.join(OUT, "36-garra-treino-hitbox.png"))


def garra_comandos():
    """37: pausa/comandos com a sequencia do Darkness."""
    img = cena_base()
    sombra(img, 220, "guigo"); sombra(img, 430, "piu")
    sprite(img, "piu", 1, "idle", 430, flip=True)
    sprite(img, "guigo", 1, "idle", 220)
    camada = Image.new("RGBA", (640, 480), (4, 2, 10, 170))
    img.alpha_composite(camada)
    d = ImageDraw.Draw(img)
    linhas = [("PAUSA", 30, (250, 204, 21), 150),
              ("START CONTINUA", 19, (255, 255, 255), 202),
              ("SELECT VOLTA AO MENU", 19, (255, 255, 255), 230),
              ("A SOCO  B CHUTE  X ESPECIAL  Y PROVOCAR", 13,
               (216, 180, 254), 264),
              ("DARKNESS: X, X, X = GARRAS DAS TREVAS (10 ENERGIA CADA)",
               13, (250, 204, 21), 284),
              ("GARRA 1 MEDIA, GARRA 2 BAIXA (DEFENDA BAIXO+TRAS), 3 DERRUBA",
               13, (255, 255, 255), 304),
              ("BAIXO+SOCO E BAIXO+CHUTE (RASTEIRA): GOLPE BAIXO", 13,
               (255, 255, 255), 324),
              ("DEFENDA BAIXO+TRAS - EM PE APANHA E CAI NA RASTEIRA", 13,
               (249, 150, 80), 344),
              ("CHUTE EM PE E GOLPE NO AR: ALTOS, DEFENDA EM PE", 13,
               (255, 255, 255), 364),
              ("SOCO EM PE E ESPECIAL: MEDIOS, DEFENDE DOS DOIS JEITOS", 13,
               (216, 180, 254), 384),
              ("2X FRENTE CORRE  2X TRAS ESQUIVA  SELECT+START SAI", 13,
               (249, 150, 80), 408)]
    for texto_, tam, cor, y in linhas:
        d.text((320, y), texto_, font=ImageFont.truetype(F, tam),
               fill=cor, anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "37-garra-comandos.png"))


def garra_cpu():
    """38: CPU Darkness emendando a sequencia no Piu."""
    img = cena_base()
    sombra(img, 235, "piu"); sombra(img, 425, "guigo")
    sprite(img, "piu", 1, "hit", 235, flash=(215, 150, 255))
    sprite(img, "guigo", 1, "especial", 425, flip=True)
    d = ImageDraw.Draw(img)
    trilhas_garras(d, 425 - 64, FLOOR - 136, -1, 1)
    impacto(d, 268, 292, direcao=-1, cor=(205, 130, 255), forca=1)
    hud(d, vida=(0.7, 0.95), nomes=("PIU", "DARKNESS"))
    faixa(d, "CPU DARKNESS COMECA DE PERTO E EMENDA X, X, X")
    img.convert("RGB").save(os.path.join(OUT, "38-garra-cpu.png"))


def renders_v150():
    garra_etapa1(); garra_etapa2_baixa(); garra_etapa3_derruba()
    garra_treino_hitbox(); garra_comandos(); garra_cpu()


# ---------- v1.6.0: estilo de cada um no X, cenas novas 39-46 ----------

def fx_estilo(d, x, y, direcao=1, ch=1, forte=False):
    """Espelho do FX_ESTILO do motor: arcos do Batuta, arco do giro
    do Nuscas, nota/chama do Piu, pegada do Mushi, fumaca do Alex."""
    if ch == 1:  # arcos sismicos abrindo pra frente (Punho Sísmico)
        for k, cor in enumerate([(220, 38, 38), (249, 115, 22),
                                 (250, 204, 21)]):
            pts = [(x + direcao * (-22 + k * 13 +
                                   16 * math.sin(seg / 10 * math.pi)),
                    y - 24 + 48 * seg / 10) for seg in range(11)]
            d.line(pts, fill=cor, width=5 - k, joint="curve")
        d.polygon([(x - direcao * 6, y - 6), (x + direcao * 18, y),
                   (x - direcao * 6, y + 6)], fill=(255, 240, 200))
    elif ch == 2:  # arco do giro
        pts = []
        for seg in range(17):
            a = seg * 0.42
            pts.append((x + math.cos(a) * 46 * direcao,
                        y + math.sin(a) * 38))
        d.line(pts, fill=(74, 222, 128), width=5, joint="curve")
        pts = [(x + math.cos(seg * 0.42 + 0.5) * 32 * direcao,
                y + math.sin(seg * 0.42 + 0.5) * 26) for seg in range(13)]
        d.line(pts, fill=(190, 242, 200), width=3, joint="curve")
    elif ch == 3 and forte:  # beat ACESO: linguas de chama no punho
        for dx, alt, larg in [(-22, 34, 13), (-4, 48, 16), (16, 38, 13)]:
            bx = x + direcao * dx
            d.polygon([(bx - larg, y + 16), (bx + direcao * 8, y - alt),
                       (bx + larg, y + 14)], fill=(249, 115, 22))
            d.polygon([(bx - larg // 2, y + 13),
                       (bx + direcao * 5, y - alt * 2 // 3),
                       (bx + larg // 2, y + 12)], fill=(250, 204, 21))
    elif ch == 3:  # nota do beat, ainda sem acender
        d.rectangle([x - 11, y - 4, x + 10, y + 11], fill=(250, 204, 21))
        d.line([x + direcao * 8, y + 4, x + direcao * 8, y - 24],
               fill=(56, 189, 248), width=4)
        d.line([x + direcao * 8, y - 24, x + direcao * 23, y - 17],
               fill=(56, 189, 248), width=4)
    elif ch == 4:  # pegada do judo: dois arcos fechando
        for k in (-1, 1):
            pts = [(x + math.cos(seg * 0.4) * 40,
                    y + k * math.sin(seg * 0.4) * 30) for seg in range(9)]
            d.line(pts, fill=(110, 225, 255), width=4, joint="curve")
    else:  # Alex: fumaca roxa + risco da garra
        for k in range(4):
            r = 16 + k * 9
            cx = x + (14 if k % 2 else -14)
            d.ellipse([cx - r // 2, y - 46 + k * 26, cx + r // 2,
                       y - 46 + k * 26 + r * 2 // 3],
                      fill=(88, 50, 140))
        if forte:
            for k in (-1, 0, 1):
                d.line([x - direcao * 26, y + k * 15 - 14,
                        x + direcao * 30, y + k * 15 + 12],
                       fill=(216, 180, 254), width=3)


def estilo_hud(d, esquerdo, direito, piu_lado=None):
    """Nome do estilo sob a barra de energia, igual ao HUD do motor
    (e os 3 quadradinhos do Piu: quantos usos faltam pra acender)."""
    d.text((24, 470), esquerdo, font=ImageFont.truetype(F, 12),
           fill=(250, 204, 21), anchor="lm")
    d.text((576, 470), direito, font=ImageFont.truetype(F, 12),
           fill=(250, 204, 21), anchor="rm")
    if piu_lado is not None:
        for q in range(3):
            px = 174 + q * 14 if piu_lado == 0 else 438 - q * 14
            d.rectangle([px, 466, px + 10, 474],
                        fill=(249, 115, 22) if q < 2 else (70, 50, 90))


def batuta_punho():
    """39: punho de pressao do Batuta derruba o Darkness (sem onda)."""
    img = cena_base()
    sombra(img, 255, "rodolpho"); sombra(img, 450, "guigo")
    sprite(img, "guigo", 1, "cair2", 450, flip=True,
           flash=(255, 170, 80))
    sprite(img, "rodolpho", 2, "soco", 255)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 255 + 58, FLOOR - 150, 1, 1)
    impacto(d, 398, 292, direcao=1, cor=(255, 170, 80), forca=2)
    hud(d, vida=(0.92, 0.62), nomes=("BATUTA", "DARKNESS"))
    estilo_hud(d, "X PUNHO PRESSAO", "X,X,X GARRAS")
    faixa(d, "BATUTA X: PUNHO DE PRESSAO COM ARMADURA, DERRUBA")
    img.convert("RGB").save(os.path.join(OUT, "39-batuta-punho-pressao.png"))


def nuscas_giro():
    """40: giro do Nuscas acertando o Piu pela 2a vez (sem erro)."""
    img = cena_base()
    sombra(img, 260, "nuscas"); sombra(img, 420, "piu")
    sprite(img, "piu", 1, "hit", 420, flip=True, flash=(74, 222, 128))
    sprite(img, "nuscas", 2, "chute", 260)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 260 + 58, FLOOR - 120, 1, 2)
    impacto(d, 392, 292, direcao=1, cor=(74, 222, 128), forca=1)
    hud(d, vida=(0.9, 0.74), nomes=("NUSCAS", "PIU"))
    estilo_hud(d, "X GIRO 2 ACERTOS", "X BEAT: 3O ACENDE", piu_lado=1)
    d.text((140, 148), "2 HITS!", font=ImageFont.truetype(F, 26),
           fill=(250, 204, 21), anchor="mm")
    faixa(d, "NUSCAS X: GIRO SAMAMBAIA AVANCA GIRANDO, 2 ACERTOS")
    img.convert("RGB").save(os.path.join(OUT, "40-nuscas-giro.png"))


def piu_beat_aceso():
    """41: o 3o uso do Piu acende e derruba o Alex."""
    img = cena_base()
    sombra(img, 255, "piu"); sombra(img, 448, "alex")
    sprite(img, "alex", 1, "cair2", 448, flip=True,
           flash=(249, 115, 22))
    sprite(img, "piu", 2, "soco", 255)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 255 + 66, FLOOR - 158, 1, 3, forte=True)
    impacto(d, 400, 292, direcao=1, cor=(249, 115, 22), forca=2)
    hud(d, vida=(0.88, 0.6), nomes=("PIU", "ALEX"))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X SOME PELAS COSTAS", piu_lado=0)
    faixa(d, "PIU X: A CADA 3O USO O BEAT ACENDE E DERRUBA")
    img.convert("RGB").save(os.path.join(OUT, "41-piu-beat-aceso.png"))


def mushi_agarrao():
    """42: agarrao de judo do Mushi jogou o Batuta pra tras dele."""
    img = cena_base()
    sombra(img, 345, "mushi"); sombra(img, 222, "rodolpho")
    sprite(img, "rodolpho", 1, "cair2", 222, flip=True,
           flash=(110, 225, 255))
    sprite(img, "mushi", 2, "bloquear", 345)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 285, FLOOR - 110, -1, 4)
    impacto(d, 262, 330, direcao=-1, cor=(110, 225, 255), forca=1)
    for x, y, r in [(222, 416, 18), (196, 420, 12), (250, 420, 11)]:
        d.ellipse([x - r, y - 5, x + r, y + 5], fill=(150, 130, 170))
    hud(d, vida=(0.9, 0.64), nomes=("MUSHI", "BATUTA"))
    estilo_hud(d, "X AGARRAO JUDO", "X PUNHO PRESSAO")
    faixa(d, "MUSHI X: AGARRAO DE JUDO JOGA PRA TRAS, NAO DEFENDE!")
    img.convert("RGB").save(os.path.join(OUT, "42-mushi-agarrao-judo.png"))


def alex_costas():
    """43: Alex sumiu (fumaca onde estava) e ataca o Darkness atras."""
    img = cena_base()
    sombra(img, 300, "guigo"); sombra(img, 435, "alex")
    sprite(img, "guigo", 1, "hit", 300, flash=(216, 180, 254))
    sprite(img, "alex", 2, "soco", 435, flip=True)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 175, FLOOR - 110, 1, 5)          # fumaca da origem
    fx_estilo(d, 435 - 58, FLOOR - 132, -1, 5, forte=True)
    impacto(d, 338, 292, direcao=-1, cor=(205, 130, 255), forca=1)
    hud(d, vida=(0.72, 0.94), nomes=("DARKNESS", "ALEX"))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    faixa(d, "ALEX X: SOME E ATACA PELAS COSTAS")
    img.convert("RGB").save(os.path.join(OUT, "43-alex-costas.png"))


def comandos_estilos():
    """44: pausa/comandos com o X de cada lutador (espelho do motor)."""
    img = cena_base()
    sombra(img, 220, "nuscas"); sombra(img, 430, "mushi")
    sprite(img, "mushi", 1, "idle", 430, flip=True)
    sprite(img, "nuscas", 1, "idle", 220)
    camada = Image.new("RGBA", (640, 480), (4, 2, 10, 170))
    img.alpha_composite(camada)
    d = ImageDraw.Draw(img)
    linhas = [("PAUSA", 30, (250, 204, 21), 150),
              ("START CONTINUA", 19, (255, 255, 255), 202),
              ("SELECT VOLTA AO MENU", 19, (255, 255, 255), 230),
              ("A SOCO  B CHUTE  X ESTILO (30 ENERGIA)  Y PROVOCAR", 13,
               (216, 180, 254), 258),
              ("DARKNESS X,X,X GARRAS (10 CADA): 2A BAIXA, 3A DERRUBA",
               13, (250, 204, 21), 276),
              ("BATUTA X PUNHO DE PRESSAO: ARMADURA, DERRUBA", 13,
               (255, 255, 255), 294),
              ("NUSCAS X GIRO SAMAMBAIA: AVANCA GIRANDO, 2 ACERTOS", 13,
               (255, 255, 255), 312),
              ("PIU X SOCO NO BEAT: A CADA 3O ACENDE E DERRUBA", 13,
               (255, 255, 255), 330),
              ("MUSHI X AGARRAO DE JUDO: DE PERTO, NAO DEFENDE!", 13,
               (249, 150, 80), 348),
              ("ALEX X SOME E ATACA PELAS COSTAS", 13,
               (255, 255, 255), 366),
              ("BAIXO+SOCO/RASTEIRA: DEFENDA BAIXO+TRAS", 13,
               (216, 180, 254), 388),
              ("CHUTE EM PE/NO AR ALTO: DEFENDA EM PE - 2X FRENTE CORRE",
               13, (216, 180, 254), 406),
              ("2X TRAS ESQUIVA  SELECT+START SAI", 13,
               (249, 150, 80), 424)]
    for texto_, tam, cor, y in linhas:
        d.text((320, y), texto_, font=ImageFont.truetype(F, tam),
               fill=cor, anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "44-comandos-estilos.png"))


def treino_estilo():
    """45: Treino com a hitbox exata do punho do Batuta (x+18..x+108,
    topo FLOOR-178, altura 84, igual ao motor)."""
    img = cena_base()
    sombra(img, 240, "rodolpho"); sombra(img, 440, "alex")
    sprite(img, "alex", 1, "idle", 440, flip=True)
    sprite(img, "rodolpho", 1, "soco", 240)
    caixas = [(240 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
              (440 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
              (240 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
              (440 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
              (240 + 18, FLOOR - 178, 90, 84, (255, 60, 60))]
    for (x, y, w, h, cor) in caixas:
        img.alpha_composite(caixa(None, x, y, w, h, cor))
    d = ImageDraw.Draw(img)
    fx_estilo(d, 240 + 58, FLOOR - 132, 1, 1)
    for (x, y, w, h, cor) in caixas:
        d.rectangle([x, y, x + w, y + h], outline=cor, width=2)
    hud(d, vida=(1.0, 1.0), nomes=("BATUTA", "ALEX"))
    estilo_hud(d, "X PUNHO PRESSAO", "X SOME PELAS COSTAS")
    faixa(d, "TREINO: HITBOX DO PUNHO DE PRESSAO", cor=(255, 60, 60))
    img.convert("RGB").save(os.path.join(OUT, "45-treino-estilo.png"))


def cpu_estilo():
    """46: CPU Alex sumindo de longe e aparecendo atras do Piu."""
    img = cena_base()
    sombra(img, 240, "piu"); sombra(img, 430, "alex")
    sprite(img, "piu", 1, "hit", 240, flash=(216, 180, 254))
    sprite(img, "alex", 1, "soco", 430, flip=True)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 545, FLOOR - 110, -1, 5)         # fumaca de onde sumiu
    fx_estilo(d, 430 - 58, FLOOR - 132, -1, 5, forte=True)
    impacto(d, 282, 292, direcao=-1, cor=(205, 130, 255), forca=1)
    hud(d, vida=(0.7, 0.95), nomes=("PIU", "ALEX (CPU)"))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X SOME PELAS COSTAS", piu_lado=0)
    faixa(d, "CPU USA O X DE CADA UM NA DISTANCIA DO ESTILO")
    img.convert("RGB").save(os.path.join(OUT, "46-cpu-estilo.png"))


# ---------- v1.6.1: Punho Sísmico do Batuta, cenas novas 47-48 ----------

def onda_sismica(d, x, y, direcao=1):
    """Espelho de desenhaProjeteis: arcos concentricos vermelhos/
    laranja/amarelos abrindo pra frente, nucleo quente, sombra e
    rachadura no chao. Caixa da onda no motor: 58x56 centrada."""
    d.ellipse([x - 26, FLOOR + 2, x + 26, FLOOR + 10], fill=(2, 0, 8))
    d.line([(x - direcao * 34, FLOOR + 2), (x - direcao * 12, FLOOR + 6),
            (x + direcao * 8, FLOOR + 2), (x + direcao * 28, FLOOR + 7)],
           fill=(20, 10, 26), width=3, joint="curve")
    for k, cor in enumerate([(220, 38, 38), (249, 115, 22),
                             (250, 204, 21)]):
        pts = [(x + direcao * (-26 + k * 15 +
                               18 * math.sin(seg / 12 * math.pi)),
                y - 26 + 52 * seg / 12) for seg in range(13)]
        d.line(pts, fill=cor, width=5 - k, joint="curve")
    d.polygon([(x - direcao * 4, y - 7), (x + direcao * 22, y),
               (x - direcao * 4, y + 7)], fill=(255, 240, 200))
    d.polygon([(x + direcao * 2, y - 4), (x + direcao * 16, y),
               (x + direcao * 2, y + 4)], fill=(249, 115, 22))


def batuta_punho_sismico():
    """47: a onda do Punho Sísmico viajando de longe; Darkness
    defendendo em pe (medio: defende dos dois jeitos)."""
    img = cena_base()
    sombra(img, 205, "rodolpho"); sombra(img, 480, "guigo")
    sprite(img, "guigo", 1, "bloquear", 480, flip=True)
    sprite(img, "rodolpho", 2, "soco", 205)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 205 + 58, FLOOR - 118, 1, 1)
    onda_sismica(d, 368, FLOOR - 96, 1)
    hud(d, vida=(0.92, 0.85), nomes=("BATUTA", "DARKNESS"))
    estilo_hud(d, "X PUNHO SÍSMICO", "X,X,X GARRAS")
    faixa(d, "BATUTA X: PUNHO SÍSMICO — A ONDA VOLTOU!")
    img.convert("RGB").save(os.path.join(
        OUT, "47-batuta-punho-sismico.png"))


def treino_punho_sismico():
    """48: Treino com a hitbox exata da onda (58x56 centrada nela,
    viajando a FLOOR-96, igual ao motor)."""
    img = cena_base()
    sombra(img, 205, "rodolpho"); sombra(img, 480, "alex")
    sprite(img, "alex", 1, "idle", 480, flip=True)
    sprite(img, "rodolpho", 1, "soco", 205)
    onda_x, onda_y = 368, FLOOR - 96
    caixas = [(205 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
              (480 - 26, FLOOR - 196, 52, 196, (70, 140, 255)),
              (205 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
              (480 - 22, FLOOR - 168, 44, 168, (60, 255, 90)),
              (onda_x - 29, onda_y - 28, 58, 56, (255, 60, 60))]
    for (x, y, w, h, cor) in caixas:
        img.alpha_composite(caixa(None, x, y, w, h, cor))
    d = ImageDraw.Draw(img)
    onda_sismica(d, onda_x, onda_y, 1)
    for (x, y, w, h, cor) in caixas:
        d.rectangle([x, y, x + w, y + h], outline=cor, width=2)
    hud(d, vida=(1.0, 1.0), nomes=("BATUTA", "ALEX"))
    estilo_hud(d, "X PUNHO SÍSMICO", "X SOME PELAS COSTAS")
    faixa(d, "TREINO: HITBOX DO PUNHO SÍSMICO", cor=(255, 60, 60))
    img.convert("RGB").save(os.path.join(
        OUT, "48-treino-punho-sismico.png"))


def renders_v161():
    batuta_punho_sismico(); treino_punho_sismico()


# ---------- v1.6.2: rastro do pe + alturas medidas, cenas 49-50 ----------

def rastro_pe(img, cx, direcao=1, ch="piu"):
    """Espelho do FX_RASTRO_PE: lascas afiladas no caminho do pe
    (sobe e estende), afinando e sumindo (fade), na cor do
    lutador, com speedlines atras. Sem anel/meio circulo."""
    cores = {"guigo": ((124, 58, 237), (216, 180, 254)),
             "rodolpho": ((220, 38, 38), (250, 204, 21)),
             "nuscas": ((22, 163, 74), (74, 222, 128)),
             "piu": ((249, 115, 22), (250, 204, 21)),
             "mushi": ((14, 165, 233), (110, 225, 255)),
             "alex": ((168, 85, 247), (216, 180, 254))}[ch]
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    ang = math.atan2(-92, direcao * 60)
    ux, uy = math.cos(ang), math.sin(ang)
    for i in range(9):  # do pe estendido pra tras, fade crescente
        t = i / 8.0
        x = cx + direcao * (98 - 60 * t)
        y = FLOOR - (178 - 92 * t)
        alfa = int(215 * (1 - t * 0.85))
        comp = 52 * (1 - t * 0.45)
        larg = 17 * (1 - t) + 3
        for esc, cor in [(1.0, cores[0]), (0.62, cores[1]),
                         (0.34, (255, 255, 255))]:
            cc = comp * (1.0 if esc == 1.0 else 0.88 if esc > 0.4
                         else 0.72)
            d.polygon([(x + ux * cc * .38, y + uy * cc * .38),
                       (x - ux * cc * .62 - uy * larg * esc,
                        y - uy * cc * .62 + ux * larg * esc),
                       (x - ux * cc * .62 + uy * larg * esc,
                        y - uy * cc * .62 - ux * larg * esc)],
                      fill=cor + (alfa,))
        for sl in (-1, 0, 1):  # speedlines atras do pe
            ox, oy = -uy * sl * 10, ux * sl * 10
            ini, fim = comp * .55, comp * .55 + 10 + 22 * (1 - t)
            d.line([x + ox - ux * ini, y + oy - uy * ini,
                    x + ox - ux * fim, y + oy - uy * fim],
                   fill=(255, 255, 255, int(alfa * .75)), width=2)
    img.alpha_composite(camada)


def piu_chute_rastro():
    """49: chute do Piu no Mushi - rastro afilado do pe com fade e
    speedlines, impacto SEM o anel/meio circulo."""
    img = cena_base()
    sombra(img, 240, "piu"); sombra(img, 435, "mushi")
    sprite(img, "mushi", 1, "hit", 435, flip=True,
           flash=(255, 140, 60))
    sprite(img, "piu", 1, "chute", 240)
    rastro_pe(img, 240, 1, "piu")
    d = ImageDraw.Draw(img)
    impacto(d, 372, 262, direcao=1, cor=(255, 138, 44), forca=1,
            sem_anel=True)
    hud(d, vida=(0.94, 0.72), nomes=("PIU", "MUSHI"))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X AGARRAO JUDO", piu_lado=0)
    faixa(d, "CHUTE DO PIU: RASTRO AFILADO DO PE, SEM MEIO CIRCULO")
    img.convert("RGB").save(os.path.join(OUT, "49-piu-chute-rastro.png"))


def elenco_alturas():
    """50: elenco inteiro na mesma linha (caixas da selecao, 168 de
    altura, recorte na caixa) com a medida de cada um. Na luta sao
    216 pra todos; o que muda e a largura do desenho."""
    img = cena_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 120))
    d.text((320, 30), "ALTURA IGUAL PRA TODOS",
           font=ImageFont.truetype(F, 26), fill=(250, 204, 21),
           anchor="mm")
    d.text((320, 58), "SELECAO 168 - LUTA 216 (MUDA SO A LARGURA)",
           font=ImageFont.truetype(F, 15), fill=(216, 180, 254),
           anchor="mm")
    larg_sel = [76, 91, 93, 93, 108, 110]   # dw exibido a 168
    larg_luta = [98, 117, 120, 120, 138, 142]  # dw exibido a 216
    for i, ch in enumerate(CHARS):
        x = 28 + i * 102
        d.rectangle([x, 84, x + 94, 274], fill=(22, 12, 40),
                    outline=(110, 80, 170), width=2)
        dh = 168
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        dw = larg_sel[i]
        im = im.resize((dw, dh), Image.LANCZOS)
        caixa_img = Image.new("RGBA", (94, 190), (0, 0, 0, 0))
        caixa_img.alpha_composite(im, (47 - dw // 2, 190 - dh))
        img.alpha_composite(caixa_img, (x, 84))
        d = ImageDraw.Draw(img)
        d.rectangle([x, 84, x + 94, 274], outline=(110, 80, 170),
                    width=2)
        d.text((x + 47, 292), NAMES[i],
               font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
               anchor="mm")
        d.text((x + 47, 312), "168 x %d" % dw,
               font=ImageFont.truetype(F, 12), fill=(250, 204, 21),
               anchor="mm")
        d.text((x + 47, 330), "luta 216x%d" % larg_luta[i],
               font=ImageFont.truetype(F, 11), fill=(200, 180, 230),
               anchor="mm")
    for gx in range(20, 626, 18):  # linha do topo (168) e dos pes
        d.line([gx, 274 - 168, gx + 11, 274 - 168],
               fill=(250, 204, 21), width=3)
        d.line([gx, 274, gx + 11, 274], fill=(74, 222, 128), width=3)
    d.text((320, 372), "PIU E MUSHI: MESMOS 216 NA LUTA - O MUSHI E",
           font=ImageFont.truetype(F, 16), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 396), "MAIS LARGO (138 CONTRA 120), NAO MAIS ALTO",
           font=ImageFont.truetype(F, 16), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 432), "NA SELECAO NINGUEM VAZA MAIS DA CAIXA",
           font=ImageFont.truetype(F, 14), fill=(249, 150, 80),
           anchor="mm")
    img.convert("RGB").save(os.path.join(OUT, "50-elenco-alturas.png"))


def renders_v162():
    piu_chute_rastro(); elenco_alturas()


def renders_v160():
    batuta_punho(); nuscas_giro(); piu_beat_aceso(); mushi_agarrao()
    alex_costas(); comandos_estilos(); treino_estilo(); cpu_estilo()


# ---------- v1.6.3: mesma proporcao, Alex poser, garras, 51-54 ----------

def elenco_proporcao():
    """51: elenco inteiro na mesma linha, TODOS 168x76 na selecao
    (216x98 na luta): mesmo tamanho e proporcao do Darkness."""
    img = cena_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 120))
    d.text((320, 30), "MESMO TAMANHO DO DARKNESS",
           font=ImageFont.truetype(F, 25), fill=(250, 204, 21),
           anchor="mm")
    d.text((320, 58), "SELECAO 168x76 - LUTA 216x98 PRA TODOS",
           font=ImageFont.truetype(F, 15), fill=(216, 180, 254),
           anchor="mm")
    for i, ch in enumerate(CHARS):
        x = 28 + i * 102
        d.rectangle([x, 84, x + 94, 274], fill=(22, 12, 40),
                    outline=(110, 80, 170), width=2)
        dh, dw = 168, largura_pose("idle", 168)
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        im = im.resize((dw, dh), Image.LANCZOS)
        img.alpha_composite(im, (x + 47 - dw // 2, 274 - dh))
        d = ImageDraw.Draw(img)
        d.rectangle([x, 84, x + 94, 274], outline=(110, 80, 170),
                    width=2)
        d.text((x + 47, 292), NAMES[i],
               font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
               anchor="mm")
        d.text((x + 47, 312), "168 x 76",
               font=ImageFont.truetype(F, 12), fill=(250, 204, 21),
               anchor="mm")
        d.text((x + 47, 330), "luta 216x98",
               font=ImageFont.truetype(F, 11), fill=(200, 180, 230),
               anchor="mm")
    for gx in range(20, 626, 18):
        d.line([gx, 274 - 168, gx + 11, 274 - 168],
               fill=(250, 204, 21), width=3)
        d.line([gx, 274, gx + 11, 274], fill=(74, 222, 128), width=3)
    d.text((320, 372), "ALTURA E LARGURA IGUAIS: NINGUEM MAIOR,",
           font=ImageFont.truetype(F, 16), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 396), "NINGUEM MAIS MUSCULOSO QUE O DARKNESS",
           font=ImageFont.truetype(F, 16), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 432), "ALEX DE PALETO VINHO + CAMISETA BRANCA",
           font=ImageFont.truetype(F, 14), fill=(249, 150, 80),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "51-elenco-mesma-proporcao.png"))


def alex_poser_garra():
    """52: Alex normal (paleto vinho + camiseta branca, sem camisa
    metal, mesma proporcao) defendendo a garra do Darkness."""
    img = cena_base()
    sombra(img, 230, "guigo"); sombra(img, 430, "alex")
    sprite(img, "alex", 1, "idle", 430, flip=True)
    sprite(img, "guigo", 1, "soco", 230)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.9, 0.86), nomes=("DARKNESS", "ALEX"))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    faixa(d, "ALEX POSER: PALETO + CAMISETA, SEM CAMISA METAL")
    img.convert("RGB").save(os.path.join(
        OUT, "52-alex-poser-garra-darkness.png"))


def darkness_garras():
    """53: maos do Darkness em garra nas poses que eram punho
    (correr, soco, vitoria) - nunca punho fechado."""
    img = cena_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 55))
    d.text((320, 34), "DARKNESS: MAO EM GARRA, NUNCA PUNHO",
           font=ImageFont.truetype(F, 21), fill=(250, 204, 21),
           anchor="mm")
    for cx, pose, rotulo in [(120, "correr2", "CORRER"),
                             (320, "soco", "SOCO = GARRA"),
                             (520, "vitoria", "VITORIA")]:
        sombra(img, cx, "guigo")
        sprite(img, "guigo", 1, pose, cx)
        d = ImageDraw.Draw(img)
        d.text((cx, 448), rotulo, font=ImageFont.truetype(F, 14),
               fill=(216, 180, 254), anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "53-darkness-maos-garra.png"))


def sismico_letterbox():
    """54: Punho Sismico preservado (unico projetil) contra o Alex
    poser, em 720x720 com letterbox - adaptavel a qualquer tela."""
    img = cena_base()
    sombra(img, 205, "rodolpho"); sombra(img, 480, "alex")
    sprite(img, "alex", 1, "bloquear", 480, flip=True)
    sprite(img, "rodolpho", 1, "soco", 205)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 205 + 58, FLOOR - 118, 1, 1)
    onda_sismica(d, 368, FLOOR - 96, 1)
    hud(d, vida=(0.92, 0.85), nomes=("BATUTA", "ALEX"))
    estilo_hud(d, "X PUNHO SÍSMICO", "X SOME PELAS COSTAS")
    faixa(d, "PUNHO SÍSMICO PRESERVADO - 720x720 LETTERBOX")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(OUT, "54-punho-sismico-720-letterbox.png"))


def renders_v163():
    elenco_proporcao(); alex_poser_garra(); darkness_garras()
    sismico_letterbox()


# ---------- v1.6.4: retrato Opcao A no HUD, 55-58 ----------

def legenda_centro(d, texto):
    """Legenda no centro, abaixo do timer e longe dos retratos."""
    f = ImageFont.truetype(F, 14)
    larg = d.textlength(texto, font=f) + 24
    d.rectangle([320 - larg / 2, 104, 320 + larg / 2, 130],
                fill=(10, 6, 20), outline=(250, 204, 21), width=2)
    d.text((320, 117), texto, font=f, fill=(255, 255, 255), anchor="mm")


def hud_retrato_luta():
    """55: Darkness acertando o Batuta - retrato fixo abaixo da
    ponta externa da barra, nome ao lado, vitoria e combo."""
    img = cena_base()
    sombra(img, 235, "guigo"); sombra(img, 425, "rodolpho")
    sprite(img, "rodolpho", 1, "hit", 425, flip=True)
    sprite(img, "guigo", 1, "soco", 235)
    d = ImageDraw.Draw(img)
    impacto(d, 345, 285, direcao=1, cor=(255, 214, 80), forca=1)
    hud(d, vida=(0.82, 0.57), nomes=("DARKNESS", "BATUTA"),
        wins=(1, 0))
    estilo_hud(d, "X,X,X GARRAS", "X PUNHO SÍSMICO")
    d.text((140, 160), "3 HITS!", font=ImageFont.truetype(F, 26),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=3, stroke_fill=(8, 4, 16))
    legenda_centro(d, "RETRATO OPCAO A: FOTO FIXA ABAIXO DA BARRA")
    img.convert("RGB").save(os.path.join(
        OUT, "55-hud-retrato-opcao-a.png"))


def hud_retrato_assombrado():
    """56: chefao Assombrado - retrato em silhueta escura com olho
    vermelho, nome ASSOMBRADO ao lado."""
    img = cena_base()
    sombra(img, 225, "guigo"); sombra(img, 430, "guigo")
    sprite(img, "guigo", 1, "idle", 430, flip=True, escurecer=True)
    sprite(img, "guigo", 1, "idle", 225)
    d = ImageDraw.Draw(img)
    d.rectangle([412, 232, 419, 237], fill=(255, 30, 30))  # olhos
    d.rectangle([426, 232, 433, 237], fill=(255, 30, 30))
    hud(d, vida=(0.74, 0.9), nomes=("DARKNESS", "ASSOMBRADO"),
        chars=("guigo", "guigo"), wins=(0, 1))
    estilo_hud(d, "X,X,X GARRAS", "X,X,X GARRAS")
    d.text((320, 72), "ETAPA 6 DE 6", font=ImageFont.truetype(F, 12),
           fill=(200, 180, 230), anchor="mm")
    legenda_centro(d, "ASSOMBRADO: SILHUETA + OLHO VERMELHO")
    img.convert("RGB").save(os.path.join(
        OUT, "56-hud-retrato-assombrado.png"))


def hud_retrato_equipe():
    """57: Equipe 3v3 - retrato, quadrados do time e proximo, tudo
    ao lado sem cobrir a foto (Piu x Mushi)."""
    img = cena_base()
    sombra(img, 235, "piu"); sombra(img, 430, "mushi")
    sprite(img, "mushi", 1, "bloquear", 430, flip=True)
    sprite(img, "piu", 1, "chute", 235)
    d = ImageDraw.Draw(img)
    impacto(d, 352, 270, direcao=1, cor=(110, 220, 255), forca=1)
    hud(d, vida=(0.86, 0.64), nomes=("PIU", "MUSHI"),
        fantasma=(0.86, 0.78),
        equipe=[(1, "PROX: NUSCAS"), (0, "PROX: ALEX")])
    estilo_hud(d, "X BEAT: 3O ACENDE", "X AGARRAO JUDO", piu_lado=0)
    legenda_centro(d, "EQUIPE 3V3: RETRATO + TIME AO LADO")
    img.convert("RGB").save(os.path.join(
        OUT, "57-hud-retrato-equipe.png"))


def hud_retrato_letterbox():
    """58: retrato em 720x720 com letterbox - adaptavel, sem
    esticar (Nuscas x Alex)."""
    img = cena_base()
    sombra(img, 230, "nuscas"); sombra(img, 435, "alex")
    sprite(img, "alex", 1, "idle", 435, flip=True)
    sprite(img, "nuscas", 1, "idle", 230)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.92, 0.85), nomes=("NUSCAS", "ALEX"), wins=(1, 1))
    estilo_hud(d, "X GIRO 2 ACERTOS", "X SOME PELAS COSTAS")
    legenda_centro(d, "720X720 LETTERBOX: RETRATO SEM ESTICAR")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(OUT, "58-hud-retrato-720-letterbox.png"))


def renders_v164():
    hud_retrato_luta(); hud_retrato_assombrado()
    hud_retrato_equipe(); hud_retrato_letterbox()


def bocas_originais_zoom():
    """59: zoom das bocas ORIGINAIS restauradas (Piu/Alex/Mushi/
    Batuta), recorte do idle ampliado com NEAREST: dente nitido,
    sem borrao da expressao redesenhada."""
    img = Image.new("RGBA", (640, 480), (16, 10, 34, 255))
    d = ImageDraw.Draw(img)
    d.text((320, 28), "BOCA ORIGINAL NITIDA (ZOOM)",
           font=ImageFont.truetype(F, 24), fill=(250, 204, 21),
           anchor="mm")
    for i, (ch, nome) in enumerate([("piu", "PIU"), ("alex", "ALEX"),
                                    ("mushi", "MUSHI"),
                                    ("rodolpho", "BATUTA")]):
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        x0 = int(im.width * 0.38)
        corte = im.crop((x0, 0, im.width, int(im.height * 0.34)))
        corte = corte.resize((148, 300), Image.NEAREST)
        x = 8 + i * 158
        fundo_c = Image.new("RGBA", (148, 300), (30, 20, 50, 255))
        fundo_c.alpha_composite(corte)
        img.alpha_composite(fundo_c, (x, 64))
        d.rectangle([x, 64, x + 147, 363],
                    outline=(250, 204, 21), width=2)
        d.text((x + 74, 388), nome, font=ImageFont.truetype(F, 20),
               fill=(255, 255, 255), anchor="mm")
    d.text((320, 436), "SEM REDESENHO, SEM BORRAO: SPRITE ORIGINAL",
           font=ImageFont.truetype(F, 17), fill=(216, 180, 254),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "59-bocas-originais-zoom.png"))


def alex_paleto_mafia():
    """60: Alex de paleto mafia estilo Poderoso Chefao (idle e
    soco) + zoom do tronco: paleto escuro fechado, camisa branca
    no triangulo, gravata, lapela firme, sem estampa."""
    img = cena_base()
    sombra(img, 150, "alex"); sombra(img, 330, "alex")
    sprite(img, "alex", 1, "idle", 150)
    sprite(img, "alex", 1, "soco", 330)
    im = Image.open(os.path.join(DATA, "sprites", "alex", "skin1",
                                 "idle.png")).convert("RGBA")
    corte = im.crop((60, 40, 260, 240)).resize((190, 190),
                                               Image.NEAREST)
    fundo_c = Image.new("RGBA", (190, 190), (30, 20, 50, 255))
    fundo_c.alpha_composite(corte)
    img.alpha_composite(fundo_c, (432, 120))
    d = ImageDraw.Draw(img)
    d.rectangle([432, 120, 621, 309], outline=(250, 204, 21),
                width=2)
    legenda_centro(d, "ALEX: PALETO MAFIA, SEM CAMISA METAL")
    img.convert("RGB").save(os.path.join(
        OUT, "60-alex-paleto-mafia.png"))


def tela_opcoes():
    """61: tela OPCOES com Tempo do round em INFINITO e musica."""
    img = cena_base()
    escuro = Image.new("RGBA", (640, 480), (4, 2, 10, 190))
    img.alpha_composite(escuro)
    d = ImageDraw.Draw(img)
    d.text((320, 84), "OPCOES", font=ImageFont.truetype(F, 38),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=3, stroke_fill=(8, 4, 16))
    itens = ["TEMPO DO ROUND: < INFINITO >", "MUSICA: < LIGADA >",
             "VOLTAR"]
    for i, t in enumerate(itens):
        y, sel = 150 + i * 64, i == 0
        d.rectangle([130, y, 510, y + 48],
                    fill=(88, 28, 140) if sel else (24, 12, 44),
                    outline=(250, 204, 21) if sel else (120, 90, 180),
                    width=3 if sel else 2)
        d.text((320, y + 24), t, font=ImageFont.truetype(F, 20),
               fill=(255, 255, 255), anchor="mm")
        if sel:
            d.rectangle([108, y + 17, 119, y + 28],
                        fill=(250, 204, 21))
            d.rectangle([520, y + 17, 531, y + 28],
                        fill=(250, 204, 21))
    d.text((320, 364), "TEMPO VALE ARCADE, VS E EQUIPE 3V3",
           font=ImageFont.truetype(F, 14), fill=(200, 180, 230),
           anchor="mm")
    d.text((320, 384), "TREINO E SEMPRE INFINITO, SEM CONTAGEM",
           font=ImageFont.truetype(F, 14), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 424), "ESQ/DIR MUDA   B VOLTA",
           font=ImageFont.truetype(F, 20), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "61-opcoes-tempo-infinito.png"))


def luta_hud_infinito():
    """62: luta com retrato Opcao A e timer INFINITO (simbolo na
    caixa), Piu x Alex de paleto mafia."""
    img = cena_base()
    sombra(img, 235, "piu"); sombra(img, 425, "alex")
    sprite(img, "alex", 1, "idle", 425, flip=True)
    sprite(img, "piu", 1, "soco", 235)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.88, 0.72), nomes=("PIU", "ALEX"), wins=(1, 0),
        timer="inf")
    estilo_hud(d, "X BEAT: 3O ACENDE", "X SOME PELAS COSTAS",
               piu_lado=0)
    legenda_centro(d, "TEMPO INFINITO: HUD COM SIMBOLO, SEM CONTAGEM")
    img.convert("RGB").save(os.path.join(
        OUT, "62-luta-hud-a-tempo-infinito.png"))


def treino_sem_contagem():
    """63: treino infinito automatico: HUD so diz TREINO, sem
    caixa de timer nem contagem."""
    img = cena_base()
    sombra(img, 235, "mushi"); sombra(img, 425, "rodolpho")
    sprite(img, "rodolpho", 1, "idle", 425, flip=True)
    sprite(img, "mushi", 1, "idle", 235)
    d = ImageDraw.Draw(img)
    hud(d, vida=(1.0, 1.0), nomes=("MUSHI", "BATUTA"),
        timer="TREINO")
    estilo_hud(d, "X AGARRAO JUDO", "X PUNHO SÍSMICO")
    legenda_centro(d, "TREINO: INFINITO AUTOMATICO, SEM CONTAGEM")
    img.convert("RGB").save(os.path.join(
        OUT, "63-treino-infinito-sem-contagem.png"))


def hud_infinito_letterbox():
    """64: HUD A + timer infinito em 720x720 letterbox."""
    img = cena_base()
    sombra(img, 230, "guigo"); sombra(img, 435, "alex")
    sprite(img, "alex", 1, "idle", 435, flip=True)
    sprite(img, "guigo", 1, "idle", 230)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.92, 0.85), nomes=("DARKNESS", "ALEX"),
        wins=(1, 1), timer="inf")
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    legenda_centro(d, "720X720 LETTERBOX: RETRATO A + INFINITO")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(OUT, "64-hud-a-infinito-720-letterbox.png"))


def renders_v170():
    bocas_originais_zoom(); alex_paleto_mafia(); tela_opcoes()
    luta_hud_infinito(); treino_sem_contagem()
    hud_infinito_letterbox()



# ---------- v1.7.1: skin unica, 65-70 ----------

def elenco_skin_unica():
    """65: os 6 na roupa unica de cada um, mesma proporcao."""
    img = cena_base()
    rotulos = ["DARKNESS", "BATUTA", "NUSCAS", "PIU", "MUSHI",
               "ALEX"]
    sub = ["principal", "o barbudo", "casaco + touca",
           "detalhado", "tatuador", "mafioso"]
    for i, ch in enumerate(CHARS):
        cx = 62 + i * 104
        sombra(img, cx, ch)
        sprite(img, ch, 1, "idle", cx)
    d = ImageDraw.Draw(img)
    for i in range(6):
        cx = 62 + i * 104
        d.text((cx, 438), rotulos[i], font=ImageFont.truetype(F, 13),
               fill=(255, 255, 255), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        d.text((cx, 456), sub[i], font=ImageFont.truetype(F, 11),
               fill=(250, 204, 21), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
    legenda_centro(d, "SKIN UNICA: UMA ROUPA POR PERSONAGEM")
    img.convert("RGB").save(os.path.join(
        OUT, "65-elenco-skin-unica.png"))


def selecao_sem_skin():
    """66: selecao sem troca de skin (sem L/R): nome + roupa unica."""
    img = cena_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 120))
    d.text((320, 36), "ESCOLHA SEU LUTADOR",
           font=ImageFont.truetype(F, 26), fill=(250, 204, 21),
           anchor="mm")
    for i, ch in enumerate(CHARS):
        x, sel = 28 + i * 102, i == 5
        d.rectangle([x, 84, x + 94, 274],
                    fill=(70, 26, 110) if sel else (22, 12, 40),
                    outline=(250, 204, 21) if sel else (120, 90, 180),
                    width=4 if sel else 2)
        # sprite 168x76 dentro da caixa, pes em 274 (igual ao motor)
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        im = im.resize((76, 168), Image.LANCZOS)
        img.alpha_composite(im, (x + 9, 274 - 168))
        d = ImageDraw.Draw(img)
        d.text((x + 47, 292), NAMES[i],
               font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
               anchor="mm")
    d.text((320, 332), "ALEX FREIRE",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 368), "ROUPA UNICA DE CADA UM",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 404), "A CONFIRMA   B VOLTA",
           font=ImageFont.truetype(F, 17), fill=(200, 180, 230),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "66-selecao-sem-troca-skin.png"))


def alex_mafioso_mushi_tatuador():
    """67: Alex mafioso (paleto + chapeu) x Mushi tatuador
    vermelho/preto (avental, tattoo, luva; sem raio)."""
    img = cena_base()
    sombra(img, 235, "alex"); sombra(img, 425, "mushi")
    sprite(img, "mushi", 1, "bloquear", 425, flip=True)
    sprite(img, "alex", 1, "soco", 235)
    d = ImageDraw.Draw(img)
    impacto(d, 345, 285, direcao=1, cor=(255, 214, 80), forca=1)
    hud(d, vida=(0.84, 0.62), nomes=("ALEX", "MUSHI"), wins=(1, 0))
    estilo_hud(d, "X SOME PELAS COSTAS", "X AGARRAO JUDO")
    legenda_centro(d, "ALEX MAFIOSO X MUSHI TATUADOR")
    img.convert("RGB").save(os.path.join(
        OUT, "67-alex-mafioso-mushi-tatuador.png"))


def nuscas_casaco_piu_detalhado():
    """68: Nuscas de casaco + touca x Piu com acabamento detalhado."""
    img = cena_base()
    sombra(img, 235, "nuscas"); sombra(img, 425, "piu")
    sprite(img, "piu", 1, "hit", 425, flip=True)
    sprite(img, "nuscas", 1, "chute", 235)
    d = ImageDraw.Draw(img)
    impacto(d, 350, 270, direcao=1, cor=(255, 170, 80), forca=1)
    hud(d, vida=(0.78, 0.55), nomes=("NUSCAS", "PIU"), wins=(0, 1))
    estilo_hud(d, "X GIRO 2 ACERTOS", "X BEAT: 3O ACENDE",
               piu_lado=1)
    legenda_centro(d, "NUSCAS CASACO+TOUCA X PIU DETALHADO")
    img.convert("RGB").save(os.path.join(
        OUT, "68-nuscas-casaco-touca-piu.png"))


def assombrado_olhos_vermelhos():
    """69: Assombrado copiando o Alex mafioso: silhueta escura
    com olhos vermelhos no corpo e no retrato do HUD."""
    img = cena_base()
    sombra(img, 225, "alex"); sombra(img, 430, "alex")
    sprite(img, "alex", 1, "idle", 430, flip=True, escurecer=True)
    sprite(img, "alex", 1, "idle", 225)
    d = ImageDraw.Draw(img)
    # olhos na cabeca do idle espelhado (mesma fracao do motor)
    d.rectangle([409, 232, 416, 237], fill=(255, 30, 30))
    d.rectangle([422, 232, 429, 237], fill=(255, 30, 30))
    d.rectangle([411, 233, 413, 235], fill=(255, 120, 120))
    d.rectangle([424, 233, 426, 235], fill=(255, 120, 120))
    hud(d, vida=(0.72, 0.9), nomes=("ALEX", "ASSOMBRADO"),
        chars=("alex", "alex"), wins=(0, 1))
    estilo_hud(d, "X SOME PELAS COSTAS", "X SOME PELAS COSTAS")
    legenda_centro(d, "ASSOMBRADO: SILHUETA + OLHOS VERMELHOS")
    img.convert("RGB").save(os.path.join(
        OUT, "69-assombrado-olhos-vermelhos.png"))


def skin_unica_letterbox():
    """70: skin unica em 720x720 com letterbox, sem esticar."""
    img = cena_base()
    sombra(img, 230, "nuscas"); sombra(img, 435, "alex")
    sprite(img, "alex", 1, "idle", 435, flip=True)
    sprite(img, "nuscas", 1, "idle", 230)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.92, 0.85), nomes=("NUSCAS", "ALEX"), wins=(1, 1))
    estilo_hud(d, "X GIRO 2 ACERTOS", "X SOME PELAS COSTAS")
    legenda_centro(d, "720X720 LETTERBOX: SKIN UNICA SEM ESTICAR")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(OUT, "70-skin-unica-720-letterbox.png"))


def renders_v171():
    elenco_skin_unica(); selecao_sem_skin()
    alex_mafioso_mushi_tatuador(); nuscas_casaco_piu_detalhado()
    assombrado_olhos_vermelhos(); skin_unica_letterbox()

# ---------- v1.7.2: reversao ao visual original, 71-77 ----------

def elenco_visual_original():
    """71: os 6 no visual de antes, mesma proporcao do Darkness."""
    img = cena_base()
    sub = ["principal garra", "o barbudo", "camiseta verde",
           "azul detalhado", "camiseta vermelha", "bandana azul"]
    for i, ch in enumerate(CHARS):
        cx = 62 + i * 104
        sombra(img, cx, ch)
        sprite(img, ch, 1, "idle", cx)
    d = ImageDraw.Draw(img)
    for i in range(6):
        cx = 62 + i * 104
        d.text((cx, 438), NAMES[i], font=ImageFont.truetype(F, 13),
               fill=(255, 255, 255), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        d.text((cx, 456), sub[i], font=ImageFont.truetype(F, 9),
               fill=(250, 204, 21), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
    legenda_centro(d, "VISUAL ORIGINAL DE VOLTA - SKIN UNICA")
    img.convert("RGB").save(os.path.join(
        OUT, "71-elenco-visual-original.png"))


def selecao_visual_original():
    """72: selecao 168x76 sem troca de skin, visual original."""
    img = cena_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 120))
    d.text((320, 36), "ESCOLHA SEU LUTADOR",
           font=ImageFont.truetype(F, 26), fill=(250, 204, 21),
           anchor="mm")
    for i, ch in enumerate(CHARS):
        x, sel = 28 + i * 102, i == 5
        d.rectangle([x, 84, x + 94, 274],
                    fill=(70, 26, 110) if sel else (22, 12, 40),
                    outline=(250, 204, 21) if sel else (120, 90, 180),
                    width=4 if sel else 2)
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        im = im.resize((76, 168), Image.LANCZOS)
        img.alpha_composite(im, (x + 9, 274 - 168))
        d = ImageDraw.Draw(img)
        d.text((x + 47, 292), NAMES[i],
               font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
               anchor="mm")
    d.text((320, 332), "ALEX FREIRE - BANDANA AZUL",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 368), "UMA SKIN SO, SEM TROCA L/R",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 404), "A CONFIRMA   B VOLTA",
           font=ImageFont.truetype(F, 17), fill=(200, 180, 230),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "72-selecao-visual-original.png"))


def alex_bandana_mushi_vermelha():
    """73: Alex de bandana (sem mafioso/fedora) x Mushi de
    camiseta vermelha (sem tatuador/avental), HUD retrato A."""
    img = cena_base()
    sombra(img, 235, "alex"); sombra(img, 425, "mushi")
    sprite(img, "mushi", 1, "bloquear", 425, flip=True)
    sprite(img, "alex", 1, "soco", 235)
    d = ImageDraw.Draw(img)
    impacto(d, 345, 285, direcao=1, cor=(255, 214, 80), forca=1)
    hud(d, vida=(0.84, 0.62), nomes=("ALEX", "MUSHI"), wins=(1, 0))
    estilo_hud(d, "X SOME PELAS COSTAS", "X AGARRAO JUDO")
    legenda_centro(d, "ALEX BANDANA X MUSHI CAMISETA VERMELHA")
    img.convert("RGB").save(os.path.join(
        OUT, "73-alex-bandana-mushi-vermelha.png"))


def nuscas_verde_piu_azul():
    """74: Nuscas de camiseta verde (sem casaco/touca) x Piu
    azul detalhado mantido."""
    img = cena_base()
    sombra(img, 235, "nuscas"); sombra(img, 425, "piu")
    sprite(img, "piu", 1, "hit", 425, flip=True)
    sprite(img, "nuscas", 1, "chute", 235)
    d = ImageDraw.Draw(img)
    impacto(d, 350, 270, direcao=1, cor=(255, 170, 80), forca=1)
    hud(d, vida=(0.78, 0.55), nomes=("NUSCAS", "PIU"), wins=(0, 1))
    estilo_hud(d, "X GIRO 2 ACERTOS", "X BEAT: 3O ACENDE",
               piu_lado=1)
    legenda_centro(d, "NUSCAS CAMISETA VERDE X PIU AZUL DETALHADO")
    img.convert("RGB").save(os.path.join(
        OUT, "74-nuscas-verde-piu-azul.png"))


def assombrado_alex_original():
    """75: Assombrado copiando o Alex original: silhueta escura
    com olhos vermelhos no corpo e no retrato do HUD."""
    img = cena_base()
    sombra(img, 225, "alex"); sombra(img, 430, "alex")
    sprite(img, "alex", 1, "idle", 430, flip=True, escurecer=True)
    sprite(img, "alex", 1, "idle", 225)
    d = ImageDraw.Draw(img)
    d.rectangle([409, 232, 416, 237], fill=(255, 30, 30))
    d.rectangle([422, 232, 429, 237], fill=(255, 30, 30))
    d.rectangle([411, 233, 413, 235], fill=(255, 120, 120))
    d.rectangle([424, 233, 426, 235], fill=(255, 120, 120))
    hud(d, vida=(0.72, 0.9), nomes=("ALEX", "ASSOMBRADO"),
        chars=("alex", "alex"), wins=(0, 1))
    estilo_hud(d, "X SOME PELAS COSTAS", "X SOME PELAS COSTAS")
    legenda_centro(d, "ASSOMBRADO: OLHOS VERMELHOS CORPO + HUD")
    img.convert("RGB").save(os.path.join(
        OUT, "75-assombrado-alex-original.png"))


def visual_original_letterbox():
    """76: visual original em 720x720 com letterbox, sem esticar."""
    img = cena_base()
    sombra(img, 230, "nuscas"); sombra(img, 435, "alex")
    sprite(img, "alex", 1, "idle", 435, flip=True)
    sprite(img, "nuscas", 1, "idle", 230)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.92, 0.85), nomes=("NUSCAS", "ALEX"), wins=(1, 1))
    estilo_hud(d, "X GIRO 2 ACERTOS", "X SOME PELAS COSTAS")
    legenda_centro(d, "720X720 LETTERBOX: VISUAL ORIGINAL")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(OUT, "76-visual-original-720-letterbox.png"))


def bocas_pescoco_zoom():
    """77: zoom da cabeca/pescoco dos revertidos - boca original
    nitida, sem borrao e sem overlay (recorte do idle real)."""
    img = Image.new("RGBA", (640, 480), (16, 8, 32, 255))
    d = ImageDraw.Draw(img)
    d.text((320, 34), "BOCA ORIGINAL NITIDA - SEM BORRAO",
           font=ImageFont.truetype(F, 22), fill=(250, 204, 21),
           anchor="mm")
    for i, (ch, rotulo) in enumerate(
            [("alex", "ALEX - BANDANA/PESCOCO"),
             ("nuscas", "NUSCAS - SEM TOUCA"),
             ("mushi", "MUSHI - SEM AVENTAL")]):
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        x0f, x1f = ROSTO[ch]
        cx0 = max(0, int(im.width * x0f) - 46)
        cx1 = int(im.width * x1f)
        corte = im.crop((cx0, 0, cx1, cx1 - cx0))
        corte = corte.resize((196, 196), Image.NEAREST)
        x = 18 + i * 212
        d.rectangle([x - 4, 76, x + 200, 280],
                    fill=(26, 12, 48), outline=(168, 85, 247), width=3)
        img.alpha_composite(corte, (x, 80))
        d = ImageDraw.Draw(img)
        d.text((x + 98, 304), rotulo,
               font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
               anchor="mm")
    d.text((320, 356), "ROSTO DO SPRITE ORIGINAL, SEM EXPRESSAO",
           font=ImageFont.truetype(F, 17), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 388), "REDESENHADA E SEM OVERLAY POR CODIGO",
           font=ImageFont.truetype(F, 17), fill=(216, 180, 254),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "77-bocas-pescoco-zoom.png"))


def renders_v172():
    elenco_visual_original(); selecao_visual_original()
    alex_bandana_mushi_vermelha(); nuscas_verde_piu_azul()
    assombrado_alex_original(); visual_original_letterbox()
    bocas_pescoco_zoom()


# ---------- v1.7.3: auditoria, opcoes completas, 78-84 ----------

def opcoes_completas_img():
    """Tela OPCOES da 1.7.3: tempo, dificuldade da CPU, musica,
    efeitos e voltar - mesma geometria do desenhaOpcoes."""
    img = cena_base()
    escuro = Image.new("RGBA", (640, 480), (4, 2, 10, 190))
    img.alpha_composite(escuro)
    d = ImageDraw.Draw(img)
    d.text((320, 62), "OPCOES", font=ImageFont.truetype(F, 38),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=3, stroke_fill=(8, 4, 16))
    itens = ["TEMPO DO ROUND: < 60 >",
             "DIFICULDADE CPU: < DIFICIL >",
             "MUSICA: < LIGADA >", "EFEITOS: < LIGADOS >", "VOLTAR"]
    for i, t in enumerate(itens):
        y, sel = 104 + i * 54, i == 1
        d.rectangle([130, y, 510, y + 44],
                    fill=(88, 28, 140) if sel else (24, 12, 44),
                    outline=(250, 204, 21) if sel else (120, 90, 180),
                    width=3 if sel else 2)
        d.text((320, y + 22), t, font=ImageFont.truetype(F, 20),
               fill=(255, 255, 255), anchor="mm")
        if sel:
            d.rectangle([108, y + 15, 119, y + 26],
                        fill=(250, 204, 21))
            d.rectangle([520, y + 15, 531, y + 26],
                        fill=(250, 204, 21))
    d.text((320, 390),
           "TEMPO E DIFICULDADE VALEM ARCADE, VS E EQUIPE 3V3",
           font=ImageFont.truetype(F, 13), fill=(200, 180, 230),
           anchor="mm")
    d.text((320, 408),
           "TREINO E SEMPRE INFINITO, SEM CONTAGEM, ENERGIA CHEIA",
           font=ImageFont.truetype(F, 13), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 432), "ESQ/DIR MUDA   B VOLTA",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 460), "AJUSTES SALVOS - SELECT+START SAI",
           font=ImageFont.truetype(F, 13), fill=(200, 180, 230),
           anchor="mm")
    return img


def opcoes_completas():
    """78: OPCOES completas, dificuldade em DIFICIL."""
    opcoes_completas_img().convert("RGB").save(os.path.join(
        OUT, "78-opcoes-completas-dificuldade.png"))


def cpu_dificil_defende_baixo():
    """79: Darkness no soco baixo, CPU Batuta defendendo baixo+tras
    (a dificuldade nova le a altura do golpe)."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 420, "rodolpho")
    sprite(img, "rodolpho", 1, "agachar", 420, flip=True)
    sprite(img, "guigo", 1, "agachar2", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 356, 330, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(0.94, 0.88), nomes=("DARKNESS", "BATUTA"),
        wins=(0, 0), timer="58")
    estilo_hud(d, "X,X,X GARRAS", "X PUNHO SÍSMICO")
    legenda_centro(d, "CPU NO DIFICIL: LE O BAIXO E DEFENDE AGACHADA")
    img.convert("RGB").save(os.path.join(
        OUT, "79-cpu-dificil-defende-baixo.png"))


def provocacao_nao_defende():
    """80: Alex provocando apanha o soco do Piu - segurar tras no
    meio da provocacao nao vira defesa de graca (1.7.3)."""
    img = cena_base()
    sombra(img, 245, "piu"); sombra(img, 420, "alex")
    sprite(img, "alex", 1, "taunt2", 420, flip=True,
           flash=(255, 205, 90))
    sprite(img, "piu", 1, "soco", 245)
    d = ImageDraw.Draw(img)
    impacto(d, 368, 262, direcao=1, cor=(255, 214, 80), forca=1)
    hud(d, vida=(0.91, 0.74), nomes=("PIU", "ALEX"),
        wins=(1, 0), timer="44")
    estilo_hud(d, "X BEAT: 3O ACENDE", "X SOME PELAS COSTAS",
               piu_lado=0)
    legenda_centro(d, "PROVOCAR NAO DEFENDE: DANO CHEIO NO ALEX")
    img.convert("RGB").save(os.path.join(
        OUT, "80-provocacao-nao-defende.png"))


def pausa_dois_jogadores():
    """81: pausa da luta (START de qualquer jogador) com os
    comandos, Nuscas x Mushi parados atras do veu."""
    img = cena_base()
    sombra(img, 235, "nuscas"); sombra(img, 430, "mushi")
    sprite(img, "mushi", 1, "idle", 430, flip=True)
    sprite(img, "nuscas", 1, "idle", 235)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.83, 0.79), nomes=("NUSCAS", "MUSHI"),
        wins=(1, 1), timer="37")
    veu = Image.new("RGBA", (640, 480), (4, 2, 10, 170))
    img.alpha_composite(veu)
    d = ImageDraw.Draw(img)
    d.text((320, 118), "PAUSA", font=ImageFont.truetype(F, 40),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=3, stroke_fill=(8, 4, 16))
    linhas = [("START CONTINUA (QUALQUER JOGADOR)", 19,
               (255, 255, 255)),
              ("SELECT VOLTA AO MENU", 19, (255, 255, 255)),
              ("A SOCO  B CHUTE  X ESTILO (30 ENERGIA)  Y PROVOCAR",
               13, (216, 180, 254)),
              ("BAIXO+SOCO/RASTEIRA: DEFENDA BAIXO+TRAS", 13,
               (216, 180, 254)),
              ("CHUTE EM PE/NO AR ALTO: DEFENDA EM PE", 13,
               (216, 180, 254)),
              ("2X FRENTE CORRE  2X TRAS ESQUIVA", 13,
               (249, 150, 80)),
              ("SELECT+START SAI DO JOGO", 13, (249, 150, 80))]
    for i, (t, tam, cor_) in enumerate(linhas):
        d.text((320, 176 + i * 36), t,
               font=ImageFont.truetype(F, tam), fill=cor_,
               anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "81-pausa-dois-jogadores.png"))


def treino_energia_cheia():
    """82: Treino com energia cheia - Darkness emendando a Garra
    no Alex parado, barra de energia no talo, sem contagem."""
    img = cena_base()
    sombra(img, 255, "guigo"); sombra(img, 435, "alex")
    sprite(img, "alex", 1, "hit2", 435, flip=True,
           flash=(215, 150, 255))
    sprite(img, "guigo", 1, "especial", 255)
    d = ImageDraw.Draw(img)
    for k in range(3):  # trilha das 3 garras
        y0 = 252 + k * 22
        d.line([352, y0 + 26, 402, y0], fill=(196, 141, 255), width=5)
        d.line([352, y0 + 26, 386, y0 + 8], fill=(255, 255, 255),
               width=2)
    impacto(d, 404, 276, direcao=1, cor=(215, 150, 255), forca=1)
    hud(d, vida=(1.0, 0.86), nomes=("DARKNESS", "ALEX"),
        wins=(0, 0), timer="TREINO")
    d.rectangle([284, 12, 356, 56], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    d.text((320, 34), "TREINO", font=ImageFont.truetype(F, 13),
           fill=(216, 180, 254), anchor="mm")
    d.rectangle([24, 448, 244, 460], fill=(168, 85, 247),
                outline=(255, 255, 255), width=2)  # energia cheia
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    legenda_centro(d, "TREINO: ENERGIA CHEIA, X SEMPRE PRONTO")
    img.convert("RGB").save(os.path.join(
        OUT, "82-treino-energia-cheia.png"))


def equipe_dificuldade_assombrado():
    """83: Equipe 3v3 no nivel Assombrado - Piu contra o
    Assombrado copiando o Nuscas (olhos vermelhos corpo + HUD)."""
    img = cena_base()
    sombra(img, 235, "piu"); sombra(img, 435, "nuscas")
    sprite(img, "nuscas", 1, "idle", 435, flip=True, escurecer=True)
    sprite(img, "piu", 1, "chute", 235)
    d = ImageDraw.Draw(img)
    d.rectangle([416, 233, 421, 236], fill=(255, 30, 30))
    d.rectangle([428, 233, 433, 236], fill=(255, 30, 30))
    d.rectangle([417, 234, 418, 235], fill=(255, 120, 120))
    d.rectangle([429, 234, 430, 235], fill=(255, 120, 120))
    hud(d, vida=(0.77, 0.93), nomes=("PIU", "ASSOMBRADO"),
        chars=("piu", "nuscas"), wins=(0, 0), timer="51",
        equipe=((0, "PROX: MUSHI"), (1, "PROX: BATUTA")))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X GIRO 2 ACERTOS",
               piu_lado=0)
    legenda_centro(d, "EQUIPE 3V3 NO NIVEL ASSOMBRADO")
    img.convert("RGB").save(os.path.join(
        OUT, "83-equipe-nivel-assombrado.png"))


def opcoes_letterbox():
    """84: OPCOES completas em 720x720 com letterbox, sem esticar."""
    img = opcoes_completas_img()
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(OUT, "84-opcoes-completas-letterbox.png"))


def renders_v173():
    opcoes_completas(); cpu_dificil_defende_baixo()
    provocacao_nao_defende(); pausa_dois_jogadores()
    treino_energia_cheia(); equipe_dificuldade_assombrado()
    opcoes_letterbox()



# ---------- v1.20.0: quebra de guarda, renders 128-130 ----------

def estrelas_tonto(d, cx, cy):
    """Estrelinhas girando acima da cabeca (espelho do motor)."""
    for k in range(3):
        ang = 0.7 + k * 2.094
        ex = cx + int(math.cos(ang) * 26)
        ey = cy + int(math.sin(ang) * 7)
        d.rectangle([ex - 1, ey - 6, ex + 1, ey + 6],
                    fill=(250, 204, 21))
        d.rectangle([ex - 6, ey - 1, ex + 6, ey + 1],
                    fill=(250, 204, 21))
        d.rectangle([ex - 1, ey - 1, ex + 1, ey + 1],
                    fill=(255, 255, 255))


def guarda_quebrada_darkness_alex():
    """128: chute defendido zera a guarda do Alex: GUARDA
    QUEBRADA!, tonto em pe com estrelas, medidor volta a 55
    (barra vermelha piscando enquanto tonto)."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 425, "alex")
    sprite(img, "alex", 1, "hit2", 425, flip=True,
           flash=(110, 225, 255))
    sprite(img, "guigo", 1, "chute", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 378, 272, direcao=1, cor=(110, 220, 255), forca=1,
            sem_anel=True)
    estrelas_tonto(d, 425, FLOOR - 232)
    hud(d, vida=(0.78, 0.66), nomes=("DARKNESS", "ALEX"),
        guarda=(82, 55), guarda_quebrada=(False, True))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    d.text((320, 156), "GUARDA QUEBRADA!",
           font=ImageFont.truetype(F, 30), fill=(255, 60, 60),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    img.convert("RGB").save(os.path.join(
        OUT, "128-guarda-quebrada-darkness-alex.png"))


def guarda_baixa_onda_batuta_piu():
    """129: onda do Punho Sismico defendida drena a guarda do
    Piu, ja baixa: barra fina vermelha sob a vida dele."""
    img = cena_base()
    sombra(img, 205, "rodolpho"); sombra(img, 455, "piu")
    sprite(img, "piu", 1, "bloquear", 455, flip=True,
           flash=(110, 225, 255))
    sprite(img, "rodolpho", 1, "soco", 205)
    d = ImageDraw.Draw(img)
    onda_sismica(d, 398, FLOOR - 96, 1)
    impacto(d, 428, FLOOR - 96, direcao=1, cor=(110, 220, 255),
            forca=1)
    hud(d, vida=(0.9, 0.72), nomes=("BATUTA", "PIU"),
        guarda=(90, 24))
    estilo_hud(d, "X PUNHO SÍSMICO", "X BEAT: 3O ACENDE",
               piu_lado=1)
    legenda_centro(d, "GUARDA BAIXA: BARRA VERMELHA SOB A VIDA")
    img.convert("RGB").save(os.path.join(
        OUT, "129-guarda-baixa-onda-batuta-piu.png"))


def guarda_baixa_cpu_foge_letterbox():
    """130: CPU (Nuscas) com guarda baixa pula pra tras pra
    escapar da pressao do Mushi; 720x720 letterbox sem
    esticar, barra de guarda legivel nas faixas."""
    img = cena_base()
    sombra(img, 245, "mushi"); sombra(img, 455, "nuscas", alt=80)
    sprite(img, "nuscas", 1, "pular2", 455, flip=True, dy=-80)
    sprite(img, "mushi", 1, "chute", 245)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.84, 0.62), nomes=("MUSHI", "NUSCAS"),
        guarda=(76, 28))
    estilo_hud(d, "X AGARRAO JUDO", "X GIRO 2 ACERTOS")
    legenda_centro(d, "CPU GUARDA BAIXA: FOGE DA PRESSAO")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(
        OUT, "130-guarda-baixa-cpu-foge-letterbox.png"))


def renders_v120():
    guarda_quebrada_darkness_alex()
    guarda_baixa_onda_batuta_piu()
    guarda_baixa_cpu_foge_letterbox()



# ---------- v1.20.1: travessia completa, renders 131-132 ----------

def equipe_selecao_terceiro():
    """131: escolhendo o 3o da Equipe - BATUTA e MUSHI ja NO TIME
    (1 e 2), cursor no PIU. Regressao do bug em que esquerda/
    direita no 2o/3o lutador nao andava o cursor (e no 3o escrevia
    fora do array). Mesma geometria da desenhaSelecao do motor."""
    img = cena_base()
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 120))
    d.text((320, 36), "EQUIPE: ESCOLHA O 3O DE 3",
           font=ImageFont.truetype(F, 26), fill=(250, 204, 21),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    no_time = {1: 1, 4: 2}  # BATUTA 1o, MUSHI 2o
    for i, ch in enumerate(CHARS):
        x, sel = 28 + i * 102, i == 3
        d.rectangle([x, 84, x + 94, 274],
                    fill=(70, 26, 110) if sel else (22, 12, 40),
                    outline=(250, 204, 21) if sel else (110, 80, 170),
                    width=4 if sel else 2)
        dh = POSE_ALT["idle"] * 168 // 216
        im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                     "idle.png")).convert("RGBA")
        dw = largura_pose("idle", dh)
        im = im.resize((dw, dh), Image.LANCZOS)
        img.alpha_composite(im, (x + 47 - dw * POSE_ANC["idle"] // 100,
                                 274 - dh))
        d = ImageDraw.Draw(img)
        d.text((x + 47, 292), NAMES[i], font=ImageFont.truetype(F, 13),
               fill=(255, 255, 255), anchor="mm")
        if i in no_time:
            camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(camada).rectangle([x, 84, x + 94, 274],
                                             fill=(4, 2, 10, 150))
            img.alpha_composite(camada)
            d = ImageDraw.Draw(img)
            d.rectangle([x, 84, x + 94, 274], outline=(110, 80, 170),
                        width=2)
            d.text((x + 47, 292), NAMES[i],
                   font=ImageFont.truetype(F, 13),
                   fill=(255, 255, 255), anchor="mm")
            d.rectangle([x + 8, 92, x + 28, 112], fill=(250, 204, 21))
            d.text((x + 18, 102), str(no_time[i]),
                   font=ImageFont.truetype(F, 16), fill=(20, 12, 30),
                   anchor="mm")
            d.text((x + 47, 256), "NO TIME",
                   font=ImageFont.truetype(F, 12), fill=(250, 204, 21),
                   anchor="mm")
    d.text((320, 332), "PIU POI PANGUA",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 368), "ROUPA UNICA DE CADA UM",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 404), "A CONFIRMA   B VOLTA",
           font=ImageFont.truetype(F, 19), fill=(200, 180, 230),
           anchor="mm")
    d.text((320, 436), "SEU TIME: BATUTA + MUSHI + ???",
           font=ImageFont.truetype(F, 14), fill=(249, 150, 80),
           anchor="mm")
    d.rectangle([128, 452, 512, 474], fill=(10, 6, 20),
                outline=(74, 222, 128), width=2)
    d.text((320, 463), "CURSOR ANDA NO 2O E NO 3O LUTADOR",
           font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "131-equipe-selecao-terceiro-cursor.png"))


def arcade_final_letterbox():
    """132: final do Arcade (desenhaCreditos com venceuArcade) em
    720x720 letterbox sem esticar: VOCE VENCEU!, o Assombrado caiu
    e A ou B volta ao menu."""
    img = cena_base()
    camada = Image.new("RGBA", img.size, (4, 2, 10, 175))
    img.alpha_composite(camada)
    d = ImageDraw.Draw(img)
    linhas = [
        (68, 34, "VOCE VENCEU!", (250, 204, 21)),
        (132, 19, "O ASSOMBRADO CAIU E A GALERA", (255, 255, 255)),
        (160, 19, "VOLTOU A TOCAR NA USINA DO METAL.", (255, 255, 255)),
        (222, 19, "AQUELA GALERA - THE FIGHTING GAME", (216, 180, 254)),
        (262, 19, "BY DARKNESSMETAL7", (250, 204, 21)),
        (300, 14, "LUTADORES: DARKNESS, BATUTA, NUSCAS,", (255, 255, 255)),
        (320, 14, "PIU, MUSHI E ALEX - A TURMA DE VERDADE",
         (255, 255, 255)),
        (352, 14, "PORT R36S/R36H - SDL2 - PORTMASTER", (200, 180, 230)),
        (376, 14, "MUSICA METAL ORIGINAL SINTETIZADA NO CODIGO",
         (200, 180, 230)),
        (432, 19, "A OU B VOLTA AO MENU", (255, 255, 255)),
    ]
    for y, tam, texto, cor in linhas:
        d.text((320, y), texto, font=ImageFont.truetype(F, tam),
               fill=cor, anchor="mm", stroke_width=2,
               stroke_fill=(8, 4, 16))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(OUT, "132-arcade-final-letterbox.png"))


def renders_v1201():
    equipe_selecao_terceiro()
    arcade_final_letterbox()



# ---------- v1.21.0: modo max, renders 133-135 ----------

def aura_max(img, cx):
    """Aura do MODO MAX igual ao motor: linguas douradas/
    vermelhas em degraus ATRAS do corpo, dos pes ate os
    ombros, sem tingir nem cobrir o rosto. Chamar ANTES do
    sprite. Fagulhas laterais subindo."""
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    for k in range(7):
        off = -58 + k * 19
        alt = 138 + ((k * 37) % 5) * 9 - (18 if k == 3 else 0)
        sway = ((k * 2) % 3) - 1
        yy = 0
        while yy < alt:
            u = yy / alt
            larg = 3 + int(15 * (1.0 - u) * (1.0 - u))
            ccx = cx + off + int(sway * u * 10) + \
                (int(u * 6) if off > 0 else -int(u * 6) if off < 0
                 else 0)
            d.rectangle([ccx - larg // 2, FLOOR - yy - 6,
                         ccx + larg // 2, FLOOR - yy],
                        fill=(255, 60, 40, int(95 * (1 - u)) + 25))
            d.rectangle([ccx - larg // 4, FLOOR - yy - 6,
                         ccx + max(2, larg // 2) - larg // 4,
                         FLOOR - yy],
                        fill=(250, 204, 21, int(135 * (1 - u)) + 35))
            yy += 6
    for k in range(5):
        d.rectangle([cx - 58 + k * 26, FLOOR - 2,
                     cx - 42 + k * 26, FLOOR],
                    fill=(250, 204, 21, 90))
    # fagulhas laterais (longe do rosto, no centro)
    rng = random.Random(cx)
    for _ in range(10):
        lado = rng.choice([-1, 1])
        fx = cx + lado * rng.randint(44, 62)
        fy = FLOOR - rng.randint(14, 112)
        cor_f = (250, 204, 21, 220) if rng.random() < 0.7 \
            else (255, 60, 40, 220)
        d.polygon([(fx, fy - 6), (fx + lado * 2, fy),
                   (fx, fy + 4), (fx - lado * 2, fy)], fill=cor_f)
    img.alpha_composite(camada)


def modo_max_darkness_alex():
    """133: Darkness no MODO MAX acertando a garra no Alex:
    aura dourada/vermelha atras do corpo (rosto limpo), aviso
    MODO MAX!, HUD MAX 7,4S + barrinha junto da energia."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 425, "alex")
    aura_max(img, 250)
    sprite(img, "alex", 1, "hit", 425, flip=True,
           flash=(255, 205, 90))
    sprite(img, "guigo", 1, "especial", 250)
    d = ImageDraw.Draw(img)
    trilhas_garras(d, 330, 282, direcao=1, etapa=1)
    impacto(d, 378, 280, direcao=1, cor=(255, 214, 80), forca=2)
    hud(d, vida=(0.84, 0.58), nomes=("DARKNESS", "ALEX"),
        energia=(0.30, 0.65), max_tempo=(7.4, None))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    d.text((320, 154), "MODO MAX!",
           font=ImageFont.truetype(F, 32), fill=(250, 204, 21),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    img.convert("RGB").save(os.path.join(
        OUT, "133-modo-max-darkness-alex.png"))


def modo_max_cpu_batuta_piu():
    """134: CPU (Batuta, lado direito) no MODO MAX soltando a
    onda do Punho Sismico no Piu defendendo: aura no Batuta,
    HUD MAX 3,2S do lado dele, onda com +15% de dano."""
    img = cena_base()
    sombra(img, 205, "piu"); sombra(img, 450, "rodolpho")
    aura_max(img, 450)
    sprite(img, "piu", 1, "bloquear", 205,
           flash=(110, 225, 255))
    sprite(img, "rodolpho", 1, "soco", 450, flip=True)
    d = ImageDraw.Draw(img)
    onda_sismica(d, 300, FLOOR - 96, -1)
    impacto(d, 252, FLOOR - 96, direcao=-1, cor=(110, 220, 255),
            forca=1)
    hud(d, vida=(0.72, 0.88), nomes=("PIU", "BATUTA"),
        energia=(0.72, 0.18), max_tempo=(None, 3.2))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X PUNHO SÍSMICO",
               piu_lado=0)
    d.rectangle([150, 140, 490, 166], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    d.text((320, 153), "CPU NO MODO MAX: ONDA +15% DE DANO",
           font=ImageFont.truetype(F, 14), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "134-modo-max-cpu-batuta-piu.png"))


def modo_max_dois_jogadores_letterbox():
    """135: VS 2 jogadores, OS DOIS no MODO MAX (Darkness x
    Mushi), em 720x720 letterbox sem esticar: auras e HUD
    MAX+tempo dos dois lados legiveis nas faixas."""
    img = cena_base()
    sombra(img, 225, "guigo"); sombra(img, 435, "mushi")
    aura_max(img, 225); aura_max(img, 435)
    sprite(img, "mushi", 1, "idle", 435, flip=True)
    sprite(img, "guigo", 1, "idle", 225)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.78, 0.81), nomes=("DARKNESS", "MUSHI"),
        energia=(0.22, 0.40), max_tempo=(5.0, 6.8))
    estilo_hud(d, "X,X,X GARRAS", "X AGARRAO JUDO")
    d.text((320, 154), "MODO MAX!",
           font=ImageFont.truetype(F, 32), fill=(250, 204, 21),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    d.rectangle([196, 176, 444, 200], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    d.text((320, 188), "OS DOIS NO MODO MAX",
           font=ImageFont.truetype(F, 14), fill=(255, 255, 255),
           anchor="mm")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(
        OUT, "135-modo-max-dois-jogadores-letterbox.png"))


def renders_v121():
    modo_max_darkness_alex()
    modo_max_cpu_batuta_piu()
    modo_max_dois_jogadores_letterbox()


# ---------- v1.22.0: Darkness penultimo, render 136 ----------

def darkness_penultimo_arcade():
    """136: penultima luta do Arcade (jogador Alex): anuncio
    PENULTIMA LUTA: DARKNESS!, HUD retrato A, ETAPA 5 DE 6 e a
    escada limpa no topo - amigos embaralhados -> DARKNESS
    PENULTIMO (destacado) -> ASSOMBRADO CHEFAO. Espelho, nao
    captura; sprites aprovados na proporcao de sempre."""
    img = cena_base()
    sombra(img, 215, "alex"); sombra(img, 435, "guigo")
    sprite(img, "guigo", 1, "idle", 435, flip=True)
    sprite(img, "alex", 1, "idle", 215)
    d = ImageDraw.Draw(img)
    hud(d, vida=(1.0, 1.0), nomes=("ALEX", "DARKNESS"),
        energia=(0.30, 0.30))
    estilo_hud(d, "X SOME PELAS COSTAS", "X,X,X GARRAS")
    d.text((320, 72), "ETAPA 5 DE 6",
           font=ImageFont.truetype(F, 12), fill=(200, 180, 230),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    # escada: 3 caixas com setas, Darkness destacado no meio
    caixas = [(62, 196, "AMIGOS", "EMBARALHADOS", False),
              (222, 418, "DARKNESS", "PENULTIMO", True),
              (444, 578, "ASSOMBRADO", "CHEFAO", False)]
    for x0, x1, titulo, sub, destaque in caixas:
        d.rectangle([x0, 138, x1, 180],
                    fill=(88, 28, 140) if destaque else (10, 6, 20),
                    outline=(250, 204, 21) if destaque
                    else (120, 90, 180),
                    width=3 if destaque else 2)
        d.text(((x0 + x1) // 2, 152), titulo,
               font=ImageFont.truetype(F, 15),
               fill=(250, 204, 21) if destaque else (255, 255, 255),
               anchor="mm")
        d.text(((x0 + x1) // 2, 170), sub,
               font=ImageFont.truetype(F, 11),
               fill=(255, 255, 255) if destaque else (200, 180, 230),
               anchor="mm")
    for cx in (209, 431):  # setas entre as caixas
        d.polygon([(cx - 7, 152), (cx + 8, 159), (cx - 7, 166)],
                  fill=(250, 204, 21))
    d.text((320, 206), "PENULTIMA LUTA: DARKNESS!",
           font=ImageFont.truetype(F, 30), fill=(250, 204, 21),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    img.convert("RGB").save(os.path.join(
        OUT, "136-darkness-penultimo-arcade.png"))


def renders_v122():
    darkness_penultimo_arcade()



# ---------- v1.23.0: empurrao CD, renders 137-139 ----------

def empurrao_cd_darkness_alex():
    """137: Darkness solta o EMPURRAO CD (soco+chute) e o Alex
    voa longe derrubado: aviso EMPURRAO!, rastro do pe, impacto
    no contato sem cobrir o rosto do Alex, HUD retrato A."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 470, "alex", alt=70)
    sprite(img, "alex", 1, "cair2", 470, flip=True, dy=-64)
    sprite(img, "guigo", 1, "chute", 250)
    rastro_pe(img, 250, 1, "guigo")
    d = ImageDraw.Draw(img)
    impacto(d, 372, 258, direcao=1, cor=(255, 170, 80), forca=1,
            sem_anel=True)
    for oy in (-34, -12, 12, 34):  # Alex voando pra longe
        d.line([398, 268 + oy, 356, 268 + oy],
               fill=(255, 255, 255), width=3)
    hud(d, vida=(0.84, 0.55), nomes=("DARKNESS", "ALEX"),
        guarda=(92, 100))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    d.text((320, 154), "EMPURRÃO!",
           font=ImageFont.truetype(F, 32), fill=(251, 146, 60),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    d.rectangle([138, 180, 502, 204], fill=(10, 6, 20),
                outline=(251, 146, 60), width=2)
    d.text((320, 192), "SOCO+CHUTE JUNTOS: VOA LONGE E DERRUBA",
           font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "137-empurrao-cd-darkness-alex.png"))


def empurrao_cd_defendido_batuta_nuscas():
    """138: CD do Batuta DEFENDIDO pelo Nuscas: chip, blockstun
    e empurrao grande dos dois (Nuscas deslizando pra tras,
    Batuta recuando), guarda do Nuscas drenada na barra fina."""
    img = cena_base()
    sombra(img, 245, "rodolpho"); sombra(img, 460, "nuscas")
    sprite(img, "nuscas", 1, "bloquear", 460, flip=True)
    sprite(img, "rodolpho", 1, "chute", 245)
    rastro_pe(img, 245, 1, "rodolpho")
    d = ImageDraw.Draw(img)
    impacto(d, 392, 270, direcao=1, cor=(110, 220, 255), forca=1,
            sem_anel=True)
    for oy in (0, 9):  # deslize dos dois, poeira rente ao chao
        d.line([478, 412 + oy, 548, 412 + oy],
               fill=(255, 255, 255), width=3)
        d.line([232, 412 + oy, 172, 412 + oy],
               fill=(255, 255, 255), width=3)
    hud(d, vida=(0.88, 0.74), nomes=("BATUTA", "NUSCAS"),
        guarda=(95, 58))
    estilo_hud(d, "X PUNHO SÍSMICO", "X GIRO 2 ACERTOS")
    d.rectangle([82, 140, 558, 166], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    d.text((320, 153), "CD DEFENDIDO: EMPURRA OS DOIS, GUARDA DRENA",
           font=ImageFont.truetype(F, 14), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "138-empurrao-cd-defendido-batuta-nuscas.png"))


def empurrao_cd_cpu_mushi_piu_letterbox():
    """139: CPU (Mushi) usa o CD no Piu encurralado de guarda
    baixa: Piu voa pro canto, aviso EMPURRAO!, barra de guarda
    dele vermelha; 720x720 letterbox sem esticar."""
    img = cena_base()
    sombra(img, 185, "piu", alt=50); sombra(img, 330, "mushi")
    sprite(img, "piu", 1, "cair2", 185, dy=-46)
    sprite(img, "mushi", 1, "chute", 330, flip=True)
    rastro_pe(img, 330, -1, "mushi")
    d = ImageDraw.Draw(img)
    impacto(d, 238, 262, direcao=-1, cor=(255, 170, 80), forca=1,
            sem_anel=True)
    hud(d, vida=(0.62, 0.85), nomes=("PIU", "MUSHI"),
        guarda=(24, 88))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X AGARRAO JUDO",
               piu_lado=0)
    d.rectangle([128, 138, 512, 164], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    d.text((320, 167), "CPU: CD NO PIU ENCURRALADO, GUARDA BAIXA",
           font=ImageFont.truetype(F, 14), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 188), "EMPURRÃO!",
           font=ImageFont.truetype(F, 30), fill=(251, 146, 60),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(
        OUT, "139-empurrao-cd-cpu-mushi-piu-letterbox.png"))


def renders_v123():
    empurrao_cd_darkness_alex()
    empurrao_cd_defendido_batuta_nuscas()
    empurrao_cd_cpu_mushi_piu_letterbox()


# ---------- v1.24.0: animacao quadro a quadro, renders 140-142 ----------

def _tira_titulo(d, titulo, sub):
    d.rectangle([0, 0, 640, 64], fill=(8, 4, 16, 235))
    d.text((320, 22), titulo, font=ImageFont.truetype(F, 20),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 48), sub, font=ImageFont.truetype(F, 12),
           fill=(220, 200, 255), anchor="mm")


def _celula(img, cx, base, pose, ch="guigo", altura=150,
            fantasma=None, alfa=56, fantasma_flip=False,
            fantasma_dx=0, flip=False):
    """Uma celula da tira: fantasma do inbetween (pose anterior,
    alfa baixo, atras) + pose do tempo, pes na mesma linha.
    1.34.0: fantasma_flip = lado antigo ao virar; fantasma_dx =
    smear deslocado pra tras."""
    d = ImageDraw.Draw(img)
    d.line([cx - 52, base + 1, cx + 52, base + 1],
           fill=(168, 85, 247), width=2)
    if fantasma:
        sprite(img, ch, 1, fantasma, cx + fantasma_dx,
               altura=altura, alfa=alfa, flip=fantasma_flip,
               dy=base - FLOOR, reflexo=False)
    sprite(img, ch, 1, pose, cx, altura=altura, flip=flip,
           dy=base - FLOOR, reflexo=False)


def animacao_idle_8_tempos():
    """140: tira do idle em 8 tempos (holds 12/7/10/7 x2 = 72f),
    fantasma da pose anterior (alfa 56) atras de cada tempo:
    inbetween DENTRO do ciclo, sem fantasma forte no rosto."""
    img = cena_base()
    poses = ["idle", "idle2", "idle3", "idle2",
             "idle", "idle2", "idle3", "idle2"]
    holds = [12, 7, 10, 7, 12, 7, 10, 7]
    for i, (pose, hold) in enumerate(zip(poses, holds)):
        cx = 86 + (i % 4) * 156
        base = 238 if i < 4 else 428
        _celula(img, cx, base, pose, altura=142,
                fantasma=poses[i - 1])
        d = ImageDraw.Draw(img)
        d.text((cx, base + 14), f"{i + 1} {pose.upper()} {hold}f",
               font=ImageFont.truetype(F, 12),
               fill=(255, 255, 255), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "IDLE: 8 TEMPOS (ANTES 4) - 72 FRAMES",
                 "render-espelho v1.24.0 (nao e captura): fantasma "
                 "alfa 56 atras, rosto limpo")
    img.convert("RGB").save(os.path.join(
        OUT, "140-animacao-idle-8-tempos.png"))


def animacao_andar_correr_8_tempos():
    """141: tiras de andar e correr em 8 tempos por passada
    (contato/passagem/voo/passagem x2), pe de apoio na linha."""
    img = cena_base()
    rotulos = ["CONTATO", "PASSAGEM", "VOO", "PASSAGEM",
               "CONTATO", "PASSAGEM", "VOO", "PASSAGEM"]
    for linha, (base_pose, titulo) in enumerate(
            [("andar", "ANDAR 8 TEMPOS - PASSADA 72PX"),
             ("correr", "CORRER 8 TEMPOS - PASSADA 120PX (VOO LONGO)")]):
        poses = [base_pose, base_pose + "2", base_pose + "3",
                 base_pose + "2"] * 2
        base = 238 if linha == 0 else 428
        for i, pose in enumerate(poses):
            cx = 44 + i * 79
            _celula(img, cx, base, pose, altura=118,
                    fantasma=poses[i - 1])
            d = ImageDraw.Draw(img)
            d.text((cx, base + 13), rotulos[i],
                   font=ImageFont.truetype(F, 9),
                   fill=(255, 255, 255), anchor="mm",
                   stroke_width=2, stroke_fill=(8, 4, 16))
        d = ImageDraw.Draw(img)
        larg = d.textlength(titulo, font=ImageFont.truetype(F, 14))
        d.rectangle([10, base - 152, 22 + larg, base - 128],
                    fill=(8, 4, 16, 235), outline=(168, 85, 247),
                    width=1)
        d.text((16, base - 148), titulo,
               font=ImageFont.truetype(F, 14),
               fill=(250, 204, 21))
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "ANDAR/CORRER: 8 TEMPOS (ANTES 4)",
                 "render-espelho v1.24.0 (nao e captura): fase pelo "
                 "deslocamento, pe sem deslizar")
    img.convert("RGB").save(os.path.join(
        OUT, "141-animacao-andar-correr-8-tempos.png"))


def animacao_soco_6_tempos_snap():
    """142: tira do soco em 6 tempos (recolhe/preparo/ATIVO/
    preparo/idle3/idle2): no ativo NAO ha fantasma (snap seco,
    hitbox so ali); na recuperacao o fantasma volta baixo."""
    img = cena_base()
    tempos = [("idle2", "0-1 RECOLHE", None),
              ("soco2", "2-4 PREPARO", "idle2"),
              ("soco", "5-8 ATIVO", None),
              ("soco2", "9-10 VOLTA", "soco"),
              ("idle3", "11-13 DEGRAU", "soco2"),
              ("idle2", "14-18 ASSENTA", "idle3")]
    for i, (pose, rotulo, fantasma) in enumerate(tempos):
        cx = 58 + i * 105
        _celula(img, cx, 356, pose, altura=196, fantasma=fantasma)
        d = ImageDraw.Draw(img)
        cor_rot = (255, 90, 90) if "ATIVO" in rotulo else (255, 255, 255)
        d.text((cx, 376), rotulo, font=ImageFont.truetype(F, 11),
               fill=cor_rot, anchor="mm", stroke_width=2,
               stroke_fill=(8, 4, 16))
    d = ImageDraw.Draw(img)
    cx = 58 + 2 * 105  # hitbox do soco: so nos frames ativos 5-8
    d.rectangle([cx + 14, 356 - 148, cx + 82, 356 - 106],
                outline=(255, 60, 60), width=3)
    d.text((cx + 48, 356 - 94), "HITBOX",
           font=ImageFont.truetype(F, 9),
           fill=(255, 90, 90), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 416), "SNAP NO ATIVO: SEM FANTASMA, IMPACTO SECO "
           "- TOTAL 19F DE SEMPRE",
           font=ImageFont.truetype(F, 14), fill=(250, 204, 21),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    _tira_titulo(d, "SOCO: 6 TEMPOS (ANTES 4)",
                 "render-espelho v1.24.0 (nao e captura): "
                 "antecipacao, ativo e recuperacao em degraus")
    img.convert("RGB").save(os.path.join(
        OUT, "142-animacao-soco-6-tempos-snap.png"))


def renders_v124():
    animacao_idle_8_tempos()
    animacao_andar_correr_8_tempos()
    animacao_soco_6_tempos_snap()


# ---------- v1.25.0: Usina do Metal viva 2, renders 143-145 ----------

def cena_base125():
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    fundo(ImageDraw.Draw(img), cenario125=True)
    return img


def usina_viva2_luta():
    """143: luta na Usina viva 2 - plateia em 3 fileiras com onda,
    radiacao trevo com luzes, barris nas pontas, equalizador LED,
    faiscas de solda e reflexo das luzes no chao."""
    img = cena_base125()
    sombra(img, 245, "guigo"); sombra(img, 405, "alex")
    sprite(img, "alex", 1, "bloquear", 405, flip=True)
    sprite(img, "guigo", 1, "especial", 245)
    d = ImageDraw.Draw(img)
    garra(d, 348, 282, direcao=1)
    hud(d, vida=(0.94, 0.78), nomes=("DARKNESS", "ALEX"))
    d.rectangle([58, 462, 582, 479], fill=(10, 6, 20),
                outline=(250, 204, 21), width=1)
    d.text((320, 471), "USINA VIVA: PLATEIA, BARRIS, RADIACAO E SOM",
           font=ImageFont.truetype(F, 13), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "143-usina-metal-viva-2.png"))


def usina_viva2_detalhes():
    """144: detalhes ampliados do cenario (recortes do espelho):
    radiacao, equalizador/cones, barris e plateia/guindaste."""
    base = cena_base125()
    img = Image.new("RGBA", (640, 480), (8, 4, 16, 255))
    paineis = [((248, 132, 392, 244), "RADIACAO TREVO + LUZES"),
               ((8, 248, 118, 402), "SOM: CONES + EQ LED 8"),
               ((36, 356, 176, 442), "BARRIS ESTAMPADOS"),
               ((150, 286, 470, 414), "PLATEIA 3 FILEIRAS + ONDA")]
    pos = [(8, 72), (330, 72), (8, 256), (330, 256)]
    for (caixa, rotulo), (x, y) in zip(paineis, pos):
        recorte = base.crop(caixa)
        escala = min(302 / recorte.width, 176 / recorte.height)
        recorte = recorte.resize(
            (max(1, int(recorte.width * escala)),
             max(1, int(recorte.height * escala))), Image.NEAREST)
        img.alpha_composite(recorte,
                            (x + (302 - recorte.width) // 2,
                             y + (176 - recorte.height) // 2))
        d = ImageDraw.Draw(img)
        d.rectangle([x, y, x + 302, y + 176],
                    outline=(168, 85, 247), width=2)
        d.rectangle([x, y + 150, x + 302, y + 176], fill=(8, 4, 16))
        d.text((x + 151, y + 163), rotulo,
               font=ImageFont.truetype(F, 14), fill=(250, 204, 21),
               anchor="mm")
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "USINA DO METAL VIVA 2 - DETALHES",
                 "render-espelho v1.25.0 (nao e captura): recortes "
                 "ampliados do cenario")
    img.convert("RGB").save(os.path.join(
        OUT, "144-usina-detalhes-radiacao-som-barris.png"))


def usina_viva2_letterbox():
    """145: Batuta x Piu na Usina viva 2 em 720x720 letterbox
    adaptavel (sem esticar), HUD retrato A intacto."""
    img = cena_base125()
    sombra(img, 230, "rodolpho"); sombra(img, 420, "piu")
    sprite(img, "piu", 1, "idle2", 420, flip=True)
    sprite(img, "rodolpho", 1, "soco", 230)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.88, 0.91), nomes=("BATUTA", "PIU"))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672), "LETTERBOX ADAPTAVEL 720X720: SEM ESTICAR",
            font=ImageFont.truetype(F, 17), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(OUT, "145-usina-viva-letterbox-720.png"))


def renders_v125():
    usina_viva2_luta()
    usina_viva2_detalhes()
    usina_viva2_letterbox()




# ---------- v1.26.0: intro e telas finais, renders 146-148 ----------

def painel_diagonal(d, x, y, w, h, sel=False, vermelho=False):
    """Espelho do painelDiagonal do motor: degrade roxo/vermelho
    com cantos cortados na diagonal e filete dourado."""
    for yy in range(h):
        corte = 10 - yy if yy < 10 else (yy - (h - 11) if yy >= h - 10
                                         else 0)
        u = yy * 100 // max(1, h - 1)
        if vermelho:
            cor_p = ((120 - u // 3, 26, 52) if sel
                     else (52 - u // 6, 12, 30))
        else:
            cor_p = ((96 - u // 3, 34 - u // 6, 150 - u // 2) if sel
                     else (30 - u // 8, 16, 58 - u // 5))
        d.rectangle([x + corte, y + yy, x + w - corte, y + yy],
                    fill=cor_p)
    borda = (250, 204, 21) if sel else (150, 70, 190)
    d.line([x + 10, y, x + w - 11, y], fill=borda, width=3 if sel else 2)
    d.line([x + 10, y + h - 2, x + w - 11, y + h - 2], fill=borda,
           width=2)
    d.line([x + 14, y + h - 6, x + w - 15, y + h - 6],
           fill=(255, 60, 60) if vermelho else (168, 85, 247), width=2)


def sprite_em(img, ch, pose, cx, chao, altura, flip=False,
              escuro=False):
    """Sprite aprovado com ancora/proporcao do Darkness, pes no
    chao dado (espelho do desenhaSpriteTela do motor)."""
    dh = POSE_ALT[pose] * altura // 216
    dw = largura_pose(pose, dh)
    im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                 pose + ".png")).convert("RGBA")
    im = im.resize((dw, dh), Image.LANCZOS)
    if escuro:
        r, g, b, a = im.split()
        im = Image.merge("RGBA", (r.point(lambda v: v * 36 // 255),
                                  g.point(lambda v: v * 30 // 255),
                                  b.point(lambda v: v * 58 // 255), a))
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    anc = POSE_ANC[pose]
    dx = cx - dw * (100 - anc) // 100 if flip else cx - dw * anc // 100
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(camada)
    for i in range(3, -1, -1):
        sw = dw * (46 + i * 14) // 100
        dc.rectangle([cx - sw // 2, chao + 2 + i * 2,
                      cx + sw // 2, chao + 5 + i * 2],
                     fill=(2, 0, 8, 110 // (i + 1)))
    img.alpha_composite(camada)
    img.alpha_composite(im, (dx, chao - dh))
    if escuro:
        d = ImageDraw.Draw(img)
        ex = dx + dw * (38 if flip else 62) // 100
        ey = chao - dh + dh * 12 // 100
        d.rectangle([ex - 9, ey, ex - 4, ey + 3], fill=(255, 30, 30))
        d.rectangle([ex + 4, ey, ex + 9, ey + 3], fill=(255, 30, 30))


def balao(d, cx, y, texto, px, py):
    """Espelho do balaoFala: branco, cantos cortados, rabinho."""
    fonte = ImageFont.truetype(F, 19)
    w = int(d.textlength(texto, font=fonte)) + 34
    h, x = 42, max(6, min(634 - w, cx - w // 2))
    d.polygon([(cx - 10, y + h - 2), (cx + 12, y + h - 2), (px, py)],
              fill=(248, 246, 255), outline=(20, 12, 30))
    d.polygon([(x + 10, y), (x + w - 10, y), (x + w, y + 10),
               (x + w, y + h - 10), (x + w - 10, y + h),
               (x + 10, y + h), (x, y + h - 10), (x, y + 10)],
              fill=(248, 246, 255), outline=(20, 12, 30), width=2)
    d.text((x + w // 2, y + h // 2), texto, font=fonte,
           fill=(24, 14, 40), anchor="mm")


def estrela_pow(d, cx, cy, r, texto="POW!"):
    for k in range(12):
        a = k * 0.5236
        rr = r * 62 // 100 if k % 2 else r
        x2, y2 = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.82
        d.line([cx, cy, x2, y2], fill=(255, 60, 60), width=9)
        d.line([cx, cy, x2, y2], fill=(250, 204, 21), width=5)
    bw = max(r, int(d.textlength(texto or "VS",
                                 font=ImageFont.truetype(F, 26))) + 18)
    d.rectangle([cx - bw // 2, cy - r // 4, cx + bw // 2, cy + r // 4],
                fill=(255, 240, 200))
    if texto:
        d.text((cx, cy), texto, font=ImageFont.truetype(F, 26),
               fill=(220, 38, 38), anchor="mm")


def praca_intro(img, dy=0, titulo=False):
    """Espelho da praca da intro: ceu, lua, predios, palco do
    show com trelica/refletores/caixas, tablado e plateia."""
    d = ImageDraw.Draw(img)
    for y in range(0, 480, 4):
        u = y * 100 // 480
        d.rectangle([0, y, 640, y + 4],
                    fill=(8 + u // 6, 3 + u // 14, 28 + u // 3))
    rng = random.Random(26)
    for _ in range(90):
        x, y = rng.randrange(640), rng.randrange(240) + dy // 3
        if y < 480:
            d.rectangle([x, y, x + 2, y + 2], fill=(220, 210, 255))
    mx, my, r = (320, 156, 64) if titulo else (472, 74, 34)
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(camada).ellipse(
        [mx - r - 14, my - r - 14, mx + r + 14, my + r + 14],
        fill=(168, 85, 247, 60))
    img.alpha_composite(camada)
    d = ImageDraw.Draw(img)
    d.ellipse([mx - r, my - r, mx + r, my + r], fill=(216, 180, 254))
    d.rectangle([mx - r // 3, my - r // 4, mx - r // 3 + r // 4,
                 my - r // 4 + r // 6], fill=(196, 141, 255))
    d.rectangle([mx + r // 5, my + r // 6, mx + r // 5 + r // 5,
                 my + r // 6 + r // 7], fill=(196, 141, 255))
    for px, alt in [(-10, 150), (86, 196), (176, 128), (402, 168),
                    (492, 214), (572, 142)]:
        topo = 332 - alt + dy
        d.rectangle([px, topo, px + 78, 332 + dy], fill=(16, 9, 34))
        d.rectangle([px, topo, px + 78, topo + 5], fill=(28, 16, 52))
        for y in range(topo + 16, 320 + dy, 24):
            for x in range(px + 10, px + 66, 20):
                if (x * 131 + y * 17) % 3:
                    d.rectangle([x, y, x + 9, y + 12],
                                fill=(249, 170, 60))
                    d.rectangle([x + 4, y, x + 6, y + 12],
                                fill=(12, 7, 24))
    topo = 104 + dy
    d.rectangle([54, topo, 586, topo + 8], fill=(20, 12, 38))
    d.rectangle([54, topo + 16, 586, topo + 22], fill=(20, 12, 38))
    for x in range(54, 578, 32):
        d.line([x, topo + 20, x + 16, topo], fill=(20, 12, 38), width=3)
        d.line([x + 16, topo, x + 32, topo + 20], fill=(20, 12, 38),
               width=3)
    d.rectangle([54, topo, 62, topo + 196], fill=(20, 12, 38))
    d.rectangle([578, topo, 586, topo + 196], fill=(20, 12, 38))
    for i in range(5):
        lx = 130 + i * 95
        camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(camada)
        cor_feixe = (168, 85, 247) if i % 2 else (255, 60, 60)
        for y in range(0, 150, 6):
            hw = 8 + y // 4
            dc.rectangle([lx - hw, topo + 40 + y, lx + hw,
                          topo + 46 + y],
                         fill=cor_feixe + (34 - y // 6,))
        img.alpha_composite(camada)
        d = ImageDraw.Draw(img)
        d.rectangle([lx - 11, topo + 22, lx + 11, topo + 38],
                    fill=(30, 18, 54))
        d.rectangle([lx - 7, topo + 34, lx + 7, topo + 40],
                    fill=(250, 204, 21))
    for sx in (34, 548):
        sy = 196 + dy
        d.rectangle([sx, sy, sx + 58, sy + 118], fill=(12, 8, 24),
                    outline=(88, 28, 140), width=3)
        for cy in (sy + 30, sy + 86):
            d.ellipse([sx + 8, cy - 21, sx + 50, cy + 21],
                      fill=(58, 38, 88))
            d.ellipse([sx + 18, cy - 11, sx + 40, cy + 11],
                      fill=(16, 10, 30))
            d.rectangle([sx + 25, cy - 4, sx + 33, cy + 4],
                        fill=(216, 180, 254))
        for b in range(6):
            alt = [18, 24, 12, 27, 20, 25][b]
            d.rectangle([sx + 5 + b * 9, sy - 4 - alt // 2,
                         sx + 11 + b * 9, sy - 4],
                        fill=(74, 222, 128) if alt <= 19 else
                        (251, 191, 36))
    painel_diagonal(d, 196, topo + 44, 248, 34, vermelho=True)
    d.text((320, topo + 61), "SHOW DE METAL",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    d.rectangle([40, 398 + dy, 600, 412 + dy], fill=(34, 20, 58))
    d.rectangle([40, 398 + dy, 600, 401 + dy], fill=(168, 85, 247))
    for y in range(412 + dy, 480, 17):
        u = (y - dy - 412) * 100 // 68
        d.rectangle([0, y, 640, y + 17],
                    fill=(24 + u // 4, 13 + u // 8, 44 + u // 3))
        d.rectangle([0, y, 640, y + 2], fill=(12, 7, 26))
    for i in range(26):
        px = 6 + i * 25
        pulo = int(abs(math.sin(200 * 0.14 + i * 0.9)) * 7)
        hy = 452 + dy - pulo
        d.rectangle([px - 1, hy - 2, px + 18, hy + 17],
                    fill=(10, 6, 22))
        d.rectangle([px - 3, hy + 16, px + 20, hy + 50],
                    fill=(10, 6, 22))
        d.line([px + 2, hy + 18, px - 5, hy - 8], fill=(10, 6, 22),
               width=5)
        d.line([px + 15, hy + 18, px + 22, hy - 8], fill=(10, 6, 22),
               width=5)


def intro_praca_pow():
    """146: intro na praca - Alex soca o Mushi (POW!), balao do
    Darkness, a turma grande na frente do palco do show."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    praca_intro(img)
    cx = [72, 166, 258, 348, 442, 540]
    poses = ["idle2", "idle", "idle", "idle", "hit", "soco"]
    for i, ch in enumerate(CHARS):
        sprite_em(img, ch, poses[i], cx[i], 402, 196,
                  flip=(i == 5))
    d = ImageDraw.Draw(img)
    estrela_pow(d, 486, 254, 48)
    balao(d, 118, 128, "Alex, calma!", cx[0] + 6, 224)
    d.text((560, 466), "START PULA", font=ImageFont.truetype(F, 13),
           fill=(200, 180, 230), anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "146-intro-praca-pow-balao.png"))


def cena_titulo():
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    praca_intro(img, dy=300, titulo=True)
    logo = Image.open(os.path.join(DATA, "logo.png")).convert("RGBA")
    logo = logo.resize((470, logo.height * 470 // logo.width),
                       Image.LANCZOS)
    img.alpha_composite(logo, (85, 74))
    d = ImageDraw.Draw(img)
    d.text((320, 330), "APERTE START", font=ImageFont.truetype(F, 30),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 382), "BY DARKNESSMETAL7",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254),
           anchor="mm")
    return img


def cena_vs():
    img = cena_base125()
    camada = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    dcam = ImageDraw.Draw(camada)
    for y in range(0, 480, 4):
        bx = 368 - (y - 240) // 3
        dcam.rectangle([0, y, bx, y + 4], fill=(46, 18, 86, 196))
        dcam.rectangle([bx, y, 640, y + 4], fill=(92, 16, 34, 196))
    img.alpha_composite(camada)
    d = ImageDraw.Draw(img)
    d.line([448, -10, 192, 490], fill=(250, 204, 21), width=5)
    painel_diagonal(d, 176, 18, 288, 40, sel=True)
    d.text((320, 38), "ARCADE - ETAPA 5 DE 6",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    sprite_em(img, "guigo", "taunt", 168, 398, 256)
    sprite_em(img, "alex", "idle2", 472, 398, 256, flip=True)
    d = ImageDraw.Draw(img)
    estrela_pow(d, 320, 222, 64, texto="")
    d.text((320, 222), "VS", font=ImageFont.truetype(F, 52),
           fill=(255, 255, 255), anchor="mm",
           stroke_width=3, stroke_fill=(20, 12, 30))
    painel_diagonal(d, 28, 404, 264, 58)
    painel_diagonal(d, 348, 404, 264, 58, vermelho=True)
    d.text((160, 424), "DARKNESS OF THE MOON",
           font=ImageFont.truetype(F, 17), fill=(255, 255, 255),
           anchor="mm")
    d.text((480, 424), "ALEX FREIRE", font=ImageFont.truetype(F, 19),
           fill=(255, 255, 255), anchor="mm")
    d.text((160, 446), "X,X,X GARRAS", font=ImageFont.truetype(F, 13),
           fill=(216, 180, 254), anchor="mm")
    d.text((480, 446), "X SOME PELAS COSTAS",
           font=ImageFont.truetype(F, 13), fill=(249, 150, 80),
           anchor="mm")
    return img


def cena_menu126():
    img = cena_base125()
    camada = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    dcam = ImageDraw.Draw(camada)
    for y in range(0, 480, 4):
        dcam.rectangle([0, y, 640, y + 4], fill=(6, 2, 16, 60 + y // 4))
    img.alpha_composite(camada)
    logo = Image.open(os.path.join(DATA, "logo.png")).convert("RGBA")
    logo = logo.resize((420, logo.height * 420 // logo.width),
                       Image.LANCZOS)
    img.alpha_composite(logo, (110, 12))
    d = ImageDraw.Draw(img)
    for i, t in enumerate(["ARCADE", "VS CPU", "VS 2 JOGADORES",
                           "EQUIPE 3V3", "TREINO", "OPCOES",
                           "CREDITOS"]):
        y, sel = 202 + i * 34, i == 0
        x = 178 if sel else 190
        painel_diagonal(d, x, y, 268, 30, sel=sel,
                        vermelho=bool(i % 2))
        d.text((x + 134, y + 15), t, font=ImageFont.truetype(F, 19),
               fill=(255, 255, 255), anchor="mm")
    return img


def cena_vitoria126():
    img = cena_base125()
    camada = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    ImageDraw.Draw(camada).rectangle([0, 0, 640, 480],
                                     fill=(4, 2, 10, 165))
    img.alpha_composite(camada)
    sprite_em(img, "guigo", "vitoria2", 110, 408, 272)
    d = ImageDraw.Draw(img)
    painel_diagonal(d, 216, 88, 400, 312)
    d.text((416, 122), "DARKNESS VENCEU!",
           font=ImageFont.truetype(F, 30), fill=(250, 204, 21),
           anchor="mm")
    d.text((416, 156), "DARKNESS OF THE MOON",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254),
           anchor="mm")
    d.text((416, 196), "A lua viu. A garra decidiu.",
           font=ImageFont.truetype(F, 19), fill=(250, 204, 21),
           anchor="mm")
    painel_diagonal(d, 268, 258, 296, 40, sel=True)
    d.text((416, 278), "A APERTA: PROXIMA LUTA",
           font=ImageFont.truetype(F, 17), fill=(255, 255, 255),
           anchor="mm")
    painel_diagonal(d, 268, 310, 296, 40, vermelho=True)
    d.text((416, 330), "B APERTA: MENU",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    return img


def titulo_e_vs():
    """147: titulo, VS, menu e vitoria novos em 4 paineis
    (recortes do espelho, sem distorcer)."""
    img = Image.new("RGBA", (640, 480), (8, 4, 16, 255))
    paineis = [(cena_titulo(), (0, 76, 640, 394),
                "TITULO: LUA + LOGO + START"),
               (cena_vs(), (0, 112, 640, 430),
                "VS: METADES DIAGONAIS"),
               (cena_menu126(), (0, 140, 640, 458),
                "MENU: PAINEIS DIAGONAIS"),
               (cena_vitoria126(), (0, 82, 640, 400),
                "VITORIA: FRASE + OPCOES")]
    pos = [(8, 42), (330, 42), (8, 262), (330, 262)]
    for (cena, caixa, rotulo), (x, y) in zip(paineis, pos):
        recorte = cena.crop(caixa).resize((302, 150), Image.LANCZOS)
        img.alpha_composite(recorte, (x, y))
        d = ImageDraw.Draw(img)
        d.rectangle([x, y, x + 302, y + 176],
                    outline=(168, 85, 247), width=2)
        d.rectangle([x, y + 150, x + 302, y + 176], fill=(8, 4, 16))
        d.text((x + 151, y + 163), rotulo,
               font=ImageFont.truetype(F, 14), fill=(250, 204, 21),
               anchor="mm")
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "INTRO E TELAS FINAIS - TITULO, VS, MENU, VITORIA",
                 "render-espelho v1.26.0 (nao e captura)")
    d.text((320, 458), "PAINEIS DIAGONAIS ROXO/VERMELHO, SEM FLAME FLARES",
           font=ImageFont.truetype(F, 14), fill=(200, 180, 230),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "147-titulo-vs-menu-vitoria.png"))


def final_letterbox():
    """148: final do Arcade do Darkness (vitoria sob a lua,
    frase de encerramento) em 720x720 letterbox sem esticar."""
    img = cena_base125()
    d = ImageDraw.Draw(img)
    camada = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    dcam = ImageDraw.Draw(camada)
    for y in range(0, 480, 4):
        dcam.rectangle([0, y, 640, y + 4], fill=(6, 2, 16, 60 + y // 4))
    img.alpha_composite(camada)
    camada = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
    ImageDraw.Draw(camada).rectangle([0, 0, 640, 480],
                                     fill=(4, 2, 10, 190))
    img.alpha_composite(camada)
    d = ImageDraw.Draw(img)
    painel_diagonal(d, 170, 22, 300, 52, sel=True, vermelho=True)
    d.text((320, 48), "VOCE VENCEU!", font=ImageFont.truetype(F, 36),
           fill=(250, 204, 21), anchor="mm")
    sprite_em(img, "guigo", "vitoria2", 150, 392, 272)
    d = ImageDraw.Draw(img)
    painel_diagonal(d, 252, 108, 360, 118)
    d.text((432, 134), "DARKNESS OF THE MOON",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254),
           anchor="mm")
    d.text((432, 168), "Era só a minha sombra.",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    d.text((432, 198), "A lua brilha na usina.",
           font=ImageFont.truetype(F, 19), fill=(255, 255, 255),
           anchor="mm")
    d.text((432, 262), "O ASSOMBRADO CAIU E A GALERA",
           font=ImageFont.truetype(F, 13), fill=(200, 180, 230),
           anchor="mm")
    painel_diagonal(d, 302, 296, 260, 36, vermelho=True)
    d.text((432, 314), "BY DARKNESSMETAL7",
           font=ImageFont.truetype(F, 19), fill=(250, 204, 21),
           anchor="mm")
    painel_diagonal(d, 190, 442, 260, 30)
    d.text((320, 457), "A OU B VOLTA AO MENU",
           font=ImageFont.truetype(F, 17), fill=(255, 255, 255),
           anchor="mm")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672), "FINAL DO ARCADE - LETTERBOX 720X720 SEM ESTICAR",
            font=ImageFont.truetype(F, 17), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(OUT, "148-final-arcade-letterbox-720.png"))


def renders_v126():
    intro_praca_pow()
    titulo_e_vs()
    final_letterbox()


# ---------- v1.27.0: sons + attract + selecao, renders 149-152 ----------

NOMES127 = ["DARKNESS", "BATUTA", "NUSCAS", "PIU", "MUSHI", "ALEX"]
COMPLETO127 = ["DARKNESS OF THE MOON", "BATUTA, O BARBUDO",
               "NUSCAS SAMAMBAIA", "PIU POI PANGUA",
               "MUSHI SALES MUSHIMBA", "ALEX FREIRE"]
ESTILO127 = ["X,X,X GARRAS", "X PUNHO SÍSMICO", "X GIRO 2 ACERTOS",
             "X BEAT: 3O ACENDE", "X AGARRAO JUDO",
             "X SOME PELAS COSTAS"]


def fundo_telas127():
    """Espelho do fundoTelas: usina escura com veu e fitas."""
    img = cena_base125()
    veu = Image.new("RGBA", (640, 480), (6, 2, 16, 120))
    img.alpha_composite(veu)
    d = ImageDraw.Draw(img)
    d.line([-20, 64, 190, -20], fill=(88, 28, 140), width=10)
    d.line([-20, 78, 190, -6], fill=(168, 85, 247), width=3)
    d.line([450, 500, 660, 416], fill=(120, 20, 36), width=10)
    d.line([450, 486, 660, 402], fill=(255, 60, 60), width=3)
    d.rectangle([0, 0, 640, 3], fill=(250, 204, 21))
    d.rectangle([0, 477, 640, 480], fill=(250, 204, 21))
    return img


def cartao127(d, x, nome, estilo, vermelho=False):
    painel_diagonal(d, x, 286, 252, 52, vermelho=vermelho)
    d.text((x + 126, 305), nome, font=ImageFont.truetype(F, 16),
           fill=(255, 255, 255), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((x + 126, 327), estilo, font=ImageFont.truetype(F, 11),
           fill=(249, 150, 80) if vermelho else (216, 180, 254),
           anchor="mm")


def grade127(img, cursor, no_time=(), marca_1p=None):
    """Grade de 7 do motor: 6 lutadores + celula SORTEIO."""
    d = ImageDraw.Draw(img)
    for i in range(7):
        x = 24 + i * 86
        sel = i == cursor
        sobe = -3 if sel else 0
        painel_diagonal(d, x, 388 + sobe, 80, 64, sel=sel,
                        vermelho=sel)
        if i == 6:
            d.text((x + 40, 414 + sobe), "?",
                   font=ImageFont.truetype(F, 30),
                   fill=(250, 204, 21), anchor="mm")
            d.text((x + 40, 446), "SORTEIO",
                   font=ImageFont.truetype(F, 9),
                   fill=(255, 255, 255), anchor="mm")
        else:
            sprite_em(img, CHARS[i], "idle", x + 40, 438 + sobe, 50)
            d = ImageDraw.Draw(img)
            d.text((x + 40, 446), NOMES127[i],
                   font=ImageFont.truetype(F, 9),
                   fill=(255, 255, 255), anchor="mm",
                   stroke_width=2, stroke_fill=(8, 4, 16))
            if i in no_time:
                veu = Image.new("RGBA", (80, 64), (4, 2, 10, 150))
                img.alpha_composite(veu, (x, 388))
                d = ImageDraw.Draw(img)
                d.rectangle([x + 4, 392, x + 22, 410],
                            fill=(250, 204, 21))
                d.text((x + 13, 401), str(no_time.index(i) + 1),
                       font=ImageFont.truetype(F, 11),
                       fill=(20, 12, 30), anchor="mm")
            if marca_1p == i:
                d.rectangle([x + 4, 392, x + 28, 408],
                            fill=(168, 85, 247))
                d.text((x + 16, 400), "1P",
                       font=ImageFont.truetype(F, 9),
                       fill=(255, 255, 255), anchor="mm")


def cena_selecao127(modo):
    """Espelho da desenhaSelecao 1.27.0 nos tres jeitos."""
    img = fundo_telas127()
    d = ImageDraw.Draw(img)
    titulo = {"vscpu": "ESCOLHA O OPONENTE",
              "equipe": "EQUIPE: ESCOLHA O 3O DE 3",
              "arcade": "ESCOLHA SEU LUTADOR"}[modo]
    tw = int(d.textlength(titulo, font=ImageFont.truetype(F, 24)))
    painel_diagonal(d, 320 - tw // 2 - 30, 8, tw + 60, 42,
                    sel=True, vermelho=True)
    d.text((320, 29), titulo, font=ImageFont.truetype(F, 24),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    rot_esq = "ESCOLHENDO AGORA" if modo == "equipe" else "VOCE"
    rot_dir = {"vscpu": "OPONENTE CPU", "equipe": "SEU TIME",
               "arcade": "NO FIM DA ESCADA"}[modo]
    d.text((28, 58), rot_esq, font=ImageFont.truetype(F, 11),
           fill=(216, 180, 254), anchor="lm")
    d.text((612, 58), rot_dir, font=ImageFont.truetype(F, 11),
           fill=(249, 150, 80), anchor="rm")
    if modo == "vscpu":
        # Darkness ja escolhido x cursor no ALEATORIO (silhueta)
        sprite_em(img, "guigo", "idle", 158, 275, 220)
        d = ImageDraw.Draw(img)
        sprite_em(img, "alex", "idle", 482, 275, 220, flip=True,
                  escuro=True)
        d = ImageDraw.Draw(img)
        d.text((424, 92), "?", font=ImageFont.truetype(F, 40),
               fill=(250, 204, 21), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        cartao127(d, 24, COMPLETO127[0], ESTILO127[0])
        cartao127(d, 364, "ALEATORIO", "SORTEIO NA CONFIRMACAO",
                  vermelho=True)
        comando = "ALEATORIO: A CONFIRMA E SORTEIA UM LUTADOR"
        linha2 = "A SOCO   B CHUTE   X ESTILO   Y PROVOCAR   " \
                 "TRAS DEFENDE"
        cursor, no_time, marca = 6, (), 0
    elif modo == "equipe":
        sprite_em(img, "mushi", "idle", 158, 275, 220)
        d = ImageDraw.Draw(img)
        cartao127(d, 24, COMPLETO127[4], ESTILO127[4])
        for t, ch in enumerate(["guigo", "rodolpho", "mushi"]):
            cx = 410 + t * 72
            sprite_em(img, ch, "idle", cx, 244, 124, flip=True)
            d = ImageDraw.Draw(img)
            if t == 2:
                d.rectangle([cx - 34, 112, cx + 34, 252],
                            outline=(250, 204, 21), width=2)
            d.text((cx, 258), ["1O", "2O", "3O"][t],
                   font=ImageFont.truetype(F, 11),
                   fill=(255, 255, 255), anchor="mm")
        cartao127(d, 364, "SEU TIME", "DARKNESS + BATUTA + ???",
                  vermelho=True)
        comando = "X AGARRAO DE JUDO: DE PERTO, NAO DEFENDE (30)"
        linha2 = "MONTE O TIME DE 3, SEM REPETIR LUTADOR"
        cursor, no_time, marca = 4, (0, 1), None
    else:  # arcade: cursor no Darkness x Assombrado no fim
        sprite_em(img, "guigo", "idle", 158, 275, 220)
        sprite_em(img, "guigo", "idle2", 482, 278, 220, flip=True,
                  escuro=True)
        d = ImageDraw.Draw(img)
        cartao127(d, 24, COMPLETO127[0], ESTILO127[0])
        cartao127(d, 364, "ASSOMBRADO", "CHEFAO FINAL DA ESCADA",
                  vermelho=True)
        comando = "X,X,X GARRAS DAS TREVAS: 10 CADA, 2A BAIXA, " \
                  "3A DERRUBA"
        linha2 = "ESCADA: DARKNESS PENULTIMO, ASSOMBRADO NO FIM"
        cursor, no_time, marca = 0, (), None
    estrela_pow(d, 320, 170, 46, texto="")
    d.text((320, 170), "3V3" if modo == "equipe" else "VS",
           font=ImageFont.truetype(F, 28), fill=(255, 255, 255),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    d.rectangle([24, 280, 276, 283], fill=(168, 85, 247))
    d.rectangle([364, 280, 616, 283], fill=(255, 60, 60))
    painel_diagonal(d, 60, 342, 520, 42)
    d.text((320, 355), comando, font=ImageFont.truetype(F, 12),
           fill=(250, 204, 21), anchor="mm")
    d.text((320, 372), linha2, font=ImageFont.truetype(F, 11),
           fill=(216, 180, 254), anchor="mm")
    grade127(img, cursor, no_time=no_time, marca_1p=marca)
    d = ImageDraw.Draw(img)
    d.text((320, 466), "ESQ/DIR ESCOLHE    A CONFIRMA    B VOLTA",
           font=ImageFont.truetype(F, 12), fill=(255, 255, 255),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    return img


def selecao_frente_a_frente():
    """149: selecao nova - Darkness escolhido x ALEATORIO."""
    cena_selecao127("vscpu").convert("RGB").save(os.path.join(
        OUT, "149-selecao-frente-a-frente-aleatorio.png"))


def selecao_equipe127():
    """150: selecao da Equipe montando o time (3o lutador)."""
    cena_selecao127("equipe").convert("RGB").save(os.path.join(
        OUT, "150-selecao-equipe-time.png"))


def attract_demo():
    """151: attract mode - demonstracao CPU x CPU na usina."""
    img = cena_base125()
    sombra(img, 250, "alex"); sombra(img, 415, "nuscas")
    sprite(img, "nuscas", 1, "hit", 415, flip=True)
    sprite(img, "alex", 1, "soco", 250)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.86, 0.64), nomes=("ALEX", "NUSCAS"))
    painel_diagonal(d, 110, 436, 420, 40, sel=True, vermelho=True)
    d.text((320, 450), "DEMONSTRACAO CPU X CPU",
           font=ImageFont.truetype(F, 17), fill=(255, 255, 255),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 468), "APERTE QUALQUER BOTAO PRA VOLTAR AO TITULO",
           font=ImageFont.truetype(F, 11), fill=(255, 220, 160),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "151-attract-demonstracao-cpu.png"))


def selecao_arcade_letterbox():
    """152: selecao do Arcade em 720x720 letterbox sem esticar."""
    img = cena_selecao127("arcade")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "SELECAO 720X720 LETTERBOX: SEM ESTICAR, CABECA INTEIRA",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(OUT, "152-selecao-arcade-letterbox-720.png"))


def renders_v127():
    selecao_frente_a_frente()
    selecao_equipe127()
    attract_demo()
    selecao_arcade_letterbox()



# ---------- v1.28.0: finais do Arcade em cutscene, renders 153-156 ----------

def legenda_final(img, texto, vermelho=False):
    """Espelho da desenhaLegendaFinal: painel + dica de pular."""
    d = ImageDraw.Draw(img)
    painel_diagonal(d, 36, 418, 568, 44, vermelho=vermelho)
    d.text((320, 440), texto, font=ImageFont.truetype(F, 19),
           fill=(255, 255, 255), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.rectangle([0, 462, 640, 480], fill=(4, 2, 10))
    d.text((320, 470), "A AVANCA A CENA - B PULA O FINAL",
           font=ImageFont.truetype(F, 11), fill=(200, 180, 230),
           anchor="mm")


def sprite_desfaz(img, ch, pose, cx, chao, altura, alfa=120):
    """Assombrado se desfazendo: fatias deslizando + alfa baixo
    + olhos vermelhos apagando (espelho do motor 1.28.0)."""
    dh = POSE_ALT[pose] * altura // 216
    dw = largura_pose(pose, dh)
    im = Image.open(os.path.join(DATA, "sprites", ch, "skin1",
                                 pose + ".png")).convert("RGBA")
    im = im.resize((dw, dh), Image.LANCZOS)
    r, g, b, a = im.split()
    im = Image.merge("RGBA", (r.point(lambda v: v * 96 // 255),
                              g.point(lambda v: v * 74 // 255),
                              b.point(lambda v: v * 150 // 255),
                              a.point(lambda v: v * alfa // 255)))
    im = im.transpose(Image.FLIP_LEFT_RIGHT)
    anc = POSE_ANC[pose]
    dx = cx - dw * (100 - anc) // 100
    rng = random.Random(28)
    for fy in range(0, dh, 8):
        fh = min(8, dh - fy)
        off = rng.randrange(-16, 17)
        fatia = im.crop((0, fy, dw, fy + fh))
        img.alpha_composite(fatia, (dx + off, chao - dh + fy))
    d = ImageDraw.Draw(img)
    ex = dx + dw * 38 // 100
    ey = chao - dh + dh * 12 // 100
    d.rectangle([ex - 9, ey, ex - 4, ey + 3], fill=(255, 30, 30))
    d.rectangle([ex + 4, ey, ex + 9, ey + 3], fill=(255, 30, 30))


def final_cena1():
    """153: cena 1 - Darkness comemora, Assombrado se desfaz."""
    img = fundo_telas127()
    sprite_em(img, "guigo", "vitoria2", 196, 414, 252)
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(camada).ellipse([366, 244, 538, 416],
                                   fill=(120, 50, 180, 38))
    img.alpha_composite(camada)
    sprite_desfaz(img, "guigo", "cair2", 452, 414, 252, alfa=150)
    legenda_final(img, "O ASSOMBRADO SE DESFAZ NA USINA DO METAL.")
    img.convert("RGB").save(os.path.join(
        OUT, "153-final-assombrado-desfaz-darkness.png"))


def turma_praca(vencedor, festa=False):
    """Turma na praca: vencedor grande no centro, amigos nos
    lugares de sempre (espelho das cenas 2/3 do motor)."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    praca_intro(img)
    if festa:
        d = ImageDraw.Draw(img)
        cores = [(250, 204, 21), (168, 85, 247), (255, 60, 60),
                 (74, 222, 128)]
        rng = random.Random(128)
        for i in range(70):
            fx, fy = rng.randrange(10, 630), rng.randrange(120, 400)
            d.rectangle([fx, fy, fx + 5, fy + 3],
                        fill=cores[i % 4])
    cx = [72, 166, 258, 348, 442, 540]
    poses_festa = ["taunt", "vitoria2", "taunt2", "vitoria"]
    for i, ch in enumerate(CHARS):
        venc = i == vencedor
        pose = poses_festa[i % 4] if (festa or venc) else "idle"
        quique = int(abs(math.sin(i * 1.1)) * 7) if festa else 0
        sprite_em(img, ch, pose, cx[i],
                  (412 if venc else 402) - quique,
                  224 if venc else 176, flip=(cx[i] >= 320))
    return img


def final_cena2():
    """154: cena 2 - Alex venceu, Mushi reage no balao."""
    img = turma_praca(5)
    d = ImageDraw.Draw(img)
    balao(d, 442, 104, "Dessa vez voce ficou!", 446, 238)
    legenda_final(img, "Sem sumico: dessa vez fiquei.",
                  vermelho=True)
    img.convert("RGB").save(os.path.join(
        OUT, "154-final-turma-praca-alex-mushi.png"))


def final_cena3():
    """155: cena 3 - Piu comemora no palco com a turma."""
    img = turma_praca(3, festa=True)
    d = ImageDraw.Draw(img)
    balao(d, 348, 84, "Qua?! Encore na praca!", 352, 200)
    legenda_final(img, "Qua?! Encore na praca!")
    img.convert("RGB").save(os.path.join(
        OUT, "155-final-comemoracao-piu-turma.png"))


def final_cena4_letterbox():
    """156: cena 4 - lua/logo/VOCE VENCEU (Batuta) em 720x720."""
    img = Image.new("RGBA", (640, 480), (4, 2, 10, 255))
    praca_intro(img, dy=300, titulo=True)
    logo = Image.open(os.path.join(DATA, "logo.png")).convert("RGBA")
    logo = logo.resize((400, logo.height * 400 // logo.width),
                       Image.LANCZOS)
    img.alpha_composite(logo, (120, 28))
    d = ImageDraw.Draw(img)
    painel_diagonal(d, 170, 196, 300, 52, sel=True, vermelho=True)
    d.text((320, 222), "VOCE VENCEU!",
           font=ImageFont.truetype(F, 30), fill=(250, 204, 21),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 270), "BATUTA, O BARBUDO",
           font=ImageFont.truetype(F, 19), fill=(216, 180, 254),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 298), "BY DARKNESSMETAL7",
           font=ImageFont.truetype(F, 11), fill=(250, 204, 21),
           anchor="mm")
    legenda_final(img, "Barba, peso e Punho Sismico!",
                  vermelho=True)
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "FINAL 720X720 LETTERBOX: SEM ESTICAR, LUA E LOGO INTEIRAS",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(OUT, "156-final-lua-logo-letterbox-720.png"))


# ---------- v1.29.0: balanceamento medido, renders 157-159 ----------

def cruzado_cpu_alex_mushi():
    """157: CPU (Alex) cruza por cima do Mushi descendo e chuta
    ja do outro lado: aviso ATAQUE CRUZADO!, Mushi defendendo
    pro lado errado apanha; HUD retrato A."""
    img = cena_base()
    sombra(img, 295, "mushi"); sombra(img, 425, "alex", alt=46)
    sprite(img, "mushi", 1, "hit", 295)
    sprite(img, "alex", 1, "chute", 425, dy=-46)
    d = ImageDraw.Draw(img)
    impacto(d, 352, 282, direcao=-1, cor=(255, 170, 80), forca=0,
            sem_anel=True)
    hud(d, vida=(0.58, 0.81), nomes=("MUSHI", "ALEX"),
        guarda=(88, 100))
    estilo_hud(d, "X AGARRAO JUDO", "X SOME PELAS COSTAS")
    d.text((320, 80), "ATAQUE CRUZADO!",
           font=ImageFont.truetype(F, 26), fill=(251, 146, 60),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    d.rectangle([92, 142, 548, 168], fill=(10, 6, 20),
                outline=(251, 146, 60), width=2)
    d.text((320, 155), "CPU CRUZA POR CIMA: DEFENDA LONGE DO OPONENTE",
           font=ImageFont.truetype(F, 14), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "157-cruzado-cpu-alex-mushi.png"))


def piu_beat_aceso_darkness():
    """158: Piu no 3o uso do Soco no Beat, aceso, derrubando o
    Darkness: impacto no contato sem cobrir rosto, quadradinhos
    do beat no HUD, HUD retrato A."""
    img = cena_base()
    sombra(img, 250, "piu"); sombra(img, 488, "guigo", alt=60)
    sprite(img, "guigo", 1, "cair2", 488, flip=True, dy=-58)
    sprite(img, "piu", 1, "especial", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 392, 288, direcao=1, cor=(249, 115, 22), forca=0,
            sem_anel=True)
    hud(d, vida=(0.76, 0.49), nomes=("PIU", "DARKNESS"),
        guarda=(100, 92))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X,X,X GARRAS", piu_lado=0)
    d.rectangle([112, 140, 528, 166], fill=(10, 6, 20),
                outline=(249, 115, 22), width=2)
    d.text((320, 153), "PIU NO BEAT: 3O USO ACENDE E DERRUBA",
           font=ImageFont.truetype(F, 15), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "158-piu-beat-aceso-darkness.png"))


def assombrado_alex_letterbox():
    """159: chefao Assombrado (copia do Alex, silhueta escura e
    olhos vermelhos) contra o Alex no fim do Arcade, em
    720x720 letterbox sem esticar; HUD retrato A."""
    img = cena_base()
    sombra(img, 225, "alex"); sombra(img, 432, "alex")
    sprite(img, "alex", 1, "idle2", 432, flip=True, escurecer=True)
    sprite(img, "alex", 1, "idle", 225)
    d = ImageDraw.Draw(img)
    d.rectangle([414, 240, 421, 245], fill=(255, 30, 30))
    d.rectangle([427, 240, 434, 245], fill=(255, 30, 30))
    d.rectangle([416, 241, 418, 243], fill=(255, 120, 120))
    d.rectangle([429, 241, 431, 243], fill=(255, 120, 120))
    hud(d, vida=(0.64, 0.88), nomes=("ALEX", "ASSOMBRADO"),
        chars=("alex", "alex"), wins=(1, 1))
    estilo_hud(d, "X SOME PELAS COSTAS", "X SOME PELAS COSTAS")
    d.rectangle([112, 140, 528, 166], fill=(10, 6, 20),
                outline=(255, 60, 60), width=2)
    d.text((320, 153), "CHEFAO: O ASSOMBRADO E A SUA SOMBRA",
           font=ImageFont.truetype(F, 15), fill=(255, 255, 255),
           anchor="mm")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    quad.save(os.path.join(
        OUT, "159-assombrado-alex-letterbox-720.png"))


def renders_v129():
    cruzado_cpu_alex_mushi()
    piu_beat_aceso_darkness()
    assombrado_alex_letterbox()


def renders_v128():
    final_cena1()
    final_cena2()
    final_cena3()
    final_cena4_letterbox()



# ---------- v1.30.0: placar do Arcade, renders 160-162 ----------

RECORDES130 = [
    ("DARKNESS", 198450, "FINAL!", "DIFICIL"),
    ("PIU", 176320, "FINAL!", "NORMAL"),
    ("MUSHI", 154780, "ETAPA 6/6", "NORMAL"),
    ("ALEX", 131240, "ETAPA 5/6", "DIFICIL"),
    ("BATUTA", 118905, "ETAPA 5/6", "NORMAL"),
    ("NUSCAS", 96410, "ETAPA 4/6", "NORMAL"),
    ("DARKNESS", 88230, "ETAPA 4/7", "FACIL"),
    ("PIU", 74560, "ETAPA 3/6", "NORMAL"),
    ("MUSHI", 52180, "ETAPA 3/6", "FACIL"),
    ("ALEX", 30940, "ETAPA 2/6", "NORMAL"),
]


def cena_placar130(novo=1):
    """Espelho da desenhaPlacar 1.30.0: top 10, linha nova
    destacada em dourado com NOVO!, colunas do motor."""
    img = fundo_telas127()
    veu = Image.new("RGBA", (640, 480), (4, 2, 10, 130))
    img.alpha_composite(veu)
    d = ImageDraw.Draw(img)
    painel_diagonal(d, 170, 16, 300, 50, sel=True, vermelho=True)
    d.text((320, 41), "PLACAR", font=ImageFont.truetype(F, 32),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 80), "RECORDES DO ARCADE - TOP 10 SALVO NO CARTAO",
           font=ImageFont.truetype(F, 12), fill=(216, 180, 254),
           anchor="mm")
    painel_diagonal(d, 50, 92, 540, 300)
    for x, rot in [(72, "POS"), (116, "LUTADOR"), (340, "CHEGOU A"),
                   (462, "DIFICULDADE")]:
        d.text((x, 110), rot, font=ImageFont.truetype(F, 11),
               fill=(200, 180, 230), anchor="lm")
    d.text((320, 110), "PONTOS", font=ImageFont.truetype(F, 11),
           fill=(200, 180, 230), anchor="rm")
    d.rectangle([66, 118, 574, 120], fill=(168, 85, 247))
    for i, (nome, pontos, chegou, dif) in enumerate(RECORDES130):
        y = 134 + i * 26
        if i == novo:
            painel_diagonal(d, 60, y - 10, 520, 24, sel=True,
                            vermelho=True)
        elif i % 2:
            camada = Image.new("RGBA", (516, 22), (255, 255, 255, 18))
            img.alpha_composite(camada, (62, y - 9))
            d = ImageDraw.Draw(img)
        fonte = ImageFont.truetype(F, 16)
        d.text((72, y), f"{i + 1}O", font=fonte,
               fill=(250, 204, 21) if i == 0 else (255, 255, 255),
               anchor="lm", stroke_width=2, stroke_fill=(8, 4, 16))
        d.text((116, y), nome, font=fonte, fill=(255, 255, 255),
               anchor="lm", stroke_width=2, stroke_fill=(8, 4, 16))
        if i == novo:
            d.text((214, y), "NOVO!",
                   font=ImageFont.truetype(F, 9),
                   fill=(74, 222, 128), anchor="lm")
        d.text((320, y), f"{pontos:06d}", font=fonte,
               fill=(250, 204, 21), anchor="rm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        d.text((340, y), chegou, font=fonte,
               fill=(74, 222, 128) if chegou == "FINAL!"
               else (249, 150, 80), anchor="lm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        d.text((462, y), dif, font=fonte, fill=(216, 180, 254),
               anchor="lm", stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 408),
           "ACERTO VALE DANO X10 - BONUS DE VIDA, TEMPO E ETAPA",
           font=ImageFont.truetype(F, 12), fill=(200, 180, 230),
           anchor="mm")
    d.text((320, 422),
           "DERROTA NA ETAPA DEVOLVE OS PONTOS DA TENTATIVA",
           font=ImageFont.truetype(F, 12), fill=(216, 180, 254),
           anchor="mm")
    painel_diagonal(d, 190, 436, 260, 30, vermelho=True)
    d.text((320, 451), "A OU B VOLTA AO MENU",
           font=ImageFont.truetype(F, 16), fill=(255, 255, 255),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    return img


def placar_top10():
    """160: tela PLACAR com o top 10 e a corrida nova em 2o."""
    cena_placar130().convert("RGB").save(os.path.join(
        OUT, "160-placar-arcade-top10.png"))


def arcade_pontos_hud():
    """161: Arcade com PONTOS no HUD e popup +720 da garra
    (72 de dano x10), combo e etapa; HUD retrato A intocado."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 465, "alex", alt=40)
    sprite(img, "alex", 1, "cair2", 465, flip=True, dy=-38)
    sprite(img, "guigo", 1, "especial", 250)
    d = ImageDraw.Draw(img)
    impacto(d, 388, 286, direcao=1, cor=(190, 120, 255), forca=1,
            sem_anel=True)
    hud(d, vida=(0.78, 0.34), nomes=("DARKNESS", "ALEX"),
        wins=(1, 0), timer="38", guarda=(100, 64))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    d.text((320, 72), "ETAPA 3 DE 6",
           font=ImageFont.truetype(F, 12), fill=(200, 180, 230),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((140, 154), "3 ACERTOS!",
           font=ImageFont.truetype(F, 24), fill=(250, 204, 21),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    # placa PONTOS do motor: 248,430 144x42 entre as energias
    placa = Image.new("RGBA", (144, 42), (8, 4, 16, 190))
    img.alpha_composite(placa, (248, 430))
    d = ImageDraw.Draw(img)
    d.rectangle([248, 430, 392, 472], outline=(250, 204, 21),
                width=2)
    d.text((320, 440), "PONTOS", font=ImageFont.truetype(F, 11),
           fill=(216, 180, 254), anchor="mm")
    d.text((320, 458), "087450", font=ImageFont.truetype(F, 20),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 414), "+720", font=ImageFont.truetype(F, 20),
           fill=(74, 222, 128), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    img.convert("RGB").save(os.path.join(
        OUT, "161-arcade-pontos-hud-popup.png"))


def placar_letterbox():
    """162: tela PLACAR em 720x720 letterbox sem esticar."""
    img = cena_placar130(novo=0)
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "PLACAR 720X720 LETTERBOX: SEM ESTICAR, TOP 10 INTEIRO",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(OUT, "162-placar-letterbox-720.png"))


def renders_v130():
    placar_top10()
    arcade_pontos_hud()
    placar_letterbox()


# ---------- v1.31.0: tontura (dizzy), renders 163-165 ----------

def estrelas_tontura(d, cx, cy=192):
    """Espelho das estrelas do motor: 3 cruzes amarelas com
    centro branco girando acima da cabeca (FLOOR_Y-232)."""
    for k in range(3):
        a = 0.7 + k * 2.094
        ex = cx + int(math.cos(a) * 26)
        ey = cy + int(math.sin(a) * 7)
        d.rectangle([ex - 1, ey - 6, ex + 1, ey + 6],
                    fill=(250, 204, 21))
        d.rectangle([ex - 6, ey - 1, ex + 6, ey + 1],
                    fill=(250, 204, 21))
        d.rectangle([ex - 1, ey - 1, ex + 1, ey + 1],
                    fill=(255, 255, 255))


def tontura_alex_darkness():
    """163: Alex TONTO (estrelas amarelas girando, aviso
    TONTURA!, barrinha amarela cheia no HUD) depois das
    garras do Darkness; HUD retrato A intocado."""
    img = cena_base()
    sombra(img, 245, "guigo"); sombra(img, 460, "alex")
    sprite(img, "alex", 1, "hit", 460, flip=True)
    sprite(img, "guigo", 1, "especial", 245)
    d = ImageDraw.Draw(img)
    estrelas_tontura(d, 488)
    hud(d, vida=(0.74, 0.38), nomes=("DARKNESS", "ALEX"),
        guarda=(100, 88), tontura=(0.35, 1.0),
        tonto=(False, True))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    d.text((320, 132), "TONTURA!",
           font=ImageFont.truetype(F, 30), fill=(250, 204, 21),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    d.rectangle([72, 154, 568, 180], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    d.text((320, 167),
           "ACERTO LIMPO ENCHE A BARRINHA AMARELA: TONTO 132F",
           font=ImageFont.truetype(F, 14), fill=(255, 255, 255),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "163-tontura-alex-darkness.png"))


def tontura_limiares_hud():
    """164: medidor no HUD (Piu 68/85, Batuta 59/118) e a
    tabela de limiares por lutador + ganho por golpe."""
    img = cena_base()
    sombra(img, 140, "piu"); sombra(img, 500, "rodolpho")
    sprite(img, "rodolpho", 1, "idle2", 500, flip=True)
    sprite(img, "piu", 1, "idle", 140)
    d = ImageDraw.Draw(img)
    hud(d, vida=(0.62, 0.71), nomes=("PIU", "BATUTA"),
        guarda=(92, 100), tontura=(68 / 85, 59 / 118))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X PUNHO SISMICO",
               piu_lado=0)
    painel_diagonal(d, 178, 128, 284, 226)
    d.text((320, 148), "LIMIARES DE TONTURA",
           font=ImageFont.truetype(F, 17), fill=(250, 204, 21),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    linhas = [("DARKNESS 100", "BATUTA 118"),
              ("NUSCAS 100", "PIU 85"),
              ("MUSHI 105", "ALEX 95"),
              ("ASSOMBRADO 105", "CHEFAO 135")]
    for i, (esq, dir_) in enumerate(linhas):
        y = 176 + i * 24
        d.text((252, y), esq, font=ImageFont.truetype(F, 14),
               fill=(255, 255, 255), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        d.text((388, y), dir_, font=ImageFont.truetype(F, 14),
               fill=(255, 255, 255), anchor="mm",
               stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 282), "CADA TONTURA NO ROUND: LIMIAR +25",
           font=ImageFont.truetype(F, 12), fill=(249, 150, 80),
           anchor="mm")
    d.text((320, 304), "SOCO +6  CHUTE +10  ESP. +13  ONDA +16",
           font=ImageFont.truetype(F, 11), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 326), "CONTRA-ATAQUE: GANHO X1,5 (TETO 24)",
           font=ImageFont.truetype(F, 12), fill=(216, 180, 254),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "164-tontura-limiares-hud.png"))


def tontura_mash_letterbox():
    """165: acordando da tontura com mash (cada aperto novo
    corta 4f, piso de resto 54f) em 720x720 letterbox."""
    img = cena_base()
    sombra(img, 230, "mushi"); sombra(img, 445, "piu")
    sprite(img, "piu", 1, "hit", 445, flip=True)
    sprite(img, "mushi", 1, "idle2", 230)
    d = ImageDraw.Draw(img)
    estrelas_tontura(d, 478)
    hud(d, vida=(0.81, 0.44), nomes=("MUSHI", "PIU"),
        guarda=(100, 76), tontura=(0.22, 1.0),
        tonto=(False, True))
    estilo_hud(d, "X AGARRAO JUDO", "X BEAT: 3O ACENDE",
               piu_lado=1)
    d.text((320, 132), "TONTURA!",
           font=ImageFont.truetype(F, 30), fill=(250, 204, 21),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    d.rectangle([62, 152, 578, 202], fill=(10, 6, 20),
                outline=(250, 204, 21), width=2)
    d.text((320, 166),
           "APERTE BOTOES E DIRECOES PRA ACORDAR ANTES",
           font=ImageFont.truetype(F, 15), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 188),
           "CADA APERTO NOVO CORTA 4F - SEM APERTAR: 132F",
           font=ImageFont.truetype(F, 13), fill=(250, 204, 21),
           anchor="mm")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "TONTURA 720X720 LETTERBOX: BARRINHA AMARELA LEGIVEL",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(OUT, "165-tontura-mash-letterbox-720.png"))


def renders_v131():
    tontura_alex_darkness()
    tontura_limiares_hud()
    tontura_mash_letterbox()


# ---------- v1.32.0: treino completo, renders 166-168 ----------

def placa_boneco(d, nome):
    """Espelho da placa BONECO sob a placa TREINO do HUD."""
    texto = f"BONECO: {nome}"
    fonte = ImageFont.truetype(F, 11)
    w = int(d.textlength(texto, font=fonte)) + 16
    d.rectangle([320 - w // 2, 56, 320 + w // 2, 72],
                fill=(8, 4, 16))
    d.text((320, 64), texto, font=fonte, fill=(200, 180, 230),
           anchor="mm")


def treino_menu_pausa():
    """166: pausa do Treino com o menu novo (boneco, energia,
    vida, caixas, posicao, reiniciar) sobre a luta."""
    img = cena_base()
    sombra(img, 220, "guigo"); sombra(img, 450, "alex")
    sprite(img, "alex", 1, "idle2", 450, flip=True)
    sprite(img, "guigo", 1, "idle", 220)
    d = ImageDraw.Draw(img)
    hud(d, vida=(1.0, 0.86), nomes=("DARKNESS", "ALEX"),
        timer="TREINO", energia=(1.0, 0.3))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    veu = Image.new("RGBA", img.size, (4, 2, 10, 185))
    img.alpha_composite(veu)
    d = ImageDraw.Draw(img)
    painel_diagonal(d, 18, 92, 604, 382)
    painel_diagonal(d, 220, 104, 200, 46, sel=True, vermelho=True)
    d.text((320, 127), "PAUSA", font=ImageFont.truetype(F, 26),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 164),
           "TREINO: CIMA/BAIXO ESCOLHE - ESQUERDA/DIREITA MUDA - A APLICA",
           font=ImageFont.truetype(F, 11), fill=(216, 180, 254),
           anchor="mm")
    linhas = [("BONECO", "DEFENDE TUDO"), ("ENERGIA", "CHEIA"),
              ("VIDA", "ENCHE"), ("CAIXAS", "DESLIGADAS"),
              ("POSICAO", "CANTO DIREITO"),
              ("REINICIAR LUTA", "APERTE A")]
    for i, (rot, val) in enumerate(linhas):
        y = 176 + i * 34
        sel = i == 0
        painel_diagonal(d, 70, y - 7, 500, 30, sel=sel,
                        vermelho=(i % 2 == 1))
        if sel:
            d.text((102, y + 8), ">", font=ImageFont.truetype(F, 17),
                   fill=(250, 204, 21), anchor="mm")
        d.text((122, y + 8), rot, font=ImageFont.truetype(F, 17),
               fill=(255, 255, 255), anchor="lm",
               stroke_width=2, stroke_fill=(8, 4, 16))
        d.text((548, y + 8), val, font=ImageFont.truetype(F, 17),
               fill=(250, 204, 21) if sel else (200, 180, 230),
               anchor="rm", stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 394),
           "START CONTINUA - SELECT VOLTA AO MENU - SELECT+START SAI",
           font=ImageFont.truetype(F, 11), fill=(255, 255, 255),
           anchor="mm")
    d.text((320, 410),
           "DEFENDE TUDO LE A ALTURA (AGARRAO FURA) - CPU USA A DIFICULDADE DAS OPCOES",
           font=ImageFont.truetype(F, 10), fill=(125, 211, 252),
           anchor="mm")
    d.text((320, 426),
           "Y LIGA/DESLIGA AS CAIXAS - BAIXO+Y MODO MAX - AJUSTES SALVOS NO CARTAO",
           font=ImageFont.truetype(F, 10), fill=(216, 180, 254),
           anchor="mm")
    d.text((320, 442),
           "A SOCO  B CHUTE  X ESTILO  Y PROVOCAR - 2X FRENTE CORRE, 2X TRAS ESQUIVA",
           font=ImageFont.truetype(F, 10), fill=(249, 150, 80),
           anchor="mm")
    d.text((320, 458),
           "VIDA NORMAL TRAVA EM 1: SEM K.O. NO TREINO, REINICIE QUANDO QUISER",
           font=ImageFont.truetype(F, 10), fill=(200, 180, 230),
           anchor="mm")
    img.convert("RGB").save(os.path.join(
        OUT, "166-treino-menu-pausa.png"))


def treino_defende_tudo():
    """167: boneco DEFENDE TUDO lendo a rasteira (postura
    baixa, so chip) - placa do boneco no HUD do Treino."""
    img = cena_base()
    sombra(img, 255, "guigo"); sombra(img, 445, "alex")
    sprite(img, "alex", 1, "agachar", 445, flip=True,
           flash=(110, 225, 255))
    sprite(img, "guigo", 1, "agachar2", 255)
    d = ImageDraw.Draw(img)
    impacto(d, 398, 392, direcao=1, cor=(110, 225, 255), forca=0)
    hud(d, vida=(1.0, 0.97), nomes=("DARKNESS", "ALEX"),
        timer="TREINO", guarda=(100, 88), energia=(1.0, 0.34))
    placa_boneco(d, "DEFENDE TUDO")
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    faixa(d, "DEFENDE TUDO LE A ALTURA: RASTEIRA VIRA CHIP",
          cor=(110, 225, 255))
    img.convert("RGB").save(os.path.join(
        OUT, "167-treino-defende-tudo-rasteira.png"))


def treino_pula_canto_letterbox():
    """168: boneco PULA encurralado no canto direito, Darkness
    pronto pro anti-aereo, em 720x720 letterbox."""
    img = cena_base()
    sombra(img, 400, "guigo"); sombra(img, 565, "piu", alt=130)
    sprite(img, "piu", 1, "pular", 565, flip=True, dy=-130)
    sprite(img, "guigo", 1, "idle2", 400)
    d = ImageDraw.Draw(img)
    hud(d, vida=(1.0, 0.92), nomes=("DARKNESS", "PIU"),
        timer="TREINO", energia=(1.0, 0.3))
    placa_boneco(d, "PULA")
    estilo_hud(d, "X,X,X GARRAS", "X BEAT: 3O ACENDE", piu_lado=1)
    faixa(d, "BONECO PULA NO CANTO: TREINE O ANTI-AEREO")
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "TREINO 720X720 LETTERBOX: MENU NA PAUSA, AJUSTES SALVOS",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(
        OUT, "168-treino-pula-canto-letterbox-720.png"))


def renders_v132():
    treino_menu_pausa()
    treino_defende_tudo()
    treino_pula_canto_letterbox()


# ---------- v1.33.0: golpe de desespero (super), renders 169-171 ----------

def aura_super(img, cx, sdm=False):
    """Espelho da aura do super: linguas atras do corpo (violeta/
    dourado; SDM vermelho), sem bola nem circulo, rosto livre."""
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    for k in range(7):
        off = -62 + k * 21
        alt = 150 + (k * 29 % 5) * 11 - (16 if k == 3 else 0)
        bx = cx + off
        cor_fora = (255, 40, 30, 120) if sdm else (147, 51, 234, 120)
        d.polygon([(bx - 15, FLOOR), (bx + (7 if off > 0 else -7),
                   FLOOR - alt), (bx + 15, FLOOR)], fill=cor_fora)
        d.polygon([(bx - 7, FLOOR), (bx + (4 if off > 0 else -4),
                   FLOOR - alt * 3 // 4), (bx + 7, FLOOR)],
                  fill=(250, 204, 21, 150))
    img.alpha_composite(camada)


def marca_super(d, energia, sdm=(False, False)):
    """Espelho da marca dos 70 na barra de energia + SUPER PRONTO
    piscando (vermelho se a vida baixa ja arma o SDM)."""
    for idx, x in enumerate((24, 356)):
        mx = x + 220 - 154 if idx else x + 154
        pronto = energia[idx] >= 0.70
        d.rectangle([mx, 445, mx + 2, 462],
                    fill=(250, 204, 21) if pronto else (120, 90, 21))
        if pronto:
            d.text((x if idx else x + 220, 470), "SUPER PRONTO",
                   font=ImageFont.truetype(F, 8),
                   fill=(255, 80, 60) if sdm[idx] else (250, 204, 21),
                   anchor="lm" if idx else "rm",
                   stroke_width=2, stroke_fill=(8, 4, 16))


def painel_super(d, nome, sdm=False):
    """Espelho do painel da congelada: nome do golpe + legenda."""
    painel_diagonal(d, 120, 330, 400, 64, sel=True, vermelho=sdm)
    d.text((320, 356), nome, font=ImageFont.truetype(F, 24),
           fill=(250, 204, 21), anchor="mm",
           stroke_width=3, stroke_fill=(8, 4, 16))
    d.text((320, 382), "GOLPE DE DESESPERO",
           font=ImageFont.truetype(F, 12), fill=(216, 180, 254),
           anchor="mm")


def super_congelada_darkness():
    """169: congelada cinematografica do super do Darkness
    (aura, faixas diagonais, painel com o nome, mundo parado)
    contra o Alex; energia ja gasta (70) e SUPER PRONTO do Alex."""
    img = cena_base()
    sombra(img, 250, "guigo"); sombra(img, 470, "alex")
    aura_super(img, 250)
    sprite(img, "alex", 1, "idle2", 470, flip=True)
    sprite(img, "guigo", 1, "especial2", 250)
    veu = Image.new("RGBA", img.size, (6, 2, 14, 110))
    img.alpha_composite(veu)
    d = ImageDraw.Draw(img)
    for i in range(7):
        d.line([-40 + i * 110, 480, 120 + i * 110, 0],
               fill=(168, 85, 247), width=3)
    garra(d, 330, FLOOR - 142, 1)
    hud(d, vida=(0.68, 0.55), nomes=("DARKNESS", "ALEX"),
        energia=(0.30, 0.82))
    estilo_hud(d, "X,X,X GARRAS", "X SOME PELAS COSTAS")
    marca_super(d, (0.30, 0.82))
    faixa(d, "SUPER: BAIXO, BAIXO-FRENTE, FRENTE X2 + X (70)")
    painel_super(d, "GARRAS DO ECLIPSE!")
    img.convert("RGB").save(os.path.join(
        OUT, "169-super-congelada-garras-eclipse.png"))


def super_onda_gigante_batuta():
    """170: ONDA SISMICA GIGANTE do super do Batuta (caixa
    92x84, lenta, chip pesado) batendo na defesa do Mushi."""
    img = cena_base()
    sombra(img, 185, "rodolpho"); sombra(img, 500, "mushi")
    aura_super(img, 185)
    sprite(img, "mushi", 1, "bloquear", 500, flip=True,
           flash=(110, 225, 255))
    sprite(img, "rodolpho", 1, "soco", 185)
    d = ImageDraw.Draw(img)
    # onda gigante: mesmos arcos da onda normal, escala 1,58
    x, y, esc = 392, FLOOR - 104, 1.58
    d.ellipse([x - 41, FLOOR + 2, x + 41, FLOOR + 11],
              fill=(2, 0, 8))
    for k, cor in enumerate([(220, 38, 38), (249, 115, 22),
                             (250, 204, 21)]):
        pts = [(x + esc * (-26 + k * 15 +
                           18 * math.sin(seg / 12 * math.pi)),
                y - 26 * esc + 52 * esc * seg / 12)
               for seg in range(13)]
        d.line(pts, fill=cor, width=8 - k, joint="curve")
    d.polygon([(x - 6, y - 11), (x + 35, y), (x - 6, y + 11)],
              fill=(255, 240, 200))
    d.polygon([(x + 3, y - 6), (x + 25, y), (x + 3, y + 6)],
              fill=(249, 115, 22))
    impacto(d, 448, FLOOR - 110, direcao=1,
            cor=(110, 225, 255), forca=1)
    hud(d, vida=(0.74, 0.61), nomes=("BATUTA", "MUSHI"),
        guarda=(100, 78), energia=(0.30, 0.75))
    estilo_hud(d, "X PUNHO SÍSMICO", "X AGARRAO JUDO")
    marca_super(d, (0.30, 0.75))
    faixa(d, "SUPER DO BATUTA: ONDA GIGANTE, DEFENDA OU PULE")
    d.text((320, 152), "ONDA SISMICA GIGANTE!",
           font=ImageFont.truetype(F, 26), fill=(250, 204, 21),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    img.convert("RGB").save(os.path.join(
        OUT, "170-super-onda-gigante-batuta.png"))


def super_sdm_piu_letterbox():
    """171: SDM do Piu (vida baixa, aura vermelha, +35% de dano)
    acertando o Nuscas, em 720x720 letterbox."""
    img = cena_base()
    sombra(img, 255, "piu"); sombra(img, 455, "nuscas")
    aura_super(img, 255, sdm=True)
    sprite(img, "nuscas", 1, "hit", 455, flip=True,
           flash=(255, 170, 80))
    sprite(img, "piu", 1, "soco", 255)
    d = ImageDraw.Draw(img)
    fx_estilo(d, 330, FLOOR - 138, 1, 3, forte=True)
    impacto(d, 398, FLOOR - 132, direcao=1,
            cor=(255, 170, 80), forca=2)
    hud(d, vida=(0.18, 0.42), nomes=("PIU", "NUSCAS"),
        energia=(0.30, 0.64))
    estilo_hud(d, "X BEAT: 3O ACENDE", "X GIRO 2 ACERTOS",
               piu_lado=0)
    marca_super(d, (0.30, 0.64), sdm=(True, False))
    faixa(d, "VIDA BAIXA: O SUPER VIRA SDM (+35% DE DANO)",
          cor=(255, 80, 60))
    d.text((320, 152), "SDM: BEAT FINAL DA TURMA!",
           font=ImageFont.truetype(F, 26), fill=(255, 120, 80),
           anchor="mm", stroke_width=3, stroke_fill=(8, 4, 16))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "SUPER 720X720 LETTERBOX: MARCA DOS 70 E SDM LEGIVEIS",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(OUT, "171-super-sdm-piu-letterbox-720.png"))


def renders_v133():
    super_congelada_darkness()
    super_onda_gigante_batuta()
    super_sdm_piu_letterbox()



# ---------- v1.34.0: animacao quadro a quadro 2, renders 172-174 ----------

def animacao_transicoes_134():
    """172: transicoes que eram degrau seco - levantar->guarda
    (4 tempos + assenta + guarda) e virar/agachar/guarda/freio,
    fantasma do inbetween atras (alfa 64/88), rosto limpo."""
    img = cena_base()
    fileiras = [
        ("LEVANTAR -> GUARDA (4 TEMPOS + ASSENTA)", [
            ("levantar", "JOELHO", None, {}),
            ("agachar2", "APOIO", "levantar", {}),
            ("agachar", "QUASE EM PE", "agachar2", {}),
            ("idle3", "GUARDA SOBE", "agachar", {}),
            ("idle2", "ASSENTA", "idle3", {}),
            ("bloquear", "GUARDA", "idle2", {}),
        ]),
        ("VIRAR / AGACHAR / GUARDA / FREIO", [
            ("andar2", "VIRAR", "idle", {"fantasma_flip": True}),
            ("agachar", "MEIO-AGACHO", "idle2", {}),
            ("agachar2", "FUNDO", "agachar", {}),
            ("bloquear2", "ENTRA GUARDA", "idle2", {}),
            ("agachar", "GUARDA BAIXA", "bloquear", {}),
            ("andar3", "FREIO", "correr3", {}),
        ]),
    ]
    for linha, (titulo, celulas) in enumerate(fileiras):
        base = 238 if linha == 0 else 428
        for i, (pose, rotulo, fantasma, kw) in enumerate(celulas):
            cx = 58 + i * 105
            _celula(img, cx, base, pose, altura=126,
                    fantasma=fantasma, alfa=64, **kw)
            d = ImageDraw.Draw(img)
            d.text((cx, base + 14), rotulo,
                   font=ImageFont.truetype(F, 10),
                   fill=(255, 255, 255), anchor="mm",
                   stroke_width=2, stroke_fill=(8, 4, 16))
        d = ImageDraw.Draw(img)
        larg = d.textlength(titulo, font=ImageFont.truetype(F, 13))
        d.rectangle([10, base - 150, 22 + larg, base - 128],
                    fill=(8, 4, 16, 235), outline=(168, 85, 247),
                    width=1)
        d.text((16, base - 146), titulo,
               font=ImageFont.truetype(F, 13),
               fill=(250, 204, 21))
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "TRANSICOES SEM DEGRAU SECO",
                 "render-espelho v1.34.0 (nao e captura): poses "
                 "existentes, fantasma atras")
    img.convert("RGB").save(os.path.join(
        OUT, "172-animacao-transicoes-levantar-virar.png"))


def animacao_soco_7_tempos_smear():
    """173: soco em 7 tempos (antecipacao em 3 degraus), snap
    seco no 1o frame ativo e smear atras do corpo depois dele
    (alfa 40, deslocado pra tras, nunca sobre o defensor)."""
    img = cena_base()
    tempos = [("idle2", "0-1 RECOLHE", None, {}),
              ("idle3", "2 DEGRAU", "idle2", {}),
              ("soco2", "3-4 PREPARO", "idle3", {}),
              ("soco", "5 ATIVO SNAP", None, {}),
              ("soco", "6-8 SMEAR", "soco",
               {"alfa": 40, "fantasma_dx": -12}),
              ("soco2", "9-10 VOLTA", "soco", {}),
              ("idle3", "11-13 DEGRAU", "soco2", {}),
              ("idle2", "14-18 ASSENTA", "idle3", {})]
    for i, (pose, rotulo, fantasma, kw) in enumerate(tempos):
        cx = 44 + i * 79
        _celula(img, cx, 356, pose, altura=168,
                fantasma=fantasma, alfa=kw.pop("alfa", 64), **kw)
        d = ImageDraw.Draw(img)
        cor_rot = (255, 90, 90) if "ATIVO" in rotulo else (255, 255, 255)
        d.text((cx, 376), rotulo, font=ImageFont.truetype(F, 9),
               fill=cor_rot, anchor="mm", stroke_width=2,
               stroke_fill=(8, 4, 16))
    d = ImageDraw.Draw(img)
    cx = 44 + 3 * 79  # hitbox so nos frames ativos 5-8
    d.rectangle([cx + 28, 356 - 126, cx + 86, 356 - 90],
                outline=(255, 60, 60), width=3)
    d.text((cx + 57, 356 - 80), "HITBOX",
           font=ImageFont.truetype(F, 9),
           fill=(255, 90, 90), anchor="mm",
           stroke_width=2, stroke_fill=(8, 4, 16))
    d.text((320, 416), "SNAP SECO NO IMPACTO, SMEAR ATRAS DEPOIS "
           "- TOTAL 19F DE SEMPRE",
           font=ImageFont.truetype(F, 14), fill=(250, 204, 21),
           anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    _tira_titulo(d, "SOCO: 7 TEMPOS (ANTES 6)",
                 "render-espelho v1.34.0 (nao e captura): "
                 "antecipacao em 3 degraus, smear seguro")
    img.convert("RGB").save(os.path.join(
        OUT, "173-animacao-soco-7-tempos-smear.png"))


def animacao_luta_letterbox_134():
    """174: luta com smear atras do soco e flash fraco no
    defensor (apagando no hitstop, rosto limpo) em 720x720
    letterbox adaptavel, HUD retrato A intacto."""
    img = cena_base125()
    sombra(img, 245, "guigo"); sombra(img, 405, "alex")
    sprite(img, "alex", 1, "bloquear", 405, flip=True)
    # flash fraco de verdade: tinge com alfa baixo por cima
    sprite(img, "alex", 1, "bloquear", 405, flip=True, alfa=70,
           flash=(110, 225, 255), reflexo=False)
    sprite(img, "guigo", 1, "soco", 233, alfa=40, reflexo=False)
    sprite(img, "guigo", 1, "soco", 245)
    d = ImageDraw.Draw(img)
    impacto(d, 352, 300, direcao=1, cor=(110, 220, 255), forca=0)
    hud(d, vida=(0.94, 0.82), nomes=("DARKNESS", "ALEX"))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672), "SMEAR ATRAS + FLASH FRACO, LETTERBOX 720X720",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(
        OUT, "174-animacao-smear-flash-letterbox-720.png"))


def renders_v134():
    animacao_transicoes_134()
    animacao_soco_7_tempos_smear()
    animacao_luta_letterbox_134()


# ---------- v1.35.0: subquadros novos, renders 175-177 ----------

def subquadros_idle_12_tempos():
    """175: idle do Darkness em 12 tempos (antes 8) com os
    subquadros NOVOS idle15/idle25 marcados em amarelo; rosto
    rigido, pes na mesma linha, fantasma atras."""
    img = cena_base()
    poses = ["idle", "idle15", "idle2", "idle25", "idle3", "idle25",
             "idle2", "idle15", "idle", "idle15", "idle2", "idle15"]
    holds = [8, 4, 6, 4, 8, 4, 6, 4, 8, 4, 6, 10]
    for i, (pose, hold) in enumerate(zip(poses, holds)):
        cx = 58 + (i % 6) * 105
        base = 238 if i < 6 else 428
        _celula(img, cx, base, pose, altura=126,
                fantasma=poses[i - 1], alfa=64)
        d = ImageDraw.Draw(img)
        novo = pose in ("idle15", "idle25")
        d.text((cx, base + 14),
               f"{i + 1} {pose.upper()} {hold}f" + (" NOVO" if novo else ""),
               font=ImageFont.truetype(F, 10),
               fill=(250, 204, 21) if novo else (255, 255, 255),
               anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "IDLE: 12 TEMPOS COM SUBQUADRO NOVO",
                 "render-espelho v1.35.0 (nao e captura): idle15/"
                 "idle25 desenhados por mascara, rosto limpo")
    img.convert("RGB").save(os.path.join(
        OUT, "175-subquadros-idle-12-tempos.png"))


def subquadros_andar_correr():
    """176: andar e correr com os subquadros novos entre contato,
    passagem e voo (16 tempos por passada; aqui os 8 da primeira
    metade de cada um, novos marcados)."""
    img = cena_base()
    fileiras = [
        ("ANDAR 16 TEMPOS/PASSADA 72PX",
         ["andar", "andar15", "andar2", "andar25",
          "andar3", "andar25", "andar2", "andar15"],
         ["CONTATO", "NOVO", "PASSAGEM", "NOVO",
          "VOO", "NOVO", "PASSAGEM", "NOVO"]),
        ("CORRER 16 TEMPOS/PASSADA 120PX",
         ["correr", "correr15", "correr2", "correr25",
          "correr3", "correr25", "correr2", "correr15"],
         ["CONTATO", "NOVO", "PASSAGEM", "NOVO",
          "VOO LONGO", "NOVO", "PASSAGEM", "NOVO"]),
    ]
    for linha, (titulo, poses, rotulos) in enumerate(fileiras):
        base = 238 if linha == 0 else 428
        for i, (pose, rotulo) in enumerate(zip(poses, rotulos)):
            cx = 44 + i * 79
            _celula(img, cx, base, pose, altura=118,
                    fantasma=poses[i - 1], alfa=64)
            d = ImageDraw.Draw(img)
            d.text((cx, base + 13), rotulo,
                   font=ImageFont.truetype(F, 9),
                   fill=(250, 204, 21) if rotulo == "NOVO"
                   else (255, 255, 255),
                   anchor="mm", stroke_width=2,
                   stroke_fill=(8, 4, 16))
        d = ImageDraw.Draw(img)
        larg = d.textlength(titulo, font=ImageFont.truetype(F, 13))
        d.rectangle([10, base - 150, 22 + larg, base - 128],
                    fill=(8, 4, 16, 235), outline=(168, 85, 247),
                    width=1)
        d.text((16, base - 146), titulo,
               font=ImageFont.truetype(F, 13), fill=(250, 204, 21))
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "ANDAR/CORRER: SUBQUADROS NOVOS",
                 "render-espelho v1.35.0 (nao e captura): fase pelo "
                 "deslocamento, pe sem deslizar")
    img.convert("RGB").save(os.path.join(
        OUT, "176-subquadros-andar-correr.png"))


def subquadros_luta_letterbox():
    """177: luta em 720x720 letterbox - Darkness respirando no
    idle15 novo contra o Assombrado no andar25 novo (silhueta,
    olhos vermelhos), HUD retrato A intacto, sem esticar."""
    img = cena_base125()
    sombra(img, 235, "guigo"); sombra(img, 420, "guigo")
    sprite(img, "guigo", 1, "idle15", 235)
    sprite(img, "guigo", 1, "andar25", 420, flip=True,
           escurecer=True)
    d = ImageDraw.Draw(img)
    # olhos vermelhos do Assombrado (fracao da pose andar25)
    d.rectangle([420 - 20, FLOOR - 196, 420 - 14, FLOOR - 192],
                fill=(255, 30, 30))
    d.rectangle([420 - 10, FLOOR - 196, 420 - 4, FLOOR - 192],
                fill=(255, 30, 30))
    hud(d, vida=(1.0, 1.0), nomes=("DARKNESS", "ASSOMBRADO"))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "SUBQUADRO NOVO NA LUTA, LETTERBOX 720X720 SEM ESTICAR",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(
        OUT, "177-subquadros-luta-letterbox-720.png"))


def renders_v135():
    subquadros_idle_12_tempos()
    subquadros_andar_correr()
    subquadros_luta_letterbox()


# ---------- v1.36.0: golpes/pulo, renders 178-180 ----------

def golpes_10_tempos():
    """178: soco e chute do Darkness em 10 tempos (antes 7) com
    os subquadros NOVOS 15 (recolhe) e 25 (avanca) marcados; o
    ATIVO e o sprite aprovado de sempre, hitbox so nele."""
    img = cena_base()
    fileiras = [
        ("SOCO/GARRA 10 TEMPOS - TOTAL 19F DE SEMPRE",
         ["idle2", "idle3", "soco15", "soco2", "soco", "soco25",
          "soco2", "soco15", "idle25", "idle2"],
         ["GUARDA", "RECOLHE", "15 NOVO", "PREPARO", "ATIVO",
          "25 NOVO", "PREPARO", "15", "IDLE25", "GUARDA"]),
        ("CHUTE 10 TEMPOS - TOTAL 30F DE SEMPRE",
         ["idle2", "idle3", "chute15", "chute2", "chute",
          "chute25", "chute2", "chute15", "idle25", "idle2"],
         ["GUARDA", "RECOLHE", "15 NOVO", "PREPARO", "ATIVO",
          "25 NOVO", "PREPARO", "15", "IDLE25", "GUARDA"]),
    ]
    for linha, (titulo, poses, rotulos) in enumerate(fileiras):
        base = 238 if linha == 0 else 428
        for i, (pose, rotulo) in enumerate(zip(poses, rotulos)):
            cx = 34 + i * 63
            _celula(img, cx, base, pose, altura=104,
                    fantasma=poses[i - 1] if rotulo != "ATIVO" else None,
                    alfa=64)
            d = ImageDraw.Draw(img)
            cor_rot = (255, 90, 90) if rotulo == "ATIVO" else \
                (250, 204, 21) if "NOVO" in rotulo else (255, 255, 255)
            d.text((cx, base + 13), rotulo,
                   font=ImageFont.truetype(F, 8), fill=cor_rot,
                   anchor="mm", stroke_width=2,
                   stroke_fill=(8, 4, 16))
        d = ImageDraw.Draw(img)
        larg = d.textlength(titulo, font=ImageFont.truetype(F, 13))
        d.rectangle([10, base - 150, 22 + larg, base - 128],
                    fill=(8, 4, 16, 235), outline=(168, 85, 247),
                    width=1)
        d.text((16, base - 146), titulo,
               font=ImageFont.truetype(F, 13), fill=(250, 204, 21))
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "GOLPES: 10 TEMPOS COM SUBQUADRO NOVO",
                 "render-espelho v1.36.0 (nao e captura): ativo "
                 "intacto, snap seco, rosto limpo")
    img.convert("RGB").save(os.path.join(
        OUT, "178-golpes-10-tempos-subquadros.png"))


def pulo_11_degraus():
    """179: pulo em 11 degraus por vy (antes 7) com pular15/25
    novos na subida/apice/descida e pouso em 7 tempos com
    agachar25; fisica e pes no chao de sempre."""
    img = cena_base()
    fileiras = [
        ("SUBIDA E APICE - PULAR15/PULAR25 NOVOS",
         ["pular", "pular15", "pular2", "pular25", "pular",
          "pular15"],
         ["IMPULSO", "15 NOVO", "ESTICA", "25 NOVO", "RECOLHE",
          "APICE 15"],
         [0, -22, -40, -54, -66, -72]),
        ("DESCIDA E POUSO 7 TEMPOS - AGACHAR25 NOVO",
         ["pular25", "pular2", "pular25", "pular", "pular15",
          "agachar2", "agachar25", "agachar15"],
         ["25 NOVO", "ESTICA", "25", "ENCOLHE", "15 NOVO",
          "POUSO", "25 NOVO", "ASSENTA"],
         [-66, -50, -34, -18, -6, 0, 0, 0]),
    ]
    for linha, (titulo, poses, rotulos, dys) in enumerate(fileiras):
        base = 238 if linha == 0 else 428
        n = len(poses)
        for i, (pose, rotulo, dy) in enumerate(
                zip(poses, rotulos, dys)):
            cx = int(44 + i * (552 / max(1, n - 1)))
            d = ImageDraw.Draw(img)
            d.line([cx - 30, base + 1, cx + 30, base + 1],
                   fill=(168, 85, 247), width=2)
            sprite(img, "guigo", 1, pose, cx, altura=104,
                   dy=base - FLOOR + dy, reflexo=False)
            d = ImageDraw.Draw(img)
            d.text((cx, base + 13), rotulo,
                   font=ImageFont.truetype(F, 8),
                   fill=(250, 204, 21) if "NOVO" in rotulo
                   else (255, 255, 255),
                   anchor="mm", stroke_width=2,
                   stroke_fill=(8, 4, 16))
        d = ImageDraw.Draw(img)
        larg = d.textlength(titulo, font=ImageFont.truetype(F, 13))
        d.rectangle([10, base - 150, 22 + larg, base - 128],
                    fill=(8, 4, 16, 235), outline=(168, 85, 247),
                    width=1)
        d.text((16, base - 146), titulo,
               font=ImageFont.truetype(F, 13), fill=(250, 204, 21))
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "PULO: 11 DEGRAUS + POUSO 7 TEMPOS",
                 "render-espelho v1.36.0 (nao e captura): subida, "
                 "apice, descida e pouso sem achatar")
    img.convert("RGB").save(os.path.join(
        OUT, "179-pulo-11-degraus-pouso.png"))


def golpes_luta_letterbox():
    """180: luta em 720x720 letterbox - Darkness no especial25
    novo (follow-through da garra, smear atras do corpo) contra
    o Alex defendendo no bloquear15, HUD retrato A intacto."""
    img = cena_base125()
    sombra(img, 245, "guigo"); sombra(img, 420, "alex")
    sprite(img, "alex", 1, "bloquear15", 420, flip=True)
    sprite(img, "guigo", 1, "especial", 233, alfa=40,
           reflexo=False)
    sprite(img, "guigo", 1, "especial25", 245)
    d = ImageDraw.Draw(img)
    impacto(d, 368, 300, direcao=1, cor=(110, 220, 255), forca=0)
    hud(d, vida=(0.96, 0.84), nomes=("DARKNESS", "ALEX"))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "ESPECIAL25 NOVO NA LUTA, LETTERBOX 720X720 SEM ESTICAR",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(
        OUT, "180-golpes-luta-letterbox-720.png"))


def renders_v136():
    golpes_10_tempos()
    pulo_11_degraus()
    golpes_luta_letterbox()


# ---------- v1.37.0: reacao/queda, renders 181-183 ----------

def _tira_reacao(img, base, titulo, poses, rotulos, altura=104):
    for i, (pose, rotulo) in enumerate(zip(poses, rotulos)):
        cx = 44 + i * 79
        _celula(img, cx, base, pose, altura=altura,
                fantasma=poses[i - 1] if i else None, alfa=56)
        d = ImageDraw.Draw(img)
        cor_rot = (250, 204, 21) if "NOVO" in rotulo else \
            (255, 255, 255)
        d.text((cx, base + 13), rotulo,
               font=ImageFont.truetype(F, 8), fill=cor_rot,
               anchor="mm", stroke_width=2, stroke_fill=(8, 4, 16))
    d = ImageDraw.Draw(img)
    larg = d.textlength(titulo, font=ImageFont.truetype(F, 13))
    d.rectangle([10, base - 150, 22 + larg, base - 128],
                fill=(8, 4, 16, 235), outline=(168, 85, 247),
                width=1)
    d.text((16, base - 146), titulo,
           font=ImageFont.truetype(F, 13), fill=(250, 204, 21))


def reacao_8_subtempos():
    """181: apanhar e bloquear em 8 subtempos do MESMO stun
    (antes 6), com hit15/25 e bloquear25 novos marcados."""
    img = cena_base()
    _tira_reacao(
        img, 238, "APANHAR 8 SUBTEMPOS - MESMO STUN DE SEMPRE",
        ["hit2", "hit15", "hit", "hit15", "hit2", "hit25",
         "idle25", "idle3"],
        ["IMPACTO", "15 NOVO", "DOBRA", "15", "VOLTA",
         "25 NOVO", "IDLE25", "GUARDA"])
    _tira_reacao(
        img, 428, "BLOQUEAR 8 SUBTEMPOS - MESMO BLOCKSTUN",
        ["bloquear", "bloquear25", "bloquear2", "bloquear25",
         "bloquear", "bloquear15", "bloquear2", "bloquear15"],
        ["ABSORVE", "25 NOVO", "FIRME", "25", "ABSORVE",
         "15", "FIRME", "GUARDA"])
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "APANHAR/BLOQUEAR: 8 SUBTEMPOS",
                 "render-espelho v1.37.0 (nao e captura): "
                 "stun igual, rosto limpo, sem borrao")
    img.convert("RGB").save(os.path.join(
        OUT, "181-reacao-8-subtempos-hit-bloquear.png"))


def cair_levantar_tempos():
    """182: cair no chao em 7 tempos (34f) emendando no
    levantar em 8 tempos (14f), com cair15/25 e
    levantar15/25 novos; rolamento alterna 4 poses."""
    img = cena_base()
    _tira_reacao(
        img, 238, "CAIR 7 TEMPOS + ROLAMENTO 4 POSES (34F/16F)",
        ["cair2", "cair15", "cair", "cair25", "cair2",
         "levantar15", "levantar", "cair25"],
        ["BATE", "15 NOVO", "DEITA", "25 NOVO", "SENTA",
         "15 NOVO", "APOIA", "ROLA 25"], altura=96)
    _tira_reacao(
        img, 428, "LEVANTAR 8 TEMPOS - MESMOS 14F DE SEMPRE",
        ["levantar", "levantar15", "levantar25", "agachar2",
         "agachar25", "agachar15", "agachar", "idle3"],
        ["JOELHO", "15 NOVO", "25 NOVO", "MEIO", "25",
         "15", "BAIXO", "GUARDA"], altura=96)
    d = ImageDraw.Draw(img)
    _tira_titulo(d, "CAIR E LEVANTAR QUADRO A QUADRO",
                 "render-espelho v1.37.0 (nao e captura): "
                 "knockdown igual, pes no chao")
    img.convert("RGB").save(os.path.join(
        OUT, "182-cair-rolar-levantar-tempos.png"))


def reacao_luta_letterbox():
    """183: luta em 720x720 letterbox - Darkness apanhando no
    hit25 novo (cabeca voltando) contra o Alex no bloquear25
    (absorvendo), HUD retrato A intacto, sem esticar."""
    img = cena_base125()
    sombra(img, 245, "guigo"); sombra(img, 420, "alex")
    sprite(img, "alex", 1, "bloquear25", 420, flip=True)
    sprite(img, "guigo", 1, "hit15", 233, alfa=48,
           reflexo=False)
    sprite(img, "guigo", 1, "hit25", 245)
    d = ImageDraw.Draw(img)
    impacto(d, 338, 300, direcao=1, cor=(255, 214, 80), forca=1)
    hud(d, vida=(0.82, 0.91), nomes=("DARKNESS", "ALEX"))
    quad = Image.new("RGB", (720, 720), (0, 0, 0))
    quad.paste(img.convert("RGB").resize((720, 540), Image.LANCZOS),
               (0, 90))
    dq = ImageDraw.Draw(quad)
    dq.text((360, 672),
            "HIT25/BLOQUEAR25 NOVOS, LETTERBOX 720X720 SEM ESTICAR",
            font=ImageFont.truetype(F, 16), fill=(250, 204, 21),
            anchor="mm")
    quad.save(os.path.join(
        OUT, "183-reacao-luta-letterbox-720.png"))


def renders_v137():
    reacao_8_subtempos()
    cair_levantar_tempos()
    reacao_luta_letterbox()


if __name__ == "__main__":
    import sys
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "antigos":
        menu(); selecao(); luta_impacto(); treino(); batuta_mushi()
    elif arg == "expressoes":
        renders_expressoes()
    elif arg == "1.3":
        menu_equipe(); equipe_luta(); usina_viva(); selecao_equipe()
        ko_proximo()
    elif arg == "1.4":
        renders_v140()
    elif arg == "1.5":
        renders_v150()
    elif arg == "1.6":
        renders_v160()
    elif arg == "1.6.1":
        renders_v161()
    elif arg == "1.6.2":
        renders_v162()
    elif arg == "1.6.3":
        renders_v163()
    elif arg == "1.6.4":
        renders_v164()
    elif arg == "1.7":
        renders_v170()
    elif arg == "1.7.1":
        renders_v171()
    elif arg == "1.7.2":
        renders_v172()
    elif arg == "1.20":
        renders_v120()
    elif arg == "1.20.1":
        renders_v1201()
    elif arg == "1.21":
        renders_v121()
    elif arg == "1.22":
        renders_v122()
    elif arg == "1.23":
        renders_v123()
    elif arg == "1.24":
        renders_v124()
    elif arg == "1.25":
        renders_v125()
    elif arg == "1.26":
        renders_v126()
    elif arg == "1.27":
        renders_v127()
    elif arg == "1.28":
        renders_v128()
    elif arg == "1.29":
        renders_v129()
    elif arg == "1.30":
        renders_v130()
    elif arg == "1.31":
        renders_v131()
    elif arg == "1.32":
        renders_v132()
    elif arg == "1.33":
        renders_v133()
    elif arg == "1.34":
        renders_v134()
    elif arg == "1.35":
        renders_v135()
    elif arg == "1.36":
        renders_v136()
    elif arg == "1.37":
        renders_v137()
    else:  # padrao: so os novos 181-183, sem sobrescrever os mostrados
        renders_v137()
    print("renders em", OUT)
