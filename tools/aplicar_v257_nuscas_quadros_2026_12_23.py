#!/usr/bin/env python3
"""2.57.0: quadros do Nuscas (R36S, local, sem subir).

Auditoria 2026-12-23 (51 clips CLIP_*_NUSCAS, 1212 slots,
nuscas/skin1 173 arquivos/166 hashes): morph elegivel 293,
52 transicoes bloqueadas por familia anterior <2 ticks no
loop, 5 bloqueadas de virada, 8 repeticoes consecutivas de
token/hash (fechamentos) e 9 slots com variante sem arquivo
no nuscas (dash_b/dash2_b/dash4_b/virar_b/virar2_b, caindo
na pose-base). 12 pares bloqueados tem ocorrencia boa
(familia anterior 1 tick, nova >=2) e nenhuma ma (nova de
1 tick), os mesmos 12 do Batuta; mas o cache medido nao
comporta todos: pre-aquecimento 48 + 12 pares do Batuta
(2.56.0) = 60 de MORPH_MAX=64, restam 4 vagas numa luta
Batuta x Nuscas (chave do cache e ch+par). Correcao
fechavel, ticks/hitbox/dano/resposta intactos:
1) morph liberado SO pro Nuscas (ch==2, sem Sombra) nos
   4 pares auditados de maior ocorrencia/frequencia que
   cabem no LRU (48+12+4=64): AGACH15->AGACH25 e
   IDLE15->IDLE3 (2 ocorrencias boas cada), IDLE3->SOC015
   e IDLE3->CHUTE15 (soco/chute). Os outros 8 pares bons
   ficaram fora por falta de vaga no cache, nao por
   auditoria; virada/snap/quadro ativo seguem bloqueando.
2) 8 fechamentos repetidos religados pra variante _b/_c/_d
   distinta ja existente no nuscas (mesma pose-base/canvas)
   e dash2_b (sem arquivo) -> dash2_c (com arquivo).
Derivado declarado, nao desenho a mao, nao declara
pronto/igual ao video.
Backup: tools/*-antes-v257-quadros-nuscas-2026-12-23.*.bak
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
troca('#define VERSAO "2.56.0"', '#define VERSAO "2.57.0"')
s = s.replace('"2.56.0"', '"2.57.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.56.0 QUADROS DO BATUTA",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.57.0 QUADROS DO NUSCAS (local, sem subir,\n"
      "   2026-12-23): auditoria dos 51 clips dele (1212\n"
      "   slots): morph liberado so pro Nuscas em 4 pares\n"
      "   auditados (familia anterior 1 tick, nova >=2,\n"
      "   pose pura pousa; os outros 8 pares bons ficaram\n"
      "   fora porque pre-aquecimento 48 + 12 do Batuta +\n"
      "   4 = 64 = MORPH_MAX, sem vaga no LRU) e\n"
      "   fechamentos repetidos religados pra variante\n"
      "   _b/_c/_d distinta ja existente no nuscas\n"
      "   (dash2_b sem arquivo -> dash2_c). Ticks/hitbox/\n"
      "   dano intactos. Derivado declarado, nao desenho\n"
      "   a mao. Teste tools/testar_nuscas_2.57.0.\n"
      "   2.56.0 QUADROS DO BATUTA")

# 2) whitelist morph do Nuscas + gate
troca("/* 2.51.0 pode mostrar o intermediario morph nesta troca?",
      "/* 2.57.0 pares do Nuscas onde a familia anterior dura\n"
      "   1 tick mas a nova dura >=2 nos clips dele (auditoria\n"
      "   2026-12-23): o morph ocupa o 1o tick e a pose pura\n"
      "   pousa no seguinte. Eram 12 pares bons (os mesmos do\n"
      "   Batuta), mas o LRU medido so tem 4 vagas livres\n"
      "   (pre-aquecimento 48 + 12 do Batuta + 4 = 64 =\n"
      "   MORPH_MAX numa luta Batuta x Nuscas): entraram os\n"
      "   de 2 ocorrencias boas e os de soco/chute. So Nuscas\n"
      "   de verdade (ch==2, sem Sombra); virada, snap/alfa e\n"
      "   quadro ativo seguem bloqueando abaixo. */\n"
      "static int morphNuscasPuraPousa(Fighter*f,int pose){\n"
      "  int a=f->poseAnt;\n"
      "  if(f->ch!=2||f->shadow) return 0;\n"
      "  return (a==POSE_AGACH15&&pose==POSE_AGACH25)||\n"
      "    (a==POSE_IDLE15&&pose==POSE_IDLE3)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_CHUTE15)||\n"
      "    (a==POSE_IDLE3&&pose==POSE_SOC015);\n"
      "}\n"
      "/* 2.51.0 pode mostrar o intermediario morph nesta troca?")
troca("  if(morphFamAntT[morphLado(f)]<1&&\n"
      "     !morphBatutaPuraPousa(f,pose)) return 0;",
      "  if(morphFamAntT[morphLado(f)]<1&&\n"
      "     !morphBatutaPuraPousa(f,pose)&&\n"
      "     !morphNuscasPuraPousa(f,pose)) return 0;")

# 3) religar slots repetidos/sem arquivo pra variante existente
RELIGA = [
    ("CLIP_AGACHADO_NUSCAS", 47, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_CD_NUSCAS", 37, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_DASH_TRAS_NUSCAS", 12, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_SOCO_BAIXO_NUSCAS", 18, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_SUPER_NUSCAS_SEQ", 8, "POSE_CHUTE", "POSE_CHUTE_B"),
    ("CLIP_VIRAR_AGACHADO_NUSCAS", 8, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_VIRAR_CORRER_NUSCAS", 8, "POSE_CORRER", "POSE_CORRER_D"),
    ("CLIP_VIRAR_GUARDA_NUSCAS", 8, "POSE_BLOQ", "POSE_BLOQ_C"),
    ("CLIP_DASH_FRENTE_NUSCAS", 4, "POSE_DASH2_B", "POSE_DASH2_C"),
    ("CLIP_DASH_FRENTE_NUSCAS", 6, "POSE_DASH2_B", "POSE_DASH2_C"),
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

# 4) teste interno 2.57.0 depois do bloco 2.56.0 do Batuta
ancora = ('    if(!ok){ printf("FALHA: 2.56.0 quadros Batuta\\n");\n'
          '      erros++; }\n  }\n')
assert s.count(ancora) == 1
bloco = ancora + (
    '  /* 2.57.0 quadros do Nuscas: morph liberado so nos\n'
    '     4 pares auditados que cabem no LRU (48 do\n'
    '     pre-aquecimento + 12 do Batuta + 4 = 64), par bom\n'
    '     sem vaga e outro personagem seguem bloqueados;\n'
    '     fechamentos religados pra variante distinta */\n'
    '  { int ok=1; Fighter salva0=F[0];\n'
    '    if(strcmp(VERSAO,"2.57.0")) ok=0;\n'
    '    if(MORPH_PRE_N*2+12+4>MORPH_MAX) ok=0;\n'
    '    memset(&F[0],0,sizeof F[0]); F[0].ch=2; F[0].shadow=0;\n'
    '    F[0].poseTransT=0; F[0].viraT=99; F[0].act=ACT_NONE;\n'
    '    morphFamAntT[0]=0; /* familia anterior: 1 tick */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_CHUTE15)) ok=0;\n'
    '    F[0].poseAnt=POSE_AGACH15;\n'
    '    if(!morphPode(&F[0],POSE_AGACH25)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE15;\n'
    '    if(!morphPode(&F[0],POSE_IDLE3)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE3; /* par bom sem vaga: bloqueia */\n'
    '    if(morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0].ch=3; F[0].poseAnt=POSE_IDLE3; /* nao-Nuscas */\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].ch=2; F[0].shadow=1;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].shadow=0; F[0].act=ACT_PUNCH;\n'
    '    F[0].actT=golpeLutador(&F[0]).startup; /* ativo */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(CLIP_AGACHADO_NUSCAS[47].pose!=POSE_AGACH_C) ok=0;\n'
    '    if(CLIP_CD_NUSCAS[37].pose!=POSE_IDLE2_C) ok=0;\n'
    '    if(CLIP_SUPER_NUSCAS_SEQ[8].pose!=POSE_CHUTE_B) ok=0;\n'
    '    if(CLIP_DASH_FRENTE_NUSCAS[4].pose!=POSE_DASH2_C||\n'
    '       CLIP_DASH_FRENTE_NUSCAS[6].pose!=POSE_DASH2_C) ok=0;\n'
    '    if(poseBaseB(CLIP_VIRAR_CORRER_NUSCAS[8].pose)!=POSE_CORRER) ok=0;\n'
    '    F[0]=salva0;\n'
    '    printf("quadros Nuscas 2.57.0: morph 4 pares, "\n'
    '           "religados _b/_c/_d, ok %d\\n",ok);\n'
    '    if(!ok){ printf("FALHA: 2.57.0 quadros Nuscas\\n");\n'
    '      erros++; }\n  }\n')
s = s.replace(ancora, bloco, 1)
p.write_text(s)

# 5) README + port.json (versao onde ela vive)
readme = BASE / "README.md"
r = readme.read_text()
assert "(v2.56.0)" in r.splitlines()[0]
r = r.replace("(v2.56.0)", "(v2.57.0)", 1)
nota = ("> **v2.57.0 LOCAL (QUADROS DO NUSCAS, 2026-12-23, sem subir, "
        "não declara pronto):** auditoria dos 51 clips do Nuscas "
        "(1212 slots): **morph liberado só pra ele em 4 pares "
        "auditados** onde a família anterior dura 1 tick mas a nova "
        "dura ≥2 (a pose pura pousa no tick seguinte; eram 12 pares "
        "bons, mas pré-aquecimento 48 + 12 do Batuta + 4 = 64 = "
        "`MORPH_MAX`, sem vaga no LRU pros outros 8) e "
        "**fechamentos repetidos religados** pra variante `_b/_c/_d` "
        "distinta já existente no nuscas (mesma pose-base/canvas; "
        "`dash2_b` sem arquivo → `dash2_c` com arquivo) — repetições "
        "consecutivas de token/hash 8→0, bloqueadas prev<2 52→46. "
        "Ticks/hitbox/dano/resposta intactos. Intermediário derivado "
        "declarado, **não** desenho à mão nem igual ao vídeo. "
        "Teste `tools/testar_nuscas_2.57.0_2026_12_23.py`.\n>\n")
linhas = r.splitlines(keepends=True)
r = linhas[0] + "\n" + nota + "".join(linhas[1:]).lstrip("\n")
readme.write_text(r)

port = BASE / "port.json"
dados = json.loads(port.read_text())
desc = dados["attr"]["desc"]
assert desc.startswith("v2.56.0")
dados["attr"]["desc"] = (
    "v2.57.0 LOCAL (sem subir): quadros do Nuscas - morph liberado "
    "so pra ele em 4 pares auditados que cabem no LRU (48+12+4=64), "
    "fechamentos repetidos religados pra variante _b/_c/_d distinta, "
    "ticks/hitbox intactos. | " + desc)
port.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")

print("aplicado 2.57.0 Nuscas")
