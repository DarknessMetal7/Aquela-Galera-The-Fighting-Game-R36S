#!/usr/bin/env python3
"""Teste interno 2.61.0 - quadros do Sombra (R36S, local).

O Sombra nao tem clips proprios: luta shadow sobre o
estilo copiado (ch 0..10, clip do base). Parse da uniao
dos 6 conjuntos-base atual x backup 2.61.0: nenhum clip
tocado (tokens/ticks/transformacoes identicos nos 7129
slots, anteriores intactos); simulacao do gate do morph
em loop antes (Sombra sem whitelist) x depois (pares por
forma: Darkness 10, Batuta/Mushi/Alex/Piu 12, Nuscas 4,
formas novas pelo base); repeticao/sem arquivo/distintos
conferidos; cache morph 80 entradas com teto de 16 MiB
simulado em LRU+bytes pelas dimensoes reais: pior caso
instantaneo forma-Darkness x Mushi (70 entradas,
14515404 bytes, 0 expulsos, pre-aquecimento residente),
maximo de entradas 72, e ciclo extremo de troca por
todas as 11 formas com/sem whitelist (tetos nunca
passam; expulsos medidos). Versao consistente. Nao prova
aparelho/CI/video.
"""
import hashlib
import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ATUAL = (BASE / "src/main.c").read_text()
BACKUP = (BASE / "tools/main-antes-v261-quadros-sombra-2026-12-23.c.bak").read_text()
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


# ch, trecho do clip, skin desenhada (copiado), pares esperados
FORMAS = [(0, "DARK", "guigo", 10), (1, "BATUTA", "rodolpho", 12),
          (2, "NUSCAS", "nuscas", 4), (3, "PIU", "piu", 12),
          (4, "MUSHI", "mushi", 12), (5, "ALEX", "alex", 12)]
BASE_CLIP = [0, 1, 2, 3, 4, 5, 5, 4, 2, 1, 3]  # chBaseClip

confere(clips(ATUAL, "SOMBRA") == {},
        "Sombra sem clips proprios (CLIP_*_SOMBRA = 0)")
confere("static const int BASE[11]={0,1,2,3,4,5,5,4,2,1,3}" in ATUAL,
        "chBaseClip intacto (formas novas pelo base)")
confere("static int chDesenhoSombra(int shadow,int ch,int pose){\n"
        "  (void)shadow; (void)pose; return ch; }" in ATUAL,
        "desenho sempre o copiado nas trevas (intacto)")

# nenhum clip tocado: todos os clips identicos ao backup
todos_a, todos_b = clips(ATUAL, ""), clips(BACKUP, "")
confere(set(todos_a) == set(todos_b) and todos_a == todos_b,
        f"todos os {len(todos_a)} clips identicos ao backup "
        "(tokens/ticks/transformacoes, anteriores intactos)")
confere(sum(len(v) for v in todos_a.values()) == 7526,
        "7526 slots no total de clips (7129 base + 397 genericos)")

HASHES = {}
for ch, trecho, dirn, _ in FORMAS:
    skin = BASE / "gamedata/sprites" / dirn / "skin1"
    arquivos = sorted(skin.glob("*.png"))
    hashes = {hashlib.sha256(f.read_bytes()).hexdigest()
              for f in arquivos}
    HASHES[ch] = {}
    for n in NOMES:
        f = skin / (n + ".png")
        HASHES[ch][n] = (hashlib.sha256(f.read_bytes()).hexdigest()
                         if f.exists() else None)
    print(f"skin {dirn}: {len(arquivos)} arquivos/{len(hashes)} hashes")


