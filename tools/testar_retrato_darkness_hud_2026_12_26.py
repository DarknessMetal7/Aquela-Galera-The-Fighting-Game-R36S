#!/usr/bin/env python3
"""2.132.0: retrato do Darkness no HUD nao e mais caixa preta.

Causa: o idle do Darkness no R36S (201x440) tem o topo vazio ate
y=96; o recorte quadrado do HUD a partir de y=0 pegava so
transparencia (0% opaco, unico dos 12). O recorte dele desceu
pro rosto/ombros (x 55..175, y 90..210). Este teste le as
fracoes ROSTO_X0/X1/Y0 do src/main.c, aplica no idle real de
cada lutador e exige conteudo opaco no recorte de todos.
Tambem confere as irmas: Mobile (idle do guigo com cabeca no
topo) e 3DS (retrato_darkness.png 64x64 proprio, opaco).
"""
import os
import re
import sys

from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARS = ["guigo", "rodolpho", "nuscas", "piu", "mushi", "alex",
         "joao-sequela", "jonathan-coutinho", "rafael-nazario",
         "gil-marvila", "paulo-vitor-pv", "sombra"]


def fracoes(nome, src):
    m = re.search(rf"{nome}\[NCHAR\+1\]=\{{([^}}]*)\}}", src)
    assert m, nome
    return [int(v) for v in m.group(1).split(",")]


def opaco_pct(im, x, y, w):
    a = im.crop((x, y, x + w, y + w)).getchannel("A")
    return 100.0 * sum(1 for v in a.getdata() if v > 128) / (w * w)


def main():
    src = open(os.path.join(RAIZ, "src/main.c")).read()
    x0s, x1s, y0s = (fracoes("ROSTO_X0", src), fracoes("ROSTO_X1", src),
                     fracoes("ROSTO_Y0", src))
    assert len(x0s) == len(x1s) == len(y0s) == 12
    falhas = []
    for i, ch in enumerate(CHARS):
        p = os.path.join(RAIZ, "gamedata/sprites", ch, "skin1/idle.png")
        im = Image.open(p).convert("RGBA")
        W, H = im.size
        x = W * x0s[i] // 1000
        w = W * (x1s[i] - x0s[i]) // 1000
        if w > H:
            w = H
        if x + w > W:
            x = W - w
        y = H * y0s[i] // 1000
        if y + w > H:
            y = H - w
        pct = opaco_pct(im, x, y, w)
        print(f"{i:2d} {ch:20s} idle {W}x{H} recorte x={x} y={y} "
              f"lado={w} opaco={pct:.1f}%")
        if pct < 20.0:
            falhas.append(f"{ch}: recorte quase vazio ({pct:.1f}%)")
        if i == 0 and (x, y, w) != (55, 90, 120):
            falhas.append(f"darkness: recorte {(x, y, w)} != (55, 90, 120)")
        if i > 0 and y != 0:
            falhas.append(f"{ch}: y={y}, esperado 0 (intocado)")

    # Irmas: mesmo defeito nao existe la (conferido, sem mudanca).
    mobile = os.path.expanduser(
        "~/workspace/jogo-luta-3ds/mobile/app/src/main/assets/"
        "sprites/guigo/skin1/idle.png")
    if os.path.exists(mobile):
        im = Image.open(mobile).convert("RGBA")
        topo = im.getchannel("A").getbbox()[1]
        print(f"mobile guigo idle {im.size} topoConteudo={topo}")
        if topo > 8:
            falhas.append("mobile: topo vazio, conferir recorteRosto")
    retrato3ds = os.path.expanduser(
        "~/workspace/jogo-luta-3ds/3ds/gfx/retrato_darkness.png")
    if os.path.exists(retrato3ds):
        im = Image.open(retrato3ds).convert("RGBA")
        pct = opaco_pct(im, 0, 0, min(im.size))
        print(f"3ds retrato_darkness {im.size} opaco={pct:.1f}%")
        # fundo transparente em volta do busto e o desenho dele
        if pct < 50.0:
            falhas.append("3ds: retrato_darkness quase vazio")

    if falhas:
        print("FALHA:", "; ".join(falhas))
        return 1
    print("OK: retrato HUD com conteudo pros 12; irmas sem o defeito")
    return 0


if __name__ == "__main__":
    sys.exit(main())
