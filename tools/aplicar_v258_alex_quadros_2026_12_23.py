#!/usr/bin/env python3
"""2.58.0: quadros do Alex + cache morph com teto de bytes
(R36S, local, sem subir).

Auditoria 2026-12-23 (51 clips CLIP_*_ALEX, 1208 slots,
alex/skin1 173 arquivos/166 hashes): morph elegivel 276,
52 transicoes bloqueadas por familia anterior <2 ticks no
loop, 5 bloqueadas de virada, 8 repeticoes consecutivas de
token/hash (fechamentos) e 9 slots com variante sem arquivo
no alex (dash_b/dash2_b/dash4_b/virar_b/virar2_b, caindo
na pose-base). 12 pares bloqueados tem ocorrencia boa
(familia anterior 1 tick, nova >=2) e nenhuma ma (nova de
1 tick) -- os mesmos 12 do Batuta. Gargalo era o cache:
pre-aquecimento 48 + 12 do Batuta + 12 do Alex = 72 >
MORPH_MAX=64 numa luta Batuta x Alex. Medido pelas
dimensoes reais das texturas (alturaPose/larguraPose/
ancoraPose): essas 72 entradas somam 12,30 MiB (as 64
atuais Batuta x Nuscas somam 11,63 MiB). Correcao segura,
ticks/hitbox/dano/resposta intactos:
1) cache morph: MORPH_MAX 64 -> 80 entradas COM teto de
   bytes explicito MORPH_BYTES_MAX=16 MiB (antes so havia
   teto de contagem; o teto de bytes limita a memoria de
   verdade e a expulsao LRU roda ate caber nos dois).
   72 entradas/12,30 MiB cabem com folga; pre-aquecimento
   e whitelists do Batuta (12) e do Nuscas (4) intactos.
2) morph liberado SO pro Alex (ch==5, sem Sombra) nos
   12 pares auditados; virada/snap/quadro ativo seguem
   bloqueando. (Nuscas segue com 4: completar os 12 dele
   agora cabe no cache, mas e rodada propria.)
3) 8 fechamentos repetidos religados pra variante _c/_d
   distinta ja existente no alex (mesma pose-base/canvas,
   conferidos visualmente) e dash2_b (sem arquivo) ->
   dash2_c (com arquivo). Visual do Alex intacto: a
   divergencia conhecida R36S x Mobile (jaqueta escura/
   gravata) NAO foi tocada sem aprovacao do Guigo.
Derivado declarado, nao desenho a mao, nao declara
pronto/igual ao video.
Backup: tools/*-antes-v258-quadros-alex-2026-12-23.*.bak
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
troca('#define VERSAO "2.57.0"', '#define VERSAO "2.58.0"')
s = s.replace('"2.57.0"', '"2.58.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.57.0 QUADROS DO NUSCAS",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.58.0 QUADROS DO ALEX + CACHE MORPH (local, sem\n"
      "   subir, 2026-12-23): auditoria dos 51 clips dele\n"
      "   (1208 slots): morph liberado so pro Alex nos 12\n"
      "   pares auditados (familia anterior 1 tick, nova\n"
      "   >=2, pose pura pousa) e fechamentos repetidos\n"
      "   religados pra variante _c/_d distinta ja\n"
      "   existente no alex (dash2_b sem arquivo ->\n"
      "   dash2_c). Gargalo era o cache: 48 do pre-\n"
      "   aquecimento + 12 do Batuta + 12 do Alex = 72 >\n"
      "   64, mas medido em bytes sao 12,30 MiB; cache\n"
      "   agora 80 entradas COM teto de 16 MiB e expulsao\n"
      "   LRU ate caber nos dois tetos (Batuta/Nuscas\n"
      "   intactos). Ticks/hitbox/dano intactos, visual\n"
      "   do Alex intacto. Derivado declarado, nao desenho\n"
      "   a mao. Teste tools/testar_alex_2.58.0.\n"
      "   2.57.0 QUADROS DO NUSCAS")

# 2) cache morph: 80 entradas + teto de bytes
troca("#define MORPH_MAX 64",
      "/* 2.58.0: 80 entradas com teto de bytes explicito.\n"
      "   Medido: pre-aquecimento (48) + whitelist Batuta\n"
      "   (12) + whitelist Alex (12) = 72 texturas, 12,30\n"
      "   MiB pelas dimensoes reais; o teto de 16 MiB\n"
      "   limita a memoria (antes so havia teto de\n"
      "   contagem) e a expulsao LRU roda ate caber. */\n"
      "#define MORPH_MAX 80\n"
      "#define MORPH_BYTES_MAX (16L*1024*1024)")
troca("   Cache LRU proprio de 32 texturas (fora do TEX_MAX das",
      "   Cache LRU proprio (fora do TEX_MAX das")
troca("""  /* vaga no cache LRU proprio */
  for(i=0;i<MORPH_MAX;i++) if(!morphCache[i].t){ vitima=i; break; }
  if(vitima<0){
    int melhorUso=0x7fffffff;
    for(i=0;i<MORPH_MAX;i++)
      if(morphCache[i].uso<melhorUso){
        melhorUso=morphCache[i].uso; vitima=i; }
    SDL_DestroyTexture(morphCache[vitima].t);
    morphBytes-=(long)morphCache[vitima].w*morphCache[vitima].h*4;
    morphCache[vitima].t=NULL; morphTotal--;
  }""",
      """  /* vaga no cache LRU proprio: expulsa o menos usado
     ate caber na contagem E no teto de bytes (2.58.0) */
  while(morphTotal>0&&(morphTotal>=MORPH_MAX||
        morphBytes+(long)W*H*4>MORPH_BYTES_MAX)){
    int melhorUso=0x7fffffff; vitima=-1;
    for(i=0;i<MORPH_MAX;i++)
      if(morphCache[i].t&&morphCache[i].uso<melhorUso){
        melhorUso=morphCache[i].uso; vitima=i; }
    if(vitima<0) break;
    SDL_DestroyTexture(morphCache[vitima].t);
    morphBytes-=(long)morphCache[vitima].w*morphCache[vitima].h*4;
    morphCache[vitima].t=NULL; morphTotal--;
  }
  vitima=-1;
  for(i=0;i<MORPH_MAX;i++) if(!morphCache[i].t){ vitima=i; break; }
  if(vitima<0){ morphFalhas++; return NULL; }""")

# 3) whitelist morph do Alex + gate
troca("/* 2.51.0 pode mostrar o intermediario morph nesta troca?",
      "/* 2.58.0 pares do Alex onde a familia anterior dura\n"
      "   1 tick mas a nova dura >=2 nos clips dele (auditoria\n"
      "   2026-12-23): o morph ocupa o 1o tick e a pose pura\n"
      "   pousa no seguinte. Sao os mesmos 12 pares bons do\n"
      "   Batuta; cabem porque o cache virou 80 entradas com\n"
      "   teto de 16 MiB (48+12+12=72, 12,30 MiB medidos).\n"
      "   So Alex de verdade (ch==5, sem Sombra); virada,\n"
      "   snap/alfa e quadro ativo seguem bloqueando abaixo. */\n"
      "static int morphAlexPuraPousa(Fighter*f,int pose){\n"
      "  int a=f->poseAnt;\n"
      "  if(f->ch!=5||f->shadow) return 0;\n"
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
troca("  if(morphFamAntT[morphLado(f)]<1&&\n"
      "     !morphBatutaPuraPousa(f,pose)&&\n"
      "     !morphNuscasPuraPousa(f,pose)) return 0;",
      "  if(morphFamAntT[morphLado(f)]<1&&\n"
      "     !morphBatutaPuraPousa(f,pose)&&\n"
      "     !morphNuscasPuraPousa(f,pose)&&\n"
      "     !morphAlexPuraPousa(f,pose)) return 0;")

# 4) religar slots repetidos/sem arquivo pra variante existente
RELIGA = [
    ("CLIP_COSTAS_ALEX", 41, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_SOCO_BAIXO_ALEX", 18, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_CD_ALEX", 37, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_DASH_TRAS_ALEX", 12, "POSE_IDLE2", "POSE_IDLE2_C"),
    ("CLIP_VIRAR_AGACHADO_ALEX", 8, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_VIRAR_GUARDA_ALEX", 8, "POSE_BLOQ", "POSE_BLOQ_C"),
    ("CLIP_VIRAR_CORRER_ALEX", 8, "POSE_CORRER", "POSE_CORRER_D"),
    ("CLIP_AGACHADO_ALEX", 47, "POSE_AGACH", "POSE_AGACH_C"),
    ("CLIP_DASH_FRENTE_ALEX", 4, "POSE_DASH2_B", "POSE_DASH2_C"),
    ("CLIP_DASH_FRENTE_ALEX", 6, "POSE_DASH2_B", "POSE_DASH2_C"),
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

# 5) teste interno 2.58.0 depois do bloco 2.57.0 do Nuscas
ancora = ('    if(!ok){ printf("FALHA: 2.57.0 quadros Nuscas\\n");\n'
          '      erros++; }\n  }\n')
assert s.count(ancora) == 1
bloco = ancora + (
    '  /* 2.58.0 quadros do Alex + cache morph: 80 entradas\n'
    '     com teto de 16 MiB (48 pre-aquecimento + 12\n'
    '     Batuta + 12 Alex = 72 cabem), morph liberado so\n'
    '     nos 12 pares auditados, snap/ativo/outro\n'
    '     personagem bloqueados; fechamentos religados */\n'
    '  { int ok=1; Fighter salva0=F[0];\n'
    '    if(strcmp(VERSAO,"2.58.0")) ok=0;\n'
    '    if(MORPH_MAX!=80||MORPH_BYTES_MAX!=16L*1024*1024) ok=0;\n'
    '    if(MORPH_PRE_N*2+12+12>MORPH_MAX) ok=0;\n'
    '    if(morphTotal>MORPH_MAX||morphBytes>MORPH_BYTES_MAX) ok=0;\n'
    '    memset(&F[0],0,sizeof F[0]); F[0].ch=5; F[0].shadow=0;\n'
    '    F[0].poseTransT=0; F[0].viraT=99; F[0].act=ACT_NONE;\n'
    '    morphFamAntT[0]=0; /* familia anterior: 1 tick */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_CHUTE15)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0].poseAnt=POSE_AGACH15;\n'
    '    if(!morphPode(&F[0],POSE_AGACH25)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE25; /* fora da lista: bloqueia */\n'
    '    if(morphPode(&F[0],POSE_IDLE2)) ok=0;\n'
    '    F[0].ch=3; F[0].poseAnt=POSE_IDLE3; /* nao-Alex */\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].ch=5; F[0].shadow=1;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].shadow=0; F[0].act=ACT_PUNCH;\n'
    '    F[0].actT=golpeLutador(&F[0]).startup; /* ativo */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(CLIP_AGACHADO_ALEX[47].pose!=POSE_AGACH_C) ok=0;\n'
    '    if(CLIP_CD_ALEX[37].pose!=POSE_IDLE2_C) ok=0;\n'
    '    if(CLIP_COSTAS_ALEX[41].pose!=POSE_IDLE2_C) ok=0;\n'
    '    if(CLIP_DASH_FRENTE_ALEX[4].pose!=POSE_DASH2_C||\n'
    '       CLIP_DASH_FRENTE_ALEX[6].pose!=POSE_DASH2_C) ok=0;\n'
    '    if(poseBaseB(CLIP_VIRAR_CORRER_ALEX[8].pose)!=POSE_CORRER) ok=0;\n'
    '    F[0]=salva0;\n'
    '    printf("quadros Alex 2.58.0: morph 12 pares, cache "\n'
    '           "%d entradas teto %ld MiB, religados _c/_d, "\n'
    '           "ok %d\\n",MORPH_MAX,MORPH_BYTES_MAX/1048576,ok);\n'
    '    if(!ok){ printf("FALHA: 2.58.0 quadros Alex\\n");\n'
    '      erros++; }\n  }\n')
s = s.replace(ancora, bloco, 1)
p.write_text(s)

# 6) README + port.json (versao onde ela vive)
readme = BASE / "README.md"
r = readme.read_text()
assert "(v2.57.0)" in r.splitlines()[0]
r = r.replace("(v2.57.0)", "(v2.58.0)", 1)
nota = ("> **v2.58.0 LOCAL (QUADROS DO ALEX + CACHE MORPH, 2026-12-23, "
        "sem subir, não declara pronto):** auditoria dos 51 clips do "
        "Alex (1208 slots): **morph liberado só pra ele nos 12 pares "
        "auditados** onde a família anterior dura 1 tick mas a nova "
        "dura ≥2 (a pose pura pousa no tick seguinte; mesmos 12 pares "
        "bons do Batuta) e **fechamentos repetidos religados** pra "
        "variante `_c/_d` distinta já existente no alex (mesma "
        "pose-base/canvas, conferidos visualmente; `dash2_b` sem "
        "arquivo → `dash2_c` com arquivo) — repetições consecutivas de "
        "token/hash 8→0, bloqueadas prev<2 52→38, elegíveis 276→290. "
        "O gargalo era o cache (48 do pré-aquecimento + 12 do Batuta + "
        "12 do Alex = 72 > 64), mas medido pelas dimensões reais são "
        "12,30 MiB: cache agora com **80 entradas e teto de bytes de "
        "16 MiB**, expulsão LRU até caber nos dois tetos — Batuta e "
        "Nuscas intactos (o Nuscas segue com 4 pares; completar os 12 "
        "dele agora cabe, em rodada própria). Ticks/hitbox/dano/resposta "
        "intactos e visual do Alex intacto (divergência conhecida "
        "R36S × Mobile da jaqueta escura/gravata não foi tocada sem "
        "aprovação do Guigo). Intermediário derivado declarado, "
        "**não** desenho à mão nem igual ao vídeo. "
        "Teste `tools/testar_alex_2.58.0_2026_12_23.py`.\n>\n")
linhas = r.splitlines(keepends=True)
r = linhas[0] + "\n" + nota + "".join(linhas[1:]).lstrip("\n")
readme.write_text(r)

port = BASE / "port.json"
dados = json.loads(port.read_text())
desc = dados["attr"]["desc"]
assert desc.startswith("v2.57.0")
dados["attr"]["desc"] = (
    "v2.58.0 LOCAL (sem subir): quadros do Alex - morph liberado "
    "so pra ele nos 12 pares auditados, fechamentos repetidos "
    "religados pra variante _c/_d distinta, cache morph 80 "
    "entradas com teto de 16 MiB (72 entradas/12,30 MiB medidos "
    "cabem), ticks/hitbox intactos. | " + desc)
port.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")

print("aplicado 2.58.0 Alex")
