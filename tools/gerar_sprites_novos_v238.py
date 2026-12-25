#!/usr/bin/env python3
"""Sprites PROVISORIOS dos 5 novos lutadores (v2.38.0, local).

Sem foto local nem folha A-E aprovada: NAO inventa rosto
definitivo. Cada novo deriva dos frames existentes de um
lutador-base por transformacao de silhueta (escala
horizontal do conteudo, mesmo canvas/altura), paleta
(deslocamento de matiz das roupas/efeitos, pele preservada)
e contorno de identidade. Intermediarios (15/25) sao os do
base transformados do mesmo jeito -- declarados derivados,
nao desenho a mao quadro a quadro padrao KOF 2002.
Aguardando folha A-E e veredito do Guigo, um de cada vez.
"""
import numpy as np
from matplotlib.colors import rgb_to_hsv, hsv_to_rgb
import os
from PIL import Image, ImageFilter

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPR = os.path.join(BASE, "gamedata", "sprites")

# novo: (base, escala largura, giro de matiz graus, cor contorno, brilho)
NOVOS = {
    "joao-sequela":     ("alex",     0.96,  150, (34, 211, 238), 1.00),
    "jonathan-coutinho": ("mushi",   1.16,  -95, (250, 204, 21), 1.03),
    "rafael-nazario":   ("nuscas",   0.84,  165, (244, 114, 182), 1.05),
    "gil-marvila":      ("rodolpho", 1.00,   95, (74, 222, 128), 0.98),
    "paulo-vitor-pv":   ("piu",      0.94, -150, (249, 115, 22), 1.02),
}


def paleta(im, giro, brilho):
    a = np.asarray(im).astype(np.float64) / 255.0
    hsv = rgb_to_hsv(a[:, :, :3])
    hh, ss, vv = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    pele = (hh > 0.02) & (hh < 0.13) & (ss > 0.18) & (ss < 0.72) & (vv > 0.35)
    gira = (~pele) & (ss > 0.16) & (a[:, :, 3] > 0)
    hh = np.where(gira, (hh + giro / 360.0) % 1.0, hh)
    ss = np.where(gira, np.minimum(1.0, ss * 1.08), ss)
    vv = np.minimum(1.0, vv * brilho)
    rgb = hsv_to_rgb(np.dstack([hh, ss, vv]))
    saida = np.dstack([rgb, a[:, :, 3]])
    return Image.fromarray((saida * 255).astype(np.uint8), "RGBA")


def transforma(im, escala, giro, cor, brilho):
    im = im.convert("RGBA")
    w, h = im.size
    caixa = im.getchannel("A").getbbox()
    if caixa and escala != 1.0:
        conteudo = im.crop(caixa)
        novo_w = max(1, int(round(conteudo.width * escala)))
        conteudo = conteudo.resize((novo_w, conteudo.height),
                                   Image.LANCZOS)
        cx = (caixa[0] + caixa[2]) // 2
        tela = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        tela.alpha_composite(conteudo, (cx - novo_w // 2, caixa[1]))
        im = tela
    im = paleta(im, giro, brilho)
    # contorno de identidade: silhueta dilatada atras do corpo
    alfa = im.getchannel("A")
    dilatado = alfa.filter(ImageFilter.MaxFilter(7))
    fundo = Image.new("RGBA", (w, h), cor + (255,))
    fundo.putalpha(dilatado)
    fundo.alpha_composite(im)
    return fundo


def main():
    for novo, (base, escala, giro, cor, brilho) in NOVOS.items():
        origem = os.path.join(SPR, base, "skin1")
        destino = os.path.join(SPR, novo, "skin1")
        os.makedirs(destino, exist_ok=True)
        nomes = sorted(n for n in os.listdir(origem)
                       if n.endswith(".png"))
        assert len(nomes) == 71, (base, len(nomes))
        for nome in nomes:
            with Image.open(os.path.join(origem, nome)) as im:
                saida = transforma(im, escala, giro, cor, brilho)
            saida.save(os.path.join(destino, nome), optimize=True)
        print(novo, "base", base, len(nomes), "sprites provisorios")


if __name__ == "__main__":
    main()
