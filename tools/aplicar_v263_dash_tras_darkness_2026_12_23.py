#!/usr/bin/env python3
"""2.63.0 (local, sem subir): dash tras sem morph + Darkness puro sem pares.

Auditoria 2026-12-23 08:04: nos clips dos 6 principais, os unicos
pares bloqueados prev<2 com ocorrencia boa (familia anterior 1 tick,
nova >=2, pura pousa) e nenhuma ma fora das whitelists eram
IDLE2->DASH4 (dash tras; o dash frente IDLE2->DASH ja tinha morph)
em todos, SOC02->SOCO (snap startup->ativo, fora de proposito) e,
no Darkness puro, os 11 pares bons sem funcao PuraPousa nenhuma
(o Sombra forma-Darkness ja tinha 10 deles). Entra IDLE2->DASH4 nas
5 funcoes + 3 ramos do Sombra (12->13, Piu 12->13, forma-Darkness
10->11) e morphDarknessPuraPousa nova com os 11 (snap ESP2->SOCO
da garra fora). Nenhum clip tocado; cache 80/16 MiB intacto (pior
instantaneo simulado 74 entradas, 15,43 MiB, 0 expulsos).
"""
import shutil
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
for origem, bak in [("src/main.c", "tools/main-antes-v263-dash-tras-darkness-2026-12-23.c.bak"),
                    ("README.md", "tools/README-antes-v263-dash-tras-darkness-2026-12-23.md.bak"),
                    ("port.json", "tools/port-antes-v263-dash-tras-darkness-2026-12-23.json.bak")]:
    if not (BASE / bak).exists():
        shutil.copy(BASE / origem, BASE / bak)

s = (BASE / "src/main.c").read_text()
assert '#define VERSAO "2.62.0"' in s

# cabecalho
s = s.replace("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n",
"""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.63.0 DASH TRAS + PARES DO DARKNESS (local, sem
   subir, 2026-12-23): auditoria dos pares bloqueados
   prev<2 com ocorrencia boa e nenhuma ma fora das
   whitelists: so IDLE2->DASH4 (dash tras; o frente
   IDLE2->DASH ja tinha morph) nos 6 principais +
   formas do Sombra, e o Darkness puro sem funcao
   PuraPousa (11 pares bons; o Sombra forma-Darkness
   ja tinha 10). Entra DASH4 em todos (12->13 pares,
   forma-Darkness 10->11) e morphDarknessPuraPousa
   com os 11 (snap ESP2->SOCO da garra fora, igual
   SOC02->SOCO dos outros). Nenhum clip/slot tocado,
   ticks/hitbox/dano/resposta intactos; cache
   80/16 MiB intacto (pior instantaneo simulado
   Sombra forma-Rafael x Darkness 72
   entradas, 15,43 MiB, 0 expulsos). Derivado declarado, nao
   desenho a mao. Teste
   tools/testar_dash_tras_darkness_2.63.0.
""", 1)

# funcao nova do Darkness + par DASH4 nas existentes
dark_fn = """/* 2.63.0 pares do Darkness onde a familia anterior
   dura 1 tick mas a nova dura >=2 nos clips dele
   (auditoria 2026-12-23): o morph ocupa o 1o tick
   e a pose pura pousa no seguinte. Ele era o unico
   principal sem funcao PuraPousa (o Sombra forma-
   Darkness ja tinha 10 destes desde a 2.61.0);
   IDLE3->CHUTE15/SOC015 nao sao bloqueados-bons
   nele e o snap ESP2->SOCO da garra segue fora.
   So Darkness de verdade (ch==0, sem Sombra). */
static int morphDarknessPuraPousa(Fighter*f,int pose){
  int a=f->poseAnt;
  if(f->ch!=0||f->shadow) return 0;
  return (a==POSE_AGACH&&pose==POSE_IDLE3)||
    (a==POSE_AGACH15&&pose==POSE_AGACH)||
    (a==POSE_AGACH15&&pose==POSE_AGACH25)||
    (a==POSE_ANDAR25&&pose==POSE_ANDAR2)||
    (a==POSE_BLOQ15&&pose==POSE_BLOQ25)||
    (a==POSE_BLOQ15&&pose==POSE_IDLE25)||
    (a==POSE_IDLE15&&pose==POSE_IDLE3)||
    (a==POSE_IDLE2&&pose==POSE_DASH)||
    (a==POSE_IDLE2&&pose==POSE_DASH4)||
    (a==POSE_IDLE25&&pose==POSE_IDLE3)||
    (a==POSE_IDLE3&&pose==POSE_IDLE15);
}
"""
anchor = "/* 2.56.0 pares do Batuta"
assert anchor in s
s = s.replace(anchor, dark_fn + anchor, 1)
# IDLE2->DASH vira DASH+DASH4 em todas as whitelists (5 funcoes + 3 ramos)
n = s.count("(a==POSE_IDLE2&&pose==POSE_DASH)||")
assert n == 9, n  # 8 existentes + a nova do Darkness
s = s.replace("(a==POSE_IDLE2&&pose==POSE_DASH)||\n    (a==POSE_IDLE25&&pose==POSE_IDLE3)||",
              "(a==POSE_IDLE2&&pose==POSE_DASH)||\n    (a==POSE_IDLE2&&pose==POSE_DASH4)||\n    (a==POSE_IDLE25&&pose==POSE_IDLE3)||")
