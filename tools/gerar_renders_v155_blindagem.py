#!/usr/bin/env python3
"""Renders-espelho 238-240 (R36S v1.55.0 BLINDAGEM).
238: luta Darkness garra x Alex, placa save/config.
239: faixa de replay, placa sanidade completa.
240: luta Piu x Mushi, letterbox 720x720 sem esticar.
Sprites reais aprovados; espelho, nao captura. Guardados."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.55.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 238 luta + blindagem de save/config
im, d = fundo()
poe(im, 'guigo', 'especial', 240, 398)
poe(im, 'alex', 'hit', 450, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.61)
placa(d, 'BLINDAGEM ANTI-CRASH E SAVE',
      'CONFIG E PLACAR COM LEITURA LIMITADA E FSYNC')
salva(im, '238-blindagem-save-darkness-alex.png')

# 239 replay com sanidade completa
im, d = fundo()
poe(im, 'mushi', 'soco', 250, 398)
poe(im, 'rodolpho', 'bloquear', 440, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.74, 'rodolpho', 'BATUTA', 0.88)
d.rectangle([0, 392, 640, 480], fill=(8, 4, 16, 225))
d.text((16, 398), 'REPLAY DA ULTIMA LUTA', font=fonte(15),
       fill=AMARELO)
d.text((624, 398), '1X', font=fonte(15), fill=BRANCO, anchor='ra')
d.rectangle([56, 428, 584, 436], fill=(30, 18, 48, 255),
            outline=ROXO, width=1)
d.rectangle([56, 428, 380, 436], fill=(168, 85, 247, 255))
d.text((320, 444), 'REPLAY ADULTERADO E RECUSADO SEM CRASH',
       font=fonte(13), fill=BRANCO, anchor='ma')
salva(im, '239-blindagem-replay-mushi-batuta.png')

# 240 letterbox 720x720
im, d = fundo()
poe(im, 'piu', 'chute', 240, 398)
poe(im, 'mushi', 'hit', 450, 398, espelhar=True)
hud(im, d, 'piu', 'PIU', 0.9, 'mushi', 'MUSHI', 0.66)
placa(d, 'PNG COM TETO ANTES DE DECODIFICAR',
      'SPRITE CORROMPIDO NAO ESTOURA A MEMORIA')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '240-blindagem-png-letterbox-720.png')
print('renders 238-240 ok')
