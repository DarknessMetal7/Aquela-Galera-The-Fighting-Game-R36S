#!/usr/bin/env python3
# Liga os 24 quadros *_b do Darkness (gerar_darkness_quadros_b_2026_12_21.py)
# nos clips _DARK/GARRA/SUPER_DARK do R36S/R36H.
# - Indices novos 71..94 no FIM do enum: os 71 aprovados nao mudam.
# - So o Darkness tem os PNGs *_b; nenhum outro clip usa as poses novas
#   (a Sombra copiando o estilo Darkness veste o sprite dele tingido,
#   como ja fazia nas poses de golpe). Tabelas dos outros = 0.
# - Altura/ancora/largura/olho do *_b = os da pose-base: exibicao
#   identica, so o desenho do cabelao/casaco se mexe.
# - Nos holds, o *_b entra em pares (2 ticks base, 2 ticks _b, ...):
#   ticks, transformacoes, hit/hurt, frame data, dano, save, PvP,
#   replay, SOCD e Corredor do Terror intactos; zero alocacao nova.
# - Indices de pose pregados nos testes antigos ficam na pose-base.
import re, sys

SRC = "src/main.c"
s = open(SRC, encoding="utf-8").read()
if "POSE_IDLE2_B" in s:
    sys.exit("ja aplicado")

# (arquivo, enum-base, familia)
QUADROS = [
    ("idle2", "POSE_IDLE2", 0), ("idle3", "POSE_IDLE3", 0),
    ("idle15", "POSE_IDLE15", 0), ("idle25", "POSE_IDLE25", 0),
    ("agachar", "POSE_AGACH", 6), ("agachar2", "POSE_AGACH2", 6),
    ("agachar15", "POSE_AGACH15", 6),
    ("especial", "POSE_ESP", 3), ("especial2", "POSE_ESP2", 3),
    ("especial15", "POSE_ESP15", 3),
    ("taunt", "POSE_TAUNT", 9), ("taunt2", "POSE_TAUNT2", 9),
    ("taunt15", "POSE_TAUNT15", 9),
    ("vitoria", "POSE_VITORIA", 10), ("vitoria2", "POSE_VITORIA2", 10),
    ("vitoria15", "POSE_VITORIA15", 10),
    ("bloquear", "POSE_BLOQ", 5), ("bloquear2", "POSE_BLOQ2", 5),
    ("tonto", "POSE_TONTO", 4), ("tonto3", "POSE_TONTO3", 4),
    ("esquiva2", "POSE_ESQUIVA2", 7), ("cair2", "POSE_CAIR2", 7),
    ("pular2", "POSE_PULAR2", 2), ("hit2", "POSE_HIT2", 4),
]
BASE_IDX = {}   # enum-base -> indice, lido do enum atual
enum_txt = re.search(r"enum \{ POSE_IDLE,(.*?)\};", s, re.S).group(1)
for i, nome in enumerate(re.findall(r"POSE_\w+", "POSE_IDLE," + enum_txt)):
    BASE_IDX[nome] = i
assert len(BASE_IDX) == 71, len(BASE_IDX)

def tabela(nome):
    m = re.search(r"(static const int %s\[NPOSE\] = \{)(.*?)(\};)" % nome,
                  s, re.S)
    vals = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
    assert len(vals) == 71, (nome, len(vals))
    return m, vals

def anexa_int(nome, novos):
    global s
    m, vals = tabela(nome)
    corpo = m.group(2).rstrip()
    if corpo.endswith("*/"):
        corpo = corpo[:corpo.rfind("/*")].rstrip()
    if not corpo.endswith(","):
        corpo += ","
    linhas = ["  /* *_b do Darkness: valor da pose-base */"]
    for i in range(0, len(novos), 8):
        linhas.append("  " + ",".join(str(v) for v in novos[i:i+8]) +
                      ("," if i + 8 < len(novos) else ""))
    s = s[:m.start()] + m.group(1) + corpo + "\n" + "\n".join(linhas) \
        + " };" + s[m.end():]

# valores da base pra cada tabela
def da_base(nome):
    _, vals = tabela(nome)
    return [vals[BASE_IDX[b]] for _, b, _ in QUADROS]

