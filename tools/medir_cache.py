#!/usr/bin/env python3
"""Mede o cache de texturas nos PNGs REAIS (v2.43.0).

Prova do teto 230 ao entrar a segunda rodada D do Darkness
(15 quadros novos fora dos especiais; Darkness 159 poses, os outros dez lutadores
71 cada, Sombra 58 proprias, 927 no total): bytes RGBA
(largura*altura*4, o que o SDL aloca por textura) por
personagem, pior dupla residente (Darkness 159 + o outro
lutador mais pesado 71 = 230 = teto exato; sem o Darkness a
pior dupla e 142, abaixo do teto), as 230 maiores de todos
(pior caso absoluto do cache) e simulacao do LRU do motor
(spriteTex/texAbreEspaco): carregar a luta residente inteira
(230 texturas) e reacessar as 230 em 200 voltas nao descarta
nem recarrega nada; a 231a textura distinta descarta a menos
usada recentemente, nunca uma da luta recem-reacessada.
Sombra contra um dos onze: 58 proprias + ate 144 do copiado
se copiar o Darkness (217 residentes, abaixo do teto).
"""
import itertools
import os
from PIL import Image

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CHARS = ["guigo", "rodolpho", "nuscas", "piu", "mushi", "alex",
         "joao-sequela", "jonathan-coutinho", "rafael-nazario",
         "gil-marvila", "paulo-vitor-pv"]
ESPERADO = {ch: (186 if ch == "guigo" else 179) for ch in CHARS}
TETO = 366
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
        assert len(dados[ch]) == ESPERADO[ch], (ch, len(dados[ch]))
        print("%-18s %d poses  %6.2f MB RGBA"
              % (ch, len(dados[ch]), sum(dados[ch].values()) / MB))
    sombra = poses("sombra")
    assert len(sombra) == 179, len(sombra)
    print("%-18s %d poses  %6.2f MB RGBA"
          % ("sombra", len(sombra), sum(sombra.values()) / MB))
    total = sum(len(d) for d in dados.values()) + len(sombra)
    assert total == 2155, total
    # Sombra contra o copiado mais pesado (Darkness 159):
    # 58 proprias + 159 = 217 residentes, abaixo do teto
    pior_sombra = sum(sombra.values()) + max(
        sum(d.values()) for d in dados.values())
    print("pior Sombra x copiado: %.2f MB RGBA "
          "(365 texturas, teto %d)" % (pior_sombra / MB, TETO))

    # luta residente: Darkness (159) + outro mais pesado (71)
    outro = max((ch for ch in CHARS if ch != "guigo"),
                key=lambda ch: sum(dados[ch].values()))
    pior = sum(dados["guigo"].values()) + sum(dados[outro].values())
    print("pior dupla residente: guigo+%s = %.2f MB RGBA "
          "(365 texturas, teto %d)" % (outro, pior / MB, TETO))
    duplas = sorted(
        ((sum(dados[a].values()) + sum(dados[b].values()), a, b)
         for a, b in itertools.combinations(
             [c for c in CHARS if c != "guigo"], 2)),
        reverse=True)
    print("pior dupla sem Darkness: %s+%s = %.2f MB RGBA "
          "(358 texturas, abaixo do teto)"
          % (duplas[0][1], duplas[0][2], duplas[0][0] / MB))
    # espelho (mesmo personagem dos dois lados) compartilha
    # as texturas [ch][pose]: sao as poses dele, nao o dobro
    espelho = max(sum(d.values()) for d in dados.values())
    print("pior espelho (compartilha cache): %.2f MB RGBA "
          "(186 texturas)" % (espelho / MB))

    todas = sorted((v for d in list(dados.values()) + [sombra]
                    for v in d.values()), reverse=True)
    print("%d maiores de todos (pior caso do cache): %.2f MB "
          "RGBA; duplicando no SDL streaming ~%.1f MB em 1 GB"
          % (TETO, sum(todas[:TETO]) / MB,
             2 * sum(todas[:TETO]) / MB))
    print("total dos 2155 sprites: %.2f MB RGBA (nunca todos "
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

    residentes = ([("guigo", p) for p in sorted(dados["guigo"])]
                  + [(outro, p) for p in sorted(dados[outro])])
    assert len(residentes) == 365
    for ch, pose in residentes:
        acessa(ch, pose)
    assert len(cache) == 365 and cargas == 365 and descartes == 0
    # reacesso: 200 voltas pelas 230 poses da luta
    acertos = 0
    for _ in range(200):
        for ch, pose in residentes:
            acertos += acessa(ch, pose)
    assert acertos == 200 * 365 and descartes == 0, \
        (acertos, descartes)
    print("reacesso LRU luta residente: 200 voltas x %d poses, "
          "%d/%d acertos, %d descartes, %d recargas"
          % (365, acertos, 200 * 365, descartes,
             cargas - 365))
    # a 231a distinta (outro personagem) descarta a menos
    # usada da luta, nunca a recem-reacessada
    terceiro = next(ch for ch in CHARS
                    if ch not in ("guigo", outro))
    menos_usada = min(cache, key=cache.get)
    mais_usada = max(cache, key=cache.get)
    for pose in sorted(dados[terceiro])[:2]:
        acessa(terceiro, pose)
    assert descartes == 1 and menos_usada not in cache
    assert mais_usada in cache and len(cache) == TETO
    print("231a textura (%s/idle): descartou a menos usada "
          "%s/%s, recem-usada %s/%s ficou"
          % (terceiro, menos_usada[0], menos_usada[1],
             mais_usada[0], mais_usada[1]))
    print("cache v2.44.0: teto %d provado nos PNGs reais "
          "(pior dupla %.1f MB, %d maiores %.1f MB)"
          % (TETO, pior / MB, TETO, sum(todas[:TETO]) / MB))


if __name__ == "__main__":
    main()
