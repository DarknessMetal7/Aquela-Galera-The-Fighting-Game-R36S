#!/usr/bin/env python3
# Aquela Galera - The Fighting Game (R36S/R36H), Darkness, 2026-12-21.
# Quadros intermediarios *_b do Darkness: movimento secundario editado
# a partir dos sprites D aprovados - cachos do cabelao cacheado roxo e
# dobras da saia do casaco se mexem entre os holds dos clips _DARK.
# NAO e pose nova: corpo, rosto e maos em garra ficam pixel-identicos
# (mascara de pele dilatada protege rosto/maos; traco so pinta sobre
# pixel opaco escuro ja existente, silhueta/ancora/proporcao intactas,
# uma skin so, magrinho, sem punho fechado e sem projetil).
# Regioes e sementes escolhidas sprite a sprite olhando a folha das
# bases; cada *_b tem hash distinto da base e dos outros *_b.
import hashlib, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.join(os.path.dirname(__file__), "..", "gamedata",
                    "sprites", "guigo", "skin1")

# nome -> (centro/raio do cabelao, centro/raio da saia do casaco,
#          semente) em fracoes do canvas, conferido na folha das bases
QUADROS = {
    "idle2":     ((.36,.17,.17,.15), (.32,.68,.20,.21), 11),
    "idle3":     ((.36,.17,.17,.15), (.32,.68,.20,.21), 23),
    "idle15":    ((.36,.17,.17,.15), (.32,.68,.20,.21), 37),
    "idle25":    ((.36,.17,.17,.15), (.32,.68,.20,.21), 41),
    "agachar":   ((.63,.23,.30,.21), (.28,.56,.28,.30), 53),
    "agachar2":  ((.68,.20,.26,.19), (.24,.58,.24,.28), 59),
    "agachar15": ((.63,.23,.30,.21), (.28,.56,.28,.30), 61),
    "especial":  ((.38,.25,.14,.16), (.30,.58,.22,.22), 67),
    "especial2": ((.38,.17,.17,.15), (.30,.68,.20,.21), 71),
    "especial15":((.38,.17,.17,.15), (.30,.68,.20,.21), 73),
    "taunt":     ((.40,.20,.18,.16), (.42,.68,.20,.20), 79),
    "taunt2":    ((.38,.17,.17,.15), (.30,.68,.20,.21), 83),
    "taunt15":   ((.36,.17,.17,.15), (.32,.68,.20,.21), 89),
    "vitoria":   ((.40,.20,.18,.16), (.42,.68,.20,.20), 97),
    "vitoria2":  ((.42,.20,.20,.16), (.44,.68,.22,.20), 101),
    "vitoria15": ((.40,.20,.18,.16), (.42,.68,.20,.20), 103),
    "bloquear":  ((.48,.30,.28,.22), (.30,.68,.24,.26), 107),
    "bloquear2": ((.42,.24,.24,.18), (.28,.70,.22,.22), 109),
    "tonto":     ((.30,.20,.18,.16), (.36,.66,.20,.22), 113),
    "tonto3":    ((.62,.24,.24,.18), (.34,.66,.20,.22), 127),
    "esquiva2":  ((.72,.58,.26,.38), (.34,.34,.28,.26), 131),
    "cair2":     ((.16,.28,.15,.24), (.42,.62,.20,.30), 137),
    "pular2":    ((.52,.20,.22,.16), (.34,.70,.20,.22), 139),
    "hit2":      ((.34,.18,.20,.15), (.36,.68,.20,.22), 149),
}

def curva(d, p0, p1, p2, cor, largura):
    pts = []
    for i in range(25):
        t = i / 24.0
        x = (1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0]
        y = (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1]
        pts.append((x, y))
    d.line(pts, fill=cor, width=largura, joint="curve")

