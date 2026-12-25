#!/usr/bin/env python3
"""Teste interno 2.56.0 - quadros do Batuta (R36S, local).

Parse dos clips CLIP_*_BATUTA atual x backup 2.55.0: ticks e
transformacoes intactos, so 9 tokens religados pra variante
distinta da mesma pose-base; simulacao do gate do morph em loop
(como a auditoria 2026-12-22) antes/depois; whitelist de 12
pares com pose pura pousando; LRU/pre-aquecimento dentro do
teto; versao consistente. Nao prova aparelho/CI/video.
"""
import hashlib
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ATUAL = (BASE / "src/main.c").read_text()
BACKUP = (BASE / "tools/main-antes-v256-2026-12-23.c.bak").read_text()
falhas = []


def confere(cond, msg):
    print(("ok  " if cond else "FALHA ") + msg)
    if not cond:
        falhas.append(msg)


def tabelas(s):
    m = re.search(r"enum \{ POSE_IDLE,(.*?)\};", s, re.S)
    corpo = re.sub(r"/\*.*?\*/", "", "POSE_IDLE," + m.group(1), flags=re.S)
    poses = [p.strip() for p in corpo.split(",")
             if p.strip().startswith("POSE_")]
    nomes = re.findall(r'"([^"]+)"',
                       re.search(r"POSE_NAME\[NPOSE\] = \{(.*?)\n\};",
                                 s, re.S).group(1))
    base_b = [int(x) for x in re.findall(
        r"\d+", re.search(r"BASE_B\[115\]=\{([^}]+)\}", s).group(1))]
    return poses, nomes, base_b


POSES, NOMES, BASE_B = tabelas(ATUAL)
IDX = {p: i for i, p in enumerate(POSES)}


def base_de(p):
    i = IDX[p]
    return BASE_B[i - 71] if 71 <= i < 186 else i


def clips(s):
    out = {}
    for m in re.finditer(
            r"static const QuadroClip (CLIP_[A-Z0-9_]*BATUTA[A-Z0-9_]*)"
            r"\[[^\]]+\]=\{(.*?)\};", s, re.S):
        out[m.group(1)] = re.findall(
            r"\{\s*(POSE_[A-Z0-9_]+)\s*,([^}]+)\}", m.group(2))
    return out


skin = BASE / "gamedata/sprites/rodolpho/skin1"
HASH = {}
for n in NOMES:
    f = skin / (n + ".png")
    HASH[n] = (hashlib.sha256(f.read_bytes()).hexdigest()
               if f.exists() else None)

ca, cb = clips(ATUAL), clips(BACKUP)
confere(len(ca) == 51 and set(ca) == set(cb),
        f"51 clips do Batuta, mesmos nomes ({len(ca)})")
confere(sum(len(v) for v in ca.values()) == 1214,
        "1214 slots/ticks no total")
ticks_ok = all(len(ca[k]) == len(cb[k]) and
               [t[1] for t in ca[k]] == [t[1] for t in cb[k]]
               for k in ca)
confere(ticks_ok, "ticks e transformacoes (dy/esc/rot/ghost/dx) "
                  "identicos ao backup em todos os slots")
diffs = [(k, i, cb[k][i][0], ca[k][i][0])
         for k in ca for i in range(len(ca[k]))
         if ca[k][i][0] != cb[k][i][0]]
confere(len(diffs) == 9, f"so 9 tokens religados ({diffs})")
confere(all(base_de(novo) == base_de(velho)
            for _, _, velho, novo in diffs),
        "religados na mesma pose-base do token original")
confere(all(HASH[NOMES[IDX[novo]]] and
            HASH[NOMES[IDX[novo]]] != HASH[NOMES[base_de(novo)]] or
            HASH[NOMES[IDX[novo]]] != HASH.get(NOMES[IDX[velho]])
            for _, _, velho, novo in diffs),
        "variantes religadas existem no rodolpho e sao distintas")


def simula(clips_, whitelist):
    """Gate do morph em loop: mesma base nao tem morph; familia
    anterior <2 ticks bloqueia (salvo whitelist); virar bloqueia."""
    c = Counter()
    for nome, entradas in clips_.items():
        toks = [t for t, _ in entradas]
        n = len(toks)
        bases = [base_de(t) for t in toks]

        def run(i, passo):
            r = 1
            while r < n and bases[(i + passo * r) % n] == bases[i]:
                r += 1
            return r

        for i in range(n):
            j = (i + 1) % n
            c["trans"] += 1
            if toks[i] == toks[j]:
                c["mesmo_token"] += 1
            hi = HASH[NOMES[IDX[toks[i]]]]
            hj = HASH[NOMES[IDX[toks[j]]]]
            if hi and hi == hj:
                c["mesmo_hash"] += 1
            if hi is None:
                c["slot_sem_arquivo"] += 1
            if bases[i] == bases[j]:
                c["mesma_base"] += 1
            elif "VIRAR" in nome:
                c["bloqueada_virar"] += 1
            elif run(i, -1) < 2 and (toks[i], toks[j]) not in whitelist:
                c["bloqueada_prev<2"] += 1
            else:
                c["elegivel"] += 1
                if run(j, 1) < 2:
                    c["elegivel_pura_nunca"] += 1
    return c


