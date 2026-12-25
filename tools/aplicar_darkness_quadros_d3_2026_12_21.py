#!/usr/bin/env python3
# Liga os 15 quadros novos do Darkness (direcao D, terceira rodada,
# 2026-12-21; gerar_darkness_quadros_d3_2026_12_21.py) no R36S/R36H.
# FORA dos especiais/super: a folha de coreografias A-E aguarda
# aprovacao do Guigo, entao nenhum clip GARRA/SUPER/especial e
# tocado (assert abaixo) e nenhuma pose nova de corpo de especial
# entra. Fecha: virar posturas 3/5 -> 5/5 nas tres, cair no ar
# 8/10 -> 12 distintas, apanhar aereo 6 -> 9, tonto 6 -> 9, e os
# holds de bloquear-baixo/cair-chao/rec-aerea/guarda-segurada/
# agachado/bloquear/correr/soco-baixo/chute-baixo/apanhar-baixo.
# - Indices 144..158 no FIM do enum (aprovados e variantes das
#   rodadas anteriores nao mudam de numero); NPOSE 144->159,
#   cache TEX_MAX 215->230 (159 do Darkness + 71 do outro lutador
#   residentes; Sombra 58 proprias + 159 do copiado = 217 < 230).
# - So o Darkness tem os PNGs novos; tabelas dos outros = 0;
#   altura/ancora/largura/olho do quadro novo = os da pose-base.
# - Religacao explicita tick a tick SO nos clips listados, com
#   assert de que poseBaseB(tick novo) == poseBaseB(tick velho):
#   ticks, transformacoes (dy/esc/rot/ghost/dx), frame data, dano,
#   caixas, save, PvP, replay, SOCD e Corredor do Terror intactos;
#   zero alocacao nova (so troca o nome da pose no clip).
# - poseBaseB/familiaPose crescem junto. Backup:
#   tools/backup-darkness-d3-2026-12-21/.
import re, sys

SRC = "src/main.c"
s = open(SRC, encoding="utf-8").read()
if "POSE_AGACH_D" in s:
    sys.exit("ja aplicado")

# (arquivo, sufixo, enum-novo, enum-base, familia) ordem do gerador
QUADROS = [
    ("agachar",  "_d", "POSE_AGACH_D",   "POSE_AGACH",   6),
    ("agachar",  "_e", "POSE_AGACH_E",   "POSE_AGACH",   6),
    ("bloquear", "_d", "POSE_BLOQ_D",    "POSE_BLOQ",    5),
    ("bloquear", "_e", "POSE_BLOQ_E",    "POSE_BLOQ",    5),
    ("correr",   "_d", "POSE_CORRER_D",  "POSE_CORRER",  1),
    ("correr",   "_e", "POSE_CORRER_E",  "POSE_CORRER",  1),
    ("cair2",    "_c", "POSE_CAIR2_C",   "POSE_CAIR2",   7),
    ("cair15",   "_c", "POSE_CAIR15_C",  "POSE_CAIR15",  7),
    ("cair25",   "_c", "POSE_CAIR25_C",  "POSE_CAIR25",  7),
    ("cair",     "_c", "POSE_CAIR_C",    "POSE_CAIR",    7),
    ("hit2",     "_c", "POSE_HIT2_C",    "POSE_HIT2",    4),
    ("pular2",   "_c", "POSE_PULAR2_C",  "POSE_PULAR2",  2),
    ("tonto",    "_c", "POSE_TONTO_C",   "POSE_TONTO",   4),
    ("tonto2",   "_c", "POSE_TONTO2_C",  "POSE_TONTO2",  4),
    ("tonto3",   "_c", "POSE_TONTO3_C",  "POSE_TONTO3",  4),
]
assert len(QUADROS) == 15
NOVOS = [q[2] for q in QUADROS]

