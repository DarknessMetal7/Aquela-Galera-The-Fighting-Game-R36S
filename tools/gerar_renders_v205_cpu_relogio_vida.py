#!/usr/bin/env python3
"""Renders-espelho 385-387 (R36S v2.05.0 CPU RELOGIO/VIDA).
385: CPU Batuta segurando a vantagem com a onda (7s).
386: CPU Alex no desespero correndo atras (6s).
387: CPU Mushi fechando no chip com o agarrao, letterbox.
Sprites reais aprovados; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.05.0"')
exec(helpers)


def relogio(d, segundos):
    # HUD-espelho marca 47 fixo; cobre com o tempo da cena
    d.rectangle([295, 11, 345, 53], fill=(8, 4, 16),
                outline=AMARELO, width=2)
    d.text((320, 17), str(segundos), font=fonte(26),
           fill=BRANCO, anchor='ma')


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 385 segurando a vantagem: Batuta zona, Darkness longe
im, d = fundo()
poe(im, 'rodolpho', 'especial', 240, 398)
poe(im, 'guigo', 'idle', 470, 398, espelhar=True)
hud(im, d, 'rodolpho', 'BATUTA', 0.86, 'guigo', 'DARKNESS', 0.34)
relogio(d, 7)
d.text((320, 96), '7s: SEGURANDO A VANTAGEM', font=fonte(28),
       fill=(140, 255, 170), anchor='ma')
placa(d, 'CPU LE O RELOGIO E A VIDA',
      'GANHANDO: ZONA COM A ONDA, SEM PULAR A TOA')
salva(im, '385-cpu-segurando-vantagem-batuta-darkness.png')

# 386 desespero: Alex correndo atras do Piu
im, d = fundo()
poe(im, 'alex', 'correr2', 250, 398)
poe(im, 'piu', 'idle2', 460, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.28, 'piu', 'PIU', 0.74)
relogio(d, 6)
d.text((320, 96), '6s: DESESPERO!', font=fonte(32),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'PERDENDO, A CPU CORRE ATRAS',
      'MAIS PRESSAO, SUPER E MAX CHAMANDO')
salva(im, '386-cpu-desespero-alex-piu.png')

# 387 fechamento no chip, letterbox
im, d = fundo()
poe(im, 'mushi', 'especial', 270, 398)
poe(im, 'nuscas', 'hit', 450, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.63, 'nuscas', 'NUSCAS', 0.06)
relogio(d, 12)
d.text((320, 96), 'VIDA DE CHIP: FECHA!', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'OPONENTE NO CHIP CHAMA PRESSAO',
      'AGARRAO DO KIT, SO DECISAO DA CPU')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '387-cpu-fechamento-chip-mushi-nuscas-letterbox-720.png')
print('renders 385-387 ok')