m = re.search(r"morphBatutaPuraPousa.*?\n\}\n", ATUAL, re.S)
whitelist = set(re.findall(r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)",
                           m.group(0)))
confere(len(whitelist) == 12, f"whitelist com 12 pares ({len(whitelist)})")
confere(("POSE_SOC02", "POSE_SOCO") not in whitelist,
        "snap startup->ativo fora da whitelist")
antes = simula(cb, set())
depois = simula(ca, whitelist)
print("antes :", dict(antes))
print("depois:", dict(depois))
confere(antes["mesmo_token"] == 7 and depois["mesmo_token"] == 0,
        "repeticao consecutiva de token 7 -> 0")
confere(antes["bloqueada_prev<2"] == 52 and
        depois["bloqueada_prev<2"] == 38,
        "bloqueadas prev<2 52 -> 38 (14 transicoes liberadas)")
confere(depois["elegivel"] == antes["elegivel"] + 14,
        "elegiveis +14")
confere(depois["elegivel_pura_nunca"] == antes["elegivel_pura_nunca"],
        "nenhuma pose pura nova deixa de pousar")
confere(antes["slot_sem_arquivo"] == 9 and depois["slot_sem_arquivo"] == 7,
        "slots com variante sem arquivo no rodolpho 9 -> 7")

# cada par da whitelist: ocorrencia boa (prev<2, nova>=2, sem
# fechamento) e nenhuma ocorrencia bloqueada com nova de 1 tick
def ocorrencias(par):
    out = []
    for nome, entradas in ca.items():
        toks = [t for t, _ in entradas]
        n = len(toks)
        bases = [base_de(t) for t in toks]
        for i in range(n):
            j = (i + 1) % n
            if (toks[i], toks[j]) != par or bases[i] == bases[j]:
                continue
            prev = 1
            while prev < n and bases[(i - prev) % n] == bases[i]:
                prev += 1
            nxt = 1
            while nxt < n and bases[(j + nxt) % n] == bases[j]:
                nxt += 1
            out.append((nome, i, prev, nxt, i == n - 1))
    return out


for par in sorted(whitelist):
    occ = ocorrencias(par)
    boa = [o for o in occ if o[2] < 2 and o[3] >= 2 and not o[4]]
    ma = [o for o in occ if o[2] < 2 and o[3] < 2 and not o[4]]
    confere(bool(boa) and not ma,
            f"par {par}: boa={boa} ma={ma}")

# LRU: pre-aquecimento 24 pares x2 lados + pares novos do Batuta
pre = re.findall(r"\{(POSE_[A-Z0-9_]+),(POSE_[A-Z0-9_]+)\}",
                 re.search(r"MORPH_PRE\[\]\[2\]=\{(.*?)\};",
                           ATUAL, re.S).group(1))
morph_max = int(re.search(r"#define MORPH_MAX (\d+)", ATUAL).group(1))
confere(len(pre) == 24 and morph_max == 64,
        f"pre-aquecimento 24 pares, MORPH_MAX={morph_max}")
lru = OrderedDict()
for i in range(48):  # ordem do morphPreaquecePasso: alterna lado
    chave = (i % 2, pre[i // 2])
    lru[chave] = True
    while len(lru) > morph_max:
        lru.popitem(last=False)
confere(len(lru) == 48, "48 do pre-aquecimento residentes, 0 expulsos")
novos = [par for par in whitelist if par not in pre]
for par in sorted(novos):  # Batuta de um lado so (ch==1)
    lru[(0, par)] = True
    while len(lru) > morph_max:
        lru.popitem(last=False)
confere(len(lru) <= morph_max and
        all((lado, par) in lru for lado in (0, 1) for par in pre),
        f"com {len(novos)} pares novos do Batuta: {len(lru)}<={morph_max}, "
        "pre-aquecimento intacto")

# versao consistente + regressoes declaradas
confere('#define VERSAO "2.56.0"' in ATUAL, "VERSAO 2.56.0 no codigo")
confere("(v2.56.0)" in (BASE / "README.md").read_text().splitlines()[0],
        "README topo v2.56.0")
desc = json.loads((BASE / "port.json").read_text())["attr"]["desc"]
confere(desc.startswith("v2.56.0"), "port.json desc v2.56.0")
confere("USINA DO METAL" in ATUAL and '"SOCO"' in ATUAL and
        "COMBINAÇÃO DE 5 GOLPES" in ATUAL,
        "Usina do Metal / SOCO / narrador presentes")
confere("aquela-galera.log" in
        (BASE / "Aquela Galera.sh").read_text(),
        "log aquela-galera.log no launcher (gamedata)")

print("\nRESULTADO:", "FALHOU " + str(falhas) if falhas else "OK")
sys.exit(1 if falhas else 0)