enum_txt = re.search(r"enum \{ POSE_IDLE,(.*?)\};", s, re.S).group(1)
BASE_IDX = {n: i for i, n in enumerate(
    re.findall(r"POSE_\w+", "POSE_IDLE," + enum_txt))}
assert len(BASE_IDX) == 144, len(BASE_IDX)

# poseBaseB de todas as poses (velhas via BASE_B, novas via QUADROS)
m_b = re.search(r"static const int BASE_B\[73\]=\{([\d,]+)\};", s)
assert m_b
BASE_B = [int(x) for x in m_b.group(1).split(",")]
assert len(BASE_B) == 73
POSE_POR_IDX = {i: n for n, i in BASE_IDX.items()}
def base_de(pose):
    if pose in NOVOS:
        return dict((q[2], q[3]) for q in QUADROS)[pose]
    i = BASE_IDX[pose]
    return POSE_POR_IDX[BASE_B[i - 71]] if 71 <= i < 144 else pose

# --- religacao explicita, so fora dos especiais/super ---
CLIPS = {
    # virar nas posturas: 3/5 -> 5/5 distintas em cada uma
    "CLIP_VIRAR_AGACHADO_DARK":
        "POSE_AGACH,POSE_AGACH,POSE_AGACH_B,POSE_AGACH_B,"
        "POSE_AGACH_C,POSE_AGACH_C,POSE_AGACH_D,POSE_AGACH_D,"
        "POSE_AGACH_E"
,
    "CLIP_VIRAR_GUARDA_DARK":
        "POSE_BLOQ,POSE_BLOQ,POSE_BLOQ_B,POSE_BLOQ_B,"
        "POSE_BLOQ_C,POSE_BLOQ_C,POSE_BLOQ_D,POSE_BLOQ_D,"
        "POSE_BLOQ_E"
,
    "CLIP_VIRAR_CORRER_DARK":
        "POSE_CORRER,POSE_CORRER,POSE_CORRER_B,POSE_CORRER_B,"
        "POSE_CORRER_C,POSE_CORRER_C,POSE_CORRER_D,"
        "POSE_CORRER_D,POSE_CORRER_E"
,
    # cair no ar: 8/10 -> 12 distintas (3 por faixa do vy)
    "CLIP_CAIR_AR_DARK":
        "POSE_CAIR2,POSE_CAIR2,POSE_CAIR2_B,POSE_CAIR2_C,"
        "POSE_CAIR15,POSE_CAIR15,POSE_CAIR15_B,POSE_CAIR15_C,"
        "POSE_CAIR25,POSE_CAIR25,POSE_CAIR25_B,POSE_CAIR25_C,"
        "POSE_CAIR,POSE_CAIR,POSE_CAIR_B,POSE_CAIR_C",
    # apanhar aereo: 6 -> 9 distintas
    "CLIP_APANHAR_AEREO_DARK":
        "POSE_HIT2,POSE_HIT2,POSE_HIT2_B,POSE_HIT2_B,"
        "POSE_HIT2_C,POSE_HIT2_C,POSE_CAIR2,POSE_CAIR2,"
        "POSE_CAIR2_B,POSE_CAIR2_B,POSE_CAIR2_C,POSE_CAIR2_C,"
        "POSE_CAIR2,POSE_CAIR2,POSE_CAIR2_B,POSE_CAIR2_B,"
        "POSE_CAIR2_C,POSE_CAIR2_C,POSE_CAIR2,POSE_CAIR2,"
        "POSE_PULAR2,POSE_PULAR2,POSE_PULAR2_B,POSE_PULAR2_B,"
        "POSE_PULAR2_C,POSE_PULAR2_C,POSE_PULAR2,POSE_PULAR2,"
        "POSE_PULAR2_B,POSE_PULAR2_B,POSE_PULAR2_C,"
        "POSE_PULAR2_C,POSE_PULAR2,POSE_PULAR2"
,
    # tonto: 6 -> 9 distintas
    "CLIP_TONTO_DARK":
        "POSE_TONTO,POSE_TONTO,POSE_TONTO_B,POSE_TONTO_B,"
        "POSE_TONTO_C,POSE_TONTO3,POSE_TONTO3,POSE_TONTO3_B,"
        "POSE_TONTO3_C,POSE_TONTO,POSE_TONTO,POSE_TONTO_B,"
        "POSE_TONTO_B,POSE_TONTO_C,POSE_TONTO2,POSE_TONTO2,"
        "POSE_TONTO2_B,POSE_TONTO2_C,POSE_TONTO3,POSE_TONTO3,"
        "POSE_TONTO3_B,POSE_TONTO3_B,POSE_TONTO3_C,"
        "POSE_TONTO3_C,POSE_TONTO3,POSE_TONTO3,POSE_TONTO3_B,"
        "POSE_TONTO,POSE_TONTO,POSE_TONTO_B,POSE_TONTO_B,"
        "POSE_TONTO_C,POSE_TONTO2,POSE_TONTO2,POSE_TONTO2_B,"
        "POSE_TONTO2_C"
,
    # bloquear baixo: 5 -> 7 distintas
    "CLIP_BLOQUEAR_BAIXO_DARK":
        "POSE_AGACH,POSE_AGACH,POSE_AGACH_B,POSE_AGACH_B,"
        "POSE_AGACH_C,POSE_AGACH_C,POSE_AGACH_D,POSE_AGACH_D,"
        "POSE_AGACH,POSE_AGACH,POSE_AGACH_E,POSE_AGACH_E,"
        "POSE_AGACH_B,POSE_AGACH_B,POSE_AGACH_C,POSE_AGACH_C,"
        "POSE_AGACH,POSE_AGACH,POSE_AGACH2,POSE_AGACH2,"
        "POSE_AGACH2_B,POSE_AGACH2_B,POSE_AGACH2,POSE_AGACH2,"
        "POSE_AGACH2_B,POSE_AGACH2_B"
,
    # cair chao/K.O.: 12 -> 16 distintas
    "CLIP_CAIR_CHAO_DARK":
        "POSE_CAIR2,POSE_CAIR2,POSE_CAIR2_B,POSE_CAIR2_C,"
        "POSE_CAIR15,POSE_CAIR15_B,POSE_CAIR15_C,POSE_CAIR,"
        "POSE_CAIR,POSE_CAIR_B,POSE_CAIR_B,POSE_CAIR_C,"
        "POSE_CAIR_C,POSE_CAIR25,POSE_CAIR25,POSE_CAIR25_B,"
        "POSE_CAIR25_B,POSE_CAIR25_C,POSE_CAIR25_C,POSE_CAIR2,"
        "POSE_CAIR2,POSE_CAIR2_B,POSE_CAIR2_B,POSE_CAIR2_C,"
        "POSE_CAIR2_C,POSE_LEVANTAR15,POSE_LEVANTAR15_B,"
        "POSE_LEVANTAR15,POSE_LEVANTAR15_B,POSE_LEVANTAR15,"
        "POSE_LEVANTAR,POSE_LEVANTAR_B,POSE_LEVANTAR,"
        "POSE_LEVANTAR_B"
,
    # recuperacao aerea: 12 -> 15 distintas
    "CLIP_REC_AEREA_DARK":
        "POSE_CAIR2,POSE_CAIR2_B,POSE_CAIR2_C,"
        "POSE_CAIR15,POSE_CAIR15_B,POSE_CAIR15_C,"
        "POSE_CAIR25,POSE_CAIR25_B,POSE_CAIR25_C,"
        "POSE_PULAR15,POSE_PULAR15_B,POSE_PULAR15,"
        "POSE_PULAR25,POSE_PULAR25_B,POSE_PULAR25,"
        "POSE_PULAR2,POSE_PULAR2_B,POSE_PULAR2_C",
}
# holds longos: so os 8 primeiros ticks (agachar/bloquear) ganham
# _d/_e; o resto do clip fica byte a byte
PREFIXOS = {
    "CLIP_GUARDA_SEG_BAIXA_DARK":
        "POSE_AGACH,POSE_AGACH,POSE_AGACH_B,POSE_AGACH_B,"
        "POSE_AGACH_C,POSE_AGACH_D,POSE_AGACH_E,POSE_AGACH"
,
    "CLIP_AGACHADO_DARK":
        "POSE_AGACH,POSE_AGACH,POSE_AGACH_B,POSE_AGACH_B,"
        "POSE_AGACH_C,POSE_AGACH_D,POSE_AGACH_E,POSE_AGACH"
,
    "CLIP_GUARDA_SEG_PE_DARK":
        "POSE_BLOQ,POSE_BLOQ,POSE_BLOQ_B,POSE_BLOQ_B,"
        "POSE_BLOQ_C,POSE_BLOQ_D,POSE_BLOQ_E,POSE_BLOQ"
,
    "CLIP_BLOQUEAR_DARK":
        "POSE_BLOQ,POSE_BLOQ,POSE_BLOQ_B,POSE_BLOQ_C"
,
}
# trocas pontuais (indice do tick -> pose nova, mesma pose-base)
PONTUAIS = {
    "CLIP_AGACHADO_DARK": {40: "POSE_AGACH_D", 41: "POSE_AGACH_D",
                           44: "POSE_AGACH_E", 45: "POSE_AGACH_E"},
    "CLIP_BLOQUEAR_DARK": {16: "POSE_BLOQ_E", 18: "POSE_BLOQ_D"},
    "CLIP_CORRER_DARK": {16: "POSE_CORRER_D", 17: "POSE_CORRER_E"},
    "CLIP_SOCO_BAIXO_DARK": {16: "POSE_AGACH_D", 17: "POSE_AGACH_E"},
    "CLIP_CHUTE_BAIXO_DARK": {21: "POSE_AGACH_D", 22: "POSE_AGACH_E",
                              26: "POSE_AGACH_D", 27: "POSE_AGACH_E"},
    "CLIP_APANHAR_BAIXO_DARK": {28: "POSE_AGACH_D", 29: "POSE_AGACH_E"},
}
for nome in list(CLIPS) + list(PREFIXOS) + list(PONTUAIS):
    assert "GARRA" not in nome and "SUPER" not in nome, nome

