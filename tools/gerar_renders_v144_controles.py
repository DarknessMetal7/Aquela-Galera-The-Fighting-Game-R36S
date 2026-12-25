#!/usr/bin/env python3
"""Renders-espelho 202-204 (R36S v1.44.0, controles configuraveis).

Espelho da tela logica 640x480 com a geometria do codigo
(desenhaOpcoes/desenhaLuta pausa): OPCOES com CONTROLES,
pagina CONTROLES do pad remapeado e pausa/COMANDOS com os
botoes atuais em letterbox 720x720. Sprites reais, proporcao
do Darkness; nao e captura do R36S.
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.44.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)
LILAS, LARANJA = (216, 180, 254), (249, 150, 80)


def fonte(s):
    return ImageFont.truetype(F, s)


def fundo():
    im = Image.new('RGBA', (640, 480), (18, 12, 34, 255))
    d = ImageDraw.Draw(im)
    for y in range(480):
        t = y / 480
        d.line([(0, y), (640, y)],
               fill=(int(18 + 26 * t), int(12 + 8 * t),
                     int(34 + 24 * t), 255))
    return im, d


def painel(d, x, y, w, h, sel=False, vermelho=False):
    cor = (104, 26, 46, 255) if vermelho else (44, 26, 74, 255)
    if sel:
        cor = (140, 36, 58, 255) if vermelho else (80, 44, 122, 255)
    d.polygon([(x + 12, y), (x + w, y), (x + w - 12, y + h),
               (x, y + h)], fill=cor, outline=ROXO, width=2)


def texto_c(d, cx, y, s, txt, cor=BRANCO):
    d.text((cx + 1, y + 1), txt, font=fonte(s), fill=(8, 4, 16),
           anchor='ma')
    d.text((cx, y), txt, font=fonte(s), fill=cor, anchor='ma')


def setas(d, x, y, w, h):
    d.line([(x - 22, y + 6), (x - 8, y + h // 2), (x - 22, y + h - 6)],
           fill=AMARELO, width=4)
    d.line([(x + w + 22, y + 6), (x + w + 8, y + h // 2),
            (x + w + 22, y + h - 6)], fill=AMARELO, width=4)


def sprite(pers, pose, altura=216, espelhar=False):
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    ref = Image.open(SPR / 'guigo' / 'skin1' / f'{pose}.png')
    largura = max(1, int(ref.width * altura / ref.height))
    im = im.resize((largura, altura), Image.LANCZOS)
    return ImageOps.mirror(im) if espelhar else im


def render202():
    """OPCOES pagina 1: 6 itens, CONTROLES selecionado."""
    im, d = fundo()
    painel(d, 196, 24, 248, 52, sel=True, vermelho=True)
    texto_c(d, 320, 36, 26, 'OPCOES', AMARELO)
    itens = ['TEMPO DO ROUND: < 60 >', 'DIFICULDADE CPU: < NORMAL >',
             'MUSICA: < LIGADA >', 'EFEITOS: < LIGADOS >',
             'CONTROLES >', 'VOLTAR']
    for i, txt in enumerate(itens):
        y, sel = 96 + i * 46, i == 4
        x = 118 if sel else 130
        painel(d, x, y, 392, 38, sel=sel, vermelho=i % 2 == 1)
        texto_c(d, x + 196, y + 10, 16, txt)
        if sel:
            setas(d, x, y, 392, 38)
    texto_c(d, 320, 374, 11,
            'TEMPO VALE ARCADE, VS E EQUIPE - DIFICULDADE '
            'TAMBEM NO BONECO CPU', (200, 180, 230))
    texto_c(d, 320, 390, 11,
            'CONTROLES: REMAPEIA PAD E TECLADO, SALVO NO CARTAO',
            LILAS)
    painel(d, 170, 406, 300, 34)
    texto_c(d, 320, 414, 16, 'ESQ/DIR MUDA   B VOLTA')
    texto_c(d, 320, 452, 11, 'AJUSTES SALVOS - SELECT+START SAI',
            (200, 180, 230))
    im.convert('RGB').save(OUT / '202-opcoes-controles.png')


def render203():
    """CONTROLES do pad remapeado (SOCO no L, CD no B)."""
    im, d = fundo()
    painel(d, 176, 22, 288, 48, sel=True, vermelho=True)
    texto_c(d, 320, 33, 26, 'CONTROLES', AMARELO)
    texto_c(d, 320, 76, 11,
            'GAMEPAD - ESQ/DIR GIRA O BOTAO DA ACAO', LILAS)
    itens = ['DISPOSITIVO: < PAD >', 'SOCO: < L >', 'CHUTE: < A >',
             'ESPECIAL: < X >', 'PROVOCACAO: < Y >',
             'EMPURRAO CD: < B >', 'MODO MAX: < R >',
             'ANALOGICO: < SENSIVEL >', 'RESTAURAR PADRAO DO PAD',
             'VOLTAR']
    for i, txt in enumerate(itens):
        y, sel = 94 + i * 32, i == 1
        x = 88 if sel else 100
        painel(d, x, y, 440, 27, sel=sel, vermelho=i % 2 == 1)
        texto_c(d, x + 220, y + 5, 15, txt)
        if sel:
            setas(d, x, y, 440, 27)
    texto_c(d, 320, 418, 11,
            'L/R VALE OMBRO OU GATILHO DO MESMO LADO - '
            'L/R TROCA A ABA', (200, 180, 230))
    texto_c(d, 320, 436, 11,
            'GIRAR TROCA COM QUEM TINHA O BOTAO - NUNCA DUPLICA',
            LILAS)
    texto_c(d, 320, 456, 11,
            'MENUS SEMPRE A CONFIRMA / B VOLTA - SALVO NO CARTAO',
            LARANJA)
    im.convert('RGB').save(OUT / '203-controles-pad-remapeado.png')


def render204():
    """Pausa/COMANDOS com botoes atuais, letterbox 720x720."""
    im, d = fundo()
    d.rectangle([0, 404, 640, 480], fill=(42, 32, 60, 255))
    d.line([(0, 404), (640, 404)], fill=ROXO, width=3)
    for pers, pose, cx, esp in [('guigo', 'idle2', 190, False),
                                ('alex', 'idle', 450, True)]:
        sp = sprite(pers, pose, 216, esp)
        im.alpha_composite(sp, (cx - sp.width // 2, 404 - sp.height))
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 185))
    painel(d, 18, 92, 604, 382)
    painel(d, 220, 104, 200, 46, sel=True, vermelho=True)
    texto_c(d, 320, 114, 22, 'PAUSA', AMARELO)
    texto_c(d, 320, 160, 16, 'START CONTINUA (QUALQUER JOGADOR)')
    texto_c(d, 320, 184, 16, 'SELECT VOLTA AO MENU')
    linhas = [
        (212, 'PAD/TECLADO: L/Z SOCO A/X CHUTE X/C ESTILO '
              'Y/V PROVOCAR B/B CD R/N MAX', LILAS),
        (224, 'DARKNESS ESPECIAL X3 GARRAS (16 CADA): '
              '2A BAIXA, 3A DERRUBA', AMARELO),
        (236, 'BATUTA ESPECIAL PUNHO SISMICO: ONDA QUE '
              'DERRUBA', BRANCO),
        (248, 'NUSCAS ESPECIAL GIRO SAMAMBAIA: AVANCA '
              'GIRANDO, 2 ACERTOS', BRANCO),
        (260, 'PIU ESPECIAL SOCO NO BEAT: A CADA 3O ACENDE '
              'E DERRUBA', BRANCO),
        (272, 'MUSHI ESPECIAL AGARRAO DE JUDO: DE PERTO, '
              'NAO DEFENDE!', LARANJA),
        (284, 'ALEX ESPECIAL SOME E ATACA PELAS COSTAS', BRANCO),
        (296, 'BAIXO+SOCO/RASTEIRA: DEFENDA BAIXO+TRAS', LILAS),
        (308, 'CHUTE EM PE/NO AR ALTO: DEFENDA EM PE - '
              '2X FRENTE CORRE', LILAS),
        (330, 'CONTRA-ATAQUE: ACERTE QUEM ESTA PREPARANDO '
              'O GOLPE = +20% DE DANO', AMARELO),
        (320, '2X TRAS ESQUIVA  SELECT+START SAI', LARANJA),
        (339, 'DEFESA PERFEITA: DEFENDA ATE 3F ANTES = SEM '
              'CHIP, TRAVA METADE', (125, 211, 252)),
        (348, 'ATAQUE CRUZADO: PULO POR CIMA BATE DO OUTRO '
              'LADO', AMARELO),
        (357, 'ESCAPE DE AGARRAO: APERTE SOCO DEFENDENDO/'
              'NO BLOCKSTUN E ESCAPA', (74, 222, 128)),
        (366, 'ROLAMENTO: DERRUBADO, APERTE CHUTE CAIDO PRA '
              'ROLAR PRA LONGE', (251, 191, 36)),
        (375, 'REVERSAL: DERRUBADO, APERTE ESPECIAL CAIDO/'
              'LEVANTANDO', (255, 120, 60)),
        (384, 'CANCELA DEFESA: NO BLOCKSTUN, APERTE '
              'ESPECIAL (30) PRA EMPURRAR', (96, 200, 250)),
        (393, 'RECUPERACAO AEREA: LANCADO NO AR, APERTE '
              'CHUTE CAINDO (1X POR VOO)', (125, 211, 252)),
        (402, 'PUNICAO: ACERTE QUEM ESTA NA RECUPERACAO DO '
              'GOLPE = PUNIU! +10%', LARANJA),
        (411, 'QUEBRA DE GUARDA: DEFENDER DRENA A BARRA; '
              'ZEROU = TONTO 69F', (255, 60, 60)),
        (420, 'MODO MAX: BAIXO+PROVOCACAO OU ATALHO R/N '
              '(50) = +15% POR 8S', AMARELO),
        (429, 'EMPURRAO CD: SOCO+CHUTE JUNTOS OU ATALHO '
              'B/B NO CHAO = VOA LONGE', LARANJA),
        (438, 'TONTURA: ACERTO LIMPO ENCHE A BARRINHA '
              'AMARELA; CHEIA = TONTO', AMARELO),
        (447, 'SUPER: BAIXO,BAIXO-FRENTE,FRENTE X2 + '
              'ESPECIAL (70 ENERGIA)', AMARELO),
        (456, 'VIDA BAIXA (25%) O SUPER VIRA SDM +35% DE '
              'DANO', (255, 120, 60)),
    ]
    for y, txt, cor in linhas:
        texto_c(d, 320, y, 11, txt, cor)
    # letterbox 720x720: 640x480 -> 720x540 centrado, sem esticar
    tela = im.convert('RGB').resize((720, 540), Image.LANCZOS)
    quadro = Image.new('RGB', (720, 720), (0, 0, 0))
    quadro.paste(tela, (0, 90))
    quadro.save(OUT / '204-comandos-botoes-atuais-letterbox-720.png')


if __name__ == '__main__':
    render202()
    render203()
    render204()
    print('renders 202-204 gerados (espelho, nao captura)')
