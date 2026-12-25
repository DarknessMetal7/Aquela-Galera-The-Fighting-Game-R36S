#!/usr/bin/env python3
# Liga os 45 quadros novos do Darkness (direcao D, segunda rodada,
# 2026-12-21; gerar_darkness_quadros_d2_2026_12_21.py) no R36S/R36H.
# - Indices 99..143 no FIM do enum (aprovados e *_b da rodada 1 nao
#   mudam de numero); NPOSE 99->144, cache TEX_MAX 170->215
#   (144 do Darkness + 71 do outro lutador residentes).
# - So o Darkness tem os PNGs novos; nenhum clip de outro lutador usa
#   as poses novas (Sombra copiando o estilo Darkness veste o sprite
#   dele tingido, como ja fazia). Tabelas dos outros = 0; altura/
#   ancora/largura/olho do quadro novo = os da pose-base.
# - Religacao so nos clips _DARK/GARRA_DARK/SUPER_DARK, trocando o
#   NOME da pose em ticks de hold: run>=4 alterna em pares
#   base/variante, run==3 poe a variante no meio, run==2 poe a
#   variante no 2o tick; onde ja alternava base/*_b, o *_c entra no
#   lugar de *_b alternados. Ticks, transformacoes (dy/esc/rot/ghost/
#   dx), frame data, dano, caixas, save, PvP, replay, SOCD e Corredor
#   do Terror intactos; zero alocacao nova.
# - poseBaseB/familiaPose crescem junto (variante = mesma familia e
#   mesmo corpo da base). Backup: tools/backup-darkness-d2-2026-12-21/.
import re, sys

SRC = "src/main.c"
s = open(SRC, encoding="utf-8").read()
if "POSE_IDLE_B" in s:
    sys.exit("ja aplicado")

# (arquivo, sufixo, enum-base, familia) na ordem do gerador
QUADROS = [
    ("idle", "_b", "POSE_IDLE", 0), ("idle2", "_c", "POSE_IDLE2", 0),
    ("taunt25", "_b", "POSE_TAUNT25", 9),
    ("taunt2", "_c", "POSE_TAUNT2", 9),
    ("agachar25", "_b", "POSE_AGACH25", 6),
    ("cair", "_b", "POSE_CAIR", 7), ("cair15", "_b", "POSE_CAIR15", 7),
    ("cair25", "_b", "POSE_CAIR25", 7),
    ("levantar", "_b", "POSE_LEVANTAR", 8),
    ("levantar15", "_b", "POSE_LEVANTAR15", 8),
    ("levantar25", "_b", "POSE_LEVANTAR25", 8),
    ("esquiva", "_b", "POSE_ESQUIVA", 7),
    ("esquiva3", "_b", "POSE_ESQUIVA3", 7),
    ("esquiva2", "_c", "POSE_ESQUIVA2", 7),
    ("dash", "_b", "POSE_DASH", 1), ("dash2", "_b", "POSE_DASH2", 1),
    ("dash3", "_b", "POSE_DASH3", 1), ("dash4", "_b", "POSE_DASH4", 1),
    ("dash3", "_c", "POSE_DASH3", 1),
    ("virar", "_b", "POSE_VIRAR", 1), ("virar2", "_b", "POSE_VIRAR2", 1),
    ("tonto2", "_b", "POSE_TONTO2", 4),
    ("agachar", "_c", "POSE_AGACH", 6),
    ("bloquear", "_c", "POSE_BLOQ", 5),
    ("andar", "_b", "POSE_ANDAR", 1), ("andar2", "_b", "POSE_ANDAR2", 1),
    ("andar3", "_b", "POSE_ANDAR3", 1),
    ("correr", "_b", "POSE_CORRER", 1),
    ("correr2", "_b", "POSE_CORRER2", 1),
    ("correr3", "_b", "POSE_CORRER3", 1),
    ("correr", "_c", "POSE_CORRER", 1),
    ("pular", "_b", "POSE_PULAR", 2),
    ("pular15", "_b", "POSE_PULAR15", 2),
    ("pular25", "_b", "POSE_PULAR25", 2),
    ("bloquear15", "_b", "POSE_BLOQ15", 5),
    ("bloquear25", "_b", "POSE_BLOQ25", 5),
    ("hit15", "_b", "POSE_HIT15", 4), ("hit25", "_b", "POSE_HIT25", 4),
    ("chute15", "_b", "POSE_CHUTE15", 3),
    ("chute2", "_b", "POSE_CHUTE2", 3),
    ("especial", "_c", "POSE_ESP", 3),
    ("especial2", "_c", "POSE_ESP2", 3),
    ("especial15", "_c", "POSE_ESP15", 3),
    ("esquiva", "_c", "POSE_ESQUIVA", 7),
    ("dash4", "_c", "POSE_DASH4", 1),
]
assert len(QUADROS) == 45
NOVOS = [b + suf.upper() for _, suf, b, _ in QUADROS]

