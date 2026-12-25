#!/usr/bin/env python3
"""CHUTE RESTANTE NA PALETA APROVADA (v2.33.0).

Auditoria quadro a quadro dos 7 (58 poses x6 + 46 proprias da
Sombra): depois das folhas de assinatura (Darkness D, Batuta D,
Nuscas D, Alex D, Piu C, Mushi E, Sombra D) e das folhas de
corpo v2.26.0/v2.27.0 (andar/pular/apanhar/cair/levantar e
correr/agachar/bloquear), a unica familia ainda no desenho
antigo harmonizado e o CHUTE: Nuscas tem o giro D completo,
mas Darkness/Batuta tem chute/chute15/chute2/chute25 antigos e
Alex/Piu/Mushi tem o chute ATIVO antigo (preparo/retorno ja
sao da folha). Medido nos PNGs da v2.32.0 (saturacao/luma
medianas, alfa>200): Darkness chute 0,31/22 e prep 0,40/23
contra idle2 D 0,25/31; Batuta prep 0,44/78-80 contra idle2 D
0,39/45 (ativo 0,25/41 ja casa com o soco D 0,28/42, intacto);
Piu chute 0,92/29 contra idle2 C 0,70/54; Mushi chute lum 70
contra idle2 E 49 (e sem a luz de borda dourada da folha E);
Alex chute com a calca azul-esverdeada antiga contra o jeans
azul da folha D. Alem disso chute15/chute2/chute25 do
Darkness e do Batuta eram quase o mesmo joelho repetido
(67-76% dos pixels iguais), sem leitura de recolhe->preparo->
retorno.

Este script, sem sprite novo e sem mudar canvas/alfa/silhueta
das poses (cache teto 116 = 2x58, frame data/caixas/ticks
intactos):
- harmoniza a paleta do chute restante pra folha aprovada de
  cada um (compressao de croma preservando luma + curva de
  luma medida; Alex: calca esverdeada vira jeans azul; Mushi:
  escurece pro tom E e ganha luz de borda dourada DENTRO do
  alfa existente, sem halo novo);
- diferencia chute15 (recolhe) e chute25 (retorno ainda
  inclinado) do Darkness/Batuta com a deformacao localizada
  de sempre (tronco rigido acima do quadril, pes plantados,
  rosto rigido), intermediarios declarados por codigo.

Nuscas (giro D) e Sombra (golpe herdado do copiado por
desenho) intactos. Honestidade: folhas geradas + derivados,
nao e desenho a mao quadro a quadro KOF 2002; virar/dash/
esquiva/tonto seguem clips de transformacao (sem slot novo:
o teto 116 e exato). Backup: tools/sprites-antes-v233-*.zip.
Sonda anti-repetir: saturacao do chute do Piu.

Uso: python3 tools/chute_restante_v233.py [saida]
Sem argumento escreve em gamedata/sprites/<pers>/skin1/.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import binary_erosion

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from desenho_d_darkness import deformar

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPRITES = os.path.join(BASE, "gamedata", "sprites")


def stats(im):
    a = np.asarray(im.convert("RGBA")).astype(float)
    rgb, alfa = a[..., :3], a[..., 3]
    m = alfa > 200
    mx, mn = rgb.max(2), rgb.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + \
        0.114 * rgb[..., 2]
    return float(np.median(sat[m])), float(np.median(lum[m]))


def harmonizar(im, k_croma, gamma, ganho=1.0):
    """Comprime croma e ajusta luma; alfa/silhueta intactos."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb, alfa = a[..., :3], a[..., 3]
    luma = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] +
            0.114 * rgb[..., 2])[..., None]
    novo = luma + (rgb - luma) * k_croma
    novo = 255.0 * np.clip(novo / 255.0, 0, 1) ** gamma * ganho
    return Image.fromarray(
        np.dstack([np.clip(novo, 0, 255), alfa]).astype(np.uint8),
        "RGBA")