# NPOSE / TEX_MAX: 95 poses, teto = Darkness (95) + outro lutador (71)
s = s.replace("#define NPOSE 71",
              "#define NPOSE 95 /* 71 aprovadas + 24 *_b do Darkness */", 1)
s = s.replace("#define TEX_MAX 142",
              "/* 2026-12-21 quadros *_b: so o Darkness tem as 24 poses\n"
              "   novas, entao a luta inteira residente e 95+71=166\n"
              "   (espelho compartilha; Sombra copia veste o dele). */\n"
              "#define TEX_MAX 166", 1)

# enum: anexa no fim
novos_enum = ",\n  ".join(b + "_B" for _, b, _ in QUADROS)
s = s.replace("POSE_TONTO,POSE_TONTO2,POSE_TONTO3,POSE_CHUTE3 };",
              "POSE_TONTO,POSE_TONTO2,POSE_TONTO3,POSE_CHUTE3,\n"
              "  /* 2026-12-21 quadros *_b do Darkness (indices 71-94,\n"
              "     aprovados intactos): movimento secundario do\n"
              "     cabelao/casaco nos holds, sem pose nova */\n  "
              + novos_enum + " };", 1)

# POSE_NAME
m = re.search(r'(static const char\* POSE_NAME\[NPOSE\] = \{)(.*?)(\};)',
              s, re.S)
nomes = re.findall(r'"[^"]+"', m.group(2))
assert len(nomes) == 71
corpo = m.group(2).rstrip()
if not corpo.endswith(","):
    corpo += ","
linhas = []
for i in range(0, len(QUADROS), 4):
    linhas.append("  " + ",".join('"%s_b"' % n
                                  for n, _, _ in QUADROS[i:i+4]) +
                  ("," if i + 4 < len(QUADROS) else ""))
s = s[:m.start()] + m.group(1) + corpo + "\n" + "\n".join(linhas) \
    + "};" + s[m.end():]

for nome in ("POSE_ALT", "POSE_ANC", "DARK_W", "DARK_H",
             "DARKD_W", "DARKD_ANC"):
    anexa_int(nome, da_base(nome))
for nome in ("BATD_W", "BATD_ANC", "NUSD_W", "NUSD_ANC", "ALEXD_W",
             "ALEXD_ANC", "PIUC_W", "PIUC_ANC", "MUSHIE_W",
             "MUSHIE_ANC", "SOMBRAD_W", "SOMBRAD_ANC"):
    anexa_int(nome, [0] * len(QUADROS))

# OLHO_X/Y (declarados dentro da funcao, mesmo formato)
for nome in ("OLHO_X", "OLHO_Y"):
    m = re.search(r"(static const int %s\[NPOSE\]=\{)(.*?)(\};)" % nome,
                  s, re.S)
    vals = [int(x) for x in re.findall(r"-?\d+", m.group(2))]
    # OLHO_* so tinha 56 valores (resto zero do C); completa ate 71
    # com o zero de sempre e so entao anexa os *_b
    assert len(vals) <= 71, (nome, len(vals))
    novos = [0] * (71 - len(vals)) + \
        [vals[BASE_IDX[b]] if BASE_IDX[b] < len(vals) else 0
         for _, b, _ in QUADROS]
    corpo = m.group(2).rstrip()
    if corpo.endswith("*/"):
        corpo = corpo[:corpo.rfind("/*")].rstrip()
    if not corpo.endswith(","):
        corpo += ","
    s = s[:m.start()] + m.group(1) + corpo + "\n      " + \
        ",".join(str(v) for v in novos) + "};" + s[m.end():]

# familiaPose: *_b na familia da base
fam = {}
for _, b, f in QUADROS:
    fam.setdefault(f, []).append(b + "_B")
bloco = "  /* 2026-12-21 *_b na familia da pose-base */\n" + "\n".join(
    "  if(%s) return %d;" % ("||".join("pose==" + p for p in ps), f)
    for f, ps in sorted(fam.items())) + "\n"
s = s.replace("static int familiaPose(int pose){\n",
              "static int familiaPose(int pose){\n" + bloco, 1)

