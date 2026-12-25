#!/usr/bin/env python3
"""2.59.0: quadros do Piu (R36S, local, sem subir).

Auditoria 2026-12-23 (52 clips CLIP_*_PIU, 1234 slots,
piu/skin1 173 arquivos/164 hashes): morph elegivel 285,
52 transicoes bloqueadas por familia anterior <2 ticks no
loop, 5 bloqueadas de virada, 8 repeticoes consecutivas de
token/hash (fechamentos) e 9 slots com variante sem arquivo
no piu (dash_b/dash2_b/dash4_b/virar_b/virar2_b, caindo na
pose-base). 12 pares bloqueados tem ocorrencia boa (familia
anterior 1 tick, nova >=2) e nenhuma ma (nova de 1 tick):
11 dos 12 do Batuta/Alex (sem IDLE3->CHUTE15, que nos clips
dele ja e elegivel) + IDLE3->PULAR15; SOC02->SOCO ficou
fora (snap startup->ativo). Cache ja corrigido na 2.58.0
(MORPH_MAX=80 + teto 16 MiB LRU): pior caso Piu x Alex
medido pelas dimensoes reais = 72 entradas, 13097448
bytes (12,49 MiB), 0 expulsos, pre-aquecimento intacto;
Piu x Batuta 72/12,14 MiB, Piu x Nuscas 64/11,82 MiB.
1) morph liberado SO pro Piu (ch==3, sem Sombra) nos 12
   pares auditados; virada/snap/quadro ativo seguem
   bloqueando. Batuta 12/Nuscas 4/Alex 12 intactos
   (completar os 12 do Nuscas segue rodada propria).
2) 8 fechamentos repetidos religados pra variante _c/_d
   distinta ja existente no piu (mesma pose-base/canvas,
   conferidos visualmente: azul, bone, cordao reto) e
   dash2_b (sem arquivo) -> dash2_c (com arquivo).
3) testes internos 2.57.0/2.58.0 usavam ch=3 como
   "nao-Nuscas/nao-Alex" no par IDLE3->SOC015; com a
   whitelist do Piu esse par agora libera pra ele, entao
   o personagem de controle vira ch=4 (Mushi, ainda sem
   whitelist) -- mesma intencao, sem afrouxar o gate.
Derivado declarado, nao desenho a mao, nao declara
pronto/igual ao video. Progresso: esta em 50%, faltam 50%.
Backup: tools/*-antes-v259-quadros-piu-2026-12-23.*.bak
"""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
p = BASE / "src/main.c"
s = p.read_text()


def troca(velho, novo, n=1):
    global s
    assert s.count(velho) >= n, velho[:90]
    s = s.replace(velho, novo, n)


# 1) versao + cabecalho
troca('#define VERSAO "2.58.0"', '#define VERSAO "2.59.0"')
s = s.replace('"2.58.0"', '"2.59.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.58.0 QUADROS DO ALEX + CACHE MORPH",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.59.0 QUADROS DO PIU (local, sem subir,\n"
      "   2026-12-23): auditoria dos 52 clips dele (1234\n"
      "   slots): morph liberado so pro Piu nos 12 pares\n"
      "   auditados (familia anterior 1 tick, nova >=2,\n"
      "   pose pura pousa; 11 dos 12 do Batuta/Alex +\n"
      "   IDLE3->PULAR15) e fechamentos repetidos\n"
      "   religados pra variante _c/_d distinta ja\n"
      "   existente no piu (dash2_b sem arquivo ->\n"
      "   dash2_c). Cache da 2.58.0 intacto (80 entradas,\n"
      "   teto 16 MiB): pior caso Piu x Alex medido 72\n"
      "   entradas/12,49 MiB, pre-aquecimento intacto;\n"
      "   Batuta/Nuscas/Alex intactos. Ticks/hitbox/dano\n"
      "   intactos, visual do Piu intacto (azul, bone,\n"
      "   cordao reto). Derivado declarado, nao desenho\n"
      "   a mao. Teste tools/testar_piu_2.59.0.\n"
      "   2.58.0 QUADROS DO ALEX + CACHE MORPH")

