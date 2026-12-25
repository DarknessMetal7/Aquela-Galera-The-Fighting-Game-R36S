#!/usr/bin/env python3
"""Renders-espelho 214-216 (R36S v1.47.0 MODO DESAFIOS).

214: menu com 10 itens, DESAFIOS selecionado.
215: luta do Desafio 3 do Piu (painel com passos, 1 feito).
216: pausa dos Desafios em letterbox 720x720 sem esticar.
Sprites reais aprovados na proporcao do Darkness; espelho,
nao captura do R36S. Guardados, nao mostrar ainda.
"""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v146_assombrado.py').read_text()
helpers = src.split('# 211')[0].replace('"1.46.0"', '"1.47.0"')
exec(helpers)

# 214 menu 10 itens
im, d = fundo()
d.text((320, 30), 'AQUELA GALERA', font=fonte(44), fill=AMARELO,
       anchor='ma')
itens = ['ARCADE', 'VS CPU', 'VS 2 JOGADORES', 'EQUIPE 3V3',
         'TREINO', 'DESAFIOS', 'PLACAR', 'REPLAY', 'OPCOES',
         'CREDITOS']
for i, nome in enumerate(itens):
    y = 176 + i * 25
    sel = i == 5
    x = 178 if sel else 190
    d.rectangle([x, y, x + 268, y + 22],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=2)
    d.text((x + 134, y + 3), nome, font=fonte(15), fill=BRANCO,
           anchor='ma')
d.rectangle([84, 446, 556, 472], fill=(24, 10, 40, 240),
            outline=ROXO, width=1)
d.text((320, 453), 'A CONFIRMA  Y MUSICA LIGADA  SELECT+START SAI  '
       'V1.47.0', font=fonte(12), fill=(200, 180, 230), anchor='ma')
salva(im, '214-menu-desafios-10-itens.png')

# 215 desafio 3 do Piu: painel + passos
im, d = fundo()
poe(im, 'piu', 'soco', 230, 398)
poe(im, 'mushi', 'hit', 430, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 1.0, 'mushi', 'MUSHI', 0.9, tempo='')
d.rectangle([288, 14, 352, 54], fill=(10, 6, 20, 255),
            outline=AMARELO, width=2)
d.text((320, 27), 'DESAFIOS', font=fonte(11),
       fill=(216, 180, 254), anchor='ma')
d.rectangle([262, 56, 378, 72], fill=(8, 4, 16, 220))
d.text((320, 59), 'DESAFIO 3/5', font=fonte(11),
       fill=(200, 180, 230), anchor='ma')
d.rectangle([18, 104, 318, 148], fill=(8, 4, 16, 235),
            outline=AMARELO, width=2)
d.text((26, 109), '3. SEQUENCIA DA TURMA', font=fonte(13),
       fill=AMARELO)
x = 24
for nm, feito in [('BAIXO+SOCO', True), ('SOCO', False),
                  ('CHUTE', False)]:
    w = int(d.textlength(nm, font=fonte(12))) + 14
    d.rectangle([x, 126, x + w, 142],
                fill=(22, 90, 40, 255) if feito else (38, 26, 54, 255),
                outline=VERDE if feito else ROXO, width=1)
    d.text((x + 7, 128), nm, font=fonte(12), fill=BRANCO)
    x += w + 14
    if nm != 'CHUTE':
        d.text((x - 12, 128), '>', font=fonte(12), fill=AMARELO)
salva(im, '215-desafio-piu-painel-passos.png')

# 216 pausa dos Desafios letterbox 720x720
im, d = fundo()
poe(im, 'guigo', 'idle2', 200, 398)
poe(im, 'alex', 'idle', 450, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 1.0, 'alex', 'ALEX', 1.0, tempo='')
d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 185))
d.rectangle([18, 92, 622, 474], fill=(16, 8, 32, 245),
            outline=ROXO, width=2)
d.rectangle([220, 104, 420, 150], fill=(52, 12, 30, 255),
            outline=AMARELO, width=2)
d.text((320, 114), 'PAUSA', font=fonte(28), fill=AMARELO,
       anchor='ma')
d.text((320, 156), 'DESAFIOS: CIMA/BAIXO ESCOLHE - ESQUERDA/'
       'DIREITA MUDA - A APLICA', font=fonte(11),
       fill=(216, 180, 254), anchor='ma')
linhas = [('DESAFIO', '< 4/5 ASSINATURA >'),
          ('REPOSICIONAR', 'APERTE A'),
          ('CAIXAS', 'DESLIGADAS'),
          ('APAGAR PROGRESSO', 'APERTE A (3/5)')]
for i, (rot, val) in enumerate(linhas):
    y = 190 + i * 40
    sel = i == 0
    d.rectangle([70, y - 7, 570, y + 25],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=1)
    d.text((96, y), '>' if sel else ' ', font=fonte(16),
           fill=AMARELO)
    d.text((122, y), rot, font=fonte(16), fill=BRANCO)
    d.text((548, y), val, font=fonte(16),
           fill=AMARELO if sel else (200, 180, 230), anchor='ra')
d.text((320, 388), 'START CONTINUA - SELECT VOLTA AO MENU - '
       'SELECT+START SAI', font=fonte(12), fill=BRANCO,
       anchor='ma')
d.text((320, 408), 'ACERTO LIMPO NA JANELA DO COMBO - DEFENDIDO '
       'NAO CONTA', font=fonte(11), fill=(125, 211, 252),
       anchor='ma')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '216-pausa-desafios-letterbox-720.png')
