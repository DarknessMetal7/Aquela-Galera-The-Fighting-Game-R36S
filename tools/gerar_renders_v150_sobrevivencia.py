#!/usr/bin/env python3
"""Renders-espelho 223-225 (R36S v1.50.0 SOBREVIVENCIA).

223: menu com 11 itens, SOBREVIVENCIA selecionado.
224: onda 3 da Sobrevivencia (Darkness x Piu), placa
     ONDA/pontos no centro inferior igual ao jogo.
225: onda 5, chefao Assombrado (sombra do Darkness com
     bonus), em letterbox 720x720 sem esticar.
Sprites reais aprovados na proporcao do Darkness (Darkness
so garra, sem bola roxa/raposa); espelho, nao captura do
R36S. Guardados, nao mostrar ainda.
"""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v149_super_multihit.py').read_text()
helpers = src.split('def faixa_super')[0].replace(
    '"1.49.0"', '"1.50.0"')
exec(helpers)


def placa_onda(d, onda, vencidas, pontos, chefao=False):
    rotulo = f'ONDA {onda} - CHEFAO' if chefao else f'ONDA {onda}'
    d.text((320, 62), rotulo, font=fonte(12),
           fill=(249, 150, 80), anchor='ma')
    d.rectangle([248, 430, 392, 472], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 433), f'ONDA {onda} - {vencidas} VENCIDAS',
           font=fonte(11), fill=(216, 180, 254), anchor='ma')
    d.text((320, 447), f'{pontos:06d}', font=fonte(17),
           fill=AMARELO, anchor='ma')


# 223 menu 11 itens, SOBREVIVENCIA selecionado
im, d = fundo()
d.text((320, 30), 'AQUELA GALERA', font=fonte(44), fill=AMARELO,
       anchor='ma')
itens = ['ARCADE', 'VS CPU', 'VS 2 JOGADORES', 'EQUIPE 3V3',
         'TREINO', 'DESAFIOS', 'SOBREVIVENCIA', 'PLACAR',
         'REPLAY', 'OPCOES', 'CREDITOS']
for i, nome in enumerate(itens):
    y = 168 + i * 23
    sel = i == 6
    x = 178 if sel else 190
    d.rectangle([x, y, x + 268, y + 20],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=2)
    d.text((x + 134, y + 2), nome, font=fonte(14), fill=BRANCO,
           anchor='ma')
d.rectangle([84, 446, 556, 472], fill=(24, 10, 40, 240),
            outline=ROXO, width=1)
d.text((320, 453), 'A CONFIRMA  Y MUSICA LIGADA  SELECT+START SAI  '
       'V1.50.0', font=fonte(12), fill=(200, 180, 230), anchor='ma')
salva(im, '223-menu-sobrevivencia-11-itens.png')

# 224 onda 3: Darkness x Piu, placa de onda/pontos
im, d = fundo()
poe(im, 'guigo', 'especial', 250, 398)
poe(im, 'piu', 'hit', 440, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.62, 'piu', 'PIU', 0.44)
placa_onda(d, 3, 2, 4750)
d.text((320, 96), 'ONDA 3!', font=fonte(30), fill=AMARELO,
       anchor='ma')
d.text((320, 404), '1 ROUND POR ONDA - RECUPERA 25% DA VIDA',
       font=fonte(12), fill=BRANCO, anchor='ma')
salva(im, '224-sobrevivencia-onda3-darkness-piu.png')

# 225 onda 5: chefao Assombrado, letterbox 720x720
im, d = fundo()
poe(im, 'guigo', 'idle2', 230, 398)
poe(im, 'guigo', 'especial', 450, 398, espelhar=True, sombra=True)
hud(im, d, 'guigo', 'DARKNESS', 0.55, 'guigo', 'ASSOMBRADO', 0.98)
placa_onda(d, 5, 4, 10250, chefao=True)
d.text((320, 96), 'ONDA 5: O ASSOMBRADO!', font=fonte(27),
       fill=VERMELHO, anchor='ma')
d.text((320, 404), 'CHEFAO A CADA 5 ONDAS - RECORDE SALVO NO CARTAO',
       font=fonte(12), fill=BRANCO, anchor='ma')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '225-sobrevivencia-onda5-chefao-letterbox-720.png')
