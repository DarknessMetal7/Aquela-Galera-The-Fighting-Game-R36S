#!/usr/bin/env python3
"""Quadros distintos de VIRAR/DASH/ESQUIVA/TONTO + CHUTE3 (v2.37.0).

Fontes EXISTENTES, sem midia nova:
- seis: folhas corpo2-virar-dash.png (q1 costas, q2 perfil,
  q3 impulso, q4 voo, q5 queda pra tras, q6 pouso agachado) e
  corpo2-esquiva-tonto.png (q1 entrada agachada, q2 bola
  rolando, q3 saida, q4 cabeca pra tras, q5 cabeca baixa,
  q6 oscilacao) em jogo-luta-3ds/opcoes/desenho-novo-<pers>/,
  nas direcoes aprovadas Darkness D, Batuta D, Nuscas D,
  Alex D, Piu C (cordao reto/centrado), Mushi E. Excecao
  conferida: no Alex o q4 da esquiva-tonto e um avanco, nao
  tonto -- tonto dele vem do q5, tonto2 do q6 e tonto3 e
  intermediario por deformacao do q5.
- Sombra D: paineis corpo-sombra-d-a.png (q1 perfil, q4
  agachado, q5 guarda, q6 avanco) e corpo-sombra-d-b.png
  (q1 recuo, q4 ajoelhado, q5 cabeca baixa, q6 bola), com
  intermediarios por deformacao onde a folha nao tem o
  quadro (virar/dash2/esquiva/tonto3). Chute3 da Sombra NAO
  tem arquivo proprio de proposito: ela copia o golpe, entao
  veste o chute3 tingido do estilo copiado (identidade).
- chute3 dos seis: follow-through derivado do chute ativo
  aprovado/harmonizado (a perna estendida nao existe nas
  folhas de assinatura): rotacao de -4,5 graus em torno do
  pe de apoio + deformacao localizada do tronco, mesmo
  canvas/ancora do chute. Declarado derivado, nao folha.

13 poses novas no fim do enum (indices 58..70, aprovados
intactos): virar/virar2, dash/dash2/dash3/dash4,
esquiva/esquiva2/esquiva3, tonto/tonto2/tonto3, chute3.
71/personagem nos seis, 58 proprias da Sombra, 484 sprites.
Cache teto 116->142 (2x71) provado em tools/medir_cache.py.
Timing/hitboxes/dano/gameplay/save/replay/PvP intocados: so
o campo pose dos clips muda, transformacoes iguais.

Uso: python3 tools/corpo2_virar_dash_esquiva_tonto_chute_v237.py [saida]
Sem argumento escreve em gamedata/sprites/<pers>/skin1/.
Imprime a tabela (canvas, *_W, ancora) em JSON.
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import (binary_dilation, binary_fill_holes,
                           center_of_mass, find_objects, label,
                           sum_labels)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import desenho_d_darkness as dd
from corpo_andar_pular_apanhar_cair_v226 import ancora_de
from desenho_d_sombra_v232 import extrair_celula, limpar_soltos

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FOLHAS = os.path.join(BASE, "..", "..", "jogo-luta-3ds", "opcoes")

# ordem do Guigo: (folha, pasta sprite, ch)
PERSONAGENS = [
    ("darkness", "guigo", 0),
    ("batuta", "rodolpho", 1),
    ("nuscas", "nuscas", 2),
    ("alex", "alex", 5),
    ("piu", "piu", 3),
    ("mushi", "mushi", 4),
]

# pose -> (canvas_h, k magreza seis, k sombra)
CANVAS = {
    "virar": (440, 0.82, 0.66), "virar2": (440, 0.82, 0.66),
    "dash": (360, 0.88, 0.70), "dash2": (300, 0.88, 0.70),
    "dash3": (360, 0.88, 0.70), "dash4": (300, 0.88, 0.70),
    "esquiva": (300, 0.88, 0.70), "esquiva2": (260, 0.88, 0.70),
    "esquiva3": (340, 0.88, 0.70),
    "tonto": (440, 0.82, 0.66), "tonto2": (400, 0.82, 0.66),
    "tonto3": (400, 0.82, 0.66),
}
# pose -> (folha corpo2, quadro 1..6)
MAPA = {
    "virar": ("virar-dash", 1), "virar2": ("virar-dash", 2),
    "dash": ("virar-dash", 3), "dash2": ("virar-dash", 4),
    "dash3": ("virar-dash", 5), "dash4": ("virar-dash", 6),
    "esquiva": ("esquiva-tonto", 1),
    "esquiva2": ("esquiva-tonto", 2),
    "esquiva3": ("esquiva-tonto", 3),
    "tonto": ("esquiva-tonto", 4),
    "tonto2": ("esquiva-tonto", 5),
    "tonto3": ("esquiva-tonto", 6),
}
# Alex: q4 e avanco; tonto=q5, tonto2=q6, tonto3=deform(q5)
MAPA_ALEX = {"tonto": ("esquiva-tonto", 5),
             "tonto2": ("esquiva-tonto", 6)}
# Sombra: pose -> (painel a/b, quadro, deformacao ou None)
MAPA_SOMBRA = {
    "virar": ("a", 1, (-10, 2, -6)),
    "virar2": ("a", 5, None),
    "dash": ("a", 2, None),
    "dash2": ("a", 3, (12, -4, 8)),
    "dash3": ("b", 1, None),
    "dash4": ("a", 4, None),
    "esquiva": ("a", 4, (-8, 4, -6)),
    "esquiva2": ("b", 6, None),
    "esquiva3": ("b", 4, None),
    "tonto": ("b", 1, None),
    "tonto2": ("b", 5, None),
    "tonto3": ("b", 5, (10, -3, 7)),
}


def extrair_folha(caminho):
    """6 quadros da folha corpo2: matte por distancia do fundo
    + pixel mais escuro que o fundo, componentes agrupados
    por centro x, sem sombra do chao."""
    src = Image.open(caminho).convert("RGB")
    a = np.asarray(src).astype(float)
    borda = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                            a[:, :6].reshape(-1, 3),
                            a[:, -6:].reshape(-1, 3)])
    bg = np.median(borda, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(2))
    lum = a.mean(2)
    alpha = np.maximum(np.clip((dist - 6) / 14, 0, 1),
                       np.clip((21 - lum) / 9, 0, 1))
    mask = alpha > 0.4
    lab, n = label(mask)
    tamanhos = sum_labels(mask, lab, range(1, n + 1))
    centros = center_of_mass(mask, lab, range(1, n + 1))
    caixas = find_objects(lab)
    comps = []
    for i in range(1, n + 1):
        caixa = caixas[i - 1]
        if tamanhos[i - 1] < 500 or caixa[0].stop - caixa[0].start < 40:
            continue
        comps.append([i, int(tamanhos[i - 1]), centros[i - 1][1]])
    comps.sort(key=lambda c: -c[1])
    principais = sorted(comps[:6], key=lambda c: c[2])
    assert len(principais) == 6, (caminho, len(principais))
    quadros = []
    for idx, (cid, _tam, cx) in enumerate(principais):
        keep = lab == cid
        dil = binary_dilation(keep, iterations=6)
        for c in comps[6:]:
            if abs(c[2] - cx) < 170 and (dil & (lab == c[0])).any():
                keep |= lab == c[0]
        keepd = binary_dilation(keep, iterations=2)
        holes = binary_fill_holes(keep) & ~keep
        hlab, hn = label(holes)
        filled = keep.copy()
        if hn:
            htam = sum_labels(holes, hlab, range(1, hn + 1))
            # nao preencher o vao entre as pernas (fundo
            # fechado pela sombra do chao): so buracos
            # pequenos e longe da base
            caixas_h = find_objects(hlab)
            pequenos = [i + 1 for i in range(hn)
                        if htam[i] < 250 and
                        caixas_h[i][0].stop < 0.8 * mask.shape[0]]
            filled |= np.isin(hlab, pequenos)
        al = np.where(keepd, alpha, 0)
        al = np.where(filled, np.maximum(al, 0.97), al)
        # sombra do chao entre as pernas: cor do fundo na
        # metade inferior nao e corpo
        fundo = (dist < 28) & (lum < 45)
        fundo[:al.shape[0] // 2] = False
        al = np.where(fundo, 0, al)
        band = slice(al.shape[0] - 24, al.shape[0])
        corpo = (lum[band] > 42) & (al[band] > 0.5)
        cols = binary_dilation(corpo.any(0), iterations=6)
        al[band] = np.where((lum[band] < 24) & ~cols[None, :], 0,
                            al[band])
        im = Image.fromarray(
            np.dstack([a, al * 255]).astype(np.uint8), "RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        quadros.append(im)
    return quadros


ALT = {"virar": 216, "virar2": 216, "dash": 170,
       "dash2": 150, "dash3": 180, "dash4": 150,
       "esquiva": 150, "esquiva2": 130, "esquiva3": 170,
       "tonto": 216, "tonto2": 200, "tonto3": 200}
ANC_FIXA = {("alex", "esquiva3"): 55,
            ("sombra", "virar2"): 48,
            ("sombra", "dash3"): 50,
            ("sombra", "esquiva3"): 55,
            ("sombra", "tonto2"): 55,
            ("sombra", "tonto3"): 55}


def encaixar_pose(im, pose, k, pasta="", altura_ref=440):
    ch_h = CANVAS[pose][0]
    anc = ancora_de(im, pose)
    if (pasta, pose) in ANC_FIXA:
        anc = ANC_FIXA[(pasta, pose)] / 100.0
    # escala pela altura do quadro na folha: corpo baixo
    # (ajoelhado/voo) nao enche o canvas nem vira gigante
    esc = (216.0 * im.height / altura_ref) / ALT[pose]
    esc = min(1.0, max(0.5, esc))
    cw = dd.largura_natural(im, ch_h, esc)
    out = dd.encaixar(im, cw, ch_h, anc, anc, esc)
    arr = np.asarray(out).copy()
    arr[arr[:, :, 3] < 8, :3] = 0
    out = Image.fromarray(arr, "RGBA")
    return out, cw, int(round(cw * k)), int(round(anc * 100))


def chute3(pasta):
    """Follow-through derivado do chute ativo aprovado."""
    caminho = os.path.join(BASE, "gamedata", "sprites", pasta,
                           "skin1", "chute.png")
    im = Image.open(caminho).convert("RGBA")
    # gira -4,5 graus (horario: perna estendida desce) em
    # torno do pe de apoio (ancora do chute, base)
    anc = ancora_de(im, "chute")
    centro = (anc * im.width, im.height * 0.96)
    girado = im.rotate(-4.5, resample=Image.BICUBIC,
                       center=centro, fillcolor=(0, 0, 0, 0))
    kk = 383 / im.height
    out = dd.deformar(girado, 7 * kk, 3 * kk, 5 * kk)
    arr = np.asarray(out).copy()
    arr[arr[:, :, 3] < 8, :3] = 0
    return Image.fromarray(arr, "RGBA")


def main():
    saida_base = sys.argv[1] if len(sys.argv) > 1 else None
    tabela = {}
    for folha, pasta, ch in PERSONAGENS:
        folhas = {}
        for tipo in ("virar-dash", "esquiva-tonto"):
            folhas[tipo] = extrair_folha(os.path.join(
                FOLHAS, "desenho-novo-" + folha,
                "corpo2-%s.png" % tipo))
        saida = (os.path.join(saida_base, pasta) if saida_base else
                 os.path.join(BASE, "gamedata", "sprites", pasta,
                              "skin1"))
        os.makedirs(saida, exist_ok=True)
        tabela[pasta] = {"ch": ch, "poses": {}}
        mapa = dict(MAPA)
        if pasta == "alex":
            mapa.update(MAPA_ALEX)
        for pose, (tipo, q) in mapa.items():
            im = folhas[tipo][q - 1]
            if pasta == "alex" and pose == "tonto3":
                kk = CANVAS[pose][0] / im.height
                # tonto3 do Alex: deformacao do q5 (tonto)
                im = dd.deformar(folhas[tipo][4], -12 * kk,
                                 4 * kk, -8 * kk)
                im = im.crop(im.getchannel("A").getbbox())
            ref = (folhas["virar-dash"][0].height
                   if tipo == "virar-dash" else
                   folhas["esquiva-tonto"][4 if pasta == "alex"
                                           else 3].height)
            out, cw, w, anc = encaixar_pose(
                im, pose, CANVAS[pose][1], pasta, ref)
            out.save(os.path.join(saida, pose + ".png"))
            tabela[pasta]["poses"][pose] = {
                "canvas": [cw, CANVAS[pose][0]], "W": w,
                "anc": anc, "fonte": "corpo2-%s q%d" % (tipo, q)}
            print("%s %s: corpo2-%s q%d canvas %dx%d W %d "
                  "ancora %d" % (pasta, pose, tipo, q, cw,
                                 CANVAS[pose][0], w, anc))
        out = chute3(pasta)
        out.save(os.path.join(saida, "chute3.png"))
        tabela[pasta]["poses"]["chute3"] = {
            "canvas": list(out.size), "W": 0, "anc": 0,
            "fonte": "derivado do chute aprovado"}
        print("%s chute3: derivado do chute canvas %s"
              % (pasta, out.size))
    # Sombra D (paineis a/b, 6 paineis de 2048/6)
    paineis = {}
    for painel in ("a", "b"):
        caminho = os.path.join(FOLHAS, "desenho-novo-sombra",
                               "corpo-sombra-d-%s.png" % painel)
        src = Image.open(caminho).convert("RGB")
        a = np.asarray(src).astype(float)
        borda = np.concatenate([a[:6].reshape(-1, 3),
                                a[-6:].reshape(-1, 3),
                                a[:, :6].reshape(-1, 3),
                                a[:, -6:].reshape(-1, 3)])
        bg = np.median(borda, axis=0)
        cols = [int(round(i * 2048 / 6)) for i in range(7)]
        paineis[painel] = [extrair_celula(a, bg, cols[j],
                                          cols[j + 1], 0, 512)
                           for j in range(6)]
    saida = (os.path.join(saida_base, "sombra") if saida_base else
             os.path.join(BASE, "gamedata", "sprites", "sombra",
                          "skin1"))
    os.makedirs(saida, exist_ok=True)
    tabela["sombra"] = {"ch": 6, "poses": {}}
    for pose, (painel, q, defo) in MAPA_SOMBRA.items():
        im = limpar_soltos(paineis[painel][q - 1])
        if pose == "esquiva2":
            # elipse do chao do painel: fora (o jogo desenha
            # a sombra dele)
            im = im.crop((0, 0, im.width,
                          int(im.height * 0.93)))
            im = im.crop(im.getchannel("A").getbbox())
        if defo:
            kk = CANVAS[pose][0] / im.height
            im = dd.deformar(im, defo[0] * kk, defo[1] * kk,
                             defo[2] * kk)
            im = im.crop(im.getchannel("A").getbbox())
        out, cw, w, anc = encaixar_pose(
            im, pose, CANVAS[pose][2], "sombra",
            paineis["a"][4].height)
        out.save(os.path.join(saida, pose + ".png"))
        tabela["sombra"]["poses"][pose] = {
            "canvas": [cw, CANVAS[pose][0]], "W": w, "anc": anc,
            "fonte": "corpo-sombra-d-%s q%d%s"
                     % (painel, q, " deform" if defo else "")}
        print("sombra %s: painel %s q%d canvas %dx%d W %d "
              "ancora %d" % (pose, painel, q, cw,
                             CANVAS[pose][0], w, anc))
    print("TABELA_JSON " + json.dumps(tabela))


if __name__ == "__main__":
    main()