relatorio = {}
def processa(m):
    nome, corpo = m.group(1), m.group(2)
    if nome not in CLIPS and nome not in PREFIXOS \
            and nome not in PONTUAIS:
        return m.group(0)
    entradas = list(re.finditer(r"\{(POSE_\w+)(\s*,)", corpo))
    poses = [e.group(1) for e in entradas]
    novas = list(poses)
    if nome in CLIPS:
        novas = CLIPS[nome].split(",")
    if nome in PREFIXOS:
        pre = PREFIXOS[nome].split(",")
        novas[:len(pre)] = pre
    for i, p in PONTUAIS.get(nome, {}).items():
        novas[i] = p
    assert len(novas) == len(poses), (nome, len(novas), len(poses))
    for velha, nova in zip(poses, novas):
        assert base_de(velha) == base_de(nova), (nome, velha, nova)
    n = sum(1 for a, b in zip(poses, novas) if a != b)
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
assert len(relatorio) == len(set(CLIPS) | set(PREFIXOS)
                               | set(PONTUAIS)), relatorio.keys()

# versao / NPOSE / cache / cabecalho
s = s.replace('#define VERSAO "2.42.0"', '#define VERSAO "2.43.0"', 1)
s = s.replace("#define NPOSE 144 /* 71 aprovadas + 73 variantes do "
              "Darkness (D) */",
              "#define NPOSE 159 /* 71 aprovadas + 88 variantes do "
              "Darkness (D) */", 1)
