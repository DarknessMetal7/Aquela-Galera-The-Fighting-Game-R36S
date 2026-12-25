#!/usr/bin/env python3
"""Renders-espelho 247-249 (R36S v1.58.0 CLIP DA ESQUIVA).

247: tira de filme dos 27 subquadros (Darkness rolando
     pra frente, pose+giro de cada tick do CLIP_ESQUIVA).
248: Darkness no meio do giro atravessando o chute do
     Alex, aviso ESQUIVA!.
249: Mushi saindo pra guarda no fim punivel contra o
     Batuta, letterbox 720x720 sem esticar.
Sprites reais aprovados, giro em torno do centro igual
ao jogo; espelho, nao captura. Guardados, nao mostrar.
"""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.58.0"')
exec(helpers)

# CLIP_ESQUIVA exato do jogo: (pose, alturaPose, dy, rot)
ALT = {'idle2': 216, 'agachar2': 142, 'cair2': 154,
       'levantar': 120}
CLIP = [
    ('idle2', 0.000, 0.000), ('agachar2', -1.105, -9.733),
    ('agachar2', -2.517, -19.704), ('cair2', -4.035, -30.140),
    ('cair2', -5.582, -41.239), ('agachar2', -7.102, -53.159),
    ('agachar2', -8.551, -66.014), ('agachar2', -9.889, -79.860),
    ('agachar2', -11.081, -94.697), ('agachar2', -12.098, -110.469),
    ('levantar', -12.915, -127.063), ('levantar', -13.513, -144.320),
    ('levantar', -13.878, -162.040), ('levantar', -14.000, -180.000),
    ('levantar', -13.878, -197.960), ('agachar2', -13.513, -215.680),
    ('agachar2', -12.915, -232.937), ('agachar2', -12.098, -249.531),
    ('agachar2', -11.081, -265.303), ('agachar2', -9.889, -280.140),
    ('levantar', -8.551, -293.986), ('levantar', -7.102, -306.841),
    ('levantar', -5.582, -318.761), ('levantar', -4.035, -329.860),
    ('idle2', -2.517, -340.296), ('idle2', -1.105, -350.267),
    ('idle2', 0.000, -360.000)]


def poe_girando(im, pers, tick, cx, chao, escala=1.0,
                espelhar=False, dir_rol=1):
    """Sprite do tick girado em torno do centro, igual ao
    jogo: angulo de tela = -rot*dir (horario positivo;
    PIL gira anti-horario, dai o sinal trocado)."""
    pose, dy, rot = CLIP[tick]
    alt = round(ALT[pose] * escala)
    sp = sprite(pers, pose, alt, espelhar)
    ang = -rot * dir_rol
    gir = sp.rotate(-ang, expand=True, resample=Image.BICUBIC)
    cy = chao - alt // 2 + round(dy * 2 / 3 * escala)
    im.alpha_composite(gir, (cx - gir.width // 2,
                             cy - gir.height // 2))


def placa(d, titulo, sub):
    d.rectangle([88, 404, 552, 466], fill=(8, 4, 16, 235),
                outline=AMARELO, width=2)
    d.text((320, 410), titulo, font=fonte(16), fill=AMARELO,
           anchor='ma')
    d.text((320, 436), sub, font=fonte(12), fill=BRANCO,
           anchor='ma')


# 247 tira de filme: 27 ticks em 3 fileiras de 9
im, d = fundo()
d.text((320, 78), 'CLIP DA ESQUIVA: 27 SUBQUADROS',
       font=fonte(24), fill=AMARELO, anchor='ma')
for tick in range(27):
    col, lin = tick % 9, tick // 9
    cx, chao = 52 + col * 67, 182 + lin * 86
    d.rectangle([cx - 32, chao - 74, cx + 32, chao + 14],
                outline=(90, 70, 140, 255), width=1)
    poe_girando(im, 'guigo', tick, cx, chao, escala=0.34)
    d.text((cx, chao + 3), str(tick), font=fonte(9),
           fill=BRANCO, anchor='ma')
placa(d, 'ENTRA DE PE, GIRA A VOLTA, SAI NA GUARDA',
      '1 SUBQUADRO POR TICK - SEM SPRITE NOVO')
salva(im, '247-clip-esquiva-27-subquadros.png')

# 248 Darkness no meio do giro atravessando o Alex
im, d = fundo()
poe_girando(im, 'guigo', 11, 320, 398)
poe(im, 'alex', 'chute', 465, 398, espelhar=True)
hud(im, d, 'guigo', 'DARKNESS', 0.82, 'alex', 'ALEX', 0.61)
d.text((320, 96), 'ESQUIVA!', font=fonte(34), fill=(74, 222, 128),
       anchor='ma')
placa(d, 'GIRO EM TORNO DO CENTRO, ATRAVESSANDO',
      'INVULNERAVEL 19F - CAIXA IGUAL A DE ANTES')
salva(im, '248-clip-esquiva-darkness-giro-alex.png')

# 249 letterbox: Mushi saindo pra guarda (fim punivel)
im, d = fundo()
poe_girando(im, 'mushi', 24, 300, 398, espelhar=True,
            dir_rol=-1)
poe(im, 'rodolpho', 'soco', 460, 398, espelhar=True)
hud(im, d, 'mushi', 'MUSHI', 0.70, 'rodolpho', 'BATUTA', 0.78)
d.text((320, 96), 'ESQUIVA!', font=fonte(34), fill=(74, 222, 128),
       anchor='ma')
placa(d, 'SAI PRA GUARDA NOS 8F PUNIVEIS',
      'O FIM VULNERAVEL SE LE NO CORPO')
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '249-clip-esquiva-mushi-guarda-letterbox-720.png')
print('renders 247-249 ok')
