#!/usr/bin/env python3
"""v1.7.0 (pedidos do Guigo, 2026-12-17):

1) BOCA ORIGINAL NITIDA: restaura os 430 sprites originais de
   sprites-antes-expressoes.zip (backup do Mobile) por cima de
   piu/alex/mushi/rodolpho. As expressoes redesenhadas (v2/v3)
   foram rejeitadas ("ta com borrao", "ta estranho"): a boca volta
   a ser a ORIGINAL do sprite, sem redesenho e sem overlay por
   codigo. As poses que nao estao no zip (taunt/vitoria e as que
   a expressao nunca tocou: boca coberta/aberta) ja estavam com a
   boca original e nao sao mexidas -- exceto o torso do Alex.

2) ALEX PALETO MAFIA: depois de restaurar (o backup traz a camisa
   de metal antiga), repinta o TORSO do Alex nas 30 poses x 5
   skins: paleto normal estilo Poderoso Chefao -- preto/cinza bem
   escuro, camisa branca, gravata escura estreita, lapelas com
   contorno firme, sem estampa. Rosto/barba/bandana/jeans/tenis
   preservados pixel a pixel (so pixel de camisa/paleto muda:
   escuro neutro, estampa clara neutra, vinho da v1.6.3 ou branco
   da camiseta, dentro da faixa do tronco e no maior trecho
   continuo da linha -- a perna levantada do chute fica fora).
   Corpo normal vem do motor (largura do Darkness, 1.6.3).

Backup do estado anterior (so na 1a rodada, nunca sobrescreve):
tools/sprites-antes-boca-original-paleto-mafia.zip
Fonte dos originais (somente leitura):
../../jogo-luta-3ds/mobile/tools/sprites-antes-expressoes.zip
(nao havia corrigir_alex_paleto_mafia.py no Mobile quando isto
rodou; ferramenta propria deste port.)
"""
import io
import os
import zipfile

import numpy as np
from PIL import Image
from scipy import ndimage

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPRITES = os.path.join(BASE, "gamedata", "sprites")
ORIGINAIS = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "mobile",
                         "tools", "sprites-antes-expressoes.zip")
BACKUP = os.path.join(BASE, "tools",
                      "sprites-antes-boca-original-paleto-mafia.zip")
POSES = ["idle", "idle2", "idle3", "andar", "andar2", "andar3",
         "correr", "correr2", "correr3", "pular", "pular2", "soco2",
         "soco", "chute2", "chute", "especial2", "especial", "hit2",
         "hit", "bloquear", "bloquear2", "agachar", "agachar2",
         "cair", "cair2", "levantar", "taunt", "taunt2", "vitoria",
         "vitoria2"]
# faixa vertical do tronco (fracao da altura), mesma da v1.6.3
BANDA = {"vitoria": (0.26, 0.65), "agachar": (0.14, 0.57),
         "agachar2": (0.14, 0.57), "levantar": (0.14, 0.59),
         "bloquear": (0.14, 0.55), "cair2": (0.10, 0.58)}


def _candidato(p):
    """Pixel pintavel de camisa/paleto (nunca pele/jeans/bandana)."""
    r, g, b, a = p
    if a <= 20:
        return False
    v, sat = max(r, g, b), max(r, g, b) - min(r, g, b)
    if b > r + 12:            # jeans/bandana azuis
        return False
    if v < 115 and sat < 50:  # camisa preta / paleto escuro
        return True
    if sat < 55 and r - b < 30:  # estampa/camisa (pele palida
        return True              # da skin4 tem r-b maior)
    if (40 < r < 165 and r > g + 25 and g < 75 and b > 0.32 * r):
        return True           # vinho v1.6.3 (pele vermelha da
    return False              # skin5 tem b baixo: fica fora)


def _trecho(p):
    """Pixel que DEFINE o trecho do tronco: so escuro neutro ou
    vinho. Claro neutro (dentes, estampa, camisa branca) NAO
    define trecho -- senao a faixa sobe ate a boca e o centro
    da linha pula (foi o defeito da 1a rodada: zigzag branco)."""
    r, g, b, a = p
    if a <= 20 or b > r + 12:
        return False
    v, sat = max(r, g, b), max(r, g, b) - min(r, g, b)
    if v < 115 and sat < 50:
        return True
    return r > 40 and r > g + 25 and r < 185 and g < 95


def _cor(px, x, y, centro, larg, t):
    _cor_eixo(px, x, y, x, centro, larg, t)


