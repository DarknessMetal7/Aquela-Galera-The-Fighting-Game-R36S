#!/usr/bin/env python3
"""Teste interno 2.64.0 - variantes dash/virar pra todos (R36S).

Lacuna: dash_b/dash2_b/dash4_b/dash3_c/virar_b/virar2_b so
existiam no Darkness; nos outros 11 o slot caia na pose-base e
repetia a silhueta vizinha (7 slots/principal, 10 repeticoes
consecutivas de arquivo/principal contando o loop). Agora: 66
PNGs derivados (173->179 poses/pasta), mesmo canvas/silhueta da
base, pele pixel-identica, hash distinto da base e das irmas.
Nenhum clip tocado (331 clips/7526 slots identicos ao backup).
Cache TEX_MAX 360->366: pior par 186+179=365, pior bytes
Jonathan x Mushi 181,38 MiB RGBA; poseSemArquivo so pula as 7
so-Darkness. Versao consistente, nao-regressoes. Nao prova
aparelho/CI/video.
"""
import hashlib, json, re, sys
sys.path.insert(0, __import__('os').path.expanduser(
    '~/workspace/jogo-luta-3ds/tools'))
from pathlib import Path
import numpy as np
from PIL import Image
from editar_variante_movimento import mascara_pele

BASE = Path(__file__).resolve().parent.parent
ATUAL = (BASE / "src/main.c").read_text()
BACKUP = (BASE / "tools/main-antes-v264-variantes-dash-virar-2026-12-23.c.bak").read_text()
falhas = []
def confere(c, m):
    print(("ok  " if c else "FALHA ") + m)
    if not c: falhas.append(m)

def clips(s):
    out = {}
    for mm in re.finditer(r"static const QuadroClip (CLIP_[A-Z0-9_]+)\[[^\]]+\]=\{(.*?)\};", s, re.S):
        out[mm.group(1)] = re.findall(r"\{\s*(POSE_[A-Z0-9_]+)\s*,([^}]+)\}", mm.group(2))
    return out
ca, cb = clips(ATUAL), clips(BACKUP)
confere(ca == cb and len(ca) == 331 and sum(len(v) for v in ca.values()) == 7526,
        "331 clips/7526 slots identicos ao backup (nenhum clip tocado)")

VAR = {'dash_b': 'dash', 'dash2_b': 'dash2', 'dash4_b': 'dash4',
       'dash3_c': 'dash3', 'virar_b': 'virar', 'virar2_b': 'virar2'}
PASTAS = ['rodolpho', 'nuscas', 'piu', 'mushi', 'alex', 'joao-sequela',
          'jonathan-coutinho', 'rafael-nazario', 'gil-marvila',
          'paulo-vitor-pv', 'sombra']
SPR = BASE / "gamedata/sprites"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
total_novos = 0
for pasta in PASTAS:
    d = SPR / pasta / "skin1"
    arquivos = sorted(p.name for p in d.glob("*.png"))
    confere(len(arquivos) == 179, f"{pasta}: 179 poses (173+6)")
    for nome, base in VAR.items():
        novo, origem = d / f"{nome}.png", d / f"{base}.png"
        assert novo.exists(), novo
        total_novos += 1
        a = np.asarray(Image.open(origem).convert('RGBA'))
        b = np.asarray(Image.open(novo).convert('RGBA'))
        pele = mascara_pele(a)
        irmas = [p for p in d.glob(base + "*.png") if p != novo]
        confere(a.shape == b.shape
                and ((a[..., 3] > 0) == (b[..., 3] > 0)).all()
                and (b[..., 3] >= a[..., 3]).all()
                and (a[pele] == b[pele]).all()
                and sha(novo) != sha(origem)
                and all(sha(novo) != sha(p) for p in irmas),
                f"{pasta}/{nome}: canvas/silhueta/pele intactos, distinta da base e irmas")
confere(total_novos == 66, "66 variantes novas (11 pastas x 6)")
confere(len(list((SPR / 'guigo/skin1').glob('*.png'))) == 186,
        "guigo segue 186 poses")

# repeticao consecutiva de arquivo por principal: antes/depois
m = re.search(r"enum \{ POSE_IDLE,(.*?)\};", ATUAL, re.S)
corpo = re.sub(r"/\*.*?\*/", "", "POSE_IDLE," + m.group(1), flags=re.S)
POSES = [p.strip() for p in corpo.split(",") if p.strip().startswith("POSE_")]
BASE_B = [int(x) for x in re.findall(r"\d+", re.search(r"BASE_B\[115\]=\{([^}]+)\}", ATUAL).group(1))]
IDX = {p: i for i, p in enumerate(POSES)}
def base_de(p):
    i = IDX[p]
    return POSES[BASE_B[i - 71]] if 71 <= i < 186 else p