def whitelist_de(funcao, texto=ATUAL):
    m = re.search(funcao + r".*?\n\}\n", texto, re.S)
    return m, set(re.findall(
        r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)", m.group(0)))


# whitelist do Sombra: pares por ramo base==0/2/3 e ramo comum
m_sombra = re.search(r"morphSombraPuraPousa.*?\n\}\n", ATUAL, re.S)
confere(m_sombra is not None and "!f->shadow" in m_sombra.group(0)
        and "base=chBaseClip(f->ch)" in m_sombra.group(0),
        "whitelist so shadow, pelo base da forma copiada")
confere("!morphSombraPuraPousa(f,pose)" in ATUAL,
        "morphPode consulta a whitelist do Sombra")
ramos = {}
for rotulo, padrao in [("dark", r"if\(base==0\) return(.*?);"),
                       ("nuscas", r"if\(base==2\) return(.*?);"),
                       ("piu", r"if\(base==3\) return(.*?);"),
                       ("comum", r"\n  return\n(.*?);\n\}")]:
    mm = re.search(padrao, m_sombra.group(0), re.S)
    ramos[rotulo] = set(re.findall(
        r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)", mm.group(1)))
confere({k: len(v) for k, v in ramos.items()} ==
        {"dark": 10, "nuscas": 4, "piu": 12, "comum": 12},
        f"pares por ramo { {k: len(v) for k, v in ramos.items()} }")
WL_BASE = {0: ramos["dark"], 1: ramos["comum"], 2: ramos["nuscas"],
           3: ramos["piu"], 4: ramos["comum"], 5: ramos["comum"]}
confere(("POSE_ESP2", "POSE_SOCO") not in ramos["dark"] and
        ("POSE_SOC02", "POSE_SOCO") not in ramos["comum"],
        "snap startup->ativo fora das whitelists")
# whitelists dos anteriores intactas e iguais aos ramos
_, wl_batuta = whitelist_de("morphBatutaPuraPousa")
_, wl_nuscas = whitelist_de("morphNuscasPuraPousa")
_, wl_alex = whitelist_de("morphAlexPuraPousa")
_, wl_piu = whitelist_de("morphPiuPuraPousa")
_, wl_mushi = whitelist_de("morphMushiPuraPousa")
confere(wl_batuta == wl_alex == wl_mushi == ramos["comum"] and
        wl_piu == ramos["piu"] and wl_nuscas == ramos["nuscas"],
        "Batuta/Nuscas/Alex/Piu/Mushi intactos (12/4/12/12/12), "
        "ramos do Sombra iguais aos deles")
for fn, ch in [("morphBatutaPuraPousa", 1), ("morphNuscasPuraPousa", 2),
               ("morphPiuPuraPousa", 3), ("morphMushiPuraPousa", 4),
               ("morphAlexPuraPousa", 5)]:
    mm, _ = whitelist_de(fn)
    confere(f"f->ch!={ch}||f->shadow" in mm.group(0),
            f"{fn} segue exigindo ch=={ch} sem shadow")


def simula(clips_, hash_, whitelist):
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
            hi = hash_[NOMES[IDX[toks[i]]]]
            hj = hash_[NOMES[IDX[toks[j]]]]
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


antes_tot, depois_tot = Counter(), Counter()
dist_tot = 0
for ch, trecho, dirn, npares in FORMAS:
    cl = clips(ATUAL, trecho)
    antes = simula(cl, HASHES[ch], set())       # Sombra sem whitelist
    depois = simula(cl, HASHES[ch], WL_BASE[ch])
    antes_tot.update(antes)
    depois_tot.update(depois)
    dist = sum(len({t for t, _ in v}) for v in cl.values())
    dist_tot += dist
    print(f"forma ch{ch} {trecho}: clips {len(cl)} slots "
          f"{sum(len(v) for v in cl.values())} distintos {dist} "
          f"elegivel {antes['elegivel']}->{depois['elegivel']} "
          f"prev<2 {antes['bloqueada_prev<2']}->"
          f"{depois['bloqueada_prev<2']}")
    confere(len(WL_BASE[ch]) == npares,
            f"forma {trecho}: {npares} pares liberados pro Sombra")
    for par in sorted(WL_BASE[ch]):
        occ = ocorrencias(cl, par)
        boa = [o for o in occ if o[2] < 2 and o[3] >= 2 and not o[4]]
        ma = [o for o in occ if o[2] < 2 and o[3] < 2 and not o[4]]
        confere(bool(boa) and not ma,
                f"forma {trecho} par {par}: boa={boa} ma={ma}")

print("antes :", dict(antes_tot))
print("depois:", dict(depois_tot))
confere(antes_tot["trans"] == 7129, "7129 slots/ticks na uniao das formas")
confere(dist_tot == 2732, f"distintos por clip (soma) {dist_tot} (sem mudanca)")
confere(antes_tot["elegivel"] == 1653 and depois_tot["elegivel"] == 1726,
        "elegiveis pro Sombra 1653 -> 1726")
confere(antes_tot["bloqueada_prev<2"] == 307 and
        depois_tot["bloqueada_prev<2"] == 234,
        "bloqueadas prev<2 307 -> 234 (73 transicoes liberadas)")
confere(antes_tot["bloqueada_virar"] == depois_tot["bloqueada_virar"] == 30,
        "bloqueadas de virada 30 -> 30")
confere(depois_tot["elegivel_pura_nunca"] ==
        antes_tot["elegivel_pura_nunca"] == 122,
        "nenhuma pose pura nova deixa de pousar (122)")
confere(antes_tot["mesmo_token"] == depois_tot["mesmo_token"] == 5 and
        antes_tot["mesmo_hash"] == depois_tot["mesmo_hash"] == 5,
        "repeticao consecutiva token/hash 5/5 (fechamentos "
        "forma-Darkness, clips compartilhados nao tocados)")
confere(antes_tot["slot_sem_arquivo"] ==
        depois_tot["slot_sem_arquivo"] == 35,
        "slots com variante sem arquivo 35 (7 por base nao-Darkness, "
        "sem variante distinta existente alem da pose-base)")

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
    # replica larguraPoseBruta (divisao inteira, positivos)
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
confere("morphBytes+(long)W*H*4>MORPH_BYTES_MAX" in ATUAL and
        "morphTotal>=MORPH_MAX" in ATUAL,
        "expulsao LRU ate caber em contagem e bytes no codigo")


class LRU:
    def __init__(self):
        self.d = OrderedDict()
        self.bytes = 0
        self.expulsos = 0
        self.geracoes = 0

    def insere(self, ch, a, b):
        chave = (ch, a, b)
        if chave in self.d:
            self.d.move_to_end(chave)
            return
        nb = dim_bytes(ch, a, b)
        self.geracoes += 1
        while self.d and (len(self.d) >= morph_max or
                          self.bytes + nb > bytes_max):
            _, velho = self.d.popitem(last=False)
            self.bytes -= velho
            self.expulsos += 1
        self.d[chave] = nb
        self.bytes += nb


def wl_sombra(ch):
    return WL_BASE[BASE_CLIP[ch]]


def wl_oponente(ch):
    return {1: wl_batuta, 2: wl_nuscas, 3: wl_piu,
            4: wl_mushi, 5: wl_alex}.get(ch, set())


def instantaneo(forma, oponente):
    lru = LRU()
    for i in range(48):  # ordem do morphPreaquecePasso: alterna lado
        ch = forma if i % 2 else oponente
        a, b = pre[i // 2]
        lru.insere(ch, a, b)
    pre_ok = len(lru.d) == (24 if forma == oponente else 48) \
        and lru.expulsos == 0
    for a, b in sorted((IDX[x], IDX[y]) for x, y in wl_oponente(oponente)):
        lru.insere(oponente, a, b)
    for a, b in sorted((IDX[x], IDX[y]) for x, y in wl_sombra(forma)):
        lru.insere(forma, a, b)
    return lru, pre_ok


# validacao da conta: Mushi x Alex da rodada anterior
lru, _ = instantaneo(4, 5)
# instantaneo(4,5) usa wl do Sombra forma-Mushi = mesmos 12
confere(len(lru.d) == 72 and lru.bytes == 13459064 and lru.expulsos == 0,
        f"conta validada contra 2.60.0: 72 entradas/13459064 bytes "
        f"({len(lru.d)}/{lru.bytes})")

piores = []
for forma in range(11):
    for oponente in range(11):
        lru, pre_ok = instantaneo(forma, oponente)
        piores.append((lru.bytes, len(lru.d), lru.expulsos,
                       forma, oponente, pre_ok))
piores.sort(reverse=True)
print("piores instantaneos (bytes,entradas,expulsos,forma,oponente,pre):",
      piores[:3])
confere(piores[0] == (14515404, 70, 0, 0, 4, True),
        "pior instantaneo: Sombra forma-Darkness x Mushi 70 entradas, "
        "14515404 bytes (13,84 MiB), 0 expulsos, pre residente")
confere(max(p[1] for p in piores) == 72 and
        all(p[2] == 0 and p[5] for p in piores),
        "maximo 72 entradas em qualquer forma x oponente, "
        "0 expulsos, pre-aquecimento residente")


def ciclo(forma_inicial, oponente, com_whitelist):
    lru = LRU()
    for i in range(48):
        ch = forma_inicial if i % 2 else oponente
        a, b = pre[i // 2]
        lru.insere(ch, a, b)
    pre_chaves = {(forma_inicial, a, b) for a, b in pre} | \
                 {(oponente, a, b) for a, b in pre}
    for a, b in sorted((IDX[x], IDX[y]) for x, y in wl_oponente(oponente)):
        lru.insere(oponente, a, b)
    for forma in [(forma_inicial + i) % 11 for i in range(11)]:
        for a, b in pre:
            lru.insere(forma, a, b)
        if com_whitelist:
            for a, b in sorted((IDX[x], IDX[y]) for x, y in wl_sombra(forma)):
                lru.insere(forma, a, b)
        for a, b in pre:  # oponente segue usando
            lru.insere(oponente, a, b)
        for a, b in sorted((IDX[x], IDX[y])
                           for x, y in wl_oponente(oponente)):
            lru.insere(oponente, a, b)
    sobrevivem = sum(1 for k in pre_chaves if k in lru.d)
    return lru, sobrevivem, len(pre_chaves)


for com in (False, True):
    lru, sob, tot = ciclo(0, 4, com)
    print(f"ciclo 11 formas forma-Darkness x Mushi "
          f"{'com' if com else 'sem'} whitelist: {len(lru.d)} entradas, "
          f"{lru.bytes} bytes ({lru.bytes / 1048576:.2f} MiB), "
          f"expulsos {lru.expulsos}, geracoes {lru.geracoes}, "
          f"pre {sob}/{tot}")
    confere(len(lru.d) <= morph_max and lru.bytes <= bytes_max,
            "tetos do cache nunca passam no ciclo extremo")
lru_sem, _, _ = ciclo(0, 4, False)
lru_com, sob, tot = ciclo(0, 4, True)
confere((lru_sem.expulsos, lru_com.expulsos) == (196, 298) and
        lru_com.geracoes - lru_sem.geracoes == 102,
        "ciclo extremo: expulsos 196 sem whitelist -> 298 com "
        "(+102 geracoes; expulsao ja existia pelas trocas de forma)")
confere(sob == 24 and tot == 48,
        "ciclo extremo: so o pre-aquecimento do oponente segue "
        "residente (24/48)")

# versao consistente + regressoes declaradas
confere('#define VERSAO "2.61.0"' in ATUAL, "VERSAO 2.61.0 no codigo")
confere("(v2.61.0)" in (BASE / "README.md").read_text().splitlines()[0],
        "README topo v2.61.0")
desc = json.loads((BASE / "port.json").read_text())["attr"]["desc"]
confere(desc.startswith("v2.61.0"), "port.json desc v2.61.0")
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
