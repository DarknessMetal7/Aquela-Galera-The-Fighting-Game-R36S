#!/usr/bin/env python3
"""Renders-espelho 379-381 (R36S v2.03.0 BALANCEAMENTO FINO).
379: faixa do elenco antes/depois (placa com numeros reais
     das simulacoes) com os 6.
380: CPU Alex pressionando de perto (agressividade do kit).
381: CPU Mushi agarrando na defesa em letterbox 720x720.
Sprites reais aprovados; espelho, nao captura.
Guardados, nao mostrar ainda (regra 3/3h)."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"2.03.0"')
exec(helpers)


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 379 faixa antes/depois
im, d = fundo()
d.text((320, 64), 'BALANCEAMENTO FINO DA CPU', font=fonte(20),
       fill=AMARELO, anchor='ma')
itens = [('guigo', 'especial', 'DARKNESS', '50,8%'),
         ('rodolpho', 'especial', 'BATUTA', '49,8%'),
         ('nuscas', 'chute', 'NUSCAS', '50,8%'),
         ('piu', 'soco', 'PIU', '49,5%'),
         ('mushi', 'bloquear', 'MUSHI', '48,2%'),
         ('alex', 'especial', 'ALEX', '50,8%')]
for col, (ch, pose, nome, pct) in enumerate(itens):
    cx = 92 + col * 92
    chao = 282
    d.rectangle([cx - 42, chao - 150, cx + 42, chao + 15],
                outline=(170, 50, 50, 255), width=1)
    poe(im, ch, pose, cx, chao, altura=110)
    d.rectangle([cx - 42, chao + 16, cx + 42, chao + 72],
                fill=(8, 4, 16, 235), outline=(170, 50, 50, 255))
    d.text((cx, chao + 24), nome, font=fonte(10),
           fill=AMARELO, anchor='ma')
    d.text((cx, chao + 46), pct, font=fonte(11),
           fill=BRANCO, anchor='ma')
placa(d, '18000 LUTAS: 48,2-50,8% (ANTES 47,3-52,9%)',
      'SO DECISAO DA CPU, GOLPE CANONICO INTACTO')
salva(im, '379-balanceamento-fino-elenco.png')

# 380 Alex pressionando
im, d = fundo()
poe(im, 'alex', 'soco', 270, 398)
poe(im, 'piu', 'bloquear', 450, 398, espelhar=True)
hud(im, d, 'alex', 'ALEX', 0.90, 'piu', 'PIU', 0.82)
d.text((320, 96), 'ALEX PRESSIONA!', font=fonte(30),
       fill=(140, 190, 255), anchor='ma')
placa(d, 'CPU ALEX MAIS AGRESSIVO DE PERTO',
      'SUMICO SO NA JANELA, NAO NO NEUTRO LIVRE')
salva(im, '380-cpu-alex-pressiona-piu.png')

# 381 letterbox Mushi agarra defesa
im, d = fundo()
poe(im, 'mushi', 'bloquear', 270, 398)
poe(im, 'rodolpho', 'bloquear2', 450, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.92, 'rodolpho', 'BATUTA', 0.85)
d.text((320, 96), 'AGARRAO NA DEFESA!', font=fonte(30),
       fill=(255, 90, 80), anchor='ma')
placa(d, 'CPU MUSHI FORA DA BORDA E DA FUGA',
      'BATUTA CONTIDO: ONDA E MAX MENOS FREQUENTES')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '381-cpu-mushi-agarra-batuta-letterbox-720.png')
print('renders 379-381 ok')