# 2) whitelist morph do Piu + gate
troca("/* 2.51.0 pode mostrar o intermediario morph nesta troca?",
      "/* 2.59.0 pares do Piu onde a familia anterior dura\n"
      "   1 tick mas a nova dura >=2 nos clips dele (auditoria\n"
      "   2026-12-23): o morph ocupa o 1o tick e a pose pura\n"
      "   pousa no seguinte. Sao 11 dos 12 pares bons do\n"
      "   Batuta/Alex (IDLE3->CHUTE15 ja e elegivel nos clips\n"
      "   dele) + IDLE3->PULAR15; cabem no cache da 2.58.0\n"
      "   (80 entradas/16 MiB; pior caso Piu x Alex 72\n"
      "   entradas, 12,49 MiB medidos). So Piu de verdade\n"
      "   (ch==3, sem Sombra); virada, snap/alfa e quadro\n"
      "   ativo seguem bloqueando abaixo. */\n"
      "static int morphPiuPuraPousa(Fighter*f,int pose){\n"
      "  int a=f->poseAnt;\n"
      "  if(f->ch!=3||f->shadow) return 0;\n"
      "  return (a==POSE_AGACH&&pose==POSE_IDLE3)||\n"
      "    (a==POSE_AGACH15&&pose==POSE_AGACH)||\n"
      "    (a==POSE_AGACH15&&pose==POSE_AGACH25)||\n"
      "    (a==POSE_ANDAR25&&pose==POSE_ANDAR2)||\n"
      "    (a==POSE_BLOQ15&&pose==POSE_BLOQ25)||\n"
      "    (a==POSE_BLOQ15&&pose==POSE_IDLE25)||\n"
      "    (a==POSE_IDLE15&&pose==POSE_IDLE3)||\n"
      "    (a==POSE_IDLE2&&pose==POSE_DASH)||\n"
      "    (a==POSE_IDLE25&&pose==POSE_IDLE3)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_IDLE15)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_PULAR15)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_SOC015);\n"
      "}\n"
      "/* 2.51.0 pode mostrar o intermediario morph nesta troca?")
troca("  if(morphFamAntT[morphLado(f)]<1&&\n"
      "     !morphBatutaPuraPousa(f,pose)&&\n"
      "     !morphNuscasPuraPousa(f,pose)&&\n"
      "     !morphAlexPuraPousa(f,pose)) return 0;",
      "  if(morphFamAntT[morphLado(f)]<1&&\n"
      "     !morphBatutaPuraPousa(f,pose)&&\n"
      "     !morphNuscasPuraPousa(f,pose)&&\n"
      "     !morphAlexPuraPuraPousa(f,pose)&&\n"
      "     !morphPiuPuraPousa(f,pose)) return 0;".replace(
          "morphAlexPuraPuraPousa", "morphAlexPuraPousa"))

# 3) controle dos testes internos antigos: ch=3 agora tem
#    whitelist propria; usa ch=4 (Mushi, sem whitelist)
troca("    F[0].ch=3; F[0].poseAnt=POSE_IDLE3; /* nao-Nuscas */",
      "    F[0].ch=4; F[0].poseAnt=POSE_IDLE3; /* nao-Nuscas */")
troca("    F[0].ch=3; F[0].poseAnt=POSE_IDLE3; /* nao-Alex */",
      "    F[0].ch=4; F[0].poseAnt=POSE_IDLE3; /* nao-Alex */")