def jeans_azul(im):
    """Calca azul-esverdeada antiga do Alex -> jeans azul D."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb, alfa = a[..., :3], a[..., 3]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    calca = (g >= b - 6) & (b > r + 8) & (lum < 130) & (alfa > 10)
    rgb[..., 1] = np.where(calca, g * 0.72, g)
    rgb[..., 2] = np.where(calca, np.minimum(255, b * 1.35 + 10), b)
    return Image.fromarray(
        np.dstack([np.clip(rgb, 0, 255), alfa]).astype(np.uint8),
        "RGBA")


def luz_borda_dourada(im):
    """Luz de borda quente da folha E, dentro do alfa existente."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    rgb, alfa = a[..., :3], a[..., 3]
    mascara = alfa > 40
    borda = mascara & ~binary_erosion(mascara, iterations=3)
    dourado = np.array([255.0, 176.0, 92.0])
    rgb[borda] = rgb[borda] * 0.45 + dourado * 0.55
    return Image.fromarray(
        np.dstack([np.clip(rgb, 0, 255), alfa]).astype(np.uint8),
        "RGBA")


def suavizar(im):
    """Sombreado suave sem borrar contorno (limpeza D/E)."""
    rgb = im.convert("RGB")
    suave = rgb.filter(ImageFilter.MedianFilter(3)).filter(
        ImageFilter.GaussianBlur(0.7))
    a = np.asarray(rgb).astype(float)
    b = np.asarray(suave).astype(float)
    alfa = np.asarray(im.getchannel("A"))
    return Image.fromarray(
        np.dstack([np.clip(a * 0.62 + b * 0.38, 0, 255), alfa])
        .astype(np.uint8), "RGBA")


# (pasta, pose, operacao) -- ordem Darkness -> Batuta -> Piu ->
# Mushi -> Alex (Nuscas/Sombra intactos, ver docstring)
TRABALHO = [
    ("guigo", "chute15", lambda im: deformar(
        harmonizar(suavizar(im), 0.72, 0.88), -9, 4, -6)),
    ("guigo", "chute2", lambda im: harmonizar(suavizar(im), 0.72, 0.88)),
    ("guigo", "chute", lambda im: harmonizar(suavizar(im), 0.80, 0.86)),
    ("guigo", "chute25", lambda im: deformar(
        harmonizar(suavizar(im), 0.72, 0.88), 7, -3, 5)),
    ("rodolpho", "chute15", lambda im: deformar(
        harmonizar(suavizar(im), 0.70, 1.28), -9, 4, -6)),
    ("rodolpho", "chute2", lambda im: harmonizar(
        suavizar(im), 0.70, 1.28)),
    ("rodolpho", "chute25", lambda im: deformar(
        harmonizar(suavizar(im), 0.70, 1.28), 7, -3, 5)),
    ("piu", "chute", lambda im: harmonizar(suavizar(im), 0.68, 0.80)),
    ("mushi", "chute", lambda im: luz_borda_dourada(
        harmonizar(suavizar(im), 0.80, 1.22))),
    ("alex", "chute", lambda im: harmonizar(
        jeans_azul(suavizar(im)), 0.94, 0.97)),
]


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else None
    sonda = stats(Image.open(
        os.path.join(SPRITES, "piu", "skin1", "chute.png")))[0]
    if sonda < 0.80 and not saida:
        print(f"chute do Piu ja harmonizado (sat {sonda:.2f} "
              "< 0,80): nao roda de novo")
        return 1
    for pasta, pose, operacao in TRABALHO:
        origem = os.path.join(SPRITES, pasta, "skin1", pose + ".png")
        im = Image.open(origem).convert("RGBA")
        antes = stats(im)
        novo = operacao(im)
        assert novo.size == im.size, (pasta, pose, novo.size, im.size)
        depois = stats(novo)
        destino = os.path.join(saida, pasta + "-" + pose + ".png") \
            if saida else origem
        novo.save(destino)
        print(f"{pasta}/{pose}: sat {antes[0]:.2f}->{depois[0]:.2f} "
              f"lum {antes[1]:.0f}->{depois[1]:.0f} "
              f"canvas {novo.size} -> {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
