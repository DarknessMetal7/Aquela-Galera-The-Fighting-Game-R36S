#!/usr/bin/env python3
"""Renders-espelho 196-198 (R36S v1.42.0, quadro a quadro 9).

Espelho dos sprites reais nas sequencias novas de transicoes
curtas (guarda/virar/pouso), rolamento, recuperacao aerea,
ativacao do MAX e chamada do super; nao e captura do R36S.
Largura exibida = proporcao do Darkness (larguraPose do motor).
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = BASE / 'renders'
assert '#define VERSAO "1.42.0"' in (BASE / 'src/main.c').read_text()
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F2 = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ROXO, BRANCO, AMARELO = (168, 85, 247), (245, 240, 255), (250, 204, 21)

# pose: (altura exibida POSE_ALT, canvas Darkness W, H)
GEO = {
 'idle2': (216, 200, 440), 'idle3': (216, 199, 440),
 'idle15': (216, 201, 440), 'idle25': (216, 199, 440),
 'andar': (212, 234, 422), 'andar2': (212, 289, 440),
 'andar15': (212, 234, 422), 'andar25': (212, 289, 440),
 'agachar': (132, 170, 204), 'agachar2': (142, 327, 360),
 'agachar15': (132, 170, 204), 'agachar25': (142, 327, 360),
 'bloquear': (200, 171, 244), 'bloquear2': (210, 274, 440),
 'bloquear15': (200, 171, 244), 'bloquear25': (200, 171, 244),
 'cair': (46, 281, 78), 'cair2': (154, 320, 300),
 'cair15': (154, 320, 300), 'cair25': (154, 320, 300),
 'levantar': (120, 181, 171), 'levantar15': (120, 181, 171),
 'pular2': (194, 287, 380), 'pular15': (180, 207, 307),
 'pular25': (194, 287, 380),
 'taunt15': (208, 143, 247), 'taunt25': (214, 304, 440),
 'especial': (208, 370, 418), 'especial2': (214, 376, 440),
 'especial15': (214, 376, 440),
 'soco': (202, 325, 381), 'soco2': (214, 350, 440),
 'soco15': (214, 350, 440),
}


def fonte(s, negrito=True):
    return ImageFont.truetype(F if negrito else F2, s)


def base(titulo, sub, w=1280, h=720):
    im = Image.new('RGBA', (w, h), (22, 16, 36, 255))
    d = ImageDraw.Draw(im)
    chao = h - 110
    d.rectangle([0, chao, w, h], fill=(38, 30, 54, 255))
    d.line([(0, chao), (w, chao)], fill=ROXO, width=3)
    d.text((40, 26), titulo, font=fonte(32 if w > 900 else 25),
           fill=BRANCO)
    d.text((40, 70), sub, font=fonte(19 if w > 900 else 16, False),
           fill=(200, 190, 230))
    d.text((40, h - 44), 'ESPELHO (não é captura do R36S)',
           font=fonte(19), fill=AMARELO)
    return im, d, chao


def sprite(pers, pose, esc=1.0, espelhar=False):
    alt, dw, dh = GEO[pose]
    altura = int(alt * esc)
    largura = max(1, int(dw * altura / dh))
    im = Image.open(SPR / pers / 'skin1' / f'{pose}.png').convert('RGBA')
    im = im.resize((largura, altura), Image.LANCZOS)
    return ImageOps.mirror(im) if espelhar else im


def colar(im, sp, cx, chao):
    im.alpha_composite(sp, (int(cx - sp.width / 2), chao - sp.height))


def fileira(im, d, seq, ychao, rotulo, pers='guigo', esc=0.82,
            espelhar=False, w=1280):
    passo = (w - 80) // max(1, len(seq))
    margem = (w - passo * (len(seq) - 1)) // 2
    for i, (pose, ticks) in enumerate(seq):
        cx = margem + i * passo
        colar(im, sprite(pers, pose, esc, espelhar), cx, ychao)
        curto = (pose.replace('bloquear', 'bloq')
                     .replace('agachar', 'agach')
                     .replace('levantar', 'lev')
                     .replace('especial', 'esp')
                     .replace('idle', 'idl'))
        d.text((cx, ychao + 5), f'{curto} {ticks}f' if ticks else f'{curto} ativo',
               font=fonte(13), fill=BRANCO, anchor='ma')
    d.text((40, ychao - int(225 * esc)), rotulo,
           font=fonte(19), fill=AMARELO)


# 196: transicoes curtas guarda/virar/pouso
im, d, chao = base('TRANSIÇÕES CURTAS — guarda · virar · pouso (v1.42.0)',
                   'Sem sprite novo · mesmos 6f/9f/11f · só pose, '
                   'comando passa por cima', h=1080)
GUARDA_E = [('idle25', 1), ('bloquear15', 1), ('bloquear25', 2),
            ('bloquear2', 2)]
GUARDA_S = [('bloquear25', 1), ('bloquear15', 2), ('idle25', 2),
            ('idle2', 1)]
VIRAR = [('andar2', 1), ('andar25', 2), ('andar', 1), ('andar15', 2),
         ('idle3', 1), ('idle25', 1), ('idle2', 1)]
POUSO = [('agachar2', 2), ('agachar25', 1), ('agachar15', 1),
         ('agachar', 2), ('agachar15', 1), ('idle3', 1),
         ('idle25', 1), ('idle15', 1), ('idle2', 1)]
assert sum(t for _, t in GUARDA_E) == 6
assert sum(t for _, t in GUARDA_S) == 6
assert sum(t for _, t in VIRAR) == 9
assert sum(t for _, t in POUSO) == 11
fileira(im, d, GUARDA_E, 330, 'GUARDA ENTRADA 4 tempos/6f (Darkness)')
fileira(im, d, GUARDA_S, 545, 'GUARDA SAÍDA 4 tempos/6f', pers='alex',
        espelhar=True)
fileira(im, d, VIRAR, 760, 'VIRAR 7 tempos/9f (fantasma 7 degraus)',
        pers='mushi')
fileira(im, d, POUSO, 1000, 'POUSO 9 tempos/11f', pers='piu', esc=0.62)
im.convert('RGB').save(OUT / '196-transicoes-guarda-virar-pouso.png')

# 197: rolamento + recuperacao aerea + MAX
im, d, chao = base('ROLAMENTO · REC. AÉREA · MODO MAX (v1.42.0)',
                   'Clips próprios sem sprite novo · 16f/18f/18f visuais, '
                   'timing de jogo intacto', h=980)
ROLA = [(p, 2) for p in ('cair2', 'cair15', 'cair', 'cair25',
                         'cair2', 'cair15', 'levantar15', 'levantar')]
REC = [(p, 3) for p in ('cair2', 'cair15', 'cair25',
                        'pular15', 'pular25', 'pular2')]
MAXC = [('agachar15', 2), ('agachar25', 2), ('idle15', 2),
        ('idle3', 3), ('taunt15', 3), ('taunt25', 2),
        ('idle25', 2), ('idle2', 2)]
assert sum(t for _, t in ROLA) == 16
assert sum(t for _, t in REC) == 18
assert sum(t for _, t in MAXC) == 18
fileira(im, d, ROLA, 330, 'ROLAMENTO 8 tempos/16f → levantar',
        pers='rodolpho')
fileira(im, d, REC, 600, 'RECUPERAÇÃO AÉREA cambalhota 6 tempos/18f',
        pers='nuscas', esc=0.78)
fileira(im, d, MAXC, 900, 'ATIVAÇÃO MAX 8 tempos/18f (sem trava)',
        pers='guigo', esc=0.78)
im.convert('RGB').save(OUT / '197-rolamento-rec-aerea-max.png')

# 198: chamada do super na congelada, letterbox 720x720
im, d, chao = base('SUPER — chamada na congelada · 720×720',
                   '30f: recolhe → prepara → startup → ativo seco (snap 0)',
                   w=720, h=720)
CHAMADA = [('idle2', 8), ('idle3', 8), ('especial15', 8),
           ('especial2', 6), ('especial15', 6), ('especial2', 6),
           ('especial', 0)]
assert sum(t for _, t in CHAMADA[:4]) == 30
fileira(im, d, CHAMADA, 360, 'DARKNESS: GARRAS DO ECLIPSE',
        pers='guigo', esc=0.66, w=720)
CHAMADA_M = [('idle2', 8), ('idle3', 8), ('bloquear15', 8),
             ('bloquear2', 6), ('bloquear15', 5), ('bloquear2', 6),
             ('bloquear', 0)]
fileira(im, d, CHAMADA_M, 610, 'MUSHI espelhado: JUDÔ QUE JOGA LONGE',
        pers='mushi', esc=0.66, espelhar=True, w=720)
im.convert('RGB').save(OUT / '198-super-chamada-letterbox-720.png')
print('renders 196-198 gerados')
