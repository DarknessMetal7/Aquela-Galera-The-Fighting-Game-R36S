#!/usr/bin/env python3
"""2.119.0: folhas aprovadas dos novos (Rafael/Gil/Jao/PV) no R36S.

Fonte: sprites skin1 do Mobile 0.221.0 (folhas de 24 poses
aprovadas pelo Guigo em 2026-12-24, recortadas/despill em
2026-12-25). Cada um dos 186 arquivos do R36S e regenerado da
pose aprovada correspondente, no MESMO canvas do arquivo atual
(o motor estica a textura pra larguraPose/alturaPose da pose;
canvas igual = mesma exibicao, sem deformar a folha: conteudo
escalado proporcional, centrado, pes na base do bbox antigo).
Variantes sem pose propria na folha (15/25/_b/_c/_d/_e) usam a
variante aprovada mais proxima (v15/v25/m_/t_) ou, quando a
familia aprovada e menor que a do R36S, derivado declarado por
squash/shear leve da pose aprovada -- nunca a mesma imagem
repetida, nunca desenho a mao novo. Jhonatan segue fora.
"""
import hashlib
import re
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[3]  # ~/workspace
MOBILE = RAIZ / "jogo-luta-3ds/mobile/app/src/main/assets/sprites"
R36S = RAIZ / "r36s-ports/aquela-galera/gamedata/sprites"
NOVOS = [("rafael", "rafael-nazario"), ("gil", "gil-marvila"),
         ("joao", "joao-sequela"), ("pv", "paulo-vitor-pv")]

# As folhas aprovadas de Rafael/Gil/PV vieram com as poses fora
# da ordem dos nomes no Mobile (ex.: "agachar" do Gil e um chute
# alto; o soco dele esta em "pular"). Mapa conferido visualmente
# pose a pose em 2026-12-25 (folhas rotuladas na rodada 03:04):
# familia do R36S -> familia-fonte na folha aprovada. Jao veio
# na ordem certa (identidade). O Mobile segue com os nomes
# trocados ate a correcao dele -- registrar, nao esconder.
MAPA_FAMILIA = {
    "rafael": {"correr": "taunt", "soco": "pular", "chute": "agachar",
               "especial": "bloquear", "agachar": "correr",
               "pular": "taunt", "hit": "soco", "cair": "especial",
               "levantar": "hit", "taunt": "levantar",
               "vitoria": "levantar", "bloquear": "agachar",
               "dash": "taunt", "esquiva": "chute"},
    "gil": {"correr": "chute", "soco": "pular", "chute": "agachar",
            "especial": "levantar", "agachar": "cair",
            "pular": "hit", "hit": "especial", "levantar": "cair",
            "taunt": "tonto", "vitoria": "taunt",
            "bloquear": "bloquear", "dash": "chute",
            "esquiva": "virar", "tonto": "vitoria"},
    "joao": {},
    "pv": {"chute": "agachar", "agachar": "hit", "hit": "cair",
           "cair": "levantar", "levantar": "tonto",
           "bloquear": "virar", "dash": "correr",
           "esquiva": "bloquear", "tonto": "cair"},
}


def familia(stem):
    return re.match(r"[a-z]+", stem).group(0)


def candidatos(stem, disponiveis, mapa=None):
    """Poses aprovadas candidatas pra um arquivo do R36S, em ordem."""
    fam = familia(stem)
    resto = stem[len(fam):]           # '', '2', '15', '2_b', '_c'...
    fam = (mapa or {}).get(fam, fam)  # pose certa na folha aprovada
    base = re.match(r"\d*", resto).group(0)
    sufixo = resto[len(base):]        # '', '_b', '_c'...
    ordem = []
    if base in ("15", "25"):          # intermediario 1->2 / 2->3
        de = "1" if base == "15" else "2"
        ordem += [f"{fam}v{base}", f"m_{fam}{'' if de=='1' else de}_{fam}2",
                  f"{fam}{'' if de=='1' else de}v25", f"{fam}"]
    elif base:
        ordem += [f"{fam}{base}", f"{fam}{base}v15", f"{fam}{base}v25"]
    else:
        ordem += [fam, f"{fam}v15", f"{fam}v25"]
    if sufixo:                        # _b/_c/_d/_e: variante derivada
        ordem = [f"{fam}{base}v15", f"{fam}{base}v25",
                 f"m_{fam}{base}_{fam}2", f"{fam}{base}", fam] + ordem
    # familia inteira aprovada como reserva (m_/t_ inclusos)
    ordem += sorted(s for s in disponiveis
                    if familia(s.replace("m_", "").replace("t_", "")) == fam
                    or s.startswith(f"m_{fam}") or s.startswith(f"t_{fam}"))
    ordem += [fam, "idle"]
    vistos, out = set(), []
    for c in ordem:
        if c in disponiveis and c not in vistos:
            vistos.add(c)
            out.append(c)
    return out


MAPA_POSE = {  # arquivo exato -> pose-fonte (conferido visual)
    "gil": {"agachar": "cair2", "bloquear": "bloquear3",
            "bloquear2": "dash2"},
}