# clips do Darkness: *_b em pares dentro de cada hold
MAPA = {b: b + "_B" for _, b, _ in QUADROS}
PREGADOS = {  # indices de pose afirmados nos testes antigos
    "CLIP_GARRA_DARK1": {8, 25}, "CLIP_GARRA_DARK3": {35},
    "CLIP_SUPER_DARK_CHAMADA": {29}, "CLIP_SUPER_DARK": {12, 61},
    "CLIP_ENTRADA_DARK": {26, 59}, "CLIP_IDLE_DARK": {22},
    "CLIP_APANHAR_DARK": {31}, "CLIP_VITORIA_DARK": {16},
}
PULAR = {"CLIP_POUSO_DARK"}  # pouso pregado tick a tick nos testes
trocas = 0

def processa(m):
    global trocas
    nome, corpo = m.group(1), m.group(2)
    if "_DARK" not in nome or nome in PULAR:
        return m.group(0)
    entradas = list(re.finditer(r"\{(POSE_\w+)(\s*,)", corpo))
    poses = [e.group(1) for e in entradas]
    rep = sum(1 for a, b in zip(poses, poses[1:]) if a == b)
    if rep < 4:
        return m.group(0)
    novas, r, prev = [], 0, None
    for i, p in enumerate(poses):
        r = r + 1 if p == prev else 0
        prev = p
        q = p
        if p in MAPA and (r // 2) % 2 == 1 \
                and i not in PREGADOS.get(nome, ()):
            q = MAPA[p]
            trocas += 1
        novas.append(q)
    # reescreve so o nome da pose de cada entrada, resto byte igual
    partes, ultimo = [], 0
    for e, q in zip(entradas, novas):
        partes.append(corpo[ultimo:e.start(1)])
        partes.append(q)
        ultimo = e.end(1)
    partes.append(corpo[ultimo:])
    return m.group(0)[:m.start(2) - m.start()] + "".join(partes) + \
        m.group(0)[m.end(2) - m.start():]

s = re.sub(r"static const Quadro(?:Clip|Esquiva) (CLIP_\w+)"
           r"\[[^\]]+\]=\s*\{(.*?)\};", processa, s, flags=re.S)
print("ticks ligados ao *_b:", trocas)

# poseBaseB: equivalencia *_b -> pose-base (mesmo corpo/rosto/garra,
# so cabelao/casaco se mexem); testes antigos de "mesma pose" usam ela
s = s.replace("static int familiaPose(int pose){",
              "static int poseBaseB(int pose){\n"
              "  static const int BASE_B[24]={" +
              ",".join(str(BASE_IDX[b]) for _, b, _ in QUADROS) + "};\n"
              "  return pose>=71&&pose<95?BASE_B[pose-71]:pose; }\n"
              "static int familiaPose(int pose){", 1)

# testes: so consequencia direta da enumeracao/teto novos
s = s.replace("NPOSE!=71", "NPOSE!=95")
s = s.replace("TEX_MAX!=142", "TEX_MAX!=166")
s = s.replace("2*NPOSE!=142||2*NPOSE>TEX_MAX",
              "NPOSE+71!=166||NPOSE+71>TEX_MAX")
s = s.replace("2*NPOSE!=TEX_MAX", "NPOSE+71!=TEX_MAX")
s = s.replace("2*NPOSE!=142", "NPOSE+71!=166")
s = s.replace("NCHAR*NPOSE!=781", "NCHAR*NPOSE!=1045")
s = s.replace("if(golpes!=13||proprias+golpes!=71) ok=0;",
              "if(golpes!=13||proprias+golpes+24!=NPOSE) ok=0; "
              "/* +24 *_b vestem o copiado */")
# tempos: os *_b em pares criam tempos novos nos holds do Darkness
for velho, novo in [
    ("tIdle!=12||tAndar!=16||tCorrer!=16||tPulo!=11||tSoco!=10||\n"
     "       tChute!=11||tCd!=11||tHit!=8||tBloq!=8||tTaunt!=14||",
     "tIdle!=30||tAndar!=16||tCorrer!=16||tPulo!=13||tSoco!=11||\n"
     "       tChute!=14||tCd!=17||tHit!=12||tBloq!=12||tTaunt!=22||"),
    ("tIdle!=12||tAndar!=16||tCorrer!=16||tAgach!=7||\n"
     "       tGuarda!=5",
     "tIdle!=30||tAndar!=16||tCorrer!=16||tAgach!=24||\n"
     "       tGuarda!=11"),
    ("tSoco!=10||tChute!=11||tCd!=11||tBaixo!=7||tBaixo2!=7",
     "tSoco!=11||tChute!=14||tCd!=17||tBaixo!=11||tBaixo2!=15"),
    ("if(tPulo!=11) ok=0;", "if(tPulo!=13) ok=0;"),
    ("tHit!=8||tHitB!=8||tBloq!=8||tBloqB!=2||tTonto!=7||",
     "tHit!=12||tHitB!=14||tBloq!=12||tBloqB!=13||tTonto!=18||"),
    ("tCairAr!=4||tCairChao!=7||tRola!=4||tLevanta!=8",
     "tCairAr!=5||tCairChao!=10||tRola!=8||tLevanta!=8"),
    ("tTaunt!=14||tVit!=16||tAgach!=7||tGuardaB!=5||",
     "tTaunt!=22||tVit!=37||tAgach!=24||tGuardaB!=12||"),
    ("tTaunt!=14||tVit!=16||tEntrada!=8||",
     "tTaunt!=22||tVit!=37||tEntrada!=27||"),
]:
    assert velho in s, velho[:40]
    s = s.replace(velho, novo, 1)
# cache: luta residente = Darkness 95 + outro 71 = teto 166
s = s.replace(
    "      for(c2=0;c2<2;c2++) for(p2=0;p2<NPOSE;p2++){\n"
    "        /* textura falsa mas alocada: o stub libera no destroy */\n"
    "        texCache[c2][p2]=(SDL_Texture*)malloc(1);\n"
    "        texUso[c2][p2]=1000+c2*NPOSE+p2; texTotal++; }\n"
    "      if(texTotal!=142||texTotal!=TEX_MAX) ok=0;",
    "      for(c2=0;c2<2;c2++) for(p2=0;p2<(c2?71:NPOSE);p2++){\n"
    "        /* textura falsa mas alocada: o stub libera no destroy */\n"
    "        texCache[c2][p2]=(SDL_Texture*)malloc(1);\n"
    "        texUso[c2][p2]=1000+c2*NPOSE+p2; texTotal++; }\n"
    "      if(texTotal!=166||texTotal!=TEX_MAX) ok=0; /* 95+71 */", 1)
s = s.replace(
    "      for(p2=0;p2<NPOSE;p2++) for(c2=4;c2<6;c2++){\n"
    "        texCache[c2][p2]=(SDL_Texture*)malloc(1);\n"
    "        texUso[c2][p2]=++texRelogio; texTotal++; }\n"
    "      if(texTotal!=142||texTotal!=TEX_MAX) ok=0;\n"
    "      for(volta=0;volta<200;volta++)\n"
    "        for(p2=0;p2<NPOSE;p2++) for(c2=4;c2<6;c2++){\n"
    "          if(!texCache[c2][p2]) perdas++; /* recarregaria PNG */\n"
    "          else texUso[c2][p2]=++texRelogio; }",
    "      for(p2=0;p2<71;p2++) for(c2=4;c2<6;c2++){\n"
    "        texCache[c2][p2]=(SDL_Texture*)malloc(1);\n"
    "        texUso[c2][p2]=++texRelogio; texTotal++; }\n"
    "      for(p2=71;p2<NPOSE;p2++){ /* *_b do Darkness completa */\n"
    "        texCache[0][p2]=(SDL_Texture*)malloc(1);\n"
    "        texUso[0][p2]=++texRelogio; texTotal++; }\n"
    "      if(texTotal!=166||texTotal!=TEX_MAX) ok=0; /* 71+71+24 */\n"
    "      for(volta=0;volta<200;volta++){\n"
    "        for(p2=0;p2<71;p2++) for(c2=4;c2<6;c2++){\n"
    "          if(!texCache[c2][p2]) perdas++; /* recarregaria PNG */\n"
    "          else texUso[c2][p2]=++texRelogio; }\n"
    "        for(p2=71;p2<NPOSE;p2++){\n"
    "          if(!texCache[0][p2]) perdas++;\n"
    "          else texUso[0][p2]=++texRelogio; } }", 1)
# comparacoes de pose nos testes: *_b equivale a base
cabeca, sep, testes = s.partition("static int testeHeadless(void){")
assert sep
testes = re.sub(r"poseAtual\(&F\[([0-9k])\]\)(!=|==)(POSE_\w+)",
                r"poseBaseB(poseAtual(&F[\1]))\2\3", testes)
testes = re.sub(r"poseAtual\(&F\[([0-9k])\]\)!=(\w+\[[0-9a-z]+\]\.pose)",
                r"poseBaseB(poseAtual(&F[\1]))!=poseBaseB(\2)", testes)
testes = re.sub(r"\b(poseDark|poseGen|poseBat|poseNus|poseAlex|"
                r"posePiu|poseMushi|poseSombra)(!=|==)(POSE_\w+)",
                r"poseBaseB(\1)\2\3", testes)
testes = testes.replace("poseGen!=poseBat",
                        "poseBaseB(poseGen)!=poseBaseB(poseBat)")
testes = re.sub(r"q->pose!=GEN\[t\]\[i2\]\.pose",
                "poseBaseB(q->pose)!=GEN[t][i2].pose", testes)
# poseAtual/q->pose contra sequencias e tabelas de pose-base
testes = re.sub(r"(?<!poseBaseB\()poseAtual\(&F\[([0-9k])\]\)(!=|==)",
                r"poseBaseB(poseAtual(&F[\1]))\2", testes)
testes = re.sub(r"!=quadro(\w+)\(&F\[([0-9])\]\)->pose",
                r"!=poseBaseB(quadro\1(&F[\2])->pose)", testes)
testes = re.sub(r"(?<!poseBaseB\()q->pose(!=|==)",
                r"poseBaseB(q->pose)\1", testes)
testes = re.sub(r"(quadro\w+\(&F\[[0-9]\]\)->pose)!=",
                r"poseBaseB(\1)!=", testes)
testes = testes.replace("if(tVit!=16) ok=0; /* 1.41.0 */",
                        "if(tVit!=37) ok=0; /* *_b em pares */")
testes = testes.replace("((ps==ext||ps==POSE_CHUTE3))",
                        "((poseBaseB(ps)==ext||ps==POSE_CHUTE3))")
testes = testes.replace("(ps>=POSE_SOC015||ps==POSE_BLOQ15)",
                        "(poseBaseB(ps)>=POSE_SOC015||ps==POSE_BLOQ15)")
testes = testes.replace(
    "(ps>=POSE_SOC015||ps==POSE_BLOQ15||ps==POSE_IDLE25)",
    "(poseBaseB(ps)>=POSE_SOC015||ps==POSE_BLOQ15||"
    "poseBaseB(ps)==POSE_IDLE25)")
testes = re.sub(r"(?<!poseBaseB\()\bps(!=|==)(POSE_\w+)",
                r"poseBaseB(ps)\1\2", testes)
testes = testes.replace("poseGen!=poseDark",
                        "poseBaseB(poseGen)!=poseBaseB(poseDark)")
testes = re.sub(r"poseDark!=(CLIP_\w+\[\w+\]\.pose)",
                r"poseBaseB(poseDark)!=poseBaseB(\1)", testes)
testes = re.sub(r"(?<!poseBaseB\()(CLIP_\w+\[\w+\]\.pose)!=POSE_",
                r"poseBaseB(\1)!=POSE_", testes)
testes = testes.replace(
    "tVira!=5||tPouso!=9||tRola!=4||tRec!=6||tMax!=8||",
    "tVira!=5||tPouso!=9||tRola!=8||tRec!=8||tMax!=10||")
testes = re.sub(r"(?<!poseBaseB\()\b(poseDark|poseGen)!=poseBaseB\(",
                r"poseBaseB(\1)!=poseBaseB(", testes)
s = cabeca + sep + testes
open(SRC, "w", encoding="utf-8").write(s)
print("OK aplicado")
