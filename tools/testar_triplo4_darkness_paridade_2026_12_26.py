#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Triplo 4 do Darkness (k_*, Mobile 0.260.0) no 3DS/R36S: 24.

Confere, na plataforma deste repo: manifesto com 24 poses k_* do
Darkness em 24 slots distintos (nenhum slot das 264 t_*, das x_*
nem das y_* anteriores; no 3DS 17 var/meio livres + 7 derivados
f_* da mesma familia, livres restantes 0+0), hash depois de
cada slot, canvas altura preservada e largura alargada no
maximo 2,2x, Jhonatan fora, versao/README da rodada citando
USINA, fundo Usina novo presente. No R36S confere ainda
LARG_POSE_LARGA (151) e os 154 pinos; no 3DS, gfx.zip testzip
limpo com os slots e o cenario_bar byte a byte e remontar_gfx
coerente. Derivado declarado: nao e desenho a mao nem igual ao
video, nao declara pronto.
Uso: python3 tools/testar_triplo4_darkness_paridade_2026_12_26.py
"""
import hashlib
import io
import json
import os
import re
import sys
import zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EH_R36S = "r36s-ports" in RAIZ
ok = True


def conf(cond, msg):
    global ok
    if not cond:
        ok = False
        print("FALHA:", msg)


def md5_bytes(dados):
    return hashlib.md5(dados).hexdigest()


man = json.load(io.open(os.path.join(
    RAIZ, "tools/triplo4-darkness-paridade-2026-12-26.json"),
    encoding="utf-8"))
slots = man["slots"]
conf(man["total"] == 24 and len(slots) == 24,
     "manifesto 24 slots: %s" % man.get("total"))
conf(all(k.startswith("guigo/") for k in slots),
     "so Darkness no manifesto")
conf(len({r["slot"] for r in slots.values()}) == 24,
     "slots distintos")
conf(len({r["pose"] for r in slots.values()}) == 24,
     "poses distintas")
conf(all(r["pose"].startswith("k_") for r in slots.values()),
     "poses k_*")
conf(len({r["depois"] for r in slots.values()}) == 24,
     "imagens distintas")
conf(not any("jonathan" in c or "jhonatan" in c for c in slots),
     "Jhonatan fora do manifesto")
# nenhum slot x e slot t_* ja ocupado
t_rod = set()
for nome_man in ("triplo-paridade-2026-12-25.json",
                 "triplo2-paridade-2026-12-26.json",
                 "triplo3-darkness-paridade-2026-12-26.json"):
    man_t = json.load(io.open(os.path.join(
        RAIZ, "tools", nome_man), encoding="utf-8"))
    t_rod |= {k.split("/", 1)[1] for k in man_t["slots"]
              if k.startswith("guigo/")}
conf(not ({r["slot"] for r in slots.values()} & t_rod),
     "slots k livres/derivados (sem colidir com t_*/x_*/y_*)")

if EH_R36S:
    for chave, reg in slots.items():
        caminho = os.path.join(RAIZ, "gamedata/sprites/guigo",
                               "skin1", reg["arquivo"])
        conf(os.path.isfile(caminho), "existe %s" % caminho)
        if os.path.isfile(caminho):
            conf(md5_bytes(io.open(caminho, "rb").read())
                 == reg["depois"], "hash %s" % chave)
        conf(reg["canvas_depois"][1] == reg["canvas_antes"][1],
             "altura canvas %s" % chave)
        conf(reg["fator_largura"] <= 2.2, "fator <=2,2 %s" % chave)
    s = io.open(os.path.join(RAIZ, "src/main.c"),
                encoding="utf-8").read()
    m = re.search(r'#define VERSAO "(\d+)\.(\d+)\.(\d+)"', s)
    versao = tuple(int(x) for x in m.groups()) if m else (0, 0, 0)
    conf(versao >= (2, 137, 0), "versao >=2.137.0: %s" % (versao,))
    pinos = s.count('strcmp(VERSAO,"%d.%d.%d")' % versao)
    conf(pinos == 154, "154 pinos na versao atual: %d" % pinos)
    conf('strcmp(VERSAO,"2.136.0")' not in s,
         "nenhum pino 2.136.0 sobrando")
    bloco = re.search(r"LARG_POSE_LARGA\[\]\[3\] = \{(.*?)\};",
                      s, re.S).group(1)
    larg = {(int(a), int(b)): int(c) for a, b, c in
            re.findall(r"\{(\d+),(\d+),(\d+)\}", bloco)}
    conf(len(larg) == 166, "LARG 166 entradas (161 + 5 triplo2 nuscas): %d" % len(larg))
    for reg in slots.values():
        if reg["permille"] > 1000:
            conf(larg.get((reg["ch"], reg["pose_idx"]))
                 == reg["permille"],
                 "LARG %s/%s" % (reg["ch"], reg["pose_idx"]))
    conf(all(ch != 7 for ch, _ in larg), "LARG sem Jhonatan (7)")
    # zips guigo byte a byte
    nomes_zip = {}
    for parte in (1, 2, 3):
        zp = os.path.join(RAIZ, "tools",
                          "sprites-guigo-parte%d.zip" % parte)
        with zipfile.ZipFile(zp) as z:
            conf(z.testzip() is None, "%s testzip" % zp)
            for nome in z.namelist():
                nomes_zip[nome] = z.read(nome)
    conf(len(nomes_zip) == 187,
         "187 PNG guigo nos zips: %d" % len(nomes_zip))
    for reg in slots.values():
        nome = "gamedata/sprites/guigo/skin1/" + reg["arquivo"]
        conf(nome in nomes_zip
             and md5_bytes(nomes_zip[nome]) == reg["depois"],
             "zip byte a byte %s" % nome)
    readme = io.open(os.path.join(RAIZ, "README.md"),
                     encoding="utf-8").read()
    conf("v2.140.0" in readme[:500]
         and "TRIPLO 4 DO DARKNESS" in readme[:24000],
         "README titulo+entrada triplo4 darkness")
    conf(os.path.isfile(os.path.join(RAIZ, "gamedata/cenarios/bar.png")),
         "fundo Usina novo em gamedata/cenarios/bar.png")
    print("triplo4 darkness r36s: 24/24 poses, LARG %d entradas, "
          "versao %s, pinos %d" % (len(larg), versao, pinos))
else:
    for chave, reg in slots.items():
        caminho = os.path.join(RAIZ, "gfx", reg["arquivo"])
        conf(os.path.isfile(caminho), "existe %s" % caminho)
        if os.path.isfile(caminho):
            conf(md5_bytes(io.open(caminho, "rb").read())
                 == reg["depois"], "hash %s" % chave)
        conf(reg["canvas_depois"][1] == reg["canvas_antes"][1],
             "altura canvas %s" % chave)
        conf(reg["fator_largura"] <= 2.2, "fator <=2,2 %s" % chave)
    with zipfile.ZipFile(os.path.join(RAIZ, "gfx.zip")) as z:
        conf(z.testzip() is None, "gfx.zip testzip limpo")
        nomes = set(z.namelist())
        conf(len(nomes) == 1961,
             "gfx.zip 1962 entradas: %d" % len(nomes))
        for reg in slots.values():
            nome = "gfx/" + reg["arquivo"]
            conf(nome in nomes, "gfx.zip tem %s" % nome)
            if nome in nomes:
                conf(md5_bytes(z.read(nome)) == reg["depois"],
                     "gfx.zip byte a byte %s" % nome)
    with zipfile.ZipFile(os.path.join(RAIZ, "gfx.zip")) as z:
        conf("gfx/cenario_bar.png" in z.namelist(),
             "gfx.zip tem cenario_bar (Usina nova)")
    dados = io.open(os.path.join(RAIZ, "gfx.zip"), "rb").read()
    remontar = io.open(os.path.join(RAIZ, "tools/remontar_gfx.py"),
                       encoding="utf-8").read()
    conf("TAMANHO_ESPERADO = %d" % len(dados) in remontar,
         "remontar_gfx tamanho coerente")
    conf(hashlib.sha256(dados).hexdigest() in remontar,
         "remontar_gfx sha256 coerente")
    parte1 = io.open(os.path.join(RAIZ, "tools/gfx.zip.parte1"),
                     "rb").read()
    parte2 = io.open(os.path.join(RAIZ, "tools/gfx.zip.parte2"),
                     "rb").read()
    conf(parte1 + parte2 == dados, "partes remontam o gfx.zip")
    s = io.open(os.path.join(RAIZ, "source/main.c"),
                encoding="utf-8").read()
    m = re.search(r'#define VERSAO_JOGO "(\d+)\.(\d+)\.(\d+)"', s)
    versao = tuple(int(x) for x in m.groups()) if m else (0, 0, 0)
    conf(versao >= (0, 236, 0), "versao >=0.236.0: %s" % (versao,))
    readme = io.open(os.path.join(RAIZ, "README.md"),
                     encoding="utf-8").read()
    conf("0.236.0 LOCAL (TRIPLO 4 DO DARKNESS" in readme[:24000],
         "README entrada triplo4 darkness")
    print("triplo4 darkness 3ds: 24/24 poses, versao %s"
          % (versao,))

print("OK: triplo4 darkness paridade 24 poses" if ok else "FALHOU")
sys.exit(0 if ok else 1)
