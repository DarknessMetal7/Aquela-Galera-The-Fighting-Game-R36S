#!/usr/bin/env python3
"""Renders-espelho 199-201 (R36S v1.43.0, replay da ultima luta).

Espelho da tela logica 640x480: menu de 9 itens com REPLAY,
replay assistindo com faixa de progresso e replay pausado em
letterbox 720x720. Sprites reais, proporcao do Darkness;
nao e captura do R36S.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.43.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
VERMELHO = (220, 60, 80)


def fonte(s):
    return ImageFont.truetype(F, s)


def fundo():
    im = Image.new('RGBA', (640, 480), (18, 12, 34, 255))
    d = ImageDraw.Draw(im)
    for y in range(480):
        t = y / 480
        d.line([(0, y), (640, y)],
               fill=(int(18 + 30 * t), int(12 + 8 * t),
                     int(34 + 26 * t), 255))
    d.rectangle([0, 404, 640, 480], fill=(42, 32, 60, 255))
    d.line([(0, 404), (640, 404)], fill=ROXO, width=3)
    return im, d


def sprite(pers, pose, altura=216, espelhar=False):
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    # largura exibida = proporcao do Darkness (larguraPose)
    ref = Image.open(SPR / 'guigo' / 'skin1' / f'{pose}.png')
    largura = max(1, int(ref.width * altura / ref.height))
    im = im.resize((largura, altura), Image.LANCZOS)
    return ImageOps.mirror(im) if espelhar else im


def colar(im, sp, cx, chao=404):
    im.alpha_composite(sp, (int(cx - sp.width / 2), chao - sp.height))


def painel(d, x, y, w, h, sel=False, vermelho=False):
    cor = (120, 30, 50, 255) if vermelho else (52, 32, 84, 255)
    if sel:
        cor = (150, 40, 60, 255) if vermelho else (84, 48, 128, 255)
    d.polygon([(x + 14, y), (x + w, y), (x + w - 14, y + h),
               (x, y + h)], fill=cor, outline=ROXO, width=2)


def texto_c(d, cx, y, s, txt, cor=BRANCO):
    d.text((cx, y), txt, font=fonte(s), fill=cor, anchor='ma')


def barra_vida(d, x, y, w, frac, espelho=False):
    d.rectangle([x, y, x + w, y + 16], fill=(30, 18, 48, 255),
                outline=AMARELO, width=2)
    fw = int((w - 4) * frac)
    x0 = x + w - 2 - fw if espelho else x + 2
    d.rectangle([x0, y + 2, x0 + fw, y + 14], fill=(74, 222, 128, 255))


def faixa_replay(d, prog, tempo, vel, estado=''):
    painel(d, 40, 428, 560, 48, sel=True, vermelho=True)
    d.text((56, 433), 'REPLAY: DARKNESS X ALEX', font=fonte(11),
           fill=BRANCO)
    rot = f'{tempo}  {vel}{estado}'
    d.text((584, 433), rot, font=fonte(11), fill=AMARELO, anchor='ra')
    d.rectangle([56, 448, 584, 456], fill=(30, 18, 48, 255))
    d.rectangle([56, 448, 56 + int(528 * prog), 456], fill=ROXO)
    d.rectangle([56, 448, 584, 456], outline=AMARELO, width=1)
    texto_c(d, 320, 461, 10,
            'START/A PAUSA  CIMA/BAIXO VELOCIDADE  ESQ/DIR PULA 5S  '
            'Y RECOMEÇA  B MENU', (255, 220, 160))


def cena_luta(pose0, pose1, hp0, hp1):
    im, d = fundo()
    colar(im, sprite('alex', pose1, 216, espelhar=True), 450)
    colar(im, sprite('guigo', pose0, 216), 195)
    barra_vida(d, 24, 24, 250, hp0)
    barra_vida(d, 366, 24, 250, hp1, espelho=True)
    d.text((24, 46), 'DARKNESS', font=fonte(13), fill=BRANCO)
    d.text((616, 46), 'ALEX', font=fonte(13), fill=BRANCO, anchor='ra')
    texto_c(d, 320, 20, 22, '47', AMARELO)
    return im, d


def salvar(im, nome, escala=2):
    if escala != 1:
        im = im.resize((im.width * escala, im.height * escala),
                       Image.NEAREST)
    im.convert('RGB').save(OUT / nome)
    print(nome, im.size)


# 199: menu de 9 itens, REPLAY selecionado
im, d = fundo()
texto_c(d, 320, 26, 34, 'AQUELA GALERA', AMARELO)
texto_c(d, 320, 68, 13, 'THE FIGHTING GAME', (200, 180, 230))
colar(im, sprite('guigo', 'idle2', 150), 92, 430)
colar(im, sprite('alex', 'idle2', 150, espelhar=True), 548, 430)
itens = ['ARCADE', 'VS CPU', 'VS 2 JOGADORES', 'EQUIPE 3V3',
         'TREINO', 'PLACAR', 'REPLAY', 'OPÇÕES', 'CRÉDITOS']
for i, nome in enumerate(itens):
    y = 178 + i * 27
    sel = i == 6
    x = 178 if sel else 190
    painel(d, x, y, 268, 24, sel=sel, vermelho=i % 2 == 1)
    texto_c(d, x + 134, y + 4, 13, nome)
    if sel:
        d.polygon([(x - 24, y + 4), (x - 8, y + 12), (x - 24, y + 20)],
                  fill=AMARELO)
        d.polygon([(x + 292, y + 4), (x + 276, y + 12),
                   (x + 292, y + 20)], fill=AMARELO)
painel(d, 84, 446, 472, 26)
texto_c(d, 320, 452, 11,
        'A CONFIRMA  Y MÚSICA LIGADA  SELECT+START SAI  V1.43.0',
        (200, 180, 230))
salvar(im, '199-menu-replay-9-itens.png')

# 200: assistindo o replay (golpe no meio, progresso andando)
im, d = cena_luta('soco', 'bloquear', 0.82, 0.55)
faixa_replay(d, 0.46, '0:25 / 0:54', '1X')
salvar(im, '200-replay-assistindo-progresso.png')

# 201: pausado em 0,25x, letterbox 720x720 sem esticar
im, d = cena_luta('especial', 'cair2', 0.64, 0.18)
faixa_replay(d, 0.78, '0:42 / 0:54', '0,25X', '  PAUSADO')
tela = Image.new('RGBA', (720, 720), (4, 2, 10, 255))
tela.alpha_composite(im.resize((720, 540), Image.NEAREST), (0, 90))
salvar(tela, '201-replay-pausado-letterbox-720.png', escala=1)
