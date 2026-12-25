#!/usr/bin/env python3
"""Render-espelho 470: os 5 novos lutadores (PROVISORIO).

Sprites derivados por paleta/silhueta/contorno dos frames
existentes, sem foto local nem folha A-E aprovada: rosto
NAO definitivo, aguardando veredito do Guigo um de cada
vez. Mesma altura pra todos (Jonathan gordinho, Rafael
magrao), idle + especial de cada um.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NOVOS = [
    ("joao-sequela", "JOAO SEQUELA", "Agente Seco - zoner"),
    ("jonathan-coutinho", "JONATHAN", "Coutinho - grappler"),
    ("rafael-nazario", "RAFAEL", "Nazario - keepaway"),
    ("gil-marvila", "GIL MARVILA", "Junior - provisorio"),
    ("paulo-vitor-pv", "PAULO VITOR", "PV - provisorio"),
]
W, H = 1280, 620
ALT = 400  # altura exibida igual pra todos


def fonte(tam):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, tam)
    return ImageFont.load_default()


def sprite(ch, pose):
    p = os.path.join(BASE, "gamedata", "sprites", ch,
                     "skin1", pose + ".png")
    im = Image.open(p).convert("RGBA")
    escala = ALT / im.height
    return im.resize((max(1, int(im.width * escala)), ALT),
                     Image.LANCZOS)


def main():
    img = Image.new("RGB", (W, H), (18, 14, 28))
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 92, W, H], fill=(34, 26, 52))
    d.line([0, H - 92, W, H - 92], fill=(168, 85, 247), width=3)
    d.text((W // 2, 34), "AQUELA GALERA - 5 NOVOS LUTADORES",
           font=fonte(34), fill=(250, 204, 21), anchor="mm")
    d.text((W // 2, 72),
           "ARTE PROVISORIA - aguardando folha A-E e veredito do Guigo",
           font=fonte(22), fill=(244, 114, 182), anchor="mm")
    col = W // 5
    for i, (ch, nome, sub) in enumerate(NOVOS):
        cx = col * i + col // 2
        idle = sprite(ch, "idle")
        caixa = idle.getbbox()
        if caixa:
            idle = idle.crop(caixa)
            idle = idle.resize(
                (max(1, int(idle.width * ALT / idle.height)), ALT),
                Image.LANCZOS)
        img.paste(idle, (cx - idle.width // 2, H - 92 - ALT), idle)
        d.text((cx, H - 66), nome, font=fonte(24),
               fill=(255, 255, 255), anchor="mm")
        d.text((cx, H - 34), sub, font=fonte(18),
               fill=(196, 181, 253), anchor="mm")
    saida = os.path.join(BASE, "renders",
                         "470-novos-lutadores-provisorio.png")
    img.save(saida)
    print(saida, img.size)


if __name__ == "__main__":
    main()
