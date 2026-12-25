#!/usr/bin/env python3
# Teste rodada 20:04 2026-12-23: apanhar baixo R36S 2.74.0.
import pathlib, re, sys
RAIZ = pathlib.Path.home() / "workspace"
SRC = (RAIZ / "r36s-ports/aquela-galera/src/main.c").read_text()
BAK = (RAIZ / "r36s-ports/aquela-galera/tools/main-antes-2.74.0-apanhar-baixo-2026-12-23.c").read_text()
falhas = []
def ok(cond, msg):
    print(("OK  " if cond else "FALHA ") + msg)
    if not cond: falhas.append(msg)

def clips(texto):
    out = {}
    for m in re.finditer(r"static const QuadroClip (CLIP_\w+)\[", texto):
        i = m.start(); j = texto.index("};", i)
        out[m.group(1)] = re.findall(r"\{(POSE_\w+)\s*,([^}]*)\}", texto[i:j])
    return out
novo, velho = clips(SRC), clips(BAK)
ok(len(novo) == len(velho) == 344, f"clips {len(velho)}->{len(novo)}")
ok(sum(len(v) for v in novo.values()) == sum(len(v) for v in velho.values()),
   "slots totais iguais")

def base(p):
    return re.sub(r"_[BCDE]$", "", p)

CINCO = ["BATUTA", "NUSCAS", "ALEX", "PIU", "MUSHI"]
padrao = [p for p, _ in novo["CLIP_APANHAR_BAIXO_DARK"]]
ok(len(padrao) == 32 and len(set(padrao)) == 11, "CLIP_APANHAR_BAIXO_DARK padrao 11/32")
ok(padrao == [p for p, _ in velho["CLIP_APANHAR_BAIXO_DARK"]], "apanhar baixo Darkness intacto")
for c in CINCO:
    seq = [p for p, _ in novo[f"CLIP_APANHAR_BAIXO_{c}"]]
    antes = [p for p, _ in velho[f"CLIP_APANHAR_BAIXO_{c}"]]
    ok(len(set(antes)) == 8 and seq == padrao and len(set(seq)) == 11,
       f"CLIP_APANHAR_BAIXO_{c} 8->11 distintas/32 = padrao Darkness")
    ok([base(p) for p in seq] == [base(p) for p in antes],
       f"CLIP_APANHAR_BAIXO_{c} sequencia-base preservada slot a slot")

mexidos = set()
for nome in novo:
    if [t for _, t in novo[nome]] != [t for _, t in velho[nome]]:
        ok(False, f"transformacoes mudaram em {nome}")
    if [p for p, _ in novo[nome]] != [p for p, _ in velho[nome]]:
        mexidos.add(nome)
ok(mexidos == {f"CLIP_APANHAR_BAIXO_{c}" for c in CINCO},
   f"clips mexidos = {len(mexidos)} esperados, resto intacto")
trocados = sum(a != b for c in CINCO
               for (a, _), (b, _) in zip(novo[f"CLIP_APANHAR_BAIXO_{c}"],
                                         velho[f"CLIP_APANHAR_BAIXO_{c}"]))
print(f"slots com pose trocada: {trocados}")
soma = lambda d: sum(len({p for p, _ in rows}) for rows in d.values())
print(f"soma poses distintas por clip: {soma(velho)}->{soma(novo)}")

def reps(d):
    return sum(a == b for rows in d.values()
               for (a, _), (b, _) in zip(rows, rows[1:]))
ok(reps(velho) == 0 and reps(novo) == 0,
   f"repeticoes consecutivas {reps(velho)}->{reps(novo)}")

sprites = RAIZ / "r36s-ports/aquela-galera/gamedata/sprites"
pastas = sorted(p for p in sprites.iterdir() if (p / "skin1").is_dir())
ok(len(pastas) == 12, f"12 pastas de sprites ({len(pastas)})")
for arq in ["agachar_c.png", "agachar_d.png", "agachar_e.png"]:
    ok(all((p / "skin1" / arq).exists() for p in pastas),
       f"{arq} existe pros 12")

# Mobile/3DS sem o mesmo defeito (evidencia, nao so afirmacao)
kt = (RAIZ / "jogo-luta-3ds/mobile/app/src/main/java/br/com/"
      "darknessmetal7/guigofighters/MainActivity.kt").read_text()
def clip_kt(nome):
    i = kt.index(f"val {nome} ")
    j = kt.index("\nval CLIP_", i + 10)
    return re.findall(r'QuadroAnim\("([^"]+)"', kt[i:j])
for nome in ["CLIP_APANHAR_BATUTA", "CLIP_APANHAR_NUSCAS",
             "CLIP_APANHAR_ALEX", "CLIP_APANHAR_PIU",
             "CLIP_APANHAR_MUSHI"]:
    seq = clip_kt(nome)
    ok(len(seq) == 17 and len(set(seq)) >= 15,
       f"Mobile {nome} {len(set(seq))}/17 assinatura propria, sem defeito")
ok("agachar_c" not in kt and "APANHAR_BAIXO" not in kt,
   "Mobile sem variante agachar_c nem clip apanhar-baixo")
ok('versionName = "0.181.0"' in
   (RAIZ / "jogo-luta-3ds/mobile/app/build.gradle.kts").read_text(),
   "Mobile segue 0.181.0 intacto")
c3 = (RAIZ / "jogo-luta-3ds/3ds/source/main.c").read_text()
ok("CLIP_APANHAR_AGACHADO" in c3 and "agachar_c" not in c3
   and "CLIP_APANHAR_BAIXO_BATUTA" not in c3,
   "3DS apanhar agachado generico + tick por personagem, sem clip apanhar-baixo")
ok('#define VERSAO_JOGO "0.177.0"' in c3, "3DS segue 0.177.0 intacto")

ok('#define VERSAO "2.74.0"' in SRC and '"2.73.0"' not in SRC, "versao 2.74.0")
ok("logJogoIniciar(baseDir,VERSAO)" in SRC, "log persistente presente")
print("FALHAS:", len(falhas))
sys.exit(1 if falhas else 0)