s = s.replace("""/* 2026-12-21 quadros *_b/*_c (direcao D, 2 rodadas): so o
   Darkness tem as 73 poses novas, entao a luta inteira
   residente e 144+71=215 (espelho compartilha; Sombra copia
   veste o dele). Memoria medida em tools/medir_cache.py. */
#define TEX_MAX 215""",
              """/* 2026-12-21 quadros _b/_c/_d/_e (direcao D, 3 rodadas):
   so o Darkness tem as 88 poses novas, entao a luta inteira
   residente e 159+71=230 (espelho compartilha; Sombra copia
   veste o dele: 58+159=217). Memoria em tools/medir_cache.py. */
#define TEX_MAX 230""", 1)
s = s.replace("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.42.0 DARKNESS DIRECAO D, SEGUNDA RODADA""",
              """/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.43.0 DARKNESS DIRECAO D, TERCEIRA RODADA (local, sem subir):
   15 quadros distintos novos FORA dos especiais/super (folha de
   coreografias A-E aguardando aprovacao do Guigo; nenhum clip
   GARRA/SUPER tocado): virar posturas 3/5->5/5 nas tres
   (agachar/bloquear/correr _d/_e), cair no ar 8/10->12
   (cair2/cair15/cair25/cair *_c), apanhar aereo 6->9
   (hit2/pular2 *_c), tonto 6->9 (tonto/tonto2/tonto3 *_c) e
   holds de bloquear-baixo/cair-chao/rec-aerea/guarda/agachado/
   bloquear/correr/baixos: NPOSE 159, cache 230 (159+71
   residentes). Religacao so nos clips do Darkness fora dos
   especiais, mesmos ticks/transformacoes (pose-base de cada
   tick conferida); frame data/dano/caixas/save/PvP/replay/
   SOCD/Terror intactos. Scripts
   tools/gerar_darkness_quadros_d3_2026_12_21.py e aplicar_...;
   backup tools/backup-darkness-d3-2026-12-21/.
   2.42.0 DARKNESS DIRECAO D, SEGUNDA RODADA""", 1)