def _cor_eixo(px, x, y, pos, centro, larg, t):
    """Terno fechado estilo Poderoso Chefao: camisa branca so no
    triangulo do pescoco (topo da faixa), gravata escura curta
    dentro dele, lapelas com contorno firme descendo ate o botao
    e, embaixo, paleto fechado com linha central e botoes. Nada
    de faixa branca longa (lia como listra esportiva)."""
    r, g, b, a = px[x, y]
    if not _candidato((r, g, b, a)):
        return
    v = max(r, g, b)
    # meia-abertura do V: abre no pescoco, fecha no botao (t=0.42)
    meia = larg * 0.20 * max(0.0, 1.0 - t / 0.5)
    d = abs(pos - centro)
    if meia > 3 and d <= max(1.8, larg * 0.02):      # gravata
        luz = 24 + (v if v < 115 else 60) * 0.2
        px[x, y] = (int(luz), int(luz), int(luz + 10), a)
    elif meia > 3 and d <= meia:                     # camisa branca
        luz = 222 + (v if v < 115 else 90) * 0.16
        px[x, y] = (int(min(250, luz)), int(min(248, luz - 3)),
                    int(min(242, luz - 9)), a)
    elif meia > 3 and d <= meia + 3:                 # lapela firme
        px[x, y] = (16, 16, 22, a)
    elif t >= 0.5 and d <= 1.6:                     # fechamento
        px[x, y] = (18, 18, 24, a)
    else:                                            # paleto escuro
        base = 40 + (v if v < 115 else 70) * 0.55
        if r > g + 25:                               # vinho achata
            base = 42 + r * 0.3
        base = min(base, 96)
        px[x, y] = (int(base * 0.94), int(base),
                    int(min(108, base * 1.14)), a)


def _mascara_tronco(im, pose):
    """Maior componente conexo de pixel de camisa/paleto na faixa
    do tronco (metodo da mascara da camiseta do Mobile): a camisa
    preta+estampa (ou paleto vinho+camisa branca) e um bloco so;
    dentes/olhos/punho sao componentes pequenos separados e nao
    puxam o centro da linha. Buracos internos (estampa/pele do
    braco sobre o peito) preenchidos."""
    arr = np.array(im).astype(int)
    h, w = arr.shape[:2]
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    v = arr[:, :, :3].max(2)
    sat = v - arr[:, :, :3].min(2)
    yy, xx = np.mgrid[0:h, 0:w]
    if pose == "cair":
        faixa = (xx >= int(w * 0.12)) & (xx < int(w * 0.48))
    else:
        fa, fb = BANDA.get(pose, (0.14, 0.50))
        faixa = (yy >= int(h * fa)) & (yy < int(h * fb))
    mask = (a > 20) & faixa & (b <= r + 12) & (
        ((v < 115) & (sat < 50)) | ((sat < 48) & (r - b < 18)) |
        ((r > 40) & (r < 165) & (r > g + 25) & (g < 75) &
         (b > 0.32 * r)))
    lab, n = ndimage.label(mask)
    if n == 0:
        return np.zeros_like(mask)
    tamanhos = ndimage.sum(mask, lab, range(1, n + 1))
    maior = 1 + int(np.argmax(tamanhos))
    comp = lab == maior
    comp = ndimage.binary_fill_holes(comp) & (a > 20) & faixa
    return comp


