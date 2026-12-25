#!/usr/bin/env python3
"""Renders-espelho 229-231 (R36S v1.52.0 PRACA DA TURMA).

229: luta na Praca (Darkness garra x Alex), coreto/torre/
     churrasco/fonte/cordoes de luz atras, placa do cenario.
230: OPCOES com 7 itens, CENARIO selecionado em PRACA.
231: Sobrevivencia onda 5 (chefao) na Praca, letterbox
     720x720 sem esticar.
Sprites reais aprovados; espelho, nao captura. Guardados."""
import math
import pathlib
import random
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.52.0"')
exec(helpers)


def fundo_praca():
    """Espelho PIL do desenhaFundoPraca (camera no centro)."""
    im = Image.new('RGBA', (640, 480), (8, 14, 40, 255))
    d = ImageDraw.Draw(im, 'RGBA')
    rng = random.Random(52)
    for i in range(30):  # ceu entardecer
        u = i * 255 // 29
        d.rectangle([0, i * 16, 640, i * 16 + 16],
                    fill=(6 + u // 14, 10 + u // 18, 34 + u // 9, 255))
    d.rectangle([0, 238, 640, 264], fill=(249, 115, 22, 36))
    for _ in range(50):
        x, y = rng.randrange(640), rng.randrange(170)
        d.rectangle([x, y, x + 2, y + 2], fill=(220, 235, 255, 170))
    # lua crescente
    d.ellipse([203, 40, 251, 88], fill=(240, 236, 255, 255))
    d.ellipse([216, 36, 260, 84], fill=(10, 18, 46, 255))
    # predios
    for i in range(10):
        x = i * 70 - 30
        alt = 90 + (i * 37) % 100
        d.rectangle([x, 336 - alt, x + 58, 394], fill=(14, 16, 40, 255))
        for k in range(6):
            if (i + k) % 3:
                wx = x + 8 + (k * 17) % 40
                wy = 344 - alt + (k * 23) % max(20, alt - 24)
                d.rectangle([wx, wy, wx + 5, wy + 6],
                            fill=(250, 190, 90, 210))
    # torre do relogio (direita, atras da fonte)
    x = 542
    d.rectangle([x - 24, 150, x + 24, 394], fill=(20, 18, 48, 255))
    d.polygon([(x - 34, 152), (x + 34, 152), (x, 104)],
              fill=(88, 28, 140, 255))
    d.ellipse([x - 27, 169, x + 27, 223], fill=(240, 236, 255, 255),
              outline=(168, 85, 247, 255), width=3)
    d.line([(x, 196), (x + 10, 186)], fill=(20, 12, 40, 255), width=4)
    d.line([(x, 196), (x - 4, 178)], fill=(20, 12, 40, 255), width=3)
    d.rectangle([x - 8, 330, x + 8, 354], fill=(249, 170, 60, 220))
    # coreto central
    cx = 320
    d.rectangle([cx - 150, 318, cx + 150, 394], fill=(52, 34, 66, 255))
    for i in range(5):  # silhuetas da banda
        sx = cx - 104 + i * 52
        d.rectangle([sx - 8, 352, sx + 8, 386], fill=(16, 9, 34, 235))
        d.rectangle([sx - 6, 338, sx + 6, 351], fill=(16, 9, 34, 235))
    for i in range(6):
        px_ = cx - 150 + i * 60
        d.rectangle([px_ - 5, 262, px_ + 5, 394], fill=(44, 30, 80, 255))
        d.rectangle([px_ - 2, 300, px_ + 2, 364],
                    fill=(250, 204, 21, 190))
    d.polygon([(cx - 176, 262), (cx + 176, 262), (cx + 130, 226),
               (cx - 130, 226)], fill=(88, 28, 140, 255))
    d.polygon([(cx - 130, 226), (cx + 130, 226), (cx + 84, 198),
               (cx - 84, 198)], fill=(104, 36, 164, 255))
    d.rectangle([cx - 4, 172, cx + 4, 198], fill=(88, 28, 140, 255))
    d.ellipse([cx - 10, 162, cx + 10, 176], fill=(216, 180, 254, 255))
    d.rectangle([cx - 176, 246, cx + 176, 250], fill=AMARELO)
    d.rectangle([cx - 118, 266, cx + 118, 296], fill=(18, 8, 36, 245),
                outline=AMARELO, width=2)
    d.text((cx, 272), 'PRACA DA TURMA', font=fonte(17), fill=BRANCO,
           anchor='ma')
    # arvores nas pontas
    for tx in (44, 604):
        d.rectangle([tx - 7, 300, tx + 7, 396], fill=(24, 14, 30, 255))
        for k in range(16):
            ex = tx - 62 + (k * 29) % 124
            ey = 206 + (k * 37) % 92
            d.ellipse([ex - 24, ey - 20, ex + 24, ey + 20],
                      fill=(18, 66, 46, 255))
    # barraca de churrasco (esquerda)
    x = 26
    d.rectangle([x, 318, x + 122, 396], fill=(30, 18, 54, 255))
    for i in range(6):
        d.rectangle([x - 8 + i * 24, 292, x + 16 + i * 24, 312],
                    fill=(240, 236, 255, 255) if i % 2 else
                    (120, 30, 160, 255))
    d.rectangle([x + 12, 326, x + 110, 348], fill=(18, 8, 36, 245),
                outline=AMARELO, width=2)
    d.text((x + 61, 331), 'CHURRASCO', font=fonte(12), fill=BRANCO,
           anchor='ma')
    d.rectangle([x + 70, 352, x + 114, 374], fill=(16, 12, 30, 255))
    for i in range(6):
        d.rectangle([x + 74 + i * 7, 354, x + 79 + i * 7, 359],
                    fill=(249, 130, 30, 255))
    for k in range(4):  # fumaca
        d.ellipse([x + 82 + k * 6, 318 - k * 16, x + 104 + k * 6,
                   334 - k * 16], fill=(190, 180, 215, 90))
    # fonte (direita)
    x = 560
    d.rectangle([x - 58, 378, x + 92, 398], fill=(40, 32, 76, 255))
    d.rectangle([x - 64, 370, x + 98, 382], fill=(64, 52, 110, 255))
    d.rectangle([x - 56, 374, x + 90, 379], fill=(90, 200, 240, 215))
    d.rectangle([x + 8, 322, x + 26, 374], fill=(52, 42, 92, 255))
    d.rectangle([x - 16, 314, x + 50, 324], fill=(64, 52, 110, 255))
    for k in range(14):
        t = k * 4
        for dir_ in (-1, 1):
            gx = x + 17 + dir_ * (6 + t)
            gy = 292 - t + t * t // 22
            if gy < 372:
                d.rectangle([gx, gy, gx + 3, gy + 5],
                            fill=(160, 225, 255, 220))
    # postes + cordoes de luz
    bulbos = [(250, 204, 21), (255, 60, 60), (168, 85, 247),
              (74, 222, 128)]
    for px_ in (96, 544):
        d.rectangle([px_ - 4, 214, px_ + 4, 396], fill=(16, 12, 36, 255))
        d.ellipse([px_ - 10, 194, px_ + 10, 214], fill=AMARELO)
    for x0 in (96, 544):
        for seg in range(23):
            u = seg / 22
            bx = x0 + (320 - x0) * u
            by = 210 + math.sin(u * math.pi) * 44 - u * 36
            c = bulbos[seg % 4]
            d.ellipse([bx - 3, by + 3, bx + 3, by + 10],
                      fill=c + (255,))
    # plateia atras da grade
    for i in range(24):
        hx = 4 + i * 27
        pulo = abs(math.sin(i * 1.63)) * 5
        d.rectangle([hx, 398 - pulo, hx + 18, 414 - pulo],
                    fill=(44, 26, 70, 255))
        d.rectangle([hx + 2, 384 - pulo, hx + 16, 398 - pulo],
                    fill=(198, 150, 112, 255))
    d.rectangle([0, 404, 640, 409], fill=(30, 22, 58, 255))
    d.rectangle([0, 404, 640, 406], fill=(120, 90, 170, 255))
    # chao de pedra
    for i in range(8):
        d.rectangle([0, 394 + i * 11, 640, 405 + i * 11],
                    fill=(34 + i * 4, 28 + i * 3, 58 + i * 5, 255))
    d.rectangle([0, 394, 640, 397], fill=AMARELO)
    for i in range(9):
        d.line([(i * 80 - 20, 397), (i * 80 - 20, 480)],
               fill=(18, 14, 38, 180), width=3)
    for a in range(36):  # medalhao
        ang = a * math.pi / 18
        mx = 320 + math.cos(ang) * 150
        my = 442 + math.sin(ang) * 23
        d.rectangle([mx - 5, my - 2, mx + 5, my + 2],
                    fill=(168, 85, 247, 150) if a % 2 else
                    (250, 204, 21, 150))
    return im, d


def placa(d, titulo, sub):
    d.rectangle([108, 404, 532, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO, anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO, anchor='ma')


# 229 luta na Praca
im, d = fundo_praca()
poe(im, 'guigo', 'especial', 240, 398)
poe(im, 'alex', 'hit', 450, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.78, 'alex', 'ALEX', 0.58)
d.text((320, 96), 'PRACA DA TURMA!', font=fonte(30), fill=AMARELO,
       anchor='ma')
placa(d, 'NOVO CENARIO JOGAVEL', 'CORETO, CHURRASCO, FONTE E LUZES')
salva(im, '229-praca-da-turma-darkness-alex.png')

# 230 OPCOES 7 itens, CENARIO em PRACA
im, d = fundo()
d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 150))
d.rectangle([196, 18, 444, 66], fill=(92, 16, 34, 245),
            outline=AMARELO, width=2)
d.text((320, 29), 'OPCOES', font=fonte(30), fill=AMARELO, anchor='ma')
itens = ['TEMPO DO ROUND: < 60 >', 'DIFICULDADE CPU: < NORMAL >',
         'CENARIO: < PRACA DA TURMA >', 'MUSICA: < LIGADA >',
         'EFEITOS: < LIGADOS >', 'CONTROLES >', 'VOLTAR']
for i, nome in enumerate(itens):
    y = 84 + i * 40
    sel = i == 2
    x = 118 if sel else 130
    d.rectangle([x, y, x + 392, y + 34],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=2)
    d.text((x + 196, y + 8), nome, font=fonte(15), fill=BRANCO,
           anchor='ma')
d.text((320, 368), 'CENARIO VALE VS, EQUIPE E TREINO - ARCADE E '
       'SOBREVIVENCIA ALTERNAM', font=fonte(11),
       fill=(200, 180, 230), anchor='ma')
d.rectangle([170, 400, 470, 434], fill=(24, 10, 40, 240),
            outline=ROXO, width=1)
d.text((320, 408), 'ESQ/DIR MUDA   B VOLTA', font=fonte(15),
       fill=BRANCO, anchor='ma')
salva(im, '230-opcoes-cenario-praca.png')

# 231 Sobrevivencia onda 5 chefao na Praca, letterbox
im, d = fundo_praca()
poe(im, 'guigo', 'idle2', 230, 398)
poe(im, 'guigo', 'especial', 450, 398, espelhar=True, sombra=True)
hud(im, d, 'guigo', 'DARKNESS', 0.55, 'guigo', 'ASSOMBRADO', 0.98)
d.text((320, 96), 'ONDA 5: O ASSOMBRADO!', font=fonte(27),
       fill=VERMELHO, anchor='ma')
placa(d, 'SOBREVIVENCIA ALTERNA O PALCO',
      'ARCADE: CHEFAO NA USINA, PENULTIMO NA PRACA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS), (0, 90))
salva(tela, '231-praca-sobrevivencia-chefao-letterbox-720.png')