# enum e POSE_NAME: anexa no fim
s = s.replace("  POSE_ESP_C,POSE_ESP2_C,POSE_ESP15_C,POSE_ESQUIVA_C,"
              "POSE_DASH4_C };",
              "  POSE_ESP_C,POSE_ESP2_C,POSE_ESP15_C,POSE_ESQUIVA_C,"
              "POSE_DASH4_C,\n"
              "  /* 2026-12-21 direcao D, 3a rodada fora dos especiais\n"
              "     (144-158): virar posturas/cair-ar/apanhar-aereo/tonto */\n  "
              + ",".join(NOVOS[:8]) + ",\n  "
              + ",".join(NOVOS[8:]) + " };", 1)
s = s.replace('  "especial_c","especial2_c","especial15_c","esquiva_c",'
              '"dash4_c"};',
              '  "especial_c","especial2_c","especial15_c","esquiva_c",'
              '"dash4_c",\n  '
              + ",".join('"%s%s"' % (q[0], q[1]) for q in QUADROS[:8])
              + ",\n  "
              + ",".join('"%s%s"' % (q[0], q[1]) for q in QUADROS[8:])
              + "};", 1)

def tabela(nome):
    m = re.search(r"(static const int %s\[NPOSE\]\s*=\s*\{)(.*?)(\};)"
                  % nome, s, re.S)
    assert m, nome
    sem_comentario = re.sub(r"/\*.*?\*/", "", m.group(2), flags=re.S)
    vals = [int(x) for x in re.findall(r"-?\d+", sem_comentario)]
    assert len(vals) == 144, (nome, len(vals))
    return m, vals

