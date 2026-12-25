#!/usr/bin/env python3
"""Renders-espelho 454-456 (R36S v2.28.0 SOMBRA BLOQUEADA).

454: selecao do Arcade bloqueada (cartao SOMBRA - CHEFAO
FINAL - BLOQUEADA ATE ZERAR, aviso do Y, rodape).
455: fim da luta final com SOMBRA DESBLOQUEADA + contador.
456: selecao liberada em letterbox 720x720 sem esticar
(Y SOMBRA no rodape, ZERADAS: 1, sombra do Darkness).
Sprites reais aprovados tingidos igual ao jogo (36,30,58)
com olhos vermelhos; espelho, nao captura do R36S.
Guardados, nao mostrar (regra 3 imagens/3h).
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "2.28.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
VERDE, VERMELHO = (74, 222, 128), (255, 80, 60)
PERS = ['guigo', 'rodolpho', 'nuscas', 'piu', 'mushi', 'alex']
NOMES = ['DARKNESS', 'BATUTA', 'NUSCAS', 'PIU', 'MUSHI', 'ALEX']


def fonte(s):
    return ImageFont.truetype(F, s)


def fundo():
    im = Image.new('RGBA', (640, 480), (16, 10, 30, 255))
    d = ImageDraw.Draw(im)
    for y in range(480):
        t = y / 480
        d.line([(0, y), (640, y)],
               fill=(int(16 + 22 * t), int(10 + 6 * t),
                     int(30 + 26 * t), 255))
    d.rectangle([0, 392, 640, 480], fill=(26, 16, 44, 255))
    d.line([(0, 392), (640, 392)], fill=ROXO, width=3)
    d.rectangle([0, 0, 640, 3], fill=AMARELO)
    d.rectangle([0, 477, 640, 480], fill=AMARELO)
    return im, d


def tinge(im):
    r, g, b, a = im.split()
    return Image.merge('RGBA', (r.point(lambda v: v * 36 // 255),
                                g.point(lambda v: v * 30 // 255),
                                b.point(lambda v: v * 58 // 255), a))


def poe(im, pers, pose, cx, chao, altura=220, espelhar=False,
        sombra=False):
    sp = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    ref = Image.open(SPR / 'guigo' / 'skin1' / f'{pose}.png').convert('RGBA')
    w = max(1, round(ref.width * altura / ref.height))
    sp = sp.resize((w, altura), Image.LANCZOS)
    if espelhar:
        sp = ImageOps.mirror(sp)
    if sombra:
        sp = tinge(sp)
    x, y = cx - sp.width // 2, chao - altura
    im.alpha_composite(sp, (x, y))
    if sombra:
        d = ImageDraw.Draw(im)
        ex = x + sp.width * (38 if espelhar else 62) // 100
        ey = y + altura * 12 // 100
        d.rectangle([ex - 9, ey, ex - 4, ey + 4], fill=(255, 30, 30, 255))
        d.rectangle([ex + 4, ey, ex + 9, ey + 4], fill=(255, 30, 30, 255))


def painel(d, x, y, w, h, sel=False):
    d.rectangle([x, y, x + w, y + h],
                fill=(70, 30, 110, 242) if sel else (30, 16, 58, 242),
                outline=AMARELO if sel else ROXO, width=2)


def cartao(d, x, nome, estilo):
    painel(d, x, 286, 252, 52)
    d.text((x + 126, 294), nome, font=fonte(17), fill=BRANCO, anchor='ma')
    d.text((x + 126, 320), estilo, font=fonte(11),
           fill=(216, 180, 254), anchor='ma')


def grade(im, d, sel, sombra_sel):
    for i in range(7):
        x = 24 + i * 86
        painel(d, x, 388, 80, 64, sel=(i == sel))
        if i == 6:
            d.text((x + 40, 396), '?', font=fonte(30), fill=AMARELO,
                   anchor='ma')
            d.text((x + 40, 440), 'SORTEIO', font=fonte(10),
                   fill=BRANCO, anchor='ma')
        else:
            poe(im, PERS[i], 'idle', x + 40, 438, 50,
                sombra=(i == sel and sombra_sel))
            d.text((x + 40, 442),
                   'SOMBRA' if i == sel and sombra_sel else NOMES[i],
                   font=fonte(10), fill=BRANCO, anchor='ma')


def selecao(bloqueada):
    im, d = fundo()
    painel(d, 150, 8, 340, 42, sel=True)
    d.text((320, 16), 'ESCOLHA SEU LUTADOR', font=fonte(24),
           fill=AMARELO, anchor='ma')
    poe(im, 'guigo', 'idle', 158, 278, 220, sombra=not bloqueada)
    poe(im, 'guigo', 'idle2', 482, 278, 220, espelhar=True, sombra=True)
    if bloqueada:
        cartao(d, 24, 'DARKNESS OF THE MOON', 'GARRAS DAS TREVAS')
        cartao(d, 364, 'SOMBRA', 'CHEFAO FINAL - BLOQUEADA ATE ZERAR')
    else:
        cartao(d, 24, 'SOMBRA', 'SOMBRA DE DARKNESS - MESMOS GOLPES')
        cartao(d, 364, 'SOMBRA', 'CHEFAO FINAL DA ESCADA')
    d.text((320, 150), 'VS', font=fonte(34), fill=BRANCO, anchor='ma')
    painel(d, 60, 334, 520, 50)
    if bloqueada:
        d.text((320, 342), 'ESCADA: DARKNESS PENULTIMO, SOMBRA NO FIM',
               font=fonte(12), fill=AMARELO, anchor='ma')
        d.text((320, 362), 'SOMBRA BLOQUEADA: ZERE O ARCADE PRA LIBERAR',
               font=fonte(12), fill=VERMELHO, anchor='ma')
    else:
        d.text((320, 342), 'SOMBRA JOGAVEL: MESMOS GOLPES, SEM BONUS',
               font=fonte(12), fill=VERMELHO, anchor='ma')
        d.text((320, 362), 'DE CHEFAO - SUPER (70 ENERGIA)',
               font=fonte(12), fill=(255, 150, 80), anchor='ma')
    grade(im, d, 0, not bloqueada)
    rodape = ('ESQ/DIR ESCOLHE  A CONFIRMA  B VOLTA  -  SOMBRA BLOQUEADA'
              if bloqueada else
              'ESQ/DIR ESCOLHE  Y SOMBRA  A CONFIRMA  B VOLTA  -  ZERADAS: 1')
    d.text((320, 460), rodape, font=fonte(12), fill=BRANCO, anchor='ma')
    if bloqueada:  # aviso do Y apertado
        painel(d, 110, 296, 420, 44, sel=True)
        d.text((320, 302), 'SOMBRA BLOQUEADA!', font=fonte(17),
               fill=VERMELHO, anchor='ma')
        d.text((320, 324), 'ZERE O ARCADE PRA LIBERAR A SOMBRA JOGAVEL',
               font=fonte(11), fill=BRANCO, anchor='ma')
    return im


def salva(im, nome):
    im.convert('RGB').save(OUT / nome)
    print(nome, im.size)


salva(selecao(True), '454-sombra-bloqueada-selecao-arcade.png')

# 455 fim da luta final: desbloqueio + contador
im, d = fundo()
poe(im, 'guigo', 'vitoria2', 110, 408, 272)
poe(im, 'guigo', 'cair2', 530, 408, 220, espelhar=True, sombra=True)
painel(d, 216, 88, 400, 312)
d.text((416, 104), 'DARKNESS VENCEU!', font=fonte(24), fill=AMARELO,
       anchor='ma')
d.text((416, 140), 'DARKNESS OF THE MOON', font=fonte(15),
       fill=(216, 180, 254), anchor='ma')
d.text((416, 180), 'ETAPA 7 DE 7 - FINAL', font=fonte(12),
       fill=(249, 150, 80), anchor='ma')
d.text((416, 202), 'PONTOS 128450', font=fonte(17), fill=AMARELO,
       anchor='ma')
d.text((416, 230), 'BONUS DA ETAPA +15000', font=fonte(12), fill=VERDE,
       anchor='ma')
d.text((416, 252), 'SOMBRA DESBLOQUEADA! Y NA SELECAO', font=fonte(13),
       fill=VERDE, anchor='ma')
painel(d, 268, 266, 296, 40, sel=True)
d.text((416, 276), 'A APERTA: FINAL', font=fonte(16), fill=BRANCO,
       anchor='ma')
painel(d, 268, 318, 296, 40)
d.text((416, 328), 'B APERTA: MENU', font=fonte(16), fill=BRANCO,
       anchor='ma')
salva(im, '455-sombra-desbloqueada-final-arcade.png')

# 456 liberada, letterbox 720x720 sem esticar
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(selecao(False).convert('RGB').resize((720, 540),
                                                 Image.LANCZOS), (0, 90))
salva(tela, '456-sombra-liberada-selecao-letterbox-720.png')
print('renders 454-456 ok')