SEM_ANTES = {"POSE_DASH_B", "POSE_DASH2_B", "POSE_DASH4_B",
             "POSE_DASH3_C", "POSE_VIRAR_B", "POSE_VIRAR2_B",
             "POSE_ESQUIVA2_C", "POSE_CORRER_C", "POSE_ESQUIVA_C",
             "POSE_DASH4_C", "POSE_CAIR15_C", "POSE_CAIR25_C", "POSE_CAIR_C"}
SEM_DEPOIS = SEM_ANTES - {"POSE_DASH_B", "POSE_DASH2_B", "POSE_DASH4_B",
                          "POSE_DASH3_C", "POSE_VIRAR_B", "POSE_VIRAR2_B"}
for trecho in ["BATUTA", "NUSCAS", "PIU", "MUSHI", "ALEX"]:
    def repete(sem):
        r = dist = 0
        for nome, entr in ca.items():
            if trecho not in nome: continue
            eff = [base_de(t) if t in sem else t for t, _ in entr]
            dist += len(set(eff))
            r += sum(1 for i in range(len(eff)) if eff[i] == eff[(i + 1) % len(eff)])
        return r, dist
    ra, da = repete(SEM_ANTES); rd, dd = repete(SEM_DEPOIS)
    confere(ra == 10 and rd == 0 and dd == da + 5,
            f"{trecho}: repeticao consecutiva de arquivo {ra}->{rd}, distintas(soma) {da}->{dd}")

# cache: teto, pior par contagem/bytes, poseSemArquivo
confere("#define TEX_MAX 366" in ATUAL and "TEX_MAX!=360" not in ATUAL,
        "TEX_MAX 366, nenhum pino 360")
def bytes_pasta(pasta):
    tot = 0
    for p in (SPR / pasta / "skin1").glob("*.png"):
        with Image.open(p) as im: tot += im.width * im.height * 4
    return tot
pastas_todas = ['guigo'] + PASTAS
pares = sorted(((bytes_pasta(a) + bytes_pasta(b), a, b)
                for i, a in enumerate(pastas_todas)
                for b in pastas_todas[i + 1:]), reverse=True)
confere(set(pares[0][1:]) == {'jonathan-coutinho', 'mushi'}
        and abs(pares[0][0] / 1048576 - 181.38) < 0.05,
        f"pior par bytes {pares[0][1]} x {pares[0][2]} = {pares[0][0]/1048576:.2f} MiB")
confere(186 + 179 <= 366, "pior par contagem 186+179=365 <= 366")
trecho = re.search(r"static int poseSemArquivo.*?\n\}", ATUAL, re.S).group(0)
confere(all(x not in trecho for x in
            ["POSE_DASH_B", "POSE_DASH2_B", "POSE_DASH4_B",
             "POSE_DASH3_C", "POSE_VIRAR_B", "POSE_VIRAR2_B"])
        and all(x in trecho for x in
                ["POSE_ESQUIVA2_C", "POSE_CORRER_C", "POSE_ESQUIVA_C",
                 "POSE_DASH4_C", "POSE_CAIR15_C", "POSE_CAIR25_C",
                 "POSE_CAIR_C"]),
        "poseSemArquivo: 6 geradas fora, 7 so-Darkness dentro")

confere('#define VERSAO "2.64.0"' in ATUAL, "VERSAO 2.64.0")
confere("(v2.64.0)" in (BASE / "README.md").read_text().splitlines()[0],
        "README topo v2.64.0")
confere(json.loads((BASE / "port.json").read_text())["attr"]["desc"].startswith("v2.64.0"),
        "port.json v2.64.0")
confere("USINA DO METAL" in ATUAL and '"SOCO"' in ATUAL
        and "COMBINAÇÃO DE 5 GOLPES" in ATUAL, "Usina/SOCO/narrador presentes")
confere("aquela-galera.log" in (BASE / "Aquela Galera.sh").read_text(),
        "log no launcher")
confere([l for l in BACKUP.splitlines() if "COPIA" in l] ==
        [l for l in ATUAL.splitlines() if "COPIA" in l],
        "nenhum texto novo/alterado do que o Sombra copiou")
print("\nRESULTADO:", "FALHOU " + str(falhas) if falhas else "OK")
sys.exit(1 if falhas else 0)