def anexa(nome, novos):
    global s
    m, _ = tabela(nome)
    corpo = m.group(2).rstrip()
    if not corpo.endswith(","):
        corpo += ","
    linhas = ["  /* variantes D3 do Darkness: valor da pose-base */"]
    for i in range(0, len(novos), 8):
        linhas.append("  " + ",".join(str(v) for v in novos[i:i+8])
                      + ("," if i + 8 < len(novos) else ""))
    s = s[:m.start()] + m.group(1) + corpo + "\n" + "\n".join(linhas) \
        + " };" + s[m.end():]

for nome in ("POSE_ALT", "POSE_ANC", "DARK_W", "DARK_H", "DARKD_W",
             "DARKD_ANC", "OLHO_X", "OLHO_Y"):
    _, vals = tabela(nome)
    anexa(nome, [vals[BASE_IDX[q[3]]] for q in QUADROS])
for nome in ("BATD_W", "BATD_ANC", "NUSD_W", "NUSD_ANC", "ALEXD_W",
             "ALEXD_ANC", "PIUC_W", "PIUC_ANC", "MUSHIE_W", "MUSHIE_ANC",
             "SOMBRAD_W", "SOMBRAD_ANC"):
    anexa(nome, [0] * len(QUADROS))

# poseBaseB cresce junto: 73 das rodadas anteriores + 15 da terceira
base_b = m_b.group(1) + "," + ",".join(str(BASE_IDX[q[3]])
                                       for q in QUADROS)
s = s.replace("static const int BASE_B[73]={%s};\n"
              "  return pose>=71&&pose<144?BASE_B[pose-71]:pose; }"
              % m_b.group(1),
              "static const int BASE_B[88]={%s};\n"
              "  return pose>=71&&pose<159?BASE_B[pose-71]:pose; }"
              % base_b, 1)

# familiaPose: variantes novas na familia da pose-base
fam = {}
for q in QUADROS:
    fam.setdefault(q[4], []).append(q[2])
bloco = "  /* 2026-12-21 variantes D3 na familia da pose-base */\n" \
    + "\n".join("  if(%s) return %d;"
                % ("||".join("pose==" + p for p in ps), f)
                for f, ps in sorted(fam.items())) + "\n"
s = s.replace("static int familiaPose(int pose){\n",
              "static int familiaPose(int pose){\n" + bloco, 1)

# testes: consequencia direta da enumeracao/teto/versao novos
s = s.replace("NPOSE!=144", "NPOSE!=159")
s = s.replace("TEX_MAX!=215", "TEX_MAX!=230")
s = s.replace("NPOSE+71!=215", "NPOSE+71!=230")
s = s.replace("texTotal!=215", "texTotal!=230")
s = s.replace("NCHAR*NPOSE!=1584", "NCHAR*NPOSE!=1749")
s = s.replace("proprias+golpes+73!=NPOSE", "proprias+golpes+88!=NPOSE")
s = s.replace('strcmp(VERSAO,"2.42.0")', 'strcmp(VERSAO,"2.43.0")')
s = s.replace("/* 144+71 */", "/* 159+71 */")
s = s.replace("/* 71+71+73 */", "/* 71+71+88 */")
# bloco 2.42.0: distintas que a 3a rodada subiu de proposito
s = s.replace("{CLIP_CAIR_CHAO_DARK,CAIR_CHAO_FRAMES,12},",
              "{CLIP_CAIR_CHAO_DARK,CAIR_CHAO_FRAMES,16}, /* 2.43.0 D3 */", 1)
s = s.replace("{CLIP_CAIR_AR_DARK,CAIR_AR_QUADROS,8},",
              "{CLIP_CAIR_AR_DARK,CAIR_AR_QUADROS,12}, /* 2.43.0 D3 */", 1)
s = s.replace("{CLIP_CORRER_DARK,LOCO_DARK_QUADROS,9},",
              "{CLIP_CORRER_DARK,LOCO_DARK_QUADROS,10}, /* 2.43.0 D3 */", 1)