enum_txt = re.search(r"enum \{ POSE_IDLE,(.*?)\};", s, re.S).group(1)
BASE_IDX = {n: i for i, n in enumerate(
    re.findall(r"POSE_\w+", "POSE_IDLE," + enum_txt))}
assert len(BASE_IDX) == 99, len(BASE_IDX)

# versao / NPOSE / cache / cabecalho
s = s.replace('#define VERSAO "2.41.0"', '#define VERSAO "2.42.0"', 1)
s = s.replace("#define NPOSE 99 /* 71 aprovadas + 28 *_b do Darkness (D) */",
              "#define NPOSE 144 /* 71 aprovadas + 73 variantes do "
              "Darkness (D) */", 1)
s = s.replace("""/* 2026-12-21 quadros *_b (direcao D): so o Darkness tem as
   28 poses novas, entao a luta inteira residente e 99+71=170
   (espelho compartilha; Sombra copia veste o dele). */
#define TEX_MAX 170""",
              """/* 2026-12-21 quadros *_b/*_c (direcao D, 2 rodadas): so o
   Darkness tem as 73 poses novas, entao a luta inteira
   residente e 144+71=215 (espelho compartilha; Sombra copia
   veste o dele). Memoria medida em tools/medir_cache.py. */
#define TEX_MAX 215""", 1)
s = s.replace("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.41.0 DARKNESS DIRECAO D""",
              """/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.42.0 DARKNESS DIRECAO D, SEGUNDA RODADA (local, sem subir):
   45 quadros distintos novos sobre os aprovados (33 *_b nas bases
   sem variante + 12 *_c onde o hold ja alternava), priorizando
   entrada (taunt25x8), cair/K.O., idle (idlex8), MAX e os clips
   abaixo da meta da auditoria (esquiva/rolamento/dash/virar/tonto/
   andar/correr/pular/bloquear/apanhar/chute/especiais): NPOSE 144,
   cache 215 (144+71 residentes). Religacao so nos clips do
   Darkness, mesmos ticks/transformacoes; frame data/dano/caixas/
   save/PvP/replay/SOCD/Terror intactos. Folha de conferencia
   guardada (nao mostrada, regra 3 imagens/3h). Scripts
   tools/gerar_darkness_quadros_d2_2026_12_21.py e aplicar_...;
   backup tools/backup-darkness-d2-2026-12-21/.
   2.41.0 DARKNESS DIRECAO D""", 1)

# enum e POSE_NAME: anexa no fim
s = s.replace("  POSE_ESP25_B,POSE_SOCO_B,POSE_SOC02_B,POSE_SOC015_B };",
              "  POSE_ESP25_B,POSE_SOCO_B,POSE_SOC02_B,POSE_SOC015_B,\n"
              "  /* 2026-12-21 direcao D, 2a rodada (99-143): entrada/\n"
              "     cair-KO/idle/MAX + clips abaixo da meta */\n  "
              + ",".join(NOVOS[:8]) + ",\n  " + ",".join(NOVOS[8:16])
              + ",\n  " + ",".join(NOVOS[16:24]) + ",\n  "
              + ",".join(NOVOS[24:32]) + ",\n  "
              + ",".join(NOVOS[32:40]) + ",\n  "
              + ",".join(NOVOS[40:]) + " };", 1)
s = s.replace('  "especial25_b","soco_b","soco2_b","soco15_b"};',
              '  "especial25_b","soco_b","soco2_b","soco15_b",\n  '
              + ",".join('"%s%s"' % (n, suf) for n, suf, _, _ in QUADROS[:8])
              + ",\n  "
              + ",".join('"%s%s"' % (n, suf) for n, suf, _, _ in QUADROS[8:16])
              + ",\n  "
              + ",".join('"%s%s"' % (n, suf) for n, suf, _, _ in QUADROS[16:24])
              + ",\n  "
              + ",".join('"%s%s"' % (n, suf) for n, suf, _, _ in QUADROS[24:32])
              + ",\n  "
              + ",".join('"%s%s"' % (n, suf) for n, suf, _, _ in QUADROS[32:40])
              + ",\n  "
              + ",".join('"%s%s"' % (n, suf) for n, suf, _, _ in QUADROS[40:])
              + "};", 1)

