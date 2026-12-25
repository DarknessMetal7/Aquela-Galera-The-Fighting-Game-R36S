#!/usr/bin/env python3
"""2.61.0: quadros do Sombra (R36S, local, sem subir).

Auditoria 2026-12-23: o Sombra nao tem clips proprios
(CLIP_*_SOMBRA = 0); ele luta com flag shadow sobre o
estilo copiado (ch 0..10, clip do base via chBaseClip:
0 Darkness, 1 Batuta, 2 Nuscas, 3 Piu, 4 Mushi, 5 Alex,
6 Jao->Alex, 7 Jonathan->Mushi, 8 Rafael->Nuscas,
9 Gil->Batuta, 10 PV->Piu), desenhado sempre como o
copiado na versao das trevas (chDesenhoSombra). Uniao
dos 6 conjuntos-base: 303 clips, 7129 slots/ticks,
distintos por clip (soma) 2732, repeticao consecutiva
token/hash 5/5 (fechamentos da forma-Darkness, clips
compartilhados com o Darkness), 35 slots com variante
sem arquivo nas skins copiadas (7 por base nao-Darkness:
dash_b/dash2_b ja religado, dash4_b/virar_b/virar2_b sem
variante distinta existente alem da pose-base que o
fallback ja desenha), virada 30. Como Sombra, ele nao
tinha whitelist nenhuma (as das rodadas anteriores
exigem !shadow): morph elegivel 1653, bloqueado
prev<2 307, virada 30.

1) morph liberado SO pro Sombra (shadow) nos pares
   auditados da forma copiada: forma-Darkness 10 pares
   bons proprios (ESP2->SOCO fora: snap startup->ativo
   da garra etapa 2; IDLE3->CHUTE15/SOC015 nao sao
   bloqueados-bons nos clips do Darkness), formas
   Batuta/Mushi/Alex 12, forma-Piu 12, forma-Nuscas so
   os 4 ja liberados (completar os 12 do Nuscas segue
   rodada propria, nao foi feito). Formas novas 6..10
   seguem o base do clip (Jao/Jonathan/Gil/PV 12,
   Rafael 4); sem shadow, ninguem muda: Darkness,
   Batuta, Nuscas, Piu, Mushi, Alex e os novos intactos.
   Virada/snap/quadro ativo seguem bloqueando abaixo.
   Elegivel 1653 -> 1726, bloqueado prev<2 307 -> 234.
2) Nenhum slot religado: os clips sao compartilhados
   com os personagens anteriores (intactos) e as
   variantes sem arquivo nao tem variante distinta
   existente nas skins copiadas alem da pose-base do
   fallback. Ticks/transformacoes identicos nos 7129
   slots (nenhum clip tocado).
3) Cache intacto (MORPH_MAX=80 + teto 16 MiB LRU,
   pre-aquecimento 24 pares x2 intacto). Pior caso
   instantaneo medido pelas dimensoes reais: Sombra
   forma-Darkness x Mushi 70 entradas/14515404 bytes
   (13,84 MiB), 0 expulsos, pre-aquecimento residente;
   maximo de entradas 72 (forma-Jao x Mushi, 12,90 MiB).
   Ciclo extremo de troca por todas as 11 formas
   gerando pre+whitelist de cada uma: tetos nunca
   passam (80 entradas, 13,86 MiB no forma-Darkness x
   Mushi), mas o LRU expulsa 298 (sem a whitelist ja
   expulsava 196 so com os pares de locomocao das
   trocas; incremento medido +102 geracoes/expulsos
   nesse modelo extremo) e so o pre-aquecimento do
   oponente segue residente (24/48).
Derivado declarado, nao desenho a mao, nao declara
pronto/igual ao video. Progresso: esta em 50%,
faltam 50%. Sem texto do que o Sombra copiou.
Backup: tools/*-antes-v261-quadros-sombra-2026-12-23.*.bak
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
p = BASE / "src/main.c"
s = p.read_text()


def troca(velho, novo, n=1):
    global s
    assert s.count(velho) >= n, velho[:90]
    s = s.replace(velho, novo, n)


# 1) versao + cabecalho
troca('#define VERSAO "2.60.0"', '#define VERSAO "2.61.0"')
s = s.replace('"2.60.0"', '"2.61.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.60.0 QUADROS DO MUSHI",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.61.0 QUADROS DO SOMBRA (local, sem subir,\n"
      "   2026-12-23): ele nao tem clips proprios; luta\n"
      "   shadow sobre o estilo copiado (clip do base).\n"
      "   Uniao dos 6 conjuntos-base: 303 clips, 7129\n"
      "   slots, distintos (soma) 2732, repeticao 5/5\n"
      "   (fechamentos forma-Darkness), 35 slots sem\n"
      "   arquivo. Morph liberado so pro Sombra nos\n"
      "   pares auditados da forma: Darkness 10 (snap\n"
      "   ESP2->SOCO fora), Batuta/Mushi/Alex/Piu 12,\n"
      "   Nuscas so os 4 (completar segue rodada\n"
      "   propria); formas novas seguem o base do clip.\n"
      "   Elegivel 1653->1726, bloqueado prev<2\n"
      "   307->234. Nenhum clip/slot tocado (comparti-\n"
      "   lhados, anteriores intactos); cache 80/16 MiB\n"
      "   e pre-aquecimento intactos (pior instantaneo\n"
      "   forma-Darkness x Mushi 70 entradas/13,84 MiB,\n"
      "   0 expulsos; ciclo de todas as formas expulsa\n"
      "   no LRU sem passar dos tetos). Sem texto da\n"
      "   copia. Derivado declarado, nao desenho a\n"
      "   mao. Teste tools/testar_sombra_2.61.0.\n"
      "   2.60.0 QUADROS DO MUSHI")

# 2) whitelist do Sombra por forma copiada + gate
COMUM = (
    "    (a==POSE_AGACH&&pose==POSE_IDLE3)||\n"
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
    "    (a==POSE_IDLE3&&pose==POSE_SOC015)")
DARK10 = (
    "    (a==POSE_AGACH&&pose==POSE_IDLE3)||\n"
    "    (a==POSE_AGACH15&&pose==POSE_AGACH)||\n"
    "    (a==POSE_AGACH15&&pose==POSE_AGACH25)||\n"
    "    (a==POSE_ANDAR25&&pose==POSE_ANDAR2)||\n"
    "    (a==POSE_BLOQ15&&pose==POSE_BLOQ25)||\n"
    "    (a==POSE_BLOQ15&&pose==POSE_IDLE25)||\n"
    "    (a==POSE_IDLE15&&pose==POSE_IDLE3)||\n"
    "    (a==POSE_IDLE2&&pose==POSE_DASH)||\n"
    "    (a==POSE_IDLE25&&pose==POSE_IDLE3)||\n"
    "    (a==POSE_IDLE3&&pose==POSE_IDLE15)")
PIU12 = (
    "    (a==POSE_AGACH&&pose==POSE_IDLE3)||\n"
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
    "    (a==POSE_IDLE3&&pose==POSE_SOC015)")
NUS4 = (
    "    (a==POSE_AGACH15&&pose==POSE_AGACH25)||\n"
    "    (a==POSE_IDLE15&&pose==POSE_IDLE3)||\n"
    "    (a==POSE_IDLE3&&pose==POSE_CHUTE15)||\n"
    "    (a==POSE_IDLE3&&pose==POSE_SOC015)")
troca("/* 2.51.0 pode mostrar o intermediario morph nesta troca?",
      "/* 2.61.0 pares do Sombra onde a familia anterior\n"
      "   dura 1 tick mas a nova dura >=2 nos clips da\n"
      "   forma copiada (auditoria 2026-12-23): o morph\n"
      "   ocupa o 1o tick e a pose pura pousa no\n"
      "   seguinte. Ele nao tem clips proprios: vale o\n"
      "   base do clip da forma (chBaseClip), desenhado\n"
      "   como o copiado nas trevas, sem texto da copia.\n"
      "   Forma-Darkness: 10 pares bons proprios (snap\n"
      "   ESP2->SOCO da garra fora; IDLE3->CHUTE15/\n"
      "   SOC015 nao sao bloqueados-bons nele). Formas\n"
      "   Batuta/Mushi/Alex: os mesmos 12 deles; forma-\n"
      "   Piu: os 12 dele; forma-Nuscas: so os 4 ja\n"
      "   liberados (completar os 12 do Nuscas segue\n"
      "   rodada propria). So shadow: sem a flag,\n"
      "   ninguem muda (anteriores intactos); virada,\n"
      "   snap/alfa e quadro ativo seguem bloqueando\n"
      "   abaixo. Cache 80/16 MiB intacto: pior caso\n"
      "   instantaneo forma-Darkness x Mushi 70\n"
      "   entradas/13,84 MiB, 0 expulsos. */\n"
      "static int morphSombraPuraPousa(Fighter*f,int pose){\n"
      "  int a=f->poseAnt,base;\n"
      "  if(!f->shadow) return 0;\n"
      "  base=chBaseClip(f->ch);\n"
      "  if(base==0) return\n" + DARK10 + ";\n"
      "  if(base==2) return\n" + NUS4 + ";\n"
      "  if(base==3) return\n" + PIU12 + ";\n"
      "  return\n" + COMUM + ";\n"
      "}\n"
      "/* 2.51.0 pode mostrar o intermediario morph nesta troca?")
troca("     !morphPiuPuraPousa(f,pose)&&\n"
      "     !morphMushiPuraPousa(f,pose)) return 0;",
      "     !morphPiuPuraPousa(f,pose)&&\n"
      "     !morphMushiPuraPousa(f,pose)&&\n"
      "     !morphSombraPuraPousa(f,pose)) return 0;")

# 3) testes internos antigos: shadow na forma liberava
#    bloqueado; agora e justamente o Sombra que libera
for ch in (1, 2, 5, 3, 4):
    troca(f"    F[0].ch={ch}; F[0].shadow=1;\n"
          "    if(morphPode(&F[0],POSE_SOC015)) ok=0;",
          f"    F[0].ch={ch}; F[0].shadow=1; /* 2.61.0 Sombra libera */\n"
          "    if(!morphPode(&F[0],POSE_SOC015)) ok=0;")

# 4) teste interno 2.61.0 depois do bloco 2.60.0 do Mushi
ancora = ('    if(!ok){ printf("FALHA: 2.60.0 quadros Mushi\\n");\n'
          '      erros++; }\n  }\n')
assert s.count(ancora) == 1
bloco = ancora + (
    '  /* 2.61.0 quadros do Sombra: morph liberado so\n'
    '     shadow, nos pares auditados da forma copiada\n'
    '     (Darkness 10, Batuta/Mushi/Alex/Piu 12, Nuscas\n'
    '     4; formas novas pelo base do clip), snap/\n'
    '     virada/ativo e sem-shadow bloqueados */\n'
    '  { int ok=1; Fighter salva0=F[0];\n'
    '    if(strcmp(VERSAO,"2.61.0")) ok=0;\n'
    '    if(MORPH_MAX!=80||MORPH_BYTES_MAX!=16L*1024*1024) ok=0;\n'
    '    if(MORPH_PRE_N*2!=48||MORPH_PRE_N*2+12+12>MORPH_MAX) ok=0;\n'
    '    if(morphTotal>MORPH_MAX||morphBytes>MORPH_BYTES_MAX) ok=0;\n'
    '    memset(&F[0],0,sizeof F[0]); F[0].shadow=1;\n'
    '    F[0].poseTransT=0; F[0].viraT=99; F[0].act=ACT_NONE;\n'
    '    morphFamAntT[0]=0; /* familia anterior: 1 tick */\n'
    '    F[0].ch=0; F[0].poseAnt=POSE_IDLE3; /* forma-Darkness */\n'
    '    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0; /* fora dos 10 */\n'
    '    F[0].poseAnt=POSE_ESP2; /* snap garra: fora */\n'
    '    if(morphPode(&F[0],POSE_SOCO)) ok=0;\n'
    '    F[0].ch=1; F[0].poseAnt=POSE_IDLE3; /* forma-Batuta */\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_CHUTE15)) ok=0;\n'
    '    F[0].ch=2; /* forma-Nuscas: so 4 pares */\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    if(morphPode(&F[0],POSE_IDLE15)) ok=0; /* sem vaga */\n'
    '    F[0].ch=3; /* forma-Piu */\n'
    '    if(!morphPode(&F[0],POSE_PULAR15)) ok=0;\n'
    '    if(morphPode(&F[0],POSE_CHUTE15)) ok=0; /* ja elegivel */\n'
    '    F[0].ch=6; /* forma-Jao: base Alex */\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].ch=8; /* forma-Rafael: base Nuscas, so 4 */\n'
    '    if(morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0].ch=10; /* forma-PV: base Piu */\n'
    '    if(!morphPode(&F[0],POSE_PULAR15)) ok=0;\n'
    '    F[0].shadow=0; /* sem shadow: novo nao libera */\n'
    '    if(morphPode(&F[0],POSE_PULAR15)) ok=0;\n'
    '    F[0].ch=0; F[0].poseAnt=POSE_IDLE3; /* Darkness puro */\n'
    '    if(morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0].shadow=1; F[0].ch=1; F[0].poseAnt=POSE_IDLE3;\n'
    '    F[0].viraT=0; /* virada bloqueia */\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].viraT=99; F[0].act=ACT_PUNCH;\n'
    '    F[0].actT=golpeLutador(&F[0]).startup; /* ativo */\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0]=salva0;\n'
    '    printf("quadros Sombra 2.61.0: morph por forma "\n'
    '           "(Darkness 10, Nuscas 4, demais 12), cache "\n'
    '           "%d entradas teto %ld MiB, ok %d\\n",\n'
    '           MORPH_MAX,MORPH_BYTES_MAX/1048576,ok);\n'
    '    if(!ok){ printf("FALHA: 2.61.0 quadros Sombra\\n");\n'
    '      erros++; }\n  }\n')
s = s.replace(ancora, bloco, 1)
p.write_text(s)

# 5) README + port.json
readme = BASE / "README.md"
r = readme.read_text()
assert "(v2.60.0)" in r.splitlines()[0]
r = r.replace("(v2.60.0)", "(v2.61.0)", 1)
nota = ("> **v2.61.0 LOCAL (QUADROS DO SOMBRA, 2026-12-23, "
        "sem subir, não declara pronto):** o Sombra não tem clips "
        "próprios — luta `shadow` sobre o estilo copiado, desenhado "
        "como o copiado na versão das trevas, sem texto da cópia. "
        "Auditoria da união dos 6 conjuntos-base (303 clips, 7129 "
        "slots, distintos (soma) 2732, repetição consecutiva 5/5 nos "
        "fechamentos da forma-Darkness, 35 slots com variante sem "
        "arquivo): **morph liberado só pro Sombra nos pares auditados "
        "da forma** onde a família anterior dura 1 tick mas a nova "
        "dura ≥2 — forma-Darkness 10 pares bons próprios (snap "
        "`ESP2→SOCO` da garra fora), formas Batuta/Mushi/Alex/Piu 12, "
        "forma-Nuscas só os 4 já liberados (completar os 12 do Nuscas "
        "segue em rodada própria) e formas novas pelo base do clip "
        "(Jão/Jonathan/Gil/PV 12, Rafael 4) — elegíveis 1653→1726, "
        "bloqueadas prev<2 307→234, virada 30. Nenhum clip/slot foi "
        "tocado (são compartilhados; anteriores intactos, ticks/"
        "transformações idênticos nos 7129 slots) e nenhum slot foi "
        "religado: as variantes sem arquivo não têm variante distinta "
        "existente nas skins copiadas além da pose-base que o fallback "
        "já desenha. Cache da 2.58.0 (80 entradas, teto de 16 MiB) e "
        "pré-aquecimento intactos: pior caso instantâneo Sombra "
        "forma-Darkness × Mushi são 70 entradas e 13,84 MiB medidos "
        "pelas dimensões reais, 0 expulsos; no ciclo extremo de troca "
        "por todas as 11 formas o LRU expulsa (298, contra 196 já sem "
        "a whitelist) sem passar dos tetos. Intermediário derivado "
        "declarado, **não** desenho à mão nem igual ao vídeo. "
        "Teste `tools/testar_sombra_2.61.0_2026_12_23.py`.\n>\n")
linhas = r.splitlines(keepends=True)
r = linhas[0] + "\n" + nota + "".join(linhas[1:]).lstrip("\n")
readme.write_text(r)

port = BASE / "port.json"
dados = json.loads(port.read_text())
desc = dados["attr"]["desc"]
assert desc.startswith("v2.60.0")
dados["attr"]["desc"] = (
    "v2.61.0 LOCAL (sem subir): quadros do Sombra - morph liberado "
    "so pra ele (shadow) nos pares auditados da forma copiada "
    "(Darkness 10, Batuta/Mushi/Alex/Piu 12, Nuscas 4), nenhum "
    "clip tocado, cache morph 80 entradas com teto de 16 MiB "
    "intacto (pior instantaneo forma-Darkness x Mushi 70 "
    "entradas/13,84 MiB medidos), ticks/hitbox intactos. | "
    + desc)
port.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")

print("aplicado 2.61.0 Sombra")
