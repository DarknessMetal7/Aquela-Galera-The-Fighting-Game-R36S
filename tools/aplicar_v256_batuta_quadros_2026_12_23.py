#!/usr/bin/env python3
"""2.56.0: quadros do Batuta (R36S, local, sem subir).

Auditoria 2026-12-23 (51 clips CLIP_*_BATUTA, 1214 slots):
52 transicoes bloqueadas por familia anterior <2 ticks no loop,
7 repeticoes consecutivas de token (fechamento) e 9 slots com
variante sem arquivo no rodolpho (dash_b/dash2_b/dash4_b/
virar_b/virar2_b, caindo na pose-base).
Correcao fechavel, ticks/hitbox/dano/resposta intactos:
1) morph liberado SO pro Batuta (ch==1, sem Sombra) em 12 pares
   auditados onde a familia anterior dura 1 tick mas a nova dura
   >=2 (a pose pura pousa no tick seguinte); os demais gates
   (virada, alfa/snap, quadro ativo) continuam valendo. Pares
   com ocorrencia bloqueada de pose nova de 1 tick ficaram fora.
2) fechamentos repetidos religados pra variante _c/_d distinta
   ja existente no rodolpho (mesma pose-base/canvas/roupa) e
   dash2_b (sem arquivo) -> dash2_c (com arquivo).
MORPH_MAX/pre-aquecimento intactos (48<=64; no maximo 12 pares
morph novos do Batuta, 48+10=58<=64). Derivado declarado, nao
desenho a mao, nao declara pronto/igual ao video.
Backup: tools/main-antes-v256-2026-12-23.c.bak (+README/port).
"""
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
troca('#define VERSAO "2.55.0"', '#define VERSAO "2.56.0"')
s = s.replace('"2.55.0"', '"2.56.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.55.0 PRE-AQUECIMENTO MORPH CABE NO LRU",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.56.0 QUADROS DO BATUTA (local, sem subir,\n"
      "   2026-12-23): auditoria dos 51 clips dele (1214\n"
      "   slots): morph liberado so pro Batuta em 12 pares\n"
      "   onde a familia anterior dura 1 tick mas a nova\n"
      "   dura >=2 (pose pura pousa no tick seguinte;\n"
      "   virada/snap/ativo seguem bloqueando) e\n"
      "   fechamentos repetidos religados pra variante\n"
      "   _c/_d distinta ja existente no rodolpho\n"
      "   (dash2_b sem arquivo -> dash2_c). Ticks/hitbox/\n"
      "   dano intactos, MORPH_MAX/pre-aquecimento\n"
      "   intactos (48+12<=64). Derivado declarado, nao\n"
      "   desenho a mao. Teste tools/testar_batuta_2.56.0.\n"
      "   2.55.0 PRE-AQUECIMENTO MORPH CABE NO LRU")

# 2) whitelist morph do Batuta + gate
troca("/* 2.51.0 pode mostrar o intermediario morph nesta troca?",
      "/* 2.56.0 pares do Batuta onde a familia anterior dura\n"
      "   1 tick mas a nova dura >=2 nos clips dele (auditoria\n"
      "   2026-12-23): o morph ocupa o 1o tick e a pose pura\n"
      "   pousa no seguinte. Par com ocorrencia de pose nova\n"
      "   de 1 tick ficou fora (a pura nunca apareceria).\n"
      "   So Batuta de verdade (ch==1, sem Sombra); virada,\n"
      "   snap/alfa e quadro ativo seguem bloqueando abaixo. */\n"
      "static int morphBatutaPuraPousa(Fighter*f,int pose){\n"
      "  int a=f->poseAnt;\n"
      "  if(f->ch!=1||f->shadow) return 0;\n"
      "  return (a==POSE_AGACH&&pose==POSE_IDLE3)||\n"
      "    (a==POSE_AGACH15&&pose==POSE_AGACH)||\n"
      "    (a==POSE_AGACH15&&pose==POSE_AGACH25)||\n"
      "    (a==POSE_ANDAR25&&pose==POSE_ANDAR2)||\n"
      "    (a==POSE_BLOQ15&&pose==POSE_BLOQ25)||\n"
      "    (a==POSE_BLOQ15&&pose==POSE_IDLE25)||\n"
      "    (a==POSE_IDLE15&&pose==POSE_IDLE3)||\n"
      "    (a==POSE_IDLE2&&pose==POSE_DASH)||\n"
      "    (a==POSE_IDLE25&&pose==POSE_IDLE3)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_CHUTE15)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_IDLE15)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_SOC015);\n"
      "}\n"
      "/* 2.51.0 pode mostrar o intermediario morph nesta troca?")