def tabela(nome):
    m = re.search(r"(static const int %s\[NPOSE\]\s*=\s*\{)(.*?)(\};)"
                  % nome, s, re.S)
    assert m, nome
    vals = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
    assert len(vals) == 99, (nome, len(vals))
    return m, vals

def anexa(nome, novos):
    global s
    m, _ = tabela(nome)
    corpo = m.group(2).rstrip()
    if not corpo.endswith(","):
        corpo += ","
    linhas = ["  /* variantes D2 do Darkness: valor da pose-base */"]
    for i in range(0, len(novos), 8):
        linhas.append("  " + ",".join(str(v) for v in novos[i:i+8])
                      + ("," if i + 8 < len(novos) else ""))
    s = s[:m.start()] + m.group(1) + corpo + "\n" + "\n".join(linhas) \
        + " };" + s[m.end():]

for nome in ("POSE_ALT", "POSE_ANC", "DARK_W", "DARK_H", "DARKD_W",
             "DARKD_ANC", "OLHO_X", "OLHO_Y"):
    _, vals = tabela(nome)
    anexa(nome, [vals[BASE_IDX[b]] for _, _, b, _ in QUADROS])
for nome in ("BATD_W", "BATD_ANC", "NUSD_W", "NUSD_ANC", "ALEXD_W",
             "ALEXD_ANC", "PIUC_W", "PIUC_ANC", "MUSHIE_W", "MUSHIE_ANC",
             "SOMBRAD_W", "SOMBRAD_ANC"):
    anexa(nome, [0] * len(QUADROS))

# poseBaseB cresce junto: 28 da rodada 1 + 45 da segunda
m = re.search(r"static const int BASE_B\[28\]=\{([\d,]+)\};\n"
              r"  return pose>=71&&pose<99\?BASE_B\[pose-71\]:pose; \}",
              s)
assert m
base_b = m.group(1) + "," + ",".join(str(BASE_IDX[b])
                                     for _, _, b, _ in QUADROS)
s = s[:m.start()] + ("static const int BASE_B[73]={%s};\n"
                     "  return pose>=71&&pose<144?BASE_B[pose-71]:pose; }"
                     % base_b) + s[m.end():]

# familiaPose: variantes novas na familia da pose-base
fam = {}
for (_, _, b, f), novo in zip(QUADROS, NOVOS):
    fam.setdefault(f, []).append(novo)
bloco = "  /* 2026-12-21 variantes D2 na familia da pose-base */\n" \
    + "\n".join("  if(%s) return %d;"
                % ("||".join("pose==" + p for p in ps), f)
                for f, ps in sorted(fam.items())) + "\n"
s = s.replace("static int familiaPose(int pose){\n",
              "static int familiaPose(int pose){\n" + bloco, 1)

# --- religacao nos clips do Darkness ---
# variantes por base, em ordem (inclui *_b ja existente quando o
# novo e *_c: ele entra alternando com o *_b de sempre)
VARIANTES = {}
for (_, suf, b, _), novo in zip(QUADROS, NOVOS):
    VARIANTES.setdefault(b, []).append(novo)
for b in ("POSE_IDLE2", "POSE_TAUNT2", "POSE_ESQUIVA2", "POSE_AGACH",
          "POSE_BLOQ", "POSE_ESP", "POSE_ESP2", "POSE_ESP15"):
    VARIANTES[b] = [b + "_B"] + VARIANTES[b]  # *_b da rodada 1 primeiro
PREGADOS = {
    "CLIP_GARRA_DARK1": {8, 25}, "CLIP_GARRA_DARK3": {35},
    "CLIP_SUPER_DARK_CHAMADA": {29}, "CLIP_SUPER_DARK": {12, 61},
    "CLIP_ENTRADA_DARK": {26, 59}, "CLIP_IDLE_DARK": {22},
    "CLIP_APANHAR_DARK": {31}, "CLIP_VITORIA_DARK": {16},
}
PULAR = {"CLIP_POUSO_DARK"}
trocas = 0
relatorio = {}

