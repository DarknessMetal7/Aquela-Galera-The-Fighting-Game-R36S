#!/usr/bin/env python3
"""Renders-espelho 241-243 (R36S v1.56.0 ESQUIVA).
241: Darkness rolando (pose cair do rolamento aprovado)
     atravessando o chute do Alex, aviso ESQUIVA!.
242: Mushi rolando pra frente saindo do canto contra o
     Batuta, placa da CPU encurralada/projetil.
243: Alex levantando do rolamento contra o Piu,
     letterbox 720x720 sem esticar.
Sprites reais aprovados; espelho, nao captura. Guardados."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.56.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 241 Darkness esquiva atravessando o Alex
im, d = fundo()
poe(im, 'guigo', 'cair15', 300, 398)
poe(im, 'alex', 'chute', 465, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.61)
d.text((320, 96), 'ESQUIVA!', font=fonte(34), fill=(74, 222, 128),
       anchor='ma')
placa(d, 'ESQUIVA: ESPECIAL+PROVOCACAO JUNTOS',
      'ROLA 27F ATRAVESSANDO - INVULNERAVEL 19F')
salva(im, '241-esquiva-darkness-atravessa-alex.png')

# 242 Mushi esquiva saindo do canto contra o Batuta
im, d = fundo()
poe(im, 'rodolpho', 'especial', 205, 398)
poe(im, 'mushi', 'cair2', 430, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.74, 'mushi', 'MUSHI', 0.66)
d.text((320, 96), 'ESQUIVA!', font=fonte(34), fill=(74, 222, 128),
       anchor='ma')
placa(d, 'CPU ENCURRALADA NO CANTO ROLA PRA FRENTE',
      'OU COM PROJETIL VINDO - NUNCA SEMPRE')
salva(im, '242-esquiva-mushi-canto-batuta.png')

# 243 letterbox 720x720: Alex levantando do rolamento
im, d = fundo()
poe(im, 'alex', 'levantar', 300, 398)
poe(im, 'piu', 'soco', 460, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.70, 'piu', 'PIU', 0.78)
d.text((320, 96), 'ESQUIVA!', font=fonte(34), fill=(74, 222, 128),
       anchor='ma')
placa(d, 'FIM DO ROLAMENTO E PUNIVEL (8F)',
      'AGARRAO INCLUSO - COOLDOWN DE 0,35S')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '243-esquiva-alex-piu-letterbox-720.png')
print('renders 241-243 ok')