s = s.replace("{CLIP_TONTO_DARK,TONTO_DARK_FRAMES,6},",
              "{CLIP_TONTO_DARK,TONTO_DARK_FRAMES,9}, /* 2.43.0 D3 */", 1)
s = s.replace("{CLIP_BLOQUEAR_BAIXO_DARK,BLOQUEAR_BAIXO_DARK_QUADROS,5},",
              "{CLIP_BLOQUEAR_BAIXO_DARK,BLOQUEAR_BAIXO_DARK_QUADROS,7},"
              " /* 2.43.0 D3 */", 1)

# tempos medidos no harness (variantes D3 criam tempos novos)
for velho, novo in [('if(tIdle!=36||tAndar!=24||tCorrer!=24||tAgach!=26||\n       tGuarda!=15) ok=0; /* 2.42.0 variantes D2 */', 'if(tIdle!=36||tAndar!=24||tCorrer!=24||tAgach!=29||\n       tGuarda!=17) ok=0; /* 2.43.0 variantes D3 */'), ('if(tSoco!=14 /* 2.42.0 variantes D2 */||tChute!=20||tCd!=23||tBaixo!=14||tBaixo2!=18) ok=0;', 'if(tSoco!=14 /* 2.43.0 variantes D3 */||tChute!=20||tCd!=23||tBaixo!=15||tBaixo2!=21) ok=0;'), ('if(tHit!=15||tHitB!=16||tBloq!=16||tBloqB!=13||tTonto!=20|| /* 2.42.0 D2 */', 'if(tHit!=15||tHitB!=17||tBloq!=16||tBloqB!=13||tTonto!=23|| /* 2.43.0 D3 */'), ('tCairAr!=8||tCairChao!=19||tRola!=11||tLevanta!=11) ok=0;', 'tCairAr!=12||tCairChao!=24||tRola!=11||tLevanta!=11) ok=0;'), ('if(tTaunt!=27||tVit!=37||tAgach!=26||tGuardaB!=13|| /* 2.42.0 D2 */', 'if(tTaunt!=27||tVit!=37||tAgach!=29||tGuardaB!=15|| /* 2.43.0 D3 */'), ('tVira!=9||tPouso!=9||tRola!=11||tRec!=16||tMax!=13|| /* 2.42.0 D2 */', 'tVira!=9||tPouso!=9||tRola!=11||tRec!=18||tMax!=13|| /* 2.43.0 D3 */')]:
    assert velho in s, velho[:60]
    s = s.replace(velho, novo, 1)

