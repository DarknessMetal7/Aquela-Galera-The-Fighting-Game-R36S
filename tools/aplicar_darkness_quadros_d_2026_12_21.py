#!/usr/bin/env python3
# Liga os 4 quadros *_b novos de especial do Darkness (direcao D,
# 2026-12-21) no R36S/R36H: especial25_b, soco_b, soco2_b, soco15_b.
# Indices 95-98 no FIM do enum (aprovados nao mudam); tabelas por pose
# ganham o valor da pose-base (outros lutadores: 0); nos clips
# _DARK/GARRA/SUPER_DARK, holds de 4+ ticks alternam base/base/_b/_b.
# Ticks, transformacoes, frame data, dano, caixas, save, PvP, replay,
# SOCD e Terror intactos. Backup: tools/backup-darkness-d-2026-12-21/.
import re, sys

SRC = "src/main.c"
s = open(SRC, encoding="utf-8").read()
if "POSE_ESP25_B" in s:
    sys.exit("ja aplicado")

NOVOS = [("especial25_b", "POSE_ESP25_B", "POSE_ESP25"),
         ("soco_b", "POSE_SOCO_B", "POSE_SOCO"),
         ("soco2_b", "POSE_SOC02_B", "POSE_SOC02"),
         ("soco15_b", "POSE_SOC015_B", "POSE_SOC015")]

enum_txt = re.search(r"enum \{ POSE_IDLE,(.*?)\};", s, re.S).group(1)
BASE_IDX = {n: i for i, n in enumerate(
    re.findall(r"POSE_\w+", "POSE_IDLE," + enum_txt))}
assert len(BASE_IDX) == 95, len(BASE_IDX)

s = s.replace("#define NPOSE 95 /* 71 aprovadas + 24 *_b do Darkness */",
              "#define NPOSE 99 /* 71 aprovadas + 28 *_b do Darkness (D) */")
s = s.replace("  POSE_HIT2_B };",
              "  POSE_HIT2_B,\n  /* 2026-12-21 direcao D: especiais (95-98) */\n"
              "  POSE_ESP25_B,POSE_SOCO_B,POSE_SOC02_B,POSE_SOC015_B };")
s = s.replace('"esquiva2_b","cair2_b","pular2_b","hit2_b"};',
              '"esquiva2_b","cair2_b","pular2_b","hit2_b",\n'
              '  "especial25_b","soco_b","soco2_b","soco15_b"};')

def anexa(nome, valores):
    global s
    m = re.search(r"((?:static const int %s\[NPOSE\] = \{|"
                  r"static const int %s\[NPOSE\]=\{))(.*?)(\};)" % (nome, nome),
                  s, re.S)
    assert m, nome
    vals = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
    assert len(vals) == 95, (nome, len(vals))
    corpo = m.group(2).rstrip()
    if corpo.endswith("*/"):
        corpo = corpo[:corpo.rfind("/*")].rstrip()
    if not corpo.endswith(","):
        corpo += ","
    novo = corpo + "\n  /* *_b D do Darkness */ " + \
        ",".join(str(v) for v in valores) + " "
    s = s[:m.start(2)] + novo + s[m.end(2):]
    return vals

for nome in ["POSE_ALT", "POSE_ANC", "DARK_W", "DARK_H", "DARKD_W",
             "DARKD_ANC", "OLHO_X", "OLHO_Y"]:
    m = re.search(r"static const int %s\[NPOSE\]\s*=\s*\{(.*?)\};" % nome,
                  s, re.S)
    vals = [int(x) for x in re.findall(r"-?\d+", m.group(1))]
    anexa(nome, [vals[BASE_IDX[b]] for _, _, b in NOVOS])
for nome in ["BATD_W", "BATD_ANC", "NUSD_W", "NUSD_ANC", "ALEXD_W",
             "ALEXD_ANC", "PIUC_W", "PIUC_ANC", "MUSHIE_W", "MUSHIE_ANC",
             "SOMBRAD_W", "SOMBRAD_ANC"]:
    anexa(nome, [0, 0, 0, 0])

# clips do Darkness: hold de 4+ da pose-base vira base/base/_b/_b...
MAPA = {b: n for _, n, b in NOVOS}
CLIPS = ["CLIP_GARRA_DARK1", "CLIP_GARRA_DARK2", "CLIP_GARRA_DARK3",
         "CLIP_SUPER_DARK_CHAMADA", "CLIP_SUPER_DARK", "CLIP_SUPER_DARK_SEQ",
         "CLIP_SOCO_DARK", "CLIP_SOCO_BAIXO_DARK"]
trocas = 0
for clip in CLIPS:
    m = re.search(r"(static const QuadroClip %s\[[^\]]+\]=\s*\{)(.*?)(\};)"
                  % clip, s, re.S)
    assert m, clip
    entradas = list(re.finditer(r"\{(POSE_\w+),", m.group(2)))
    poses = [e.group(1) for e in entradas]
    novas = list(poses)
    i = 0
    while i < len(poses):
        j = i
        while j < len(poses) and poses[j] == poses[i]:
            j += 1
        if poses[i] in MAPA and j - i >= 4:
            for k in range(i + 2, j):
                if (k - i) % 4 >= 2:
                    novas[k] = MAPA[poses[i]]
        i = j
    corpo = m.group(2)
    for e, nova in zip(reversed(entradas), reversed(novas)):
        if nova != e.group(1):
            corpo = corpo[:e.start(1)] + nova + corpo[e.end(1):]
            trocas += 1
    s = s[:m.start(2)] + corpo + s[m.end(2):]

open(SRC, "w", encoding="utf-8").write(s)
print(f"OK 4 quadros ligados, {trocas} ticks de clip alternando *_b D")
