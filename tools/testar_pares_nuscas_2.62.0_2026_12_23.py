#!/usr/bin/env python3
"""Teste interno 2.62.0 - pares morph do Nuscas completos (R36S).

Fecha a lacuna da 2.57.0 (so 4 de 12 pares, LRU de 64):
morph do Nuscas 4 -> 12 pares, e do Sombra forma-Nuscas/
forma-Rafael idem (ramo base==2 removido, cai no comum).
Parse atual x backup 2.62.0: nenhum clip tocado (tokens/
ticks/transformacoes identicos nos 7526 slots); simulacao
do gate nos clips do Nuscas antes (4 pares) x depois (12):
elegivel 299 -> 307, bloqueado prev<2 46 -> 38, virada 5,
pura-nunca 21, repeticao 0, sem arquivo 7; cada par novo
com ocorrencia boa e nenhuma ma; uniao das formas do
Sombra 1726 -> 1734 / 234 -> 226. Cache 80/16 MiB simulado
em LRU+bytes pelas dimensoes reais em todas as combinacoes
puro/sombra x oponente: pior Sombra forma-Rafael x Nuscas
72 entradas/15509340 bytes, 0 expulsos. Versao consistente,
nao-regressoes (Usina/SOCO/narrador/log/sem texto da copia).
Nao prova aparelho/CI/video.
"""
import hashlib
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ATUAL = (BASE / "src/main.c").read_text()
BACKUP = (BASE / "tools/main-antes-v262-pares-nuscas-2026-12-23.c.bak").read_text()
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


