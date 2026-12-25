#!/usr/bin/env python3
"""2.62.0: completa os pares morph do Nuscas (R36S, local).

Rodada propria registrada desde a 2.57.0: o Nuscas tinha
so 4 dos 12 pares bons liberados porque o LRU era
MORPH_MAX=64 (pre-aquecimento 48 + 12 do Batuta + 4 = 64).
A 2.58.0 subiu o cache pra 80 entradas com teto de 16 MiB,
entao os 8 pares restantes cabem sem tocar no cache.

Medido antes de aplicar (clips do Nuscas, 51 clips/1212
slots): elegivel 299 -> 307, bloqueado prev<2 46 -> 38,
virada 5, pura-nunca 21, repeticao 0, sem arquivo 7.
Os 8 pares novos sao os mesmos do Batuta/Alex/Mushi, cada
um com ocorrencia boa (familia anterior 1 tick, nova >=2,
pose pura pousa) e nenhuma ocorrencia ma (prev<2 com nova
de 1 tick) nos clips dele. Vale pro Nuscas de verdade
(ch==2, sem shadow) e, pela mesma lacuna, pro Sombra
forma-Nuscas/forma-Rafael (base==2, que na 2.61.0 herdou
so os 4): o ramo base==2 sai e cai no ramo comum de 12.
Uniao das formas do Sombra: elegivel 1726 -> 1734,
bloqueado prev<2 234 -> 226.

Cache intacto (80/16 MiB, pre-aquecimento 24x2): pior caso
instantaneo medido pelas dimensoes reais em todas as
combinacoes puro/sombra x oponente = Sombra forma-Rafael
x Nuscas, 72 entradas/15509340 bytes (14,79 MiB), 0
expulsos, pre-aquecimento residente; Nuscas x Batuta
72/13842132 (13,20 MiB). Nenhum clip/slot tocado:
ticks/transformacoes identicos, hitbox/dano/resposta ao
botao intactos. Intermediario derivado declarado, nao
desenho a mao, nao igual ao video, nao pronto.
Progresso: esta em 50%, faltam 50%.
Backup: tools/*-antes-v262-pares-nuscas-2026-12-23.*.bak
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
troca('#define VERSAO "2.61.0"', '#define VERSAO "2.62.0"')
s = s.replace('"2.61.0"', '"2.62.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.61.0 QUADROS DO SOMBRA",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.62.0 PARES DO NUSCAS COMPLETOS (local, sem\n"
      "   subir, 2026-12-23): morph do Nuscas de 4 pra 12\n"
      "   pares auditados (os mesmos do Batuta/Alex/Mushi;\n"
      "   a lacuna era o LRU de 64 da 2.57.0, o cache de\n"
      "   80/16 MiB da 2.58.0 comporta). Vale tambem pro\n"
      "   Sombra forma-Nuscas/forma-Rafael (base 2 cai no\n"
      "   ramo comum de 12). Clips dele: elegivel 299->307,\n"
      "   bloqueado prev<2 46->38, virada 5, pura-nunca 21.\n"
      "   Nenhum clip/slot tocado, ticks/hitbox/dano\n"
      "   intactos; pior instantaneo medido Sombra forma-\n"
      "   Rafael x Nuscas 72 entradas/14,79 MiB, 0 expulsos.\n"
      "   Derivado declarado, nao desenho a mao. Teste\n"
      "   tools/testar_pares_nuscas_2.62.0.\n"
      "   2.61.0 QUADROS DO SOMBRA")

# 2) whitelist do Nuscas: 4 -> 12 pares
troca("""/* 2.57.0 pares do Nuscas onde a familia anterior dura
   1 tick mas a nova dura >=2 nos clips dele (auditoria
   2026-12-23): o morph ocupa o 1o tick e a pose pura
   pousa no seguinte. Eram 12 pares bons (os mesmos do
   Batuta), mas o LRU medido so tem 4 vagas livres
   (pre-aquecimento 48 + 12 do Batuta + 4 = 64 =
   MORPH_MAX numa luta Batuta x Nuscas): entraram os
   de 2 ocorrencias boas e os de soco/chute. So Nuscas
   de verdade (ch==2, sem Sombra); virada, snap/alfa e
   quadro ativo seguem bloqueando abaixo. */
