#!/usr/bin/env python3
"""2.55.0: pre-aquecimento morph cabe no LRU (R36S, local).

Auditoria 2026-12-22: MORPH_PRE tinha 42 pares x2 lados = 84
insercoes num LRU MORPH_MAX=64; andar (pares 0-7) e o comeco
do correr eram expulsos antes da luta e regeneravam morph na
1a ocorrencia em luta. Agora pre-aquece so idle+andar+correr
(24 pares x2 = 48 <= 64, com folga pros morphs de luta);
pulo/agachar/bloquear/taunt/vitoria geram na 1a ocorrencia e
ficam no LRU (como ja era fora dos ciclos). Sem mexer em
MORPH_MAX/bytes (aparelho nao medido), ticks/hitbox intactos.
Local, sem subir, nao declara pronto.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
p = BASE / "src/main.c"
s = p.read_text()

def troca(velho, novo, n=1):
    global s
    assert s.count(velho) >= n, velho[:80]
    s = s.replace(velho, novo, n)

troca('#define VERSAO "2.54.0"', '#define VERSAO "2.55.0"')
s = s.replace('"2.54.0"', '"2.55.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.54.0 CARD FRENTE SO PERSONAGEM",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.55.0 PRE-AQUECIMENTO MORPH CABE NO LRU (local, sem\n"
      "   subir, 2026-12-22 noite): MORPH_PRE tinha 42 pares x2\n"
      "   lados = 84 insercoes num LRU MORPH_MAX=64 -- andar e o\n"
      "   comeco do correr eram expulsos antes da luta e\n"
      "   regeneravam morph na 1a ocorrencia em luta (auditoria\n"
      "   triplo). Agora pre-aquece so idle+andar+correr (24\n"
      "   pares x2 = 48 <= 64, folga pros morphs de luta);\n"
      "   pulo/agachar/bloquear/taunt/vitoria geram na 1a\n"
      "   ocorrencia e ficam no LRU. MORPH_MAX/bytes intactos\n"
      "   (sem medir no aparelho nao sobe), ticks/hitbox\n"
      "   intactos. Teste interno 2.55.0 simula o LRU.\n"
      "   2.54.0 CARD FRENTE SO PERSONAGEM")
troca("/* 2.51.0 pre-aquece os intermediarios dos ciclos que\n"
      "   rodam o tempo todo (andar/correr/idle/pulo/agachar/\n"
      "   bloquear/taunt/vitoria) pros dois lutadores, 1 por\n"
      "   quadro da tela VS: na luta o morph dos ciclos ja esta\n"
      "   no cache e nao gera nada no meio do quadro. Fora dos\n"
      "   ciclos, a 1a ocorrencia gera uma vez e fica no LRU. */",
      "/* 2.55.0 pre-aquece SO idle+andar+correr pros dois\n"
      "   lutadores, 1 por quadro da tela VS (24 pares x2 = 48\n"
      "   insercoes <= MORPH_MAX=64: nada do pre-aquecimento e\n"
      "   expulso antes da luta; a 2.51.0 pre-aquecia 42 pares\n"
      "   x2 = 84 > 64 e expulsava andar/correr, que\n"
      "   regeneravam na 1a ocorrencia em luta). Pulo/agachar/\n"
      "   bloquear/taunt/vitoria: 1a ocorrencia gera uma vez e\n"
      "   fica no LRU, com folga de 16 vagas pros morphs de\n"
      "   luta sem expulsar os ciclos. */")
# corta os pares fora de idle/andar/correr (pulo em diante)
ini = s.index("  {POSE_PULAR_B,POSE_PULAR}")
fim = s.index("};", ini)
s = s[:ini].rstrip().rstrip(",") + "};\n" + s[fim + 3:]
# teste interno 2.55.0 logo depois do bloco 2.51.0
troca('    if(!ok){ printf("FALHA: 2.51.0 morph/fichas\\n"); erros++; }\n  }',
      '    if(!ok){ printf("FALHA: 2.51.0 morph/fichas\\n"); erros++; }\n  }\n'
      '  /* 2.55.0 pre-aquecimento cabe no LRU: 24 pares x2 lados\n'
      '     = 48 <= MORPH_MAX, nenhum par fora de\n'
      '     idle/andar/correr, simulacao LRU sem expulsao dos\n'
      '     ciclos (antes 42x2=84 expulsava andar/correr) */\n'
      '  { int ok=1,i,lado,uso[128],nUso=0,expulsos=0;\n'
      '    if(MORPH_PRE_N!=24||MORPH_PRE_N*2>MORPH_MAX) ok=0;\n'
      '    for(i=0;i<MORPH_PRE_N;i++){\n'
      '      int a=MORPH_PRE[i][0],b=MORPH_PRE[i][1];\n'
      '      int famA=(a==POSE_ANDAR_B||a==POSE_ANDAR15_B||\n'
      '        a==POSE_ANDAR2_B||a==POSE_ANDAR25_B||\n'
      '        a==POSE_ANDAR3_B||a==POSE_CORRER_B||\n'
      '        a==POSE_CORRER15_B||a==POSE_CORRER2_B||\n'
      '        a==POSE_CORRER25_B||a==POSE_CORRER3_B||\n'
      '        a==POSE_IDLE_B||a==POSE_IDLE15_B||\n'
      '        a==POSE_IDLE2_B||a==POSE_IDLE25_B||\n'
      '        a==POSE_IDLE3_B);\n'
      '      if(!famA||b<0||b>=NPOSE) ok=0; }\n'
      '    /* LRU vazio, lados distintos: insere os 48 na ordem\n'
      '       do pre-aquecimento e confere que os 48 seguem\n'
      '       residentes (nenhum expulso) */\n'
      '    for(i=0;i<MORPH_PRE_N*2;i++){\n'
      '      lado=i%2;\n'
      '      if(nUso>=MORPH_MAX) expulsos++;\n'
      '      else uso[nUso++]=lado*1000+i/2; }\n'
      '    if(expulsos!=0||nUso!=48) ok=0;\n'
      '    if(strcmp(VERSAO,"2.55.0")) ok=0;\n'
      '    printf("morph pre-aquecimento 2.55.0: %d pares x2=%d "\n'
      '           "<= LRU %d, expulsos %d, ok %d\\n",\n'
      '           MORPH_PRE_N,MORPH_PRE_N*2,MORPH_MAX,expulsos,ok);\n'
      '    if(!ok){ printf("FALHA: 2.55.0 morph pre-aquecimento\\n");\n'
      '      erros++; }\n'
      '  }')
p.write_text(s)
print("main.c 2.55.0 aplicado")

r = (BASE / "README.md").read_text()
import re as _re
r = _re.sub(r"\(v2\.\d+\.0\)", "(v2.55.0)", r, count=1)
nota = ("> **v2.55.0 LOCAL (PRÉ-AQUECIMENTO MORPH CABE NO LRU, "
        "2026-12-22 noite, sem subir):** o pré-aquecimento da tela VS "
        "tinha 42 pares ×2 lados = 84 inserções num cache LRU de 64 — "
        "andar e o começo do correr eram expulsos antes da luta e "
        "regeneravam no meio dela. Agora pré-aquece só **idle+andar+"
        "correr** (24 pares ×2 = 48 ≤ 64, com folga); pulo/agachar/"
        "bloquear/taunt/vitória geram na 1ª ocorrência e ficam no "
        "cache. `MORPH_MAX`/bytes intactos (sem medir no aparelho não "
        "sobe), ticks/hitbox intactos. Teste interno 2.55.0 simula o "
        "LRU. Não prova aparelho/CI nem igual ao vídeo.\n>\n")
if "v2.55.0 LOCAL" not in r:
    linhas = r.splitlines(keepends=True)
    r = linhas[0] + "\n" + nota + "".join(linhas[1:]).lstrip("\n")
    (BASE / "README.md").write_text(r)
print("README 2.55.0 aplicado")

pj = BASE / "port.json"
t = pj.read_text()
desc = ("v2.55.0 LOCAL (sem subir): pre-aquecimento morph so "
        "idle+andar+correr (48 <= LRU 64, nao expulsa andar/correr). | ")
if "v2.55.0 LOCAL" not in t:
    t = t.replace('"desc": "', '"desc": "' + desc, 1)
    pj.write_text(t)
print("port.json 2.55.0 aplicado")
