#!/usr/bin/env python3
"""Teste interno 2.60.0 - quadros do Mushi (R36S, local).

Parse dos clips CLIP_*_MUSHI atual x backup 2.60.0: ticks e
transformacoes intactos, so 9 tokens religados pra variante
distinta da mesma pose-base; clips dos outros personagens
intactos; simulacao do gate do morph em loop antes/depois;
whitelist de 12 pares com pose pura pousando; cache morph
80 entradas com teto de 16 MiB (2.58.0, intacto) simulado
em LRU+bytes pelas dimensoes reais das texturas nos piores
casos Mushi x Alex (72 entradas/12,84 MiB) e Mushi x Piu
(72/12,67 MiB), sem expulsar pre-aquecimento; Batuta 12/
Nuscas 4/Alex 12/Piu 12 intactos; versao consistente. Nao
prova aparelho/CI/video.
"""
import hashlib
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ATUAL = (BASE / "src/main.c").read_text()
BACKUP = (BASE / "tools/main-antes-v260-quadros-mushi-2026-12-23.c.bak").read_text()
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


def clips(s, trecho):
    out = {}
    for m in re.finditer(
            r"static const QuadroClip (CLIP_[A-Z0-9_]*" + trecho +
            r"[A-Z0-9_]*)\[[^\]]+\]=\{(.*?)\};", s, re.S):
        out[m.group(1)] = re.findall(
            r"\{\s*(POSE_[A-Z0-9_]+)\s*,([^}]+)\}", m.group(2))
    return out


skin = BASE / "gamedata/sprites/mushi/skin1"
arquivos = sorted(skin.glob("*.png"))
hashes = {hashlib.sha256(f.read_bytes()).hexdigest() for f in arquivos}
confere(len(arquivos) == 173 and len(hashes) == 165,
        f"mushi/skin1 {len(arquivos)} arquivos/{len(hashes)} hashes")
HASH = {}
for n in NOMES:
    f = skin / (n + ".png")
    HASH[n] = (hashlib.sha256(f.read_bytes()).hexdigest()
               if f.exists() else None)

ca, cb = clips(ATUAL, "MUSHI"), clips(BACKUP, "MUSHI")
confere(len(ca) == 51 and set(ca) == set(cb),
        f"51 clips do Mushi, mesmos nomes ({len(ca)})")
confere(sum(len(v) for v in ca.values()) == 1198,
        "1198 slots/ticks no total")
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
            HASH[NOMES[IDX[novo]]] != HASH.get(NOMES[IDX[velho]])
            for _, _, velho, novo in diffs),
        "variantes religadas existem no mushi e sao distintas")
dist_antes = sum(len({t for t, _ in v}) for v in cb.values())
dist_depois = sum(len({t for t, _ in v}) for v in ca.values())
confere((dist_antes, dist_depois) == (435, 442),
        f"distintos por clip (soma) {dist_antes} -> {dist_depois}")

# clips dos outros personagens intactos (tokens+ticks)
todos_a = clips(ATUAL, "")
todos_b = clips(BACKUP, "")
outros = [k for k in todos_a if "MUSHI" not in k]
confere(set(todos_a) == set(todos_b) and
        all(todos_a[k] == todos_b[k] for k in outros),
        f"clips dos outros personagens intactos ({len(outros)} clips)")


def simula(clips_, whitelist):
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


