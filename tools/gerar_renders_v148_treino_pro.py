#!/usr/bin/env python3
"""Renders-espelho 217-219 (R36S v1.48.0 TREINO PROFISSIONAL).

217: treino com painel DADOS (combo/recorde/historico) e
     boneco DEFENDE APOS 1O defendendo a sequencia.
218: GRAVANDO o boneco (jogador controla o Alex, Darkness
     parado), placa com o tempo da fita.
219: pausa do Treino com 9 itens em letterbox 720x720.
Sprites reais aprovados na proporcao do Darkness; espelho,
nao captura do R36S. Guardados, nao mostrar ainda.
"""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v147_desafios.py').read_text()
helpers = src.split('# 214')[0].replace('"1.47.0"', '"1.48.0"')
exec(helpers)


def placa_treino(d, linha2):
    d.rectangle([288, 14, 352, 54], fill=(10, 6, 20, 255),
                outline=AMARELO, width=2)
    d.text((320, 27), 'TREINO', font=fonte(11),
           fill=(216, 180, 254), anchor='ma')
    w = int(d.textlength(linha2, font=fonte(11))) + 16
    d.rectangle([320 - w // 2, 56, 320 + w // 2, 72],
                fill=(8, 4, 16, 220))
    d.text((320, 59), linha2, font=fonte(11),
           fill=(200, 180, 230), anchor='ma')


def painel_dados(d, linha1, historico):
    d.rectangle([18, 104, 378, 182], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((26, 109), linha1, font=fonte(12), fill=AMARELO)
    d.text((26, 123), 'RECORDE DA SESSAO: 187 DE DANO (4 ACERTOS)',
           font=fonte(11), fill=(216, 180, 254))
    d.text((26, 137), 'HISTORICO (GOLPE ALTURA DANO):',
           font=fonte(11), fill=(200, 180, 230))
    for i, (txt, cor) in enumerate(historico):
        d.text((26 + (i % 5) * 70, 151 + (i // 5) * 14), txt,
               font=fonte(10), fill=cor)


# 217 dados + defende apos 1o
im, d = fundo()
poe(im, 'piu', 'soco', 250, 398)
poe(im, 'mushi', 'bloquear', 440, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 1.0, 'mushi', 'MUSHI', 0.92, tempo='')
placa_treino(d, 'BONECO: DEFENDE APOS 1O')
painel_dados(d, 'COMBO 3 ACERTOS - DANO 128 - ULTIMO 5', [
    ('SOCO M 46', VERDE), ('CHUTE A 41', VERDE),
    ('SOCO B 36', VERDE), ('CHUTE A D5', (125, 211, 252)),
    ('ESPEC M D7', (125, 211, 252)), ('SOCO M 46', VERDE),
    ('GARRA M A11', (251, 146, 60))])
salva(im, '217-treino-dados-defende-apos-1o.png')

# 218 gravando o boneco
im, d = fundo()
poe(im, 'guigo', 'idle2', 230, 398)
poe(im, 'alex', 'chute', 430, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 1.0, 'alex', 'ALEX', 1.0, tempo='')
placa_treino(d, 'GRAVANDO 4,2S/10S')
painel_dados(d, 'VOCE CONTROLA O BONECO - START PAUSA E PARA', [])
salva(im, '218-treino-gravando-boneco.png')

# 219 pausa 9 itens letterbox 720x720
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
d.text((320, 152),
       'TREINO: CIMA/BAIXO ESCOLHE - ESQUERDA/DIREITA MUDA - A APLICA',
       font=fonte(11), fill=(216, 180, 254), anchor='ma')
linhas = [('BONECO', 'DEFENDE APOS 1O'), ('ENERGIA', 'CHEIA'),
          ('VIDA', 'ENCHE'), ('CAIXAS', 'DESLIGADAS'),
          ('POSICAO', 'CENTRO'),
          ('GRAVACAO', 'ESPACO 1: 4,2S A GRAVA'),
          ('REPRODUCAO', 'LOOP A REPRODUZ'),
          ('DADOS', 'LIGADO'), ('REINICIAR LUTA', 'APERTE A')]
for i, (rot, val) in enumerate(linhas):
    y = 170 + i * 24
    sel = i == 5
    d.rectangle([70, y - 5, 570, y + 17],
                fill=(96, 26, 52, 255) if sel else (30, 16, 58, 255),
                outline=AMARELO if sel else ROXO, width=1)
    d.text((96, y), '>' if sel else ' ', font=fonte(15),
           fill=AMARELO)
    d.text((122, y), rot, font=fonte(15), fill=BRANCO)
    d.text((548, y), val, font=fonte(15),
           fill=AMARELO if sel else (200, 180, 230), anchor='ra')
d.text((320, 388),
       'START CONTINUA - SELECT VOLTA AO MENU - SELECT+START SAI',
       font=fonte(11), fill=BRANCO, anchor='ma')
d.text((320, 402),
       'APOS 1O: 1O ACERTO ENTRA, RESTO DEFENDE - 50/50 SORTEIA POSTURA',
       font=fonte(11), fill=(125, 211, 252), anchor='ma')
d.text((320, 416),
       'GRAVACAO: VOCE CONTROLA O BONECO (ATE 10S) - DEPOIS ELE REPETE',
       font=fonte(11), fill=VERDE, anchor='ma')
d.text((320, 444),
       'DADOS: HISTORICO E DANO DO COMBO - VIDA NORMAL TRAVA EM 1, SEM K.O.',
       font=fonte(11), fill=(200, 180, 230), anchor='ma')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '219-pausa-treino-9-itens-letterbox-720.png')