def gera(nome, cabelo, casaco, semente):
    im = Image.open(os.path.join(BASE, nome + ".png")).convert("RGBA")
    w, h = im.size
    a = np.array(im).astype(int)
    opaco = a[:, :, 3] > 160
    escuro = opaco & (a[:, :, :3].max(2) < 125)
    pele = opaco & (a[:, :, 0] > 105) & (a[:, :, 0] > a[:, :, 1] + 22) \
        & (a[:, :, 1] > a[:, :, 2] + 8)
    # dilata a pele: rosto e maos em garra fora do alcance do traco
    pele_img = Image.fromarray((pele * 255).astype("uint8"))
    pele_dil = np.array(pele_img.filter(ImageFilter.MaxFilter(31))) > 0
    mascara = escuro & ~pele_dil
    # cacho so sobre roxo do cabelao; dobra so na saia (esquerda
    # das pernas), nunca em manga/perna/bota
    roxo = opaco & (a[:, :, 2] >= a[:, :, 0] - 4) & \
        (a[:, :, 2] > a[:, :, 1] + 5) & (a[:, :, :3].max(2) < 145)
    mascara_cabelo = roxo & ~pele_dil
    limite_x = int((casaco[0] + casaco[2] * 0.35) * w)
    mascara_casaco = mascara.copy(); mascara_casaco[:, limite_x:] = False

    sobre = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sobre)
    sobre_casaco = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(sobre_casaco)
    rng = random.Random(semente)
    escala = max(3, round(min(w, h) / 62))

    # cachos: arcos roxos (luz + sombra ao lado) dentro do cabelao
    cx, cy, rx, ry = cabelo[0]*w, cabelo[1]*h, cabelo[2]*w, cabelo[3]*h
    for i in range(6):
        ang = rng.uniform(0.5, 2.6)          # lado esquerdo/baixo
        x0 = cx + math.cos(ang) * rx * rng.uniform(.35, .8)
        y0 = cy + math.sin(ang) * ry * rng.uniform(.1, .7)
        comp = rng.uniform(.55, 1.0)
        x2 = x0 - rx * comp * rng.uniform(.5, .9)
        y2 = y0 + ry * comp * rng.uniform(.7, 1.2)
        xm = (x0 + x2) / 2 - rx * .45
        ym = (y0 + y2) / 2 + ry * .1
        curva(d, (x0+escala, y0), (xm+escala, ym), (x2+escala, y2),
              (20, 8, 28, 150), escala)
        curva(d, (x0, y0), (xm, ym), (x2, y2),
              (96, 52, 112, 150), max(2, escala - 1))

    # dobras: curvas verticais de luz/sombra na saia do casaco
    cx, cy, rx, ry = casaco[0]*w, casaco[1]*h, casaco[2]*w, casaco[3]*h
    for i in range(5):
        x0 = cx + rng.uniform(-.75, .55) * rx
        y0 = cy - ry * rng.uniform(.25, .6)
        x2 = x0 - rx * rng.uniform(.25, .7)
        y2 = cy + ry * rng.uniform(.35, .8)
        xm = (x0 + x2) / 2 + rx * rng.uniform(.18, .38)
        ym = (y0 + y2) / 2
        curva(d2, (x0+escala, y0), (xm+escala, ym), (x2+escala, y2),
              (8, 8, 12, 150), escala)
        curva(d2, (x0, y0), (xm, ym), (x2, y2),
              (72, 66, 80, 135), max(2, escala - 1))

    # so pinta onde ja havia pixel escuro do personagem
    s = np.array(sobre); s[~mascara_cabelo] = 0
    s2 = np.array(sobre_casaco); s2[~mascara_casaco] = 0
    sobre = Image.alpha_composite(Image.fromarray(s2),
                                  Image.fromarray(s))
    saida = Image.alpha_composite(im, sobre)
    saida.putalpha(im.getchannel("A"))  # silhueta identica a aprovada
    destino = os.path.join(BASE, nome + "_b.png")
    saida.save(destino)

    # conferencia: pele pixel-identica, alfa identico, hash distinto
    b = np.array(saida).astype(int)
    assert (a[pele] == b[pele]).all(), nome + ": pele mudou"
    assert (a[:, :, 3] == b[:, :, 3]).all(), nome + ": alfa mudou"
    dif = int((np.abs(a[:, :, :3] - b[:, :, :3]).max(2) > 12).sum())
    h_base = hashlib.sha256(open(os.path.join(BASE, nome + ".png"),
                                 "rb").read()).hexdigest()[:10]
    h_novo = hashlib.sha256(open(destino, "rb").read()).hexdigest()[:10]
    assert h_base != h_novo
    print(f"{nome}_b {w}x{h} pixels_editados={dif} "
          f"({100.0*dif/max(1,int(opaco.sum())):.1f}% do sprite) "
          f"hash {h_base}->{h_novo}")
    return h_novo

if __name__ == "__main__":
    hashes = [gera(n, *v) for n, v in QUADROS.items()]
    assert len(set(hashes)) == len(hashes), "hash repetido entre *_b"
    print(f"OK {len(hashes)} quadros *_b distintos")