# bloco de teste novo 2.43.0, antes do printf final
bloco_teste = """  { /* 2.43.0 terceira rodada D do Darkness fora dos especiais:
       15 quadros novos; virar posturas 5/5, cair ar 12,
       apanhar aereo/tonto 9; GARRA/SUPER intocados (distintas
       de sempre conferidas no bloco 2.42.0) */
    int ok=1,i,j,ticksNovos=0;
    static const struct{const QuadroClip*c;int n;int esp;} CL[]={
      {CLIP_VIRAR_AGACHADO_DARK,VIRAR_FRAMES,5},
      {CLIP_VIRAR_GUARDA_DARK,VIRAR_FRAMES,5},
      {CLIP_VIRAR_CORRER_DARK,VIRAR_FRAMES,5},
      {CLIP_CAIR_AR_DARK,CAIR_AR_QUADROS,12},
      {CLIP_APANHAR_AEREO_DARK,APANHAR_AEREO_DARK_QUADROS,9},
      {CLIP_TONTO_DARK,TONTO_DARK_FRAMES,9},
      {CLIP_BLOQUEAR_BAIXO_DARK,BLOQUEAR_BAIXO_DARK_QUADROS,7},
      {CLIP_CAIR_CHAO_DARK,CAIR_CHAO_FRAMES,16},
      {CLIP_REC_AEREA_DARK,REC_AEREA_DARK_FRAMES,16},
      {CLIP_GUARDA_SEG_PE_DARK,GUARDA_SEG_PE_DARK_FRAMES,11},
      {CLIP_GUARDA_SEG_BAIXA_DARK,GUARDA_SEG_BAIXA_DARK_FRAMES,11},
      {CLIP_AGACHADO_DARK,AGACHADO_DARK_FRAMES,11},
      {CLIP_BLOQUEAR_DARK,BLOQUEAR_DARK_QUADROS,11},
      {CLIP_CORRER_DARK,LOCO_DARK_QUADROS,10},
      {CLIP_SOCO_BAIXO_DARK,SOCO_DARK_FRAMES,9},
      {CLIP_CHUTE_BAIXO_DARK,CHUTE_DARK_FRAMES,11},
      {CLIP_APANHAR_BAIXO_DARK,APANHAR_DARK_QUADROS,11}};
    if(NPOSE!=159||TEX_MAX!=230||NPOSE+71!=TEX_MAX||
       strcmp(VERSAO,"2.43.0")) ok=0;
    for(i=144;i<NPOSE;i++){ int base=poseBaseB(i);
      if(base<0||base>=71) ok=0;
      if(familiaPose(i)!=familiaPose(base)) ok=0;
      if(larguraPose(0,i,216)!=larguraPose(0,base,216)) ok=0;
      if(ancoraPose(0,i)!=ancoraPose(0,base)) ok=0;
      if(POSE_ALT[i]!=POSE_ALT[base]) ok=0;
      if(posePropriaSombra(i)) ok=0; /* Sombra veste o copiado */
    }
    if(strcmp(POSE_NAME[POSE_AGACH_D],"agachar_d")||
       strcmp(POSE_NAME[POSE_BLOQ_E],"bloquear_e")||
       strcmp(POSE_NAME[POSE_CORRER_E],"correr_e")||
       strcmp(POSE_NAME[POSE_CAIR_C],"cair_c")||
       strcmp(POSE_NAME[POSE_TONTO3_C],"tonto3_c")) ok=0;
    for(i=0;i<(int)(sizeof CL/sizeof CL[0]);i++){
      int visto[NPOSE]; int distintas=0;
      memset(visto,0,sizeof visto);
      for(j=0;j<CL[i].n;j++){ int p=CL[i].c[j].pose;
        if(p<0||p>=NPOSE) ok=0;
        else if(!visto[p]){ visto[p]=1; distintas++; }
        if(p>=144) ticksNovos++; }
      if(distintas!=CL[i].esp) ok=0;
    }
    if(ticksNovos<60) ok=0;
    if(sizeof(ReplaySnap)!=3380||SUPER_CUSTO!=70) ok=0;
    printf("darkness direcao D3 2.43.0 fora dos especiais: 15 "
           "quadros novos, virar posturas 5/5/5, cair-ar 12, "
           "apanhar-aereo 9, tonto 9, cair-chao 16, rec-aerea 16 "
           "distintas, %d ticks nos novos, exibicao = pose-base, "
           "cache %d, snapshot 3380, versao %s, ok %d\\n",
           ticksNovos,TEX_MAX,VERSAO,ok);
    if(!ok){ printf("FALHA: darkness direcao D3 2.43.0\\n");
      erros++; }
  }
"""
alvo = '  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n"'
assert alvo in s
s = s.replace(alvo, bloco_teste + alvo, 1)

open(SRC, "w", encoding="utf-8").write(s)
trocas = 0
for nome in sorted(relatorio):
    t, antes, depois, n = relatorio[nome]
    trocas += n
    print(f"{nome:32s} ticks={t:3d} distintas {antes}->{depois} "
          f"ticks_trocados={n}")
print(f"OK 15 quadros ligados fora dos especiais, {trocas} ticks "
      f"de clip alternando variante D3")
