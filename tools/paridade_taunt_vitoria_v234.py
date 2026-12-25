#!/usr/bin/env python3
"""PARIDADE FINA TAUNT/VITORIA (v2.34.0, espelho Mobile 0.158.0).

Auditoria contra Mobile 0.158.0 / 3DS 0.151.0: telas, menus,
3 slots + autosave + Carregar jogo salvo, Sombra D liberada
uma vez e fica, super canonico 70 ja estavam iguais. O resto
medido aqui: taunt/taunt15 (canvas 247px de altura; Batuta
264) e vitoria/vitoria15 (261; Batuta 264) dos 7 lutadores
eram a unica familia de poses em pe fora dos 440px das irmas
taunt2/taunt25/vitoria2/vitoria25 -- exibidas a 208/222px,
quase sem supersampling, borravam ao lado das irmas (o mesmo
defeito que o Mobile corrigiu no Piu/Batuta na 0.158.0; aqui
as poses ja sao as aprovadas de corpo inteiro, so a resolucao
do canvas era antiga).

Este script normaliza as 28 poses (7 x taunt/taunt15/vitoria/
vitoria15) pra 440px de altura: Lanczos premultiplicado (sem
halo de alfa) + unsharp suave so no interior do alfa. Mesmo
aspecto/ancora/POSE_ALT: as tabelas *_W/DARK_H em src/main.c
escalam pelo mesmo fator e larguraPose nao muda (conferido
no teste headless 2.34.0). Sem sprite novo: cache teto 116,
frame data/dano/caixas/super 70/save/replay 3380 intocados.
Honestidade: reescala declarada de pose aprovada, nao e
desenho novo nem quadro a quadro KOF 2002. Sonda
anti-repetir: altura do canvas taunt do Piu == 440.

Uso: python3 tools/paridade_taunt_vitoria_v234.py [saida]
Sem argumento escreve em gamedata/sprites/<pers>/skin1/.
Backup: tools/sprites-antes-v234-paridade-taunt-vitoria.zip.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPRITES = os.path.join(BASE, "gamedata", "sprites")
PERS = ["guigo", "rodolpho", "nuscas", "alex", "piu", "mushi",
        "sombra"]
POSES = ["taunt", "taunt15", "vitoria", "vitoria15"]
ALTURA = 440


def nitidez(im):
    a = np.asarray(im.convert("RGBA")).astype(float)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + \
        0.114 * a[..., 2]
    m = a[..., 3] > 200
    lap = np.abs(-4 * lum[1:-1, 1:-1] + lum[:-2, 1:-1] +
                 lum[2:, 1:-1] + lum[1:-1, :-2] +
                 lum[1:-1, 2:])
    return float(lap[m[1:-1, 1:-1]].mean())


def normalizar(im):
    """440px de altura, aspecto igual, sem halo, nitidez suave."""
    w = max(1, round(im.width * ALTURA / im.height))
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    alfa = a[..., 3:4] / 255.0
    pre = np.dstack([a[..., :3] * alfa, a[..., 3]])
    grande = Image.fromarray(
        np.clip(pre, 0, 255).astype(np.uint8), "RGBA").resize(
            (w, ALTURA), Image.LANCZOS)
    b = np.asarray(grande).astype(np.float32)
    alfa2 = np.maximum(b[..., 3:4] / 255.0, 1e-4)
    rgb = np.clip(b[..., :3] / alfa2, 0, 255)
    saida = Image.fromarray(
        np.dstack([rgb, b[..., 3]]).astype(np.uint8), "RGBA")
    # unsharp suave, so onde o alfa e cheio (sem halo na borda)
    nitido = saida.filter(ImageFilter.UnsharpMask(
        radius=2, percent=68, threshold=2))
    x = np.asarray(saida).astype(np.float32)
    y = np.asarray(nitido).astype(np.float32)
    cheio = (x[..., 3] > 245)[..., None]
    x[..., :3] = np.where(cheio, y[..., :3], x[..., :3])
    return Image.fromarray(
        np.clip(x, 0, 255).astype(np.uint8), "RGBA")


def main():
    saida = sys.argv[1] if len(sys.argv) > 1 else SPRITES
    for pers in PERS:
        for pose in POSES:
            caminho = os.path.join(SPRITES, pers, "skin1",
                                   pose + ".png")
            im = Image.open(caminho).convert("RGBA")
            if im.height == ALTURA:
                print(f"{pers}/{pose}: ja 440, intacto")
                continue
            antes = nitidez(im)
            novo = normalizar(im)
            # nitidez comparavel: mede na altura de exibicao
            exib = novo.resize(
                (max(1, round(novo.width * 216 / ALTURA)), 216),
                Image.LANCZOS)
            depois = nitidez(exib)
            destino = os.path.join(saida, pers, "skin1",
                                   pose + ".png")
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            novo.save(destino)
            print(f"{pers}/{pose}: {im.width}x{im.height} -> "
                  f"{novo.width}x{novo.height} nitidez "
                  f"{antes:.1f} -> {depois:.1f} (exibicao)")


if __name__ == "__main__":
    main()
