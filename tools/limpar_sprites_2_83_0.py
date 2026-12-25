#!/usr/bin/env python3
"""2.83.0 limpeza visual dos sprites (local, sem subir).

Problema conferido em folha de prova 2026-12-23: Mushi e o
Jhonatan provisorio carregam um blob escuro de fundo com borda
dura/serrilhada em todas as poses; os 5 novos tem contorno neon
grosso (verde/laranja/rosa/ciano/amarelo) e linhas retas soltas
no topo de algumas poses (PV/Jao), destoando dos 6 originais.

O que faz, sem mudar dimensao de canvas (tabelas do motor e
testes intactos), sem inventar rosto (Jhonatan segue provisorio):
- remove componentes soltos pequenos/finos (respingo, linha);
- PV/Jao: apaga linha reta que ocupa >80% das primeiras linhas;
- contorno neon vira contorno escuro (24,18,30), como os demais;
  neon puro do Gil/Rafael/Jhonatan e recolorido em qualquer
  profundidade (na roupa/pele deles essa cor so existe como
  artefato), PV/Jao so perto da borda (efeito do golpe fica);
- blob do Mushi/Jao/Jhonatan: borda ganha feather de alfa e o
  fundo escuro e rebaixado, virando aura suave em vez de caixa.
  Nao segmenta o corpo (tentativa vazava pra camisa/cabelo).
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "..", "gamedata", "sprites")
# (regra neon, profundidade maxima ou None = qualquer)
NEON = {
    "gil-marvila": (lambda r, g, b: (g > 110) & (g > r + 50)
                    & (g > b + 40), None),
    "rafael-nazario": (lambda r, g, b: (r > 180) & (g < 160)
                       & (b > 110) & (r > g + 70), None),
    "jonathan-coutinho": (lambda r, g, b: (r > 200) & (g > 160)
                          & (b < 80), None),
    "paulo-vitor-pv": (lambda r, g, b: (r > 140) & (g > 60)
                       & (g < 190) & (b < 90) & (r > g + 50), 7),
    "joao-sequela": (lambda r, g, b: (g > 120) & (b > 120)
                     & (r < 110), 7),
}
BLOB = {"mushi", "joao-sequela", "jonathan-coutinho"}
CHARS = ["mushi", "jonathan-coutinho", "rafael-nazario",
         "gil-marvila", "joao-sequela", "paulo-vitor-pv"]


def limpa(path, ch):
    im = np.array(Image.open(path).convert("RGBA")).astype(np.float32)
    r, g, b, a = im[:, :, 0], im[:, :, 1], im[:, :, 2], im[:, :, 3]
    antes = im.copy()
    # componentes soltos pequenos/finos
    lab, n = ndimage.label(a > 10)
    if n > 1:
        sizes = ndimage.sum(a > 10, lab, range(1, n + 1))
        main = 1 + int(np.argmax(sizes))
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            if i == main:
                continue
            h = sl[0].stop - sl[0].start
            w = sl[1].stop - sl[1].start
            if sizes[i - 1] < 250 or h <= 4 or (w <= 4
                                                and sizes[i - 1] < 800):
                a[lab == i] = 0
    # linha reta solta no topo (PV/Jao)
    if ch in ("paulo-vitor-pv", "joao-sequela"):
        for y in range(min(8, a.shape[0])):
            if (a[y] > 10).mean() > 0.8:
                a[y] = 0
    solid = a > 10
    dist = ndimage.distance_transform_edt(solid)
    if ch in NEON:
        regra, prof = NEON[ch]
        m = solid & regra(r, g, b)
        if prof is not None:
            m &= dist <= prof
        r[m], g[m], b[m] = 24, 18, 30
    if ch in BLOB:
        lum = (r + g + b) / 3
        sat = np.max(im[:, :, :3], 2) - np.min(im[:, :, :3], 2)
        if ch == "jonathan-coutinho":
            bg = (lum < 135) & (b >= r - 10)
        else:
            bg = (lum < 115) & (sat < 85)
        # feather tambem rumo as bordas laterais do canvas
        xs = np.arange(a.shape[1])
        dist_borda = np.minimum(xs, a.shape[1] - 1 - xs)[None, :] + 1
        eff = np.minimum(dist, dist_borda)
        m = solid & bg & (eff <= 14)
        f = np.clip(eff / 14, 0, 1)
        f = 0.05 + 0.95 * f * f * (3 - 2 * f)
        a[m] *= f[m]
        m2 = solid & bg & (eff <= 40)
        # aura translucida perto da borda (corpo fica opaco:
        # calca/cabelo estao longe do transparente/borda)
        a[m2] *= 0.45 + 0.55 * np.clip(eff[m2] / 40, 0, 1)
        r[m2] *= 0.68
        g[m2] *= 0.68
        b[m2] *= 0.75
    im[:, :, 0], im[:, :, 1], im[:, :, 2], im[:, :, 3] = r, g, b, a
    out = np.clip(im, 0, 255).astype("uint8")
    if np.array_equal(out, antes.astype("uint8")):
        return False
    Image.fromarray(out).save(path, optimize=True)
    return True


def main():
    total = mudados = 0
    for ch in CHARS:
        arquivos = sorted(glob.glob(os.path.join(
            BASE, ch, "skin1", "*.png")))
        mudou = sum(1 for p in arquivos if limpa(p, ch))
        print(f"{ch}: {mudou}/{len(arquivos)} sprites limpos")
        total += len(arquivos)
        mudados += mudou
    print(f"total: {mudados}/{total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
