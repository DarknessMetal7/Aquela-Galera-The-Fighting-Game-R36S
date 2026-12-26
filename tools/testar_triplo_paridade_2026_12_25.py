#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Triplo 2026-12-25 (Mobile 0.250.0) no 3DS/R36S: 264 poses.

Confere, na plataforma deste repo: manifesto com 11 lutadores x 24
poses t_* = 264 slots distintos, arquivo de cada slot com o hash
depois do manifesto e imagem unica no lutador, canvas altura
preservada e largura alargada no maximo 2,2x, Jhonatan fora do
manifesto, versao/README da rodada presentes. No R36S confere
ainda a tabela LARG_POSE_LARGA do main.c contra o permille do
manifesto; no 3DS, gfx.zip testzip limpo com os slots byte a byte
iguais aos do disco. Derivado declarado: nao e desenho a mao nem
igual ao video, nao declara pronto.
Uso: python3 tools/testar_triplo_paridade_2026_12_25.py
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
    RAIZ, "tools/triplo-paridade-2026-12-25.json"), encoding="utf-8"))
slots = man["slots"]
conf(man["total"] == 264 and len(slots) == 264,
     "manifesto 264 slots: %s" % man.get("total"))
por_lutador = {}
for chave, reg in slots.items():
    por_lutador.setdefault(chave.split("/")[0], []).append(reg)
conf(len(por_lutador) == 11, "11 lutadores: %d" % len(por_lutador))
for mob, regs in sorted(por_lutador.items()):
    conf(len(regs) == 24, "%s 24 poses: %d" % (mob, len(regs)))
    conf(len({r["slot"] for r in regs}) == 24,
         "%s slots distintos" % mob)
    conf(len({r["pose"] for r in regs}) == 24,
         "%s poses distintas" % mob)
    conf(len({r["depois"] for r in regs}) == 24,
         "%s imagens distintas" % mob)
conf(not any("jonathan" in c or "jhonatan" in c for c in slots),
     "Jhonatan fora do manifesto")

if EH_R36S:
    pasta = {"guigo": "guigo", "rodolpho": "rodolpho",
             "nuscas": "nuscas", "alex": "alex", "piu": "piu",
             "mushi": "mushi", "sombra": "sombra",
             "rafael": "rafael-nazario", "gil": "gil-marvila",
             "joao": "joao-sequela", "pv": "paulo-vitor-pv"}
    for chave, reg in slots.items():
        mob = chave.split("/")[0]
        caminho = os.path.join(RAIZ, "gamedata/sprites", pasta[mob],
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
    m = re.search(r"#define VERSAO \"(\d+)\.(\d+)\.(\d+)\"", s)
    versao = tuple(int(x) for x in m.groups()) if m else (0, 0, 0)
    conf(versao >= (2, 127, 0), "versao >=2.127.0: %s" % (versao,))
    conf('strcmp(VERSAO,"%d.%d.%d")' % versao in s,
         "asserts headless na versao atual")
    bloco = re.search(r"LARG_POSE_LARGA\[\]\[3\] = \{(.*?)\};",
                      s, re.S).group(1)
    larg = {(int(a), int(b)): int(c) for a, b, c in
            re.findall(r"\{(\d+),(\d+),(\d+)\}", bloco)}
    for reg in slots.values():
        if reg["permille"] > 1000:
            conf(larg.get((reg["ch"], reg["pose_idx"]))
                 == reg["permille"],
                 "LARG %s/%s" % (reg["ch"], reg["pose_idx"]))
    conf(all(ch != 7 for ch, _ in larg), "LARG sem Jhonatan (7)")
    readme = io.open(os.path.join(RAIZ, "README.md"),
                     encoding="utf-8").read()
    conf("TRIPLO 2026-12-25" in readme[:4000]
         or "264" in readme[:4000], "README entrada triplo")
    print("triplo r36s: 264/264 poses mapeadas, LARG %d entradas, "
          "versao %s" % (len(larg), versao))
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
        for reg in slots.values():
            nome = "gfx/" + reg["arquivo"]
            conf(nome in nomes, "gfx.zip tem %s" % nome)
            if nome in nomes:
                conf(md5_bytes(z.read(nome)) == reg["depois"],
                     "gfx.zip byte a byte %s" % nome)
    s = io.open(os.path.join(RAIZ, "source/main.c"),
                encoding="utf-8").read()
    m = re.search(r"#define VERSAO_JOGO \"(\d+)\.(\d+)\.(\d+)\"", s)
    versao = tuple(int(x) for x in m.groups()) if m else (0, 0, 0)
    conf(versao >= (0, 227, 0), "versao >=0.227.0: %s" % (versao,))
    readme = io.open(os.path.join(RAIZ, "README.md"),
                     encoding="utf-8").read()
    conf("TRIPLO 2026-12-25" in readme[:4000]
         or "264" in readme[:4000], "README entrada triplo")
    print("triplo 3ds: 264/264 poses mapeadas, versao %s"
          % (versao,))

print("OK: triplo paridade 264 poses" if ok else "FALHOU")
sys.exit(0 if ok else 1)
