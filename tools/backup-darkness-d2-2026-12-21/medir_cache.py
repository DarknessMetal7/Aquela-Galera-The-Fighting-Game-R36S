#!/usr/bin/env python3
"""Mede o cache de texturas nos PNGs REAIS (v2.38.0).

Prova do teto 116->142 ao entrar o corpo2
(71 poses/personagem nos onze (5 novos provisorios),
58 proprias da Sombra, 839 no total): bytes RGBA
(largura*altura*4, o que o SDL aloca por textura) por
personagem, pior dupla distinta, as 116 maiores de todos
(pior caso absoluto do cache) e simulacao do LRU do
motor (spriteTex/texAbreEspaco): carregar a pior dupla
inteira (142 texturas = teto exato) e reacessar as 142
em 200 voltas alternadas nao descarta nem recarrega
nada; a 143a textura distinta descarta a menos usada
recentemente, nunca uma da luta recem-reacessada.
"""
import itertools
import os
from PIL import Image

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CHARS = ["guigo", "rodolpho", "nuscas", "piu", "mushi", "alex",
         "joao-sequela", "jonathan-coutinho", "rafael-nazario",
         "gil-marvila", "paulo-vitor-pv"]
TETO = 142
MB = 1048576.0


def poses(ch):
    pasta = os.path.join(BASE, "gamedata", "sprites", ch, "skin1")
    out = {}
    for nome in sorted(os.listdir(pasta)):
        if nome.endswith(".png"):
            with Image.open(os.path.join(pasta, nome)) as im:
                out[nome[:-4]] = im.width * im.height * 4
    return out


def main():
    dados = {ch: poses(ch) for ch in CHARS}
    for ch in CHARS:
        assert len(dados[ch]) == 71, (ch, len(dados[ch]))
        print("%-9s %d poses  %6.2f MB RGBA"
              % (ch, len(dados[ch]), sum(dados[ch].values()) / MB))
    sombra = poses("sombra")
    assert len(sombra) == 58, len(sombra)
    print("%-9s %d poses  %6.2f MB RGBA"
          % ("sombra", len(sombra), sum(sombra.values()) / MB))
    total = sum(len(d) for d in dados.values()) + len(sombra)
    assert total == 839, total
    # Sombra contra um dos onze: 58 proprias + ate 71 do
    # copiado (golpes) = 129 residentes, abaixo do teto
    pior_sombra = sum(sombra.values()) + max(
        sum(d.values()) for d in dados.values())
    print("pior Sombra x copiado: %.2f MB RGBA "
          "(129 texturas, teto %d)" % (pior_sombra / MB, TETO))

    duplas = sorted(
        ((sum(dados[a].values()) + sum(dados[b].values()), a, b)
         for a, b in itertools.combinations(CHARS, 2)),
        reverse=True)
    pior, pa, pb = duplas[0]
    print("pior dupla distinta: %s+%s = %.2f MB RGBA "
          "(142 texturas = teto exato)" % (pa, pb, pior / MB))
    # espelho (mesmo personagem dos dois lados) compartilha
    # as texturas [ch][pose]: sao 71 residentes, nao 142
    espelho = max(sum(d.values()) for d in dados.values())
    print("pior espelho (compartilha cache): %.2f MB RGBA "
          "(71 texturas)" % (espelho / MB))

    todas = sorted((v for d in list(dados.values()) + [sombra]
                    for v in d.values()), reverse=True)
    print("%d maiores de todos (pior caso do cache): %.2f MB "
          "RGBA; duplicando no SDL streaming ~%.1f MB em 1 GB"
          % (TETO, sum(todas[:TETO]) / MB,
             2 * sum(todas[:TETO]) / MB))
    print("total dos 839 sprites: %.2f MB RGBA (nunca todos "
          "residentes: teto %d)" % (sum(todas) / MB, TETO))

    # --- simulacao do LRU do motor (mesma regra) ---
    cache = {}   # (ch, pose) -> ordem do ultimo uso
    relogio = [0]
    cargas = descartes = 0

    def acessa(ch, pose):
        nonlocal cargas, descartes
        relogio[0] += 1
        if (ch, pose) in cache:
            cache[(ch, pose)] = relogio[0]
            return True
        if len(cache) >= TETO:  # texAbreEspaco: sai o LRU
            vitima = min(cache, key=cache.get)
            del cache[vitima]
            descartes += 1
        cache[(ch, pose)] = relogio[0]
        cargas += 1
        return False

    # carrega a pior dupla inteira, alternando os lutadores
    for pose in sorted(dados[pa]):
        acessa(pa, pose)
        acessa(pb, pose)
    assert len(cache) == TETO and cargas == TETO and descartes == 0
    # reacesso: 200 voltas pelas 142 poses da luta
    acertos = 0
    for _ in range(200):
        for pose in sorted(dados[pa]):
            acertos += acessa(pa, pose)
            acertos += acessa(pb, pose)
    assert acertos == 200 * TETO and descartes == 0, \
        (acertos, descartes)
    print("reacesso LRU pior dupla: 200 voltas x %d poses, "
          "%d/%d acertos, %d descartes, %d recargas"
          % (TETO, acertos, 200 * TETO, descartes,
             cargas - TETO))
    # a 143a distinta (outro personagem) descarta a menos
    # usada da luta, nunca a recem-reacessada
    outro = next(ch for ch in CHARS if ch not in (pa, pb))
    menos_usada = min(cache, key=cache.get)
    mais_usada = max(cache, key=cache.get)
    acessa(outro, "idle")
    assert descartes == 1 and menos_usada not in cache
    assert mais_usada in cache and len(cache) == TETO
    print("143a textura (%s/idle): descartou a menos usada "
          "%s/%s, recem-usada %s/%s ficou"
          % (outro, menos_usada[0], menos_usada[1],
             mais_usada[0], mais_usada[1]))
    print("cache v2.38.0: teto %d provado nos PNGs reais "
          "(pior dupla %.1f MB, %d maiores %.1f MB)"
          % (TETO, pior / MB, TETO, sum(todas[:TETO]) / MB))


if __name__ == "__main__":
    main()