static int morphNuscasPuraPousa(Fighter*f,int pose){
  int a=f->poseAnt;
  if(f->ch!=2||f->shadow) return 0;
  return (a==POSE_AGACH15&&pose==POSE_AGACH25)||
    (a==POSE_IDLE15&&pose==POSE_IDLE3)||
    (a==POSE_IDLE3&&pose==POSE_CHUTE15)||
    (a==POSE_IDLE3&&pose==POSE_SOC015);
}""",
      """/* 2.62.0 pares do Nuscas onde a familia anterior dura
   1 tick mas a nova dura >=2 nos clips dele (auditoria
   2026-12-23): o morph ocupa o 1o tick e a pose pura
   pousa no seguinte. A 2.57.0 liberou so 4 dos 12 pares
   bons (LRU de 64: 48 do pre-aquecimento + 12 do Batuta
   + 4); com o cache de 80 entradas/16 MiB da 2.58.0 os
   8 restantes cabem (pior instantaneo 72 entradas,
   14,79 MiB, 0 expulsos) e entram agora: sao os mesmos
   12 do Batuta/Alex/Mushi, cada um com ocorrencia boa
   e nenhuma ma nos clips dele. So Nuscas de verdade
   (ch==2, sem Sombra); virada, snap/alfa e quadro
   ativo seguem bloqueando abaixo. */
static int morphNuscasPuraPousa(Fighter*f,int pose){
  int a=f->poseAnt;
  if(f->ch!=2||f->shadow) return 0;
  return (a==POSE_AGACH&&pose==POSE_IDLE3)||
    (a==POSE_AGACH15&&pose==POSE_AGACH)||
    (a==POSE_AGACH15&&pose==POSE_AGACH25)||
    (a==POSE_ANDAR25&&pose==POSE_ANDAR2)||
    (a==POSE_BLOQ15&&pose==POSE_BLOQ25)||
    (a==POSE_BLOQ15&&pose==POSE_IDLE25)||
    (a==POSE_IDLE15&&pose==POSE_IDLE3)||
    (a==POSE_IDLE2&&pose==POSE_DASH)||
    (a==POSE_IDLE25&&pose==POSE_IDLE3)||
    (a==POSE_IDLE3&&pose==POSE_CHUTE15)||
    (a==POSE_IDLE3&&pose==POSE_IDLE15)||
    (a==POSE_IDLE3&&pose==POSE_SOC015);
}""")

# 3) Sombra forma-Nuscas/Rafael: ramo base==2 (4 pares) sai,
#    cai no ramo comum de 12
troca("""   Piu: os 12 dele; forma-Nuscas: so os 4 ja
   liberados (completar os 12 do Nuscas segue
   rodada propria). So shadow: sem a flag,""",
      """   Piu: os 12 dele; forma-Nuscas/Rafael: os 12
   do ramo comum desde a 2.62.0 (eram so 4).
   So shadow: sem a flag,""")
troca("""  if(base==2) return
    (a==POSE_AGACH15&&pose==POSE_AGACH25)||
    (a==POSE_IDLE15&&pose==POSE_IDLE3)||
    (a==POSE_IDLE3&&pose==POSE_CHUTE15)||
    (a==POSE_IDLE3&&pose==POSE_SOC015);