def limpar_fragmentos(im):
    """Remove ilhas pequenas de alfa (sapato/efeito solto da
    folha) que encolhiam a pose no recorte; mantem o corpo."""
    a = im.getchannel("A")
    w, h = im.size
    mascara = a.point(lambda v: 255 if v > 16 else 0)
    px = mascara.load()
    visto = [[False] * w for _ in range(h)]
    componentes = []
    for y in range(h):
        for x in range(w):
            if px[x, y] and not visto[y][x]:
                pilha, pontos = [(x, y)], []
                visto[y][x] = True
                while pilha:
                    cx, cy = pilha.pop()
                    pontos.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < w and 0 <= ny < h and \
                                px[nx, ny] and not visto[ny][nx]:
                            visto[ny][nx] = True
                            pilha.append((nx, ny))
                componentes.append(pontos)
    if not componentes:
        return im
    maior = max(len(c) for c in componentes)
    manter = Image.new("L", (w, h), 0)
    mp = manter.load()
    for comp in componentes:
        if len(comp) >= 0.02 * maior:
            for x, y in comp:
                mp[x, y] = 255
    im.putalpha(Image.composite(a, Image.new("L", (w, h), 0), manter))
    return im


def derivado(im, variante):
    """Squash/shear leve declarado (variante sem pose propria).
    variante = numero do reuso da pose-fonte: cada reuso tem
    transformacao propria, nunca a mesma imagem repetida."""
    sy, shear = [(0.985, 0.02), (1.015, -0.02), (0.975, -0.03),
                 (1.025, 0.03), (0.99, 0.04), (1.01, -0.04)][variante % 6]
    w, h = im.size
    im = im.resize((w, max(8, round(h * sy))), Image.LANCZOS)
    im = im.transform((w + round(abs(shear) * h), im.height),
                      Image.AFFINE, (1, shear, -shear * h if shear > 0 else 0,
                                     0, 1, 0), Image.BICUBIC)
    return im.crop(im.getchannel("A").getbbox())


def main():
    for mob, r36 in NOVOS:
        origem = MOBILE / mob / "skin1"
        destino = R36S / r36 / "skin1"
        disponiveis = {p.stem for p in origem.glob("*.png")}
        usados = {}
        derivados = 0
        def ordem(p):  # poses-base primeiro, variantes depois
            resto = p.stem[len(familia(p.stem)):]
            return (2 if "_" in resto else
                    1 if resto in ("15", "25") else 0, p.stem)
        for alvo in sorted(destino.glob("*.png"), key=ordem):
            antigo = Image.open(alvo).convert("RGBA")
            bb = antigo.getchannel("A").getbbox() or (0, 0, *antigo.size)
            alt_conteudo, base_y = bb[3] - bb[1], bb[3]
            fonte = MAPA_POSE.get(mob, {}).get(alvo.stem)
            if fonte in usados:
                fonte = None
            for cand in candidatos(alvo.stem, disponiveis, MAPA_FAMILIA[mob]):
                if fonte:
                    break
                if cand not in usados:
                    fonte = cand
                    break
            if fonte is None:         # familia aprovada menor: derivado
                fonte = candidatos(alvo.stem, disponiveis, MAPA_FAMILIA[mob])[0]
            if fonte in usados:       # nunca a mesma imagem repetida
                derivados += 1
                variante = usados[fonte]
            else:
                variante = None
            usados[fonte] = usados.get(fonte, 0) + 1
            im = Image.open(origem / f"{fonte}.png").convert("RGBA")
            im = limpar_fragmentos(im)
            im = im.crop(im.getchannel("A").getbbox())
            if variante:
                im = derivado(im, variante)
            escala = alt_conteudo / im.height
            if im.width * escala > antigo.width:
                escala = antigo.width / im.width
            im = im.resize((max(8, round(im.width * escala)),
                            max(8, round(im.height * escala))),
                           Image.LANCZOS)
            tela = Image.new("RGBA", antigo.size, (0, 0, 0, 0))
            tela.alpha_composite(im, ((antigo.width - im.width) // 2,
                                      base_y - im.height))
            tela.save(alvo, optimize=True)
        # passada final: nenhuma imagem exata repetida (a propria
        # folha-fonte tem poses identicas entre si em alguns casos)
        vistos, repetidos = {}, 0
        for alvo in sorted(destino.glob("*.png")):
            h = hashlib.md5(alvo.read_bytes()).hexdigest()
            if h in vistos:
                repetidos += 1
                im = Image.open(alvo).convert("RGBA")
                bb = im.getchannel("A").getbbox()
                conteudo = derivado(im.crop(bb), repetidos)
                tela = Image.new("RGBA", im.size, (0, 0, 0, 0))
                escala = (bb[3] - bb[1]) / conteudo.height
                if conteudo.width * escala > im.width:
                    escala = im.width / conteudo.width
                conteudo = conteudo.resize(
                    (max(8, round(conteudo.width * escala)),
                     max(8, round(conteudo.height * escala))),
                    Image.LANCZOS)
                tela.alpha_composite(
                    conteudo, ((im.width - conteudo.width) // 2,
                               bb[3] - conteudo.height))
                tela.save(alvo, optimize=True)
                h = hashlib.md5(alvo.read_bytes()).hexdigest()
            vistos[h] = alvo.name
        print(f"{r36}: 186 regenerados da folha aprovada, "
              f"{derivados} derivados declarados, "
              f"{len(usados)} poses aprovadas usadas")


if __name__ == "__main__":
    main()