def whitelist_de(funcao, texto):
    m = re.search(funcao + r".*?\n\}\n", texto, re.S)
    return m, set(re.findall(
        r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)", m.group(0)))


# nenhum clip tocado
todos_a, todos_b = clips(ATUAL, ""), clips(BACKUP, "")
confere(todos_a == todos_b and len(todos_a) == 331,
        f"todos os {len(todos_a)} clips identicos ao backup "
        "(tokens/ticks/transformacoes, anteriores intactos)")
confere(sum(len(v) for v in todos_a.values()) == 7526,
        "7526 slots no total de clips")

# whitelists: Nuscas 4 -> 12, igual Batuta/Alex/Mushi
_, wl_nus_antes = whitelist_de("morphNuscasPuraPousa", BACKUP)
_, wl_nus = whitelist_de("morphNuscasPuraPousa", ATUAL)
_, wl_bat = whitelist_de("morphBatutaPuraPousa", ATUAL)
_, wl_alex = whitelist_de("morphAlexPuraPousa", ATUAL)
_, wl_mushi = whitelist_de("morphMushiPuraPousa", ATUAL)
_, wl_piu = whitelist_de("morphPiuPuraPousa", ATUAL)
confere(len(wl_nus_antes) == 4 and len(wl_nus) == 12 and
        wl_nus_antes < wl_nus,
        f"Nuscas 4 -> 12 pares (novos: {sorted(wl_nus - wl_nus_antes)})")
confere(wl_nus == wl_bat == wl_alex == wl_mushi and len(wl_piu) == 12,
        "12 pares iguais aos do Batuta/Alex/Mushi; Piu segue 12")
m_nus, _ = whitelist_de("morphNuscasPuraPousa", ATUAL)
confere("f->ch!=2||f->shadow" in m_nus.group(0),
        "morphNuscasPuraPousa segue exigindo ch==2 sem shadow")
confere(("POSE_ESP2", "POSE_SOCO") not in wl_nus and
        ("POSE_SOC02", "POSE_SOCO") not in wl_nus,
        "snap startup->ativo fora da whitelist")

# Sombra: ramo base==2 removido, forma-Nuscas/Rafael no comum
m_sombra = re.search(r"morphSombraPuraPousa.*?\n\}\n", ATUAL, re.S)
confere("if(base==2)" not in m_sombra.group(0) and
        "if(base==0)" in m_sombra.group(0) and
        "if(base==3)" in m_sombra.group(0),
        "Sombra sem ramo base==2 (forma-Nuscas/Rafael: 12 do comum)")
ramos = {}
for rotulo, padrao in [("dark", r"if\(base==0\) return(.*?);"),
                       ("piu", r"if\(base==3\) return(.*?);"),
                       ("comum", r"\n  return\n(.*?);\n\}")]:
    mm = re.search(padrao, m_sombra.group(0), re.S)
    ramos[rotulo] = set(re.findall(
        r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)", mm.group(1)))
confere({k: len(v) for k, v in ramos.items()} ==
        {"dark": 10, "piu": 12, "comum": 12} and
        ramos["comum"] == wl_nus and ramos["piu"] == wl_piu,
        f"ramos do Sombra { {k: len(v) for k, v in ramos.items()} }")

# simulacao do gate nos clips do Nuscas
skin = BASE / "gamedata/sprites/nuscas/skin1"
HASH = {}
for n in NOMES:
    f = skin / (n + ".png")
    HASH[n] = (hashlib.sha256(f.read_bytes()).hexdigest()
               if f.exists() else None)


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


def ocorrencias(clips_, par):
    out = []
    for nome, entradas in clips_.items():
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


cl_nus = clips(ATUAL, "NUSCAS")
antes = simula(cl_nus, wl_nus_antes)
depois = simula(cl_nus, wl_nus)
print("antes :", dict(antes))
print("depois:", dict(depois))
confere(len(cl_nus) == 51 and antes["trans"] == 1212,
        "51 clips/1212 slots do Nuscas")
confere(antes["elegivel"] == 299 and depois["elegivel"] == 307 and
        antes["bloqueada_prev<2"] == 46 and
        depois["bloqueada_prev<2"] == 38,
        "elegivel 299 -> 307, bloqueada prev<2 46 -> 38 (+8 transicoes)")
confere(depois["bloqueada_virar"] == 5 and
        depois["elegivel_pura_nunca"] == 21 and
        depois["mesmo_token"] == 0 and depois["mesmo_hash"] == 0 and
        depois["slot_sem_arquivo"] == 7,
        "virada 5, pura-nunca 21, repeticao 0/0, sem arquivo 7")
for par in sorted(wl_nus):
    occ = ocorrencias(cl_nus, par)
    boa = [o for o in occ if o[2] < 2 and o[3] >= 2 and not o[4]]
    ma = [o for o in occ if o[2] < 2 and o[3] < 2 and not o[4]]
    confere(bool(boa) and not ma, f"par {par}: boa={boa} ma={ma}")
# uniao das formas do Sombra: so o conjunto Nuscas muda (+8/-8)
confere(1726 + (depois["elegivel"] - antes["elegivel"]) == 1734 and
        234 - (antes["bloqueada_prev<2"] - depois["bloqueada_prev<2"]) == 226,
        "uniao Sombra: elegivel 1726 -> 1734, bloqueada 234 -> 226")

# cache morph: dimensoes reais pela mesma conta do morphGera
def arr(nome):
    mm = re.search(nome + r"\[[^\]]*\]\s*=\s*\{(.*?)\};", ATUAL, re.S)
    return [int(x) for x in re.findall(
        r"-?\d+", re.sub(r"/\*.*?\*/", "", mm.group(1), flags=re.S))]


POSE_ALT, DARK_W, DARK_H = arr("POSE_ALT"), arr("DARK_W"), arr("DARK_H")
POSE_ANC, FATOR = arr("POSE_ANC"), arr("FATOR_PROPORCAO")
W_TAB = {0: arr("DARKD_W"), 1: arr("BATD_W"), 2: arr("NUSD_W"),
         3: arr("PIUC_W"), 4: arr("MUSHIE_W"), 5: arr("ALEXD_W")}
ANC_TAB = {0: arr("DARKD_ANC"), 1: arr("BATD_ANC"), 2: arr("NUSD_ANC"),
           3: arr("PIUC_ANC"), 4: arr("MUSHIE_ANC"), 5: arr("ALEXD_ANC")}


def largura_bruta(ch, pose, dh):
    if ch == 6 and W_TAB[5][pose]:
        return W_TAB[5][pose] * 96 * dh // (100 * DARK_H[pose])
    if ch == 7 and W_TAB[4][pose]:
        return W_TAB[4][pose] * 116 * dh // (100 * DARK_H[pose])
    if ch == 8 and W_TAB[2][pose]:
        return W_TAB[2][pose] * 84 * dh // (100 * DARK_H[pose])
    if ch == 9 and W_TAB[1][pose]:
        return W_TAB[1][pose] * dh // DARK_H[pose]
    if ch == 10 and W_TAB[3][pose]:
        return W_TAB[3][pose] * 94 * dh // (100 * DARK_H[pose])
    if ch in W_TAB and W_TAB[ch][pose]:
        return W_TAB[ch][pose] * dh // DARK_H[pose]
    return DARK_W[pose] * dh // DARK_H[pose]


def largura(ch, pose, dh):
    return (largura_bruta(ch, pose, dh) * FATOR[ch] + 500) // 1000


def ancora(ch, pose):
    cc = {6: 5, 7: 4, 8: 2, 9: 1, 10: 3}.get(ch, ch)
    if cc in ANC_TAB and ANC_TAB[cc][pose]:
        return ANC_TAB[cc][pose]
    if ch == 3 and POSES[pose] in ("POSE_CHUTE2", "POSE_CHUTE15",
                                   "POSE_CHUTE25"):
        return 24
    return POSE_ANC[pose]


def dim_bytes(ch, a, b):
    def dh(p):
        return POSE_ALT[p] * 274 // 216

    def dw(p):
        return largura(ch, p, dh(p))

    esq_a = -((dw(a) * ancora(ch, a)) // 100)
    esq_b = -((dw(b) * ancora(ch, b)) // 100)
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
        f"pre-aquecimento 24 pares, MORPH_MAX={morph_max}, teto 16 MiB")


class LRU:
    def __init__(self):
        self.d = OrderedDict()
        self.bytes = 0
        self.expulsos = 0

    def insere(self, ch, a, b):
        chave = (ch, a, b)
        if chave in self.d:
            self.d.move_to_end(chave)
            return
        nb = dim_bytes(ch, a, b)
        while self.d and (len(self.d) >= morph_max or
                          self.bytes + nb > bytes_max):
            _, velho = self.d.popitem(last=False)
            self.bytes -= velho
            self.expulsos += 1
        self.d[chave] = nb
        self.bytes += nb


BASE_CLIP = [0, 1, 2, 3, 4, 5, 5, 4, 2, 1, 3]
WL_PURO = {1: wl_bat, 2: wl_nus, 3: wl_piu, 4: wl_mushi, 5: wl_alex}
WL_SOMBRA_BASE = {0: ramos["dark"], 1: ramos["comum"], 2: ramos["comum"],
                  3: ramos["piu"], 4: ramos["comum"], 5: ramos["comum"]}


def instantaneo(wl_a, wl_b, ch_a, ch_b):
    lru = LRU()
    for i in range(48):  # ordem do morphPreaquecePasso: alterna lado
        ch = ch_a if i % 2 else ch_b
        a, b = pre[i // 2]
        lru.insere(ch, a, b)
    pre_ok = len(lru.d) == (24 if ch_a == ch_b else 48) \
        and lru.expulsos == 0
    for a, b in sorted((IDX[x], IDX[y]) for x, y in wl_b):
        lru.insere(ch_b, a, b)
    for a, b in sorted((IDX[x], IDX[y]) for x, y in wl_a):
        lru.insere(ch_a, a, b)
    return lru, pre_ok


piores = []
for a in range(11):
    for b in range(11):
        for tipo, wl_a in [("puro", WL_PURO.get(a, set())),
                           ("sombra", WL_SOMBRA_BASE[BASE_CLIP[a]])]:
            lru, pre_ok = instantaneo(wl_a, WL_PURO.get(b, set()), a, b)
            piores.append((lru.bytes, len(lru.d), lru.expulsos,
                           tipo, a, b, pre_ok))
piores.sort(reverse=True)
print("piores instantaneos (bytes,entradas,expulsos,tipo,a,b,pre):",
      piores[:3])
confere(piores[0] == (15509340, 72, 0, "sombra", 8, 2, True),
        "pior instantaneo: Sombra forma-Rafael x Nuscas 72 entradas, "
        "15509340 bytes (14,79 MiB), 0 expulsos, pre residente")
confere(max(p[1] for p in piores) == 72 and
        all(p[2] == 0 and p[6] for p in piores),
        "maximo 72 entradas em qualquer puro/sombra x oponente, "
        "0 expulsos, pre-aquecimento residente")
lru, _ = instantaneo(wl_nus, wl_bat, 2, 1)
confere(len(lru.d) == 72 and lru.bytes == 13842132 and lru.expulsos == 0,
        f"Nuscas x Batuta: 72 entradas/13842132 bytes "
        f"({len(lru.d)}/{lru.bytes})")

# versao consistente + nao-regressoes
confere('#define VERSAO "2.62.0"' in ATUAL, "VERSAO 2.62.0 no codigo")
confere("(v2.62.0)" in (BASE / "README.md").read_text().splitlines()[0],
        "README topo v2.62.0")
desc = json.loads((BASE / "port.json").read_text())["attr"]["desc"]
confere(desc.startswith("v2.62.0"), "port.json desc v2.62.0")
confere("USINA DO METAL" in ATUAL and '"SOCO"' in ATUAL and
        "COMBINAÇÃO DE 5 GOLPES" in ATUAL,
        "Usina do Metal / SOCO / narrador presentes")
confere("aquela-galera.log" in (BASE / "Aquela Galera.sh").read_text(),
        "log aquela-galera.log no launcher (gamedata)")
copia_antes = [l for l in BACKUP.splitlines() if "COPIA" in l]
copia_depois = [l for l in ATUAL.splitlines() if "COPIA" in l]
confere(copia_antes == copia_depois,
        "nenhum texto novo/alterado do que o Sombra copiou")

print("\nRESULTADO:", "FALHOU " + str(falhas) if falhas else "OK")
sys.exit(1 if falhas else 0)