assert s.count("pose==POSE_DASH4)") == 9
# morphPode liga a funcao nova
s = s.replace("     !morphBatutaPuraPousa(f,pose)&&",
              "     !morphDarknessPuraPousa(f,pose)&&\n     !morphBatutaPuraPousa(f,pose)&&", 1)
# pinos de versao dos blocos internos + pin Darkness puro do bloco 2.61
s = s.replace('strcmp(VERSAO,"2.62.0")', 'strcmp(VERSAO,"2.63.0")')
s = s.replace("""    F[0].ch=0; F[0].poseAnt=POSE_IDLE3; /* Darkness puro */
    if(morphPode(&F[0],POSE_IDLE15)) ok=0;""",
"""    F[0].ch=0; F[0].poseAnt=POSE_IDLE3; /* Darkness puro: 2.63.0 libera */
    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;""", 1)
s = s.replace('#define VERSAO "2.62.0"', '#define VERSAO "2.63.0"', 1)

# bloco interno 2.63.0 apos o bloco 2.62.0
bloco = """  /* 2.63.0 dash tras + pares do Darkness: IDLE2->
     DASH4 libera nos 6 principais e nas formas do
     Sombra; Darkness puro ganha os 11 pares bons
     (snap da garra e SOC015 fora); virada/ativo e
     fora-da-lista seguem bloqueados; cache 80/16
     MiB comporta 48+13+13=74 */
  { int ok=1; Fighter salva0=F[0]; int chs[6]={0,1,2,3,4,5}; int ci;
    if(strcmp(VERSAO,"2.63.0")) ok=0;
    if(MORPH_MAX!=80||MORPH_BYTES_MAX!=16L*1024*1024) ok=0;
    if(MORPH_PRE_N*2!=48||MORPH_PRE_N*2+13+13>MORPH_MAX) ok=0;
    if(morphTotal>MORPH_MAX||morphBytes>MORPH_BYTES_MAX) ok=0;
    memset(&F[0],0,sizeof F[0]);
    F[0].poseTransT=0; F[0].viraT=99; F[0].act=ACT_NONE;
    morphFamAntT[0]=0; /* familia anterior: 1 tick */
    for(ci=0;ci<6;ci++){ F[0].ch=chs[ci]; F[0].shadow=0;
      F[0].poseAnt=POSE_IDLE2;
      if(!morphPode(&F[0],POSE_DASH4)) ok=0;
      if(!morphPode(&F[0],POSE_DASH)) ok=0; }
    F[0].ch=0; F[0].poseAnt=POSE_IDLE3; /* Darkness puro */
    if(!morphPode(&F[0],POSE_IDLE15)) ok=0;
    if(morphPode(&F[0],POSE_SOC015)) ok=0; /* fora dos 11 */
    F[0].poseAnt=POSE_ESP2; /* snap garra: fora */
    if(morphPode(&F[0],POSE_SOCO)) ok=0;
    F[0].poseAnt=POSE_IDLE25; /* fora da lista */
    if(morphPode(&F[0],POSE_IDLE2)) ok=0;
    F[0].shadow=1; /* forma-Darkness: 11 pares */
    F[0].poseAnt=POSE_IDLE2;
    if(!morphPode(&F[0],POSE_DASH4)) ok=0;
    F[0].ch=8; /* forma-Rafael: base Nuscas */
    if(!morphPode(&F[0],POSE_DASH4)) ok=0;
    F[0].ch=10; /* forma-PV: base Piu */
    if(!morphPode(&F[0],POSE_DASH4)) ok=0;
    F[0].shadow=0; F[0].ch=2; F[0].poseAnt=POSE_IDLE2;
    F[0].viraT=0; /* virada bloqueia */
    if(morphPode(&F[0],POSE_DASH4)) ok=0;
    F[0].viraT=99; F[0].act=ACT_PUNCH;
    F[0].actT=golpeLutador(&F[0]).startup; /* ativo */
    F[0].poseAnt=POSE_IDLE3;
    if(morphPode(&F[0],POSE_SOC015)) ok=0;
    F[0]=salva0;
    printf("dash tras/Darkness 2.63.0: morph DASH4 em "
           "todos, Darkness 11 pares, cache %d "
           "entradas teto %ld MiB, ok %d\\n",
           MORPH_MAX,MORPH_BYTES_MAX/1048576,ok);
    if(!ok){ printf("FALHA: 2.63.0 dash tras/Darkness\\n");
      erros++; }
  }
"""
anchor2 = "  /* 2.52.0 cards que giram"
assert anchor2 in s
s = s.replace(anchor2, bloco + anchor2, 1)
(BASE / "src/main.c").write_text(s)