def _suaviza(valores):
    """Mediana de janela larga + limite de inclinacao: o centro
    do V anda no maximo ~1px por linha, sem zigzag."""
    n = len(valores)
    med = []
    for i in range(n):
        viz = sorted(valores[j] for j in range(max(0, i - 15),
                                                min(n, i + 16))
                     if valores[j] is not None)
        med.append(viz[len(viz) // 2] if viz else None)
    for i in range(1, n):
        if med[i] is not None and med[i - 1] is not None:
            med[i] = max(med[i - 1] - 1.2, min(med[i - 1] + 1.2, med[i]))
    validos = sorted(v for v in med if v is not None)
    if validos:
        gm = validos[len(validos) // 2]
        med = [None if v is None else max(gm - 12, min(gm + 12, v))
               for v in med]
    for i in range(n - 2, -1, -1):
        if med[i] is not None and med[i + 1] is not None:
            med[i] = max(med[i + 1] - 1.2, min(med[i + 1] + 1.2, med[i]))
    return med


def _achata_paleto(im, comp):
    """Some com o fantasma da estampa: o paleto pintado preservava
    a luminancia do desenho (caveira/METAL em relevo). Troca a cor
    do paleto pela versao borrada dele mesmo (blur mascarado
    normalizado, sigma 7: so pixels do paleto entram na media,
    sem vazar cor da pele/jeans pras bordas). Dobras largas
    ficam, o desenho some. Camisa/gravata/lapela nao sao tocadas."""
    arr = np.array(im).astype(float)
    v = arr[:, :, :3].max(2)
    sat = v - arr[:, :, :3].min(2)
    paleto = (arr[:, :, 2] > arr[:, :, 0]) & \
        (arr[:, :, 2] - arr[:, :, 0] < 18) & (v >= 34) & \
        (v < 118) & (sat < 38) & (arr[:, :, 3] > 20)
    paleto &= ndimage.binary_dilation(comp, iterations=6)
    # estampa clara que escapou da pintura (skin5: "METAL" rosado,
    # r-b alto demais pro candidato) dentro do tronco e abaixo do
    # triangulo da camisa: vira paleto borrado tambem
    ys = np.where(comp.any(axis=1))[0]
    yy = np.mgrid[0:arr.shape[0], 0:arr.shape[1]][0]
    estampa = comp & (v >= 110) & (sat < 85) & (arr[:, :, 3] > 20)
    if len(ys):
        estampa &= yy > ys.min() + 0.45 * (ys.max() - ys.min())
    peso = ndimage.gaussian_filter(paleto.astype(float), 7)
    peso[peso < 1e-6] = 1e-6
    for c in range(3):
        borrado = ndimage.gaussian_filter(
            arr[:, :, c] * paleto, 7) / peso
        arr[:, :, c] = np.where(paleto | estampa, borrado,
                                arr[:, :, c])
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "RGBA")


def alex_paleto_mafia(im, pose):
    im = im.convert("RGBA")
    W, H = im.size
    px = im.load()
    comp = _mascara_tronco(im, pose)
    if pose == "cair":  # deitado: linhas viram colunas
        x0, x1 = int(W * 0.12), int(W * 0.48)
        centros, larguras, faixas = [], [], []
        for x in range(x0, x1):
            ys = np.where(comp[:, x])[0]
            if len(ys) >= 20 and ys.max() - ys.min() >= 30:
                centros.append((ys.min() + ys.max()) / 2)
                larguras.append(float(ys.max() - ys.min()))
                faixas.append((int(ys.min()), int(ys.max())))
            else:
                centros.append(None); larguras.append(None)
                faixas.append(None)
        centros, larguras = _suaviza(centros), _suaviza(larguras)
        centros = [None if c is None else c + 0.07 * (l or 0)
                   for c, l in zip(centros, larguras)]
        for i in range(x1 - x0):
            if not faixas[i] or centros[i] is None:
                continue
            lo, hi = faixas[i]
            t = i / max(1, x1 - x0)
            for y in range(lo, hi + 1):
                _cor_eixo(px, x0 + i, y, y, centros[i],
                          larguras[i], t)
        return _achata_paleto(im, comp)
    fa, fb = BANDA.get(pose, (0.14, 0.50))
    y0, y1 = int(H * fa), int(H * fb)
    centros, larguras, faixas = [], [], []
    for y in range(y0, y1):
        xs = np.where(comp[y])[0]
        if len(xs) >= 20 and xs.max() - xs.min() >= 30:
            centros.append((xs.min() + xs.max()) / 2)
            larguras.append(float(xs.max() - xs.min()))
            faixas.append((int(xs.min()), int(xs.max())))
        else:
            centros.append(None); larguras.append(None)
            faixas.append(None)
    centros, larguras = _suaviza(centros), _suaviza(larguras)
    centros = [None if c is None else c + 0.07 * (l or 0)
               for c, l in zip(centros, larguras)]
    for i in range(y1 - y0):
        if not faixas[i] or centros[i] is None:
            continue
        lo, hi = faixas[i]
        t = i / max(1, y1 - y0)
        for x in range(lo, hi + 1):
            _cor(px, x, y0 + i, centros[i], larguras[i], t)
    return _achata_paleto(im, comp)


def main():
    z = zipfile.ZipFile(ORIGINAIS)
    nomes = [n for n in z.namelist() if n.endswith(".png")]
    assert len(nomes) == 430, len(nomes)
    # backup do estado atual dos arquivos que vao mudar (1a vez so)
    if not os.path.exists(BACKUP):
        with zipfile.ZipFile(BACKUP, "w", zipfile.ZIP_DEFLATED) as bk:
            for n in nomes:  # sprites/<char>/skinN/<pose>.png
                bk.write(os.path.join(BASE, "gamedata", n), n)
            for skin in range(1, 6):  # poses do Alex fora do zip
                for pose in POSES:
                    rel = f"sprites/alex/skin{skin}/{pose}.png"
                    if rel not in nomes:
                        bk.write(os.path.join(BASE, "gamedata", rel), rel)
        print("backup:", BACKUP)
    # 1) boca original: restaura os 430 byte a byte
    for n in nomes:
        destino = os.path.join(BASE, "gamedata", n)
        with open(destino, "wb") as f:
            f.write(z.read(n))
    print(f"{len(nomes)} sprites originais restaurados "
          "(piu/alex/mushi/rodolpho)")
    # poses do Alex fora do zip voltam do backup (estado v1.6.3)
    # antes de repintar: rodar de novo nao acumula pintura
    if os.path.exists(BACKUP):
        with zipfile.ZipFile(BACKUP) as bk:
            for rel in bk.namelist():
                if rel.startswith("sprites/alex/") and rel not in nomes:
                    with open(os.path.join(BASE, "gamedata", rel),
                              "wb") as f:
                        f.write(bk.read(rel))
    # 2) Alex paleto mafia nas 30 poses x 5 skins
    n = 0
    for skin in range(1, 6):
        for pose in POSES:
            p = os.path.join(SPRITES, "alex", f"skin{skin}",
                             pose + ".png")
            alex_paleto_mafia(Image.open(p), pose).save(p)
            n += 1
    print(f"Alex paleto mafia: {n} sprites (30 poses x 5 skins)")


if __name__ == "__main__":
    main()
