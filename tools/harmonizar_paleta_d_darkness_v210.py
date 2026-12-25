#!/usr/bin/env python3
"""CORPO DO DARKNESS NA PALETA D (v2.10.0, paridade Mobile 0.133.0).

A folha D aprovada pelo Guigo em 2026-12-19 18:00 so tem quadros
em pe (cruzado/abrindo/guarda/garra): nao ha andar/correr/pular/
apanhar/cair desenhados nela, e derivar essas poses recortando
tronco/perna da folha viraria Frankenstein -- arte inventada que
nao entra. A lacuna real auditada e a QUEBRA DE COR entre o idle
D novo e o corpo restante: medido nos sprites da v2.09.0, o roxo
das 33 poses restantes dele (andar/correr/pular/chute/agachar/
hit/cair/levantar e subquadros) tinha saturacao mediana
0,70-0,90 (cabelo/chama neon, halo roxo na borda do alfa)
contra 0,23-0,36 nos quadros D (sombreado suave, rosto limpo).
Sair do idle cruzado D pra andar/apanhar/cair estourava de cor.

Este script harmoniza as 33 poses restantes dele (pasta guigo,
fora as 25 derivadas da folha D na v2.08.0, que ficam byte a
byte) pra paleta D, sem redesenhar nada: compressao de croma
preservando luma -- roxo/magenta mantem 38% do croma no pico de
saturacao (rampa suave 0,25-0,70; mais forte que o Mobile
0.133.0 porque a extracao D daqui e menos saturada que a de la,
0,23-0,36 contra 0,42-0,50), o resto saturado mantem 82%
(rampa 0,45-0,85) e a borda semitransparente roxa ganha despill
(35% do croma) pra matar o halo. Alfa, dimensoes, silhueta,
rosto e pose intactos; cabelo segue roxo, so sem neon.

Honestidade: NAO e desenho novo nem quadro a quadro KOF 2002 --
e a mesma recombinacao fina das poses aprovadas, agora na mesma
paleta do desenho D. Andar/pular/apanhar/cair desenhados de
verdade dependem de folha nova aprovada pelo Guigo. Backup das
58 poses de antes: tools/sprites-guigo-antes-v210-paleta-d-corpo.zip.
So o Darkness (1/6): os outros cinco nao sao tocados. Sonda
anti-repetir: se andar2 ja estiver harmonizado, nao roda de novo.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

BASE = pathlib.Path(__file__).resolve().parent.parent
DESTINO = BASE / 'gamedata' / 'sprites' / 'guigo' / 'skin1'
# 25 poses derivadas da folha D na v2.08.0: intactas byte a byte
PREFIXOS_D = ('idle', 'taunt', 'vitoria', 'soco', 'especial',
              'bloquear')


def saturacao_roxo(im):
    a = np.asarray(im.convert('RGBA')).astype(float)
    rgb, alfa = a[..., :3], a[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    roxo = (b >= r) & (r >= g) & (b > g + 8) & (alfa > 200) \
        & (mx > 40)
    return float(np.median(sat[roxo])) if roxo.sum() else 0.0


def harmonizar(im):
    """Comprime o croma pra paleta D preservando luma e alfa.
    Retorna (imagem, pixels mudados)."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb, alfa = a[..., :3], a[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(2), rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    roxo = (b >= r) & (r >= g) & (b > g + 8)

    def rampa(s0, s1):
        return np.clip((sat - s0) / (s1 - s0), 0, 1)

    k = np.ones_like(sat)
    k = np.where(roxo, 1 - 0.62 * rampa(0.25, 0.70), k)
    k = np.where(~roxo, 1 - 0.18 * rampa(0.45, 0.85), k)
    borda = (alfa > 0) & (alfa < 210) & roxo
    k = np.where(borda, np.minimum(k, 0.35), k)
    luma = (0.299 * r + 0.587 * g + 0.114 * b)[..., None]
    novo = luma + (rgb - luma) * k[..., None]
    mudados = int(((np.abs(novo - rgb).max(2) > 1)
                   & (alfa > 0)).sum())
    saida = np.dstack([np.clip(novo, 0, 255), alfa])
    return Image.fromarray(saida.astype(np.uint8)), mudados


def main():
    sonda = saturacao_roxo(Image.open(DESTINO / 'andar2.png'))
    if sonda < 0.60:
        print(f'andar2 ja harmonizado (saturacao roxo '
              f'{sonda:.2f} < 0,60): nao roda de novo')
        return 1
    total = 0
    poses = 0
    for caminho in sorted(DESTINO.glob('*.png')):
        if caminho.stem.startswith(PREFIXOS_D):
            print(f'{caminho.name}: quadro D, intacto')
            continue
        antes = saturacao_roxo(Image.open(caminho))
        img, mudados = harmonizar(Image.open(caminho))
        img.save(caminho)
        total += mudados
        poses += 1
        print(f'{caminho.name}: {mudados} pixels harmonizados '
              f'pra paleta D (saturacao roxo '
              f'{antes:.2f} -> {saturacao_roxo(img):.2f})')
    print(f'total: {total} pixels nas {poses} poses restantes '
          f'do Darkness')
    return 0


if __name__ == '__main__':
    sys.exit(main())