def whitelist_de(funcao):
    m = re.search(funcao + r".*?\n\}\n", ATUAL, re.S)
    return m, set(re.findall(
        r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)", m.group(0)))


m, whitelist = whitelist_de("morphMushiPuraPousa")
confere(len(whitelist) == 12, f"whitelist com 12 pares ({sorted(whitelist)})")
confere("f->ch!=4||f->shadow" in m.group(0),
        "whitelist so Mushi de verdade (ch==4, sem Sombra)")
confere("!morphMushiPuraPousa(f,pose)" in ATUAL,
        "morphPode consulta a whitelist do Mushi")
confere(("POSE_SOC02", "POSE_SOCO") not in whitelist,
        "snap startup->ativo fora da whitelist")
_, wl_batuta = whitelist_de("morphBatutaPuraPousa")
_, wl_nuscas = whitelist_de("morphNuscasPuraPousa")
_, wl_alex = whitelist_de("morphAlexPuraPousa")
_, wl_piu = whitelist_de("morphPiuPuraPousa")
confere(len(wl_batuta) == 12 and len(wl_nuscas) == 4 and
        len(wl_alex) == 12 and len(wl_piu) == 12,
        f"Batuta {len(wl_batuta)} / Nuscas {len(wl_nuscas)} / "
        f"Alex {len(wl_alex)} / Piu {len(wl_piu)} pares intactos")
confere(whitelist == wl_batuta == wl_alex,
        "12 pares do Mushi = mesmos 12 do Batuta/Alex")

antes = simula(cb, set())
depois = simula(ca, whitelist)
print("antes :", dict(antes))
print("depois:", dict(depois))
confere(antes["mesmo_token"] == 7 and depois["mesmo_token"] == 0,
        "repeticao consecutiva de token 7 -> 0")
confere(antes["mesmo_hash"] == 7 and depois["mesmo_hash"] == 0,
        "repeticao consecutiva de hash 7 -> 0")
confere(antes["bloqueada_prev<2"] == 52 and
        depois["bloqueada_prev<2"] == 38,
        "bloqueadas prev<2 52 -> 38 (14 transicoes liberadas)")
confere(antes["elegivel"] == 273 and depois["elegivel"] == 287,
        "elegiveis 273 -> 287")
confere(depois["elegivel_pura_nunca"] == antes["elegivel_pura_nunca"] == 21,
        "nenhuma pose pura nova deixa de pousar (21)")
confere(antes["bloqueada_virar"] == depois["bloqueada_virar"] == 5,
        "bloqueadas de virada 5 -> 5")
confere(antes["slot_sem_arquivo"] == 9 and depois["slot_sem_arquivo"] == 7,
        "slots com variante sem arquivo no mushi 9 -> 7")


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

# cache morph: dimensoes reais das texturas pela mesma conta
# do morphGera (alturaPose/larguraPose/ancoraPose, altura 274)
def arr(nome):
    mm = re.search(nome + r"\[[^\]]*\]\s*=\s*\{(.*?)\};", ATUAL, re.S)
    return [int(x) for x in re.findall(
        r"-?\d+", re.sub(r"/\*.*?\*/", "", mm.group(1), flags=re.S))]


POSE_ALT, DARK_W, DARK_H = arr("POSE_ALT"), arr("DARK_W"), arr("DARK_H")
POSE_ANC, FATOR = arr("POSE_ANC"), arr("FATOR_PROPORCAO")
W_CH = {1: arr("BATD_W"), 3: arr("PIUC_W"), 4: arr("MUSHIE_W"),
        5: arr("ALEXD_W")}
ANC_CH = {1: arr("BATD_ANC"), 3: arr("PIUC_ANC"), 4: arr("MUSHIE_ANC"),
          5: arr("ALEXD_ANC")}


def dim_bytes(ch, a, b):
    def dh(pose):
        return POSE_ALT[pose] * 274 // 216

    def dw(pose):
        d = dh(pose)
        w = W_CH[ch][pose]
        bruta = (w if w else DARK_W[pose]) * d // DARK_H[pose]
        return (bruta * FATOR[ch] + 500) // 1000

    def anc(pose):
        if ANC_CH[ch][pose]:
            return ANC_CH[ch][pose]
        if ch == 3 and POSES[pose] in ("POSE_CHUTE2", "POSE_CHUTE15",
                                       "POSE_CHUTE25"):
            return 24  # mesma excecao do ancoraPose
        return POSE_ANC[pose]

    esq_a = int(-dw(a) * anc(a) / 100)
    esq_b = int(-dw(b) * anc(b) / 100)
    w = max(esq_a + dw(a), esq_b + dw(b)) + 6 - (min(esq_a, esq_b) - 6)
    h = max(dh(a), dh(b)) + 12
    return w * h * 4


pre = [(IDX[a], IDX[b]) for a, b in re.findall(
    r"\{(POSE_[A-Z0-9_]+),(POSE_[A-Z0-9_]+)\}",
    re.search(r"MORPH_PRE\[\]\[2\]=\{(.*?)\};", ATUAL, re.S).group(1))]
morph_max = int(re.search(r"#define MORPH_MAX (\d+)", ATUAL).group(1))
bytes_max = 16 * 1024 * 1024
confere(len(pre) == 24 and morph_max == 80 and
        "#define MORPH_BYTES_MAX (16L*1024*1024)" in ATUAL,
        f"pre-aquecimento 24 pares, MORPH_MAX={morph_max}, "
        "teto 16 MiB")
confere("morphBytes+(long)W*H*4>MORPH_BYTES_MAX" in ATUAL and
        "morphTotal>=MORPH_MAX" in ATUAL,
        "expulsao LRU ate caber em contagem e bytes no codigo")


def pior_caso(opp, wl_opp):
    lru = OrderedDict()
    estado = {"bytes": 0, "expulsos": 0}

    def insere(chave, nbytes):
        if chave in lru:
            lru.move_to_end(chave)
            return
        while lru and (len(lru) >= morph_max or
                       estado["bytes"] + nbytes > bytes_max):
            _, velho = lru.popitem(last=False)
            estado["bytes"] -= velho
            estado["expulsos"] += 1
        lru[chave] = nbytes
        estado["bytes"] += nbytes

    for i in range(48):  # ordem do morphPreaquecePasso: alterna lado
        ch = 4 if i % 2 else opp
        a, b = pre[i // 2]
        insere((ch, a, b), dim_bytes(ch, a, b))
    pre_ok = len(lru) == 48 and estado["expulsos"] == 0
    for a, b in sorted((IDX[x], IDX[y]) for x, y in wl_opp):
        insere((opp, a, b), dim_bytes(opp, a, b))
    for a, b in sorted((IDX[x], IDX[y]) for x, y in whitelist):
        insere((4, a, b), dim_bytes(4, a, b))
    return lru, estado, pre_ok


# pior caso: Mushi (ch4) x Alex (ch5), 12 pares dos dois lados
lru, estado, pre_ok = pior_caso(5, wl_alex)
confere(pre_ok, "48 do pre-aquecimento residentes, 0 expulsos")
confere(len(lru) == 72 and estado["expulsos"] == 0 and
        all((ch, a, b) in lru for ch in (4, 5) for a, b in pre),
        f"Mushi x Alex: 72 entradas, 0 expulsos, "
        f"pre-aquecimento intacto ({estado['bytes']} bytes = "
        f"{estado['bytes'] / 1048576:.2f} MiB <= 16 MiB)")
confere(estado["bytes"] == 13459064,
        f"bytes medidos exatos 13459064 ({estado['bytes']})")
confere(morph_max - len(lru) == 8,
        "folga de 8 entradas alem das 72 do pior caso")

# segundo pior caso: Mushi x Piu (12 pares dos dois lados)
lru, estado, pre_ok = pior_caso(3, wl_piu)
confere(len(lru) == 72 and estado["expulsos"] == 0 and
        all((ch, a, b) in lru for ch in (3, 4) for a, b in pre),
        f"Mushi x Piu: 72 entradas, 0 expulsos, "
        f"pre-aquecimento intacto ({estado['bytes']} bytes = "
        f"{estado['bytes'] / 1048576:.2f} MiB <= 16 MiB)")
confere(estado["bytes"] == 13283800,
        f"bytes medidos exatos 13283800 ({estado['bytes']})")

# versao consistente + regressoes declaradas
confere('#define VERSAO "2.60.0"' in ATUAL, "VERSAO 2.60.0 no codigo")
confere("(v2.60.0)" in (BASE / "README.md").read_text().splitlines()[0],
        "README topo v2.60.0")
desc = json.loads((BASE / "port.json").read_text())["attr"]["desc"]
confere(desc.startswith("v2.60.0"), "port.json desc v2.60.0")
confere("USINA DO METAL" in ATUAL and '"SOCO"' in ATUAL and
        "COMBINAÇÃO DE 5 GOLPES" in ATUAL,
        "Usina do Metal / SOCO / narrador presentes")
confere("aquela-galera.log" in
        (BASE / "Aquela Galera.sh").read_text(),
        "log aquela-galera.log no launcher (gamedata)")

copia_antes = [l for l in BACKUP.splitlines() if "COPIA" in l]
copia_depois = [l for l in ATUAL.splitlines() if "COPIA" in l]
confere(copia_antes == copia_depois,
        "nenhum texto novo/alterado do que o Sombra copiou")

print("\nRESULTADO:", "FALHOU " + str(falhas) if falhas else "OK")
sys.exit(1 if falhas else 0)