def processa(m):
    global trocas
    nome, corpo = m.group(1), m.group(2)
    if "_DARK" not in nome or nome in PULAR \
            or nome.startswith("CLIP_ASSENTA") \
            or nome.startswith("CLIP_GUARDA_ENTRADA") \
            or nome.startswith("CLIP_GUARDA_SAIDA"):
        return m.group(0)
    entradas = list(re.finditer(r"\{(POSE_\w+)(\s*,)", corpo))
    poses = [e.group(1) for e in entradas]
    novas = list(poses)
    # runs da sequencia
    runs = []
    for i, p in enumerate(poses):
        if runs and runs[-1][0] == p:
            runs[-1][2] += 1
        else:
            runs.append([p, i, 1])
    ocorrencia = {}
    for pose, ini, tam in runs:
        # base com variante nova (var[0] novo ou var=[*_b velho,*_c])
        if pose in VARIANTES:
            var = VARIANTES[pose]
            velho_b = var[0] == pose + "_B" and len(var) > 1
            tem_b_no_clip = (pose + "_B") in poses
            ocorrencia[pose] = ocorrencia.get(pose, 0) + 1
            oc = ocorrencia[pose]
            if velho_b and tem_b_no_clip:
                continue  # quem alterna e o run do *_b (abaixo)
            if tam >= 4:
                padrao = [pose, var[0]] + ([var[1]] if len(var) > 1
                                           else [pose]) + [var[0]]
                for r in range(tam):
                    novas[ini + r] = padrao[(r // 2) % 4]
            elif tam == 3:
                novas[ini + 1] = var[min(oc - 1, len(var) - 1)]
                if len(var) > 1 and oc == 1:
                    novas[ini + 2] = var[1]
            elif tam == 2:
                novas[ini + 1] = var[min(oc - 1, len(var) - 1)]
            continue
        # run do *_b velho cuja base ganhou *_c: alterna *_b/*_c
        if pose.endswith("_B") and pose[:-2] in VARIANTES \
                and len(VARIANTES[pose[:-2]]) > 1 \
                and VARIANTES[pose[:-2]][0] == pose:
            chave = pose + "#b"
            ocorrencia[chave] = ocorrencia.get(chave, 0) + 1
            oc = ocorrencia[chave]
            c = VARIANTES[pose[:-2]][1]
            if tam >= 4:
                for r in range(tam):
                    novas[ini + r] = pose if (r // 2) % 2 == 0 else c
            elif oc % 2 == 0:
                for r in range(tam):
                    novas[ini + r] = c
    for i in PREGADOS.get(nome, ()):
        novas[i] = poses[i]
    n = sum(1 for a, b in zip(poses, novas) if a != b)
    if n:
        trocas += n
        relatorio[nome] = (len(poses), len(set(poses)), len(set(novas)), n)
    partes, ultimo = [], 0
    for e, q in zip(entradas, novas):
        partes.append(corpo[ultimo:e.start(1)])
        partes.append(q)
        ultimo = e.end(1)
    partes.append(corpo[ultimo:])
    return m.group(0)[:m.start(2) - m.start()] + "".join(partes) \
        + m.group(0)[m.end(2) - m.start():]

s = re.sub(r"static const Quadro(?:Clip|Esquiva) (CLIP_\w+)"
           r"\[[^\]]+\]=\s*\{(.*?)\};", processa, s, flags=re.S)

# testes: consequencia direta da enumeracao/teto/versao novos
s = s.replace("NPOSE!=99", "NPOSE!=144")
s = s.replace("TEX_MAX!=170", "TEX_MAX!=215")
s = s.replace("NPOSE+71!=170", "NPOSE+71!=215")
s = s.replace("texTotal!=170", "texTotal!=215")
s = s.replace("NCHAR*NPOSE!=1089", "NCHAR*NPOSE!=1584")
s = s.replace("proprias+golpes+28!=NPOSE", "proprias+golpes+73!=NPOSE")
s = s.replace('strcmp(VERSAO,"2.41.0")', 'strcmp(VERSAO,"2.42.0")')
s = s.replace("/* 99+71 */", "/* 144+71 */")
s = s.replace("/* 71+71+28 */", "/* 71+71+73 */")

# tempos medidos no harness (variantes criam tempos novos nos holds)
for velho, novo in [('if(tIdle!=30||tAndar!=16||tCorrer!=16||tPulo!=13||tSoco!=14 /* 2.41.0 +3 tempos *_b D */||\n       tChute!=14||tCd!=17||tHit!=12||tBloq!=12||tTaunt!=22||', 'if(tIdle!=36||tAndar!=24||tCorrer!=24||tPulo!=29||tSoco!=14 /* 2.42.0 variantes D2 */||\n       tChute!=20||tCd!=23||tHit!=15||tBloq!=16||tTaunt!=27||'), ('if(tIdle!=30||tAndar!=16||tCorrer!=16||tAgach!=24||\n       tGuarda!=11) ok=0; /* 1.37.0 */', 'if(tIdle!=36||tAndar!=24||tCorrer!=24||tAgach!=26||\n       tGuarda!=15) ok=0; /* 2.42.0 variantes D2 */'), ('if(tSoco!=14 /* 2.41.0 +3 tempos *_b D */||tChute!=14||tCd!=17||tBaixo!=11||tBaixo2!=15) ok=0;', 'if(tSoco!=14 /* 2.42.0 variantes D2 */||tChute!=20||tCd!=23||tBaixo!=14||tBaixo2!=18) ok=0;'), ('if(tPulo!=13) ok=0;', 'if(tPulo!=29) ok=0; /* 2.42.0 variantes D2 */'), ('if(tHit!=12||tHitB!=14||tBloq!=12||tBloqB!=13||tTonto!=18||', 'if(tHit!=15||tHitB!=16||tBloq!=16||tBloqB!=13||tTonto!=20|| /* 2.42.0 D2 */'), ('tCairAr!=5||tCairChao!=10||tRola!=8||tLevanta!=8) ok=0;', 'tCairAr!=8||tCairChao!=19||tRola!=11||tLevanta!=11) ok=0;'), ('if(tTaunt!=22||tVit!=37||tAgach!=24||tGuardaB!=12||', 'if(tTaunt!=27||tVit!=37||tAgach!=26||tGuardaB!=13|| /* 2.42.0 D2 */'), ('if(tDash!=5||tFreio!=7||tVira!=5||tGuarda!=4||tGuardaB!=4||\n       tDesce!=4||tSobe!=4||tGiro!=5||tGiroSuper!=15) ok=0;', 'if(tDash!=10||tFreio!=10||tVira!=9||tGuarda!=4||tGuardaB!=4|| /* 2.42.0 D2 */\n       tDesce!=6||tSobe!=5||tGiro!=5||tGiroSuper!=15) ok=0;'), ('if(tTaunt!=22||tVit!=37||tEntrada!=27||', 'if(tTaunt!=27||tVit!=37||tEntrada!=30|| /* 2.42.0 D2 */'), ('tVira!=5||tPouso!=9||tRola!=8||tRec!=8||tMax!=10||', 'tVira!=9||tPouso!=9||tRola!=11||tRec!=16||tMax!=13|| /* 2.42.0 D2 */'), ('if(poseBaseB(poseAtual(&F[0]))!=poseViva) ok=0;', 'if(poseBaseB(poseAtual(&F[0]))!=poseBaseB(poseViva)) ok=0; /* 2.42.0 D2 */'), ('if(post==0&&poseViva!=POSE_AGACH&&\n           poseViva!=POSE_AGACH15&&poseViva!=POSE_AGACH25&&\n           poseViva!=POSE_AGACH2) ok=0;', 'if(post==0&&poseBaseB(poseViva)!=POSE_AGACH&&\n           poseBaseB(poseViva)!=POSE_AGACH15&&poseBaseB(poseViva)!=POSE_AGACH25&&\n           poseBaseB(poseViva)!=POSE_AGACH2) ok=0;'), ('if(post==1&&poseViva!=POSE_BLOQ&&\n           poseViva!=POSE_BLOQ25&&poseViva!=POSE_BLOQ2&&\n           poseViva!=POSE_BLOQ15) ok=0;', 'if(post==1&&poseBaseB(poseViva)!=POSE_BLOQ&&\n           poseBaseB(poseViva)!=POSE_BLOQ25&&poseBaseB(poseViva)!=POSE_BLOQ2&&\n           poseBaseB(poseViva)!=POSE_BLOQ15) ok=0;'), ('if(post==2&&poseViva!=POSE_CORRER&&\n           poseViva!=POSE_CORRER15&&poseViva!=POSE_CORRER2&&\n           poseViva!=POSE_CORRER25&&poseViva!=POSE_CORRER3)', 'if(post==2&&poseBaseB(poseViva)!=POSE_CORRER&&\n           poseBaseB(poseViva)!=POSE_CORRER15&&poseBaseB(poseViva)!=POSE_CORRER2&&\n           poseBaseB(poseViva)!=POSE_CORRER25&&poseBaseB(poseViva)!=POSE_CORRER3)')]:
    assert velho in s, velho[:60]
    s = s.replace(velho, novo, 1)

open(SRC, "w", encoding="utf-8").write(s)
for nome in sorted(relatorio):
    t, antes, depois, n = relatorio[nome]
    print(f"{nome:32s} ticks={t:3d} distintas {antes}->{depois} "
          f"ticks_trocados={n}")
print(f"OK 45 quadros ligados, {trocas} ticks de clip alternando variante D2")
