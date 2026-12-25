#!/usr/bin/env python3
"""Renders-espelho 226-228 (R36S v1.51.0 SOCD NEUTRO).
226: Darkness neutro (esq+dir) diante do Alex atacando -
     sem guarda e sem andar, placa SOCD.
227: Piu neutro cima+baixo diante do Mushi, sem agachar/pular.
228: Batuta x Nuscas em letterbox 720x720, soltar um lado reaplica.
Sprites reais aprovados; espelho, nao captura. Guardados."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v150_sobrevivencia.py').read_text()
helpers = src.split('def placa_onda')[0].replace('"1.50.0"', '"1.51.0"')
exec(helpers)

def placa(d, titulo, sub):
    d.rectangle([108, 404, 532, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO, anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO, anchor='ma')

im, d = fundo()
poe(im, 'guigo', 'idle2', 240, 398)
poe(im, 'alex', 'chute', 450, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.78, 'alex', 'ALEX', 0.66)
d.text((320, 96), 'ESQ+DIR = NEUTRO!', font=fonte(30), fill=AMARELO, anchor='ma')
placa(d, 'SOCD: OPOSTOS SE CANCELAM', 'NAO DEFENDE ANDANDO PRA FRENTE')
salva(im, '226-socd-neutro-darkness-alex.png')

im, d = fundo()
poe(im, 'piu', 'idle2', 240, 398)
poe(im, 'mushi', 'soco', 450, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.70, 'mushi', 'MUSHI', 0.58)
d.text((320, 96), 'CIMA+BAIXO = NEUTRO!', font=fonte(28), fill=AMARELO, anchor='ma')
placa(d, 'SOCD: OPOSTOS SE CANCELAM', 'NAO AGACHA PULANDO NEM PULA AGACHADO')
salva(im, '227-socd-cima-baixo-piu-mushi.png')

im, d = fundo()
poe(im, 'rodolpho', 'andar2', 240, 398)
poe(im, 'nuscas', 'idle2', 450, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.82, 'nuscas', 'NUSCAS', 0.74)
d.text((320, 96), 'SOLTOU UM LADO, O OUTRO VOLTA!', font=fonte(24), fill=AMARELO, anchor='ma')
placa(d, 'SOCD NEUTRO V1.51.0', 'SOLTAR REAPLICA COM APERTO NOVO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS), (0, 90))
salva(tela, '228-socd-soltar-reaplica-letterbox-720.png')