troca("  if(morphFamAntT[morphLado(f)]<1) return 0;",
      "  if(morphFamAntT[morphLado(f)]<1&&\n"
      "     !morphBatutaPuraPousa(f,pose)) return 0;")

# 3) religar slots repetidos/sem arquivo pra variante existente
RELIGA = [
    ("CLIP_AGACHADO_BATUTA", 47, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_CD_BATUTA", 37, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_DASH_TRAS_BATUTA", 12, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_SOCO_BAIXO_BATUTA", 18, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_VIRAR_AGACHADO_BATUTA", 8, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_VIRAR_CORRER_BATUTA", 8, "POSE_CORRER", "POSE_CORRER_D"),
    ("CLIP_VIRAR_GUARDA_BATUTA", 8, "POSE_BLOQ", "POSE_BLOQ_C"),
    ("CLIP_DASH_FRENTE_BATUTA", 4, "POSE_DASH2_B", "POSE_DASH2_C"),
    ("CLIP_DASH_FRENTE_BATUTA", 6, "POSE_DASH2_B", "POSE_DASH2_C"),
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

# 4) teste interno 2.56.0 depois do bloco 2.55.0
ancora = ('    if(!ok){ printf("FALHA: 2.55.0 morph pre-aquecimento\\n");\n'
          '      erros++; }\n  }\n')
assert s.count(ancora) == 1
bloco = ancora + (
    '  /* 2.56.0 quadros do Batuta: morph liberado so nos\n'
    '     pares auditados (familia anterior 1 tick, pose\n'
    '     pura pousa no seguinte), snap/ativo e outro\n'
    '     personagem seguem bloqueados; fechamentos\n'
    '     religados pra variante distinta da mesma base */\n'
    '  { int ok=1; Fighter salva0=F[0];\n'
    '    if(strcmp(VERSAO,"2.56.0")) ok=0;\n'
    '    if(MORPH_PRE_N*2!=48||MORPH_PRE_N*2+12>MORPH_MAX) ok=0;\n'
    '    memset(&F[0],0,sizeof F[0]); F[0].ch=1; F[0].shadow=0;\n'
    '    F[0].poseTransT=0; F[0].viraT=99; F[0].act=ACT_NONE;\n'
    '    morphFamAntT[0]=0; /* familia anterior: 1 tick */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].poseAnt=POSE_AGACH15;\n'
    '    if(!morphPode(&F[0],POSE_AGACH25)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE25; /* fora da lista: bloqueia */\n'
    '    if(morphPode(&F[0],POSE_IDLE2)) ok=0;\n'
    '    F[0].ch=0; F[0].poseAnt=POSE_IDLE3; /* nao-Batuta */\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].ch=1; F[0].shadow=1;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].shadow=0; F[0].act=ACT_PUNCH;\n'
    '    F[0].actT=golpeLutador(&F[0]).startup; /* ativo */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(CLIP_AGACHADO_BATUTA[47].pose!=POSE_AGACH_C) ok=0;\n'
    '    if(CLIP_CD_BATUTA[37].pose!=POSE_IDLE2_C) ok=0;\n'
    '    if(CLIP_DASH_FRENTE_BATUTA[4].pose!=POSE_DASH2_C||\n'
    '       CLIP_DASH_FRENTE_BATUTA[6].pose!=POSE_DASH2_C) ok=0;\n'
    '    if(poseBaseB(CLIP_VIRAR_CORRER_BATUTA[8].pose)!=POSE_CORRER) ok=0;\n'
    '    F[0]=salva0;\n'
    '    printf("quadros Batuta 2.56.0: morph 12 pares, "\n'
    '           "religados _c/_d, ok %d\\n",ok);\n'
    '    if(!ok){ printf("FALHA: 2.56.0 quadros Batuta\\n");\n'
    '      erros++; }\n  }\n')
s = s.replace(ancora, bloco, 1)

p.write_text(s)
print("aplicado 2.56.0 Batuta")