r = (BASE / "README.md").read_text()
r = r.replace("(v2.62.0)", "(v2.63.0)", 1)
nota = """> **v2.63.0 LOCAL (DASH TRÁS + PARES DO DARKNESS, 2026-12-23, sem subir, não declara pronto):** auditoria dos pares morph bloqueados `prev<2` com ocorrência boa (família anterior de 1 tick, nova ≥2, pose pura pousa) e nenhuma má fora das whitelists: só `IDLE2→DASH4` (dash trás — o dash frente `IDLE2→DASH` já tinha morph) nos 6 principais e nas formas do Sombra, mais o Darkness puro, único principal sem função PuraPousa (11 pares bons; o Sombra forma-Darkness já tinha 10). Entra o DASH4 em todos (12→13 pares; forma-Darkness 10→11) e a `morphDarknessPuraPousa` com os 11 (snap `ESP2→SOCO` da garra fora, igual ao `SOC02→SOCO` dos outros). Nenhum clip/slot tocado (ticks/transformações idênticos, hitbox/dano/resposta ao botão intactos); cache 80 entradas/16 MiB intacto — pior caso instantâneo simulado pelas dimensões reais em todas as combinações puro/sombra × oponente: Sombra forma-Rafael × Darkness, 72 entradas e 15,43 MiB (máximo de entradas 74, forma-Rafael × Nuscas), 0 expulsos, pré-aquecimento residente. Intermediário derivado declarado, **não** desenho à mão nem igual ao vídeo. Teste `tools/testar_dash_tras_darkness_2.63.0_2026_12_23.py`.

"""
linhas = r.splitlines(keepends=True)
r = linhas[0] + "\n" + nota + "".join(linhas[1:]).lstrip("\n")
(BASE / "README.md").write_text(r)

import json
p = json.loads((BASE / "port.json").read_text())
p["attr"]["desc"] = ("v2.63.0 LOCAL (sem subir): dash tras com morph (IDLE2->DASH4) nos 6 "
  "principais e formas do Sombra (12->13 pares) + Darkness puro ganha os 11 pares bons "
  "(snap da garra fora), nenhum clip tocado, cache 80 entradas/16 MiB intacto (pior "
  "instantaneo forma-Rafael x Darkness 72 entradas/15,43 MiB, max 74 entradas medidos, 0 expulsos), "
  "ticks/hitbox intactos. | " + p["attr"]["desc"])
(BASE / "port.json").write_text(json.dumps(p, ensure_ascii=False, indent=2) + "\n")
print("aplicado 2.63.0")