# 4) religar slots repetidos/sem arquivo pra variante existente
RELIGA = [
    ("CLIP_BEAT_PIU", 35, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_SOCO_BAIXO_PIU", 18, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_CD_PIU", 37, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_DASH_TRAS_PIU", 12, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_VIRAR_AGACHADO_PIU", 8, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_VIRAR_GUARDA_PIU", 8, "POSE_BLOQ", "POSE_BLOQ_C"),
    ("CLIP_VIRAR_CORRER_PIU", 8, "POSE_CORRER", "POSE_CORRER_D"),
    ("CLIP_AGACHADO_PIU", 47, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_DASH_FRENTE_PIU", 4, "POSE_DASH2_B", "POSE_DASH2_C"),
    ("CLIP_DASH_FRENTE_PIU", 6, "POSE_DASH2_B", "POSE_DASH2_C"),
]
for clip, slot, velho, novo in RELIGA:
    m = re.search(r"(static const QuadroClip " + clip +
                  r"\[[^\]]+\]=\{)(.*?)(\};)", s, re.S)
    assert m, clip
    corpo = m.group(2)
    toks = list(re.finditer(r"\{\s*(POSE_[A-Z0-9_]+)\s*,", corpo))
    assert slot < len(toks), (clip, slot)
    assert toks[slot].group(1) == velho, (clip, slot, toks[slot].group(1))
    ini, fim = toks[slot].span(1)
    corpo = corpo[:ini] + novo + corpo[fim:]
    s = s[:m.start(2)] + corpo + s[m.end(2):]

# 5) teste interno 2.59.0 depois do bloco 2.58.0 do Alex
ancora = ('    if(!ok){ printf("FALHA: 2.58.0 quadros Alex\\n");\n'
          '      erros++; }\n  }\n')
assert s.count(ancora) == 1
bloco = ancora + (
    '  /* 2.59.0 quadros do Piu: morph liberado so nos 12\n'
    '     pares auditados (cache 80/16 MiB da 2.58.0,\n'
    '     pior caso Piu x Alex 72 entradas), snap/ativo/\n'
    '     outro personagem bloqueados; religados */\n'
    '  { int ok=1; Fighter salva0=F[0];\n'
    '    if(strcmp(VERSAO,"2.59.0")) ok=0;\n'
    '    if(MORPH_MAX!=80||MORPH_BYTES_MAX!=16L*1024*1024) ok=0;\n'
    '    if(MORPH_PRE_N*2+12+12>MORPH_MAX) ok=0;\n'
    '    if(morphTotal>MORPH_MAX||morphBytes>MORPH_BYTES_MAX) ok=0;\n'
    '    memset(&F[0],0,sizeof F[0]); F[0].ch=3; F[0].shadow=0;\n'
    '    F[0].poseTransT=0; F[0].viraT=99; F[0].act=ACT_NONE;\n'
    '    morphFamAntT[0]=0; /* familia anterior: 1 tick */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_PULAR15)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    if(morphPode(&F[0],POSE_CHUTE15)) ok=0; /* fora: ja elegivel */\n'
    '    F[0].poseAnt=POSE_AGACH15;\n'
    '    if(!morphPode(&F[0],POSE_AGACH25)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE25; /* fora da lista: bloqueia */\n'
    '    if(morphPode(&F[0],POSE_IDLE2)) ok=0;\n'
    '    F[0].ch=4; F[0].poseAnt=POSE_IDLE3; /* nao-Piu */\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].ch=3; F[0].shadow=1;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].shadow=0; F[0].act=ACT_PUNCH;\n'
    '    F[0].actT=golpeLutador(&F[0]).startup; /* ativo */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(CLIP_AGACHADO_PIU[47].pose!=POSE_AGACH_C) ok=0;\n'
    '    if(CLIP_CD_PIU[37].pose!=POSE_IDLE2_C) ok=0;\n'
    '    if(CLIP_BEAT_PIU[35].pose!=POSE_IDLE2_C) ok=0;\n'
    '    if(CLIP_DASH_FRENTE_PIU[4].pose!=POSE_DASH2_C||\n'
    '       CLIP_DASH_FRENTE_PIU[6].pose!=POSE_DASH2_C) ok=0;\n'
    '    if(poseBaseB(CLIP_VIRAR_CORRER_PIU[8].pose)!=POSE_CORRER) ok=0;\n'
    '    F[0]=salva0;\n'
    '    printf("quadros Piu 2.59.0: morph 12 pares, cache "\n'
    '           "%d entradas teto %ld MiB, religados _c/_d, "\n'
    '           "ok %d\\n",MORPH_MAX,MORPH_BYTES_MAX/1048576,ok);\n'
    '    if(!ok){ printf("FALHA: 2.59.0 quadros Piu\\n");\n'
    '      erros++; }\n  }\n')
s = s.replace(ancora, bloco, 1)
p.write_text(s)

# 6) README + port.json (versao onde ela vive; config.txt
#    nao carrega versao)
readme = BASE / "README.md"
r = readme.read_text()
assert "(v2.58.0)" in r.splitlines()[0]
r = r.replace("(v2.58.0)", "(v2.59.0)", 1)
nota = ("> **v2.59.0 LOCAL (QUADROS DO PIU, 2026-12-23, "
        "sem subir, não declara pronto):** auditoria dos 52 clips do "
        "Piu (1234 slots): **morph liberado só pra ele nos 12 pares "
        "auditados** onde a família anterior dura 1 tick mas a nova "
        "dura ≥2 (a pose pura pousa no tick seguinte; 11 dos 12 pares "
        "bons do Batuta/Alex + `IDLE3→PULAR15`, porque `IDLE3→CHUTE15` "
        "já era elegível nos clips dele) e **fechamentos repetidos "
        "religados** pra variante `_c/_d` distinta já existente no piu "
        "(mesma pose-base/canvas, conferidos visualmente — azul, boné, "
        "cordão reto; `dash2_b` sem arquivo → `dash2_c` com arquivo) — "
        "repetições consecutivas de token/hash 8→0, bloqueadas prev<2 "
        "52→38, elegíveis 285→299, distintos (soma) 453→461. O cache "
        "da 2.58.0 (80 entradas, teto de 16 MiB) fica intacto: pior "
        "caso Piu × Alex medido pelas dimensões reais são 72 entradas "
        "e 12,49 MiB, pré-aquecimento intacto, Batuta/Nuscas/Alex "
        "intactos (o Nuscas segue com 4 pares; completar os 12 dele "
        "segue em rodada própria). Ticks/hitbox/dano/resposta intactos "
        "e visual do Piu intacto. Intermediário derivado declarado, "
        "**não** desenho à mão nem igual ao vídeo. "
        "Teste `tools/testar_piu_2.59.0_2026_12_23.py`.\n>\n")
linhas = r.splitlines(keepends=True)
r = linhas[0] + "\n" + nota + "".join(linhas[1:]).lstrip("\n")
readme.write_text(r)

port = BASE / "port.json"
dados = json.loads(port.read_text())
desc = dados["attr"]["desc"]
assert desc.startswith("v2.58.0")
dados["attr"]["desc"] = (
    "v2.59.0 LOCAL (sem subir): quadros do Piu - morph liberado "
    "so pra ele nos 12 pares auditados, fechamentos repetidos "
    "religados pra variante _c/_d distinta, cache morph 80 "
    "entradas com teto de 16 MiB intacto (pior caso Piu x Alex "
    "72 entradas/12,49 MiB medidos), ticks/hitbox intactos. | "
    + desc)
port.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")

print("aplicado 2.59.0 Piu")
