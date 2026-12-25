#!/usr/bin/env python3
"""Renders-espelho 232-234 (R36S v1.53.0 ACESSIBILIDADE).
232: OPCOES > ACESSIBILIDADE (6 itens, flash reduzido).
233: luta com alto contraste + indicadores forma/% no HUD.
234: luta letterbox 720x720, flash/tremor desligados.
Sprites reais aprovados; espelho, nao captura. Guardados."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.53.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([108, 404, 532, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO, anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO, anchor='ma')


def indicadores(d, pct1, pct2, contraste=False):
    # espelho do HUD 1.53.0: triangulo J1 / quadrado J2 + %
    if contraste:
        d.rectangle([20, 16, 288, 42], outline=BRANCO, width=3)
        d.rectangle([352, 16, 620, 42], outline=BRANCO, width=3)
    d.polygon([(30, 33), (36, 24), (42, 33)], outline=BRANCO, width=3)
    d.text((46, 25), f'J1 {pct1}%', font=fonte(11), fill=BRANCO)
    d.rectangle([598, 24, 610, 34], fill=BRANCO)
    t = f'J2 {pct2}%'
    d.text((594 - d.textlength(t, font=fonte(11)), 25), t,
           font=fonte(11), fill=BRANCO)


# 232 pagina ACESSIBILIDADE
im, d = fundo()
d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 150))
d.rectangle([140, 22, 500, 70], fill=(92, 16, 34, 245),
            outline=AMARELO, width=2)
d.text((320, 33), 'ACESSIBILIDADE', font=fonte(30), fill=AMARELO,
       anchor='ma')
d.text((320, 76), 'FLASH E TREMOR SEM FORCAR A VISTA - SALVO NO CARTAO',
       font=fonte(11), fill=(216, 180, 254), anchor='ma')
itens = ['FLASHES: < REDUZIDOS >', 'TREMOR: < REDUZIDO >',
         'INDICADORES: < LIGADOS >',
         'CONTRASTE DO HUD: < LIGADO >',
         'RESTAURAR PADRAO', 'VOLTAR']
for i, nome in enumerate(itens):
    y = 98 + i * 44
    sel = i == 0
    x = 88 if sel else 100
    d.rectangle([x, y, x + 440, y + 36],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=2)
    d.text((x + 220, y + 11), nome, font=fonte(15), fill=BRANCO,
           anchor='ma')
d.polygon([(196, 382), (204, 371), (212, 382)], outline=BRANCO, width=3)
d.text((218, 372), 'J1', font=fonte(11), fill=BRANCO)
d.rectangle([268, 371, 280, 382], fill=BRANCO)
d.text((286, 372), 'J2 - FORMA E % DE VIDA NA BARRA', font=fonte(11),
       fill=(216, 180, 254))
d.text((320, 398), 'REDUZIDO: FLASH E TREMOR A 35%, AVISOS DO HUD FIRMES',
       font=fonte(11), fill=(200, 180, 230), anchor='ma')
d.rectangle([170, 430, 470, 464], fill=(24, 10, 40, 240),
            outline=ROXO, width=1)
d.text((320, 438), 'ESQ/DIR MUDA   B VOLTA', font=fonte(15),
       fill=BRANCO, anchor='ma')
salva(im, '232-opcoes-acessibilidade.png')

# 233 luta alto contraste + indicadores
im, d = fundo()
poe(im, 'guigo', 'especial', 240, 398)
poe(im, 'alex', 'hit', 450, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.78, 'alex', 'ALEX', 0.58)
indicadores(d, 78, 58, contraste=True)
placa(d, 'ALTO CONTRASTE + FORMA E %', 'TRIANGULO J1, QUADRADO J2 NA BARRA')
salva(im, '233-acessibilidade-contraste-indicadores.png')

# 234 letterbox, flash/tremor desligados (sem clarao no impacto)
im, d = fundo()
poe(im, 'piu', 'chute', 240, 398)
poe(im, 'mushi', 'hit', 450, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.64, 'mushi', 'MUSHI', 0.41)
indicadores(d, 64, 41)
placa(d, 'FLASH E TREMOR DESLIGADOS', 'IMPACTO LIMPO, A LUTA NAO MUDA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS), (0, 90))
salva(tela, '234-acessibilidade-sem-flash-letterbox-720.png')
print('renders 232-234 ok')