""", "")

# 4) testes internos antigos que pinavam a lacuna
troca("""    F[0].poseAnt=POSE_IDLE3; /* par bom sem vaga: bloqueia */
    if(morphPode(&F[0],POSE_IDLE15)) ok=0;""",
      """    F[0].poseAnt=POSE_IDLE3; /* 2.62.0: par completo libera */
    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;""")
troca('    printf("quadros Nuscas 2.57.0: morph 4 pares, "',
      '    printf("quadros Nuscas 2.57.0: morph 12 pares (2.62.0), "')
troca("""    F[0].ch=2; /* forma-Nuscas: so 4 pares */
    if(!morphPode(&F[0],POSE_SOC015)) ok=0;
    if(morphPode(&F[0],POSE_IDLE15)) ok=0; /* sem vaga */""",
      """    F[0].ch=2; /* forma-Nuscas: 12 pares desde a 2.62.0 */
    if(!morphPode(&F[0],POSE_SOC015)) ok=0;
    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;""")
troca("""    F[0].ch=8; /* forma-Rafael: base Nuscas, so 4 */
    if(morphPode(&F[0],POSE_IDLE15)) ok=0;""",
      """    F[0].ch=8; /* forma-Rafael: base Nuscas, 12 pares */
    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;""")
troca('           "(Darkness 10, Nuscas 4, demais 12), cache "',
      '           "(Darkness 10, demais 12), cache "')

# 5) teste interno 2.62.0 depois do bloco 2.61.0 do Sombra
ancora = ('    if(!ok){ printf("FALHA: 2.61.0 quadros Sombra\\n");\n'
          '      erros++; }\n  }\n')
assert s.count(ancora) == 1
bloco = ancora + (
    '  /* 2.62.0 pares do Nuscas completos: 12 pares pro\n'
    '     Nuscas de verdade e pro Sombra forma-Nuscas/\n'
    '     Rafael, fora da lista/virada/ativo bloqueados,\n'
    '     cache 80/16 MiB comporta 48+12+12=72 */\n'
    '  { int ok=1; Fighter salva0=F[0];\n'
    '    if(strcmp(VERSAO,"2.62.0")) ok=0;\n'
    '    if(MORPH_MAX!=80||MORPH_BYTES_MAX!=16L*1024*1024) ok=0;\n'
    '    if(MORPH_PRE_N*2!=48||MORPH_PRE_N*2+12+12>MORPH_MAX) ok=0;\n'
    '    if(morphTotal>MORPH_MAX||morphBytes>MORPH_BYTES_MAX) ok=0;\n'
    '    memset(&F[0],0,sizeof F[0]); F[0].ch=2; F[0].shadow=0;\n'
    '    F[0].poseTransT=0; F[0].viraT=99; F[0].act=ACT_NONE;\n'
    '    morphFamAntT[0]=0; /* familia anterior: 1 tick */\n'
    '    F[0].poseAnt=POSE_AGACH;\n'
    '    if(!morphPode(&F[0],POSE_IDLE3)) ok=0;\n'
    '    F[0].poseAnt=POSE_AGACH15;\n'
    '    if(!morphPode(&F[0],POSE_AGACH)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_AGACH25)) ok=0;\n'
    '    F[0].poseAnt=POSE_ANDAR25;\n'
    '    if(!morphPode(&F[0],POSE_ANDAR2)) ok=0;\n'
    '    F[0].poseAnt=POSE_BLOQ15;\n'
    '    if(!morphPode(&F[0],POSE_BLOQ25)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_IDLE25)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE15;\n'
    '    if(!morphPode(&F[0],POSE_IDLE3)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE2;\n'
    '    if(!morphPode(&F[0],POSE_DASH)) ok=0;\n'
    '    F[0].poseAnt=POSE_IDLE25;\n'
    '    if(!morphPode(&F[0],POSE_IDLE3)) ok=0;\n'
    '    if(morphPode(&F[0],POSE_IDLE2)) ok=0; /* fora da lista */\n'
    '    F[0].poseAnt=POSE_IDLE3;\n'
    '    if(!morphPode(&F[0],POSE_CHUTE15)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    if(!morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].viraT=0; /* virada bloqueia */\n'
    '    if(morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0].viraT=99; F[0].act=ACT_PUNCH;\n'
    '    F[0].actT=golpeLutador(&F[0]).startup; /* ativo */\n'
    '    if(morphPode(&F[0],POSE_SOC015)) ok=0;\n'
    '    F[0].act=ACT_NONE; F[0].shadow=1; /* forma-Nuscas */\n'
    '    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0].ch=8; /* forma-Rafael: base Nuscas */\n'
    '    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0].shadow=0; /* Rafael puro: sem whitelist */\n'
    '    if(morphPode(&F[0],POSE_IDLE15)) ok=0;\n'
    '    F[0]=salva0;\n'
    '    printf("pares Nuscas 2.62.0: morph 12 pares, cache "\n'
    '           "%d entradas teto %ld MiB, ok %d\\n",\n'
    '           MORPH_MAX,MORPH_BYTES_MAX/1048576,ok);\n'
    '    if(!ok){ printf("FALHA: 2.62.0 pares Nuscas\\n");\n'
    '      erros++; }\n  }\n')
s = s.replace(ancora, bloco, 1)
p.write_text(s)

# 6) README + port.json
readme = BASE / "README.md"
r = readme.read_text()
assert "(v2.61.0)" in r.splitlines()[0]
r = r.replace("(v2.61.0)", "(v2.62.0)", 1)
nota = ("> **v2.62.0 LOCAL (PARES DO NUSCAS COMPLETOS, 2026-12-23, "
        "sem subir, não declara pronto):** fecha a lacuna registrada "
        "desde a 2.57.0 — o Nuscas tinha só 4 dos 12 pares morph "
        "bons liberados porque o LRU era de 64 entradas "
        "(pré-aquecimento 48 + 12 do Batuta + 4); com o cache de 80 "
        "entradas e teto de 16 MiB da 2.58.0, os 8 pares restantes "
        "entram (são os mesmos 12 do Batuta/Alex/Mushi, cada um com "
        "ocorrência boa — família anterior de 1 tick, nova ≥2, pose "
        "pura pousa — e nenhuma ocorrência má nos clips dele). Vale "
        "pro Nuscas de verdade e pro Sombra forma-Nuscas/"
        "forma-Rafael, que na 2.61.0 herdou só os 4. Nos clips dele "
        "(51 clips, 1212 slots): elegíveis 299→307, bloqueadas "
        "prev<2 46→38, virada 5, pura-nunca 21; na união das formas "
        "do Sombra, elegíveis 1726→1734 e bloqueadas 234→226. "
        "Nenhum clip/slot foi tocado (ticks/transformações "
        "idênticos, hitbox/dano/resposta ao botão intactos) e o "
        "cache não mudou: pior caso instantâneo medido pelas "
        "dimensões reais em todas as combinações puro/sombra × "
        "oponente é Sombra forma-Rafael × Nuscas, 72 entradas e "
        "14,79 MiB, 0 expulsos, pré-aquecimento residente. "
        "Intermediário derivado declarado, **não** desenho à mão "
        "nem igual ao vídeo. "
        "Teste `tools/testar_pares_nuscas_2.62.0_2026_12_23.py`.\n>\n")
linhas = r.splitlines(keepends=True)
r = linhas[0] + "\n" + nota + "".join(linhas[1:]).lstrip("\n")
readme.write_text(r)

port = BASE / "port.json"
dados = json.loads(port.read_text())
desc = dados["attr"]["desc"]
assert desc.startswith("v2.61.0")
dados["attr"]["desc"] = (
    "v2.62.0 LOCAL (sem subir): pares morph do Nuscas completos "
    "4->12 (mesmos do Batuta/Alex/Mushi; lacuna era o LRU de 64 "
    "da 2.57.0), tambem pro Sombra forma-Nuscas/Rafael, nenhum "
    "clip tocado, cache 80 entradas/16 MiB intacto (pior "
    "instantaneo forma-Rafael x Nuscas 72 entradas/14,79 MiB "
    "medidos, 0 expulsos), ticks/hitbox intactos. | " + desc)
port.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")

print("aplicado 2.62.0 pares do Nuscas")
