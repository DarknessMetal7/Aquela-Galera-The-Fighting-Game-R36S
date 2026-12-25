#!/usr/bin/env python3
"""2.64.0: variantes dash/virar com arquivo pra todos (R36S, local).

66 PNGs novos (tools/gerar_variantes_dash_virar_v264): dash_b,
dash2_b, dash4_b, dash3_c, virar_b, virar2_b pros 11 sem arquivo
(173->179 poses; Darkness segue 186). Eram os slots que caiam na
pose-base e repetiam a silhueta vizinha no dash frente/tras,
freio e virar (7 slots/principal). Nenhum clip tocado: ticks/
transformacoes/hitbox/dano/resposta intactos, so o arquivo que
o slot ja pedia passou a existir.

Cache de sprites (a rodada que a auditoria das 08:04 pediu
antes de gerar variante): TEX_MAX 360->366 medido nos PNGs
reais (tools/medir_cache.py atualizado): pior par em contagem
Darkness 186 + outro 179 = 365 <= 366 (1 de folga); pior par em
bytes Jonathan x Mushi 358 texturas/181,38 MiB RGBA (antes
175,06 MiB); Darkness x Mushi 365/178,10 MiB. poseSemArquivo
perde as 6 geradas (sobram as 7 so-Darkness: esquiva2_c,
correr_c, esquiva_c, dash4_c, cair15_c, cair25_c, cair_c), o
preload da tela VS passa a carregar as variantes e o par
residente continua cabendo sem expulsar pelo LRU.
Derivado declarado, nao desenho a mao, nao igual ao video.
Backups: tools/*-antes-v264-*.
"""
import json, re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
p = BASE / "src/main.c"
s = p.read_text()

def troca(velho, novo, n=1):
    global s
    assert s.count(velho) >= n, velho[:100]
    s = s.replace(velho, novo, n)

# 1) versao + cabecalho
troca('#define VERSAO "2.63.0"', '#define VERSAO "2.64.0"')
s = s.replace('"2.63.0"', '"2.64.0"')  # pinos dos testes internos
troca("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.63.0 DASH TRAS + PARES DO DARKNESS (local, sem",
      "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
      "   2.64.0 VARIANTES DASH/VIRAR PRA TODOS (local,\n"
      "   sem subir, 2026-12-23): as 6 variantes que os\n"
      "   clips dos principais/genericos pediam sem\n"
      "   arquivo (dash_b, dash2_b, dash4_b, dash3_c,\n"
      "   virar_b, virar2_b) ganham PNG derivado pros 11\n"
      "   (173->179 poses; Darkness 186): o slot do meio\n"
      "   do dash frente/tras, freio e virar nao cai\n"
      "   mais na pose-base repetindo a silhueta vizinha\n"
      "   (7 slots/principal). Nenhum clip tocado,\n"
      "   ticks/hitbox/dano/resposta intactos. Cache\n"
      "   TEX_MAX 360->366 medido: pior par 186+179=365,\n"
      "   pior bytes 181,38 MiB RGBA; poseSemArquivo\n"
      "   perde as 6 (sobram as 7 so-Darkness) e o\n"
      "   preload carrega as variantes. Derivado\n"
      "   declarado, nao desenho a mao. Teste\n"
      "   tools/testar_variantes_dash_virar_2.64.0.\n"
      "   2.63.0 DASH TRAS + PARES DO DARKNESS (local, sem")

# 2) teto do cache + pinos internos
troca("#define TEX_MAX 360", "#define TEX_MAX 366")
s = s.replace("TEX_MAX!=360", "TEX_MAX!=366")
s = s.replace("NPOSE+174!=360", "NPOSE+180!=366")
s = s.replace("NPOSE+174!=TEX_MAX", "NPOSE+180!=TEX_MAX")
# testes que enchem o cache na mao
troca("for(c2=0;c2<2;c2++) for(p2=0;p2<(c2?174:NPOSE);p2++){",
      "for(c2=0;c2<2;c2++) for(p2=0;p2<(c2?180:NPOSE);p2++){")
troca("if(texTotal!=360||texTotal!=TEX_MAX) ok=0; /* 186+174 */",
      "if(texTotal!=366||texTotal!=TEX_MAX) ok=0; /* 186+180 */")
troca("      for(p2=0;p2<173;p2++) for(c2=4;c2<6;c2++){\n"
      "        texCache[c2][p2]=(SDL_Texture*)malloc(1);\n"
      "        texUso[c2][p2]=++texRelogio; texTotal++; }\n"
      "      texCache[0][0]=(SDL_Texture*)malloc(1);\n"
      "      texUso[0][0]=++texRelogio; texTotal++;\n"
      "      for(p2=173;p2<NPOSE;p2++){ /* extras do Darkness completa */",
      "      for(p2=0;p2<179;p2++) for(c2=4;c2<6;c2++){\n"
      "        texCache[c2][p2]=(SDL_Texture*)malloc(1);\n"
      "        texUso[c2][p2]=++texRelogio; texTotal++; }\n"
      "      for(p2=179;p2<NPOSE;p2++){ /* extras do Darkness completa */")
troca("      if(texTotal!=360||texTotal!=TEX_MAX) ok=0; /* 173+173+14 */",
      "      if(texTotal!=365||texTotal!=TEX_MAX-1) ok=0; /* 179+179+7 */")
troca("        for(p2=0;p2<173;p2++) for(c2=4;c2<6;c2++){\n"
      "          if(!texCache[c2][p2]) perdas++; /* recarregaria PNG */\n"
      "          else texUso[c2][p2]=++texRelogio; }\n"
      "        if(!texCache[0][0]) perdas++;\n"
      "        else texUso[0][0]=++texRelogio;\n"
      "        for(p2=173;p2<NPOSE;p2++){",
      "        for(p2=0;p2<179;p2++) for(c2=4;c2<6;c2++){\n"
      "          if(!texCache[c2][p2]) perdas++; /* recarregaria PNG */\n"
      "          else texUso[c2][p2]=++texRelogio; }\n"
      "        for(p2=179;p2<NPOSE;p2++){")
# o bloco acima agora enche 365 (179+179+7); a 366a entra antes
# do texAbreEspaco pra provar a expulsao da menos usada
troca("      if(perdas||texTotal!=TEX_MAX||texDescartes!=desc0) ok=0;\n"
      "      texAbreEspaco(); /* 117a: sai a menos usada (Mushi/0) */",
      "      if(perdas||texTotal!=TEX_MAX-1||texDescartes!=desc0) ok=0;\n"
      "      texCache[0][0]=(SDL_Texture*)malloc(1); /* 366a: teto */\n"
      "      texUso[0][0]=++texRelogio; texTotal++;\n"
      "      if(texTotal!=TEX_MAX) ok=0;\n"
      "      texAbreEspaco(); /* cheia: sai a menos usada (Mushi/0) */")

# 3) poseSemArquivo: saem as 6 geradas, sobram as 7 so-Darkness
troca("""/* 2026-12-22 comprovacao R36S: as 13 variantes _b/_c que so
   existem no disco do Darkness (186 poses; os outros 173).
   Preload nao carrega pose sem arquivo: virava copia da
   pose-base no cache e o par 186+186=372 passava do teto
   360, expulsando pelo LRU pose ja carregada pra recarregar
   PNG no meio da luta. Com o pulo: pior par 186+173=359. */
static int poseSemArquivo(int ch,int pose){
  if(ch==0) return 0;
  switch(pose){
    case POSE_ESQUIVA2_C: case POSE_DASH_B: case POSE_DASH2_B:
    case POSE_DASH4_B: case POSE_DASH3_C: case POSE_VIRAR_B:
    case POSE_VIRAR2_B: case POSE_CORRER_C: case POSE_ESQUIVA_C:
    case POSE_DASH4_C: case POSE_CAIR15_C: case POSE_CAIR25_C:
    case POSE_CAIR_C: return 1;
    default: return 0; } }""",
"""/* 2026-12-22 comprovacao R36S: variantes _b/_c que so
   existem no disco do Darkness. Preload nao carrega pose
   sem arquivo: virava copia da pose-base no cache e o par
   passava do teto, expulsando pelo LRU pose ja carregada
   pra recarregar PNG no meio da luta. 2.64.0: dash_b,
   dash2_b, dash4_b, dash3_c, virar_b e virar2_b ganharam
   arquivo pros 11 (173->179 poses, teto 360->366 medido,
   pior par 186+179=365); sobram sem arquivo as 7 que so
   os clips _DARK pedem (esquiva/cair/correr _c). */
static int poseSemArquivo(int ch,int pose){
  if(ch==0) return 0;
  switch(pose){
    case POSE_ESQUIVA2_C: case POSE_CORRER_C:
    case POSE_ESQUIVA_C: case POSE_DASH4_C:
    case POSE_CAIR15_C: case POSE_CAIR25_C:
    case POSE_CAIR_C: return 1;
    default: return 0; } }""")

# 4) comentarios/contagens do preload e da simulacao
troca("   decode+upload. So no jogo de verdade (preloadLiberado, ligado\n"
      "   no main apos o renderer): autoteste nao envenena o cache\n"
      "   negativo com baseDir de teste. Cache teto 360 comporta o par\n"
      "   (pior dupla 359); pose ja residente custa so o acerto. */",
      "   decode+upload. So no jogo de verdade (preloadLiberado, ligado\n"
      "   no main apos o renderer): autoteste nao envenena o cache\n"
      "   negativo com baseDir de teste. Cache teto 366 comporta o par\n"
      "   (pior dupla 365); pose ja residente custa so o acerto. */")
troca("""      /* 2026-12-22 comprovacao R36S: so o Darkness tem as 186
         poses no disco; os outros 11 (Sombra inclusa) tem 173
         -- faltam 13 variantes _b/_c (virar_b, dash_b, cair_c
         e afins) que os clips de TODOS referenciam. Cair pro""",
"""      /* 2026-12-22 comprovacao R36S: so o Darkness tem as 186
         poses no disco; os outros 11 (Sombra inclusa) tinham
         173 -- faltavam 13 variantes _b/_c. A 2.64.0 gerou as
         6 que os clips de todos pedem (dash/virar); sobram 7
         so dos clips _DARK (cair_c e afins). Cair pro""")
troca("""  /* deixa a pior dupla residente: Darkness+Mushi, so poses
     com arquivo (186+173=359) */""",
"""  /* deixa a pior dupla residente: Darkness+Mushi, so poses
     com arquivo (186+179=365) */""")
troca('"reacesso luta Darkness x Mushi pior dupla residente "\n'
      '         "(200 voltas x 359 poses): "',
      '"reacesso luta Darkness x Mushi pior dupla residente "\n'
      '         "(200 voltas x 365 poses): "')
troca("""     Darkness+Mushi (186+173=359 <= teto 360, ~175 MB RGBA
     medidos em tools/medir_cache.py); reacessar Mushi+Alex
     inteiros (186+186=372) passava do teto e media thrash
     do LRU, nao a luta residente. */""",
"""     Darkness+Mushi (186+179=365 <= teto 366, ~178 MB RGBA
     medidos em tools/medir_cache.py); reacessar Mushi+Alex
     inteiros (179+179=358) cabe; o que passava do teto era
     186+186 com copia de pose-base, que o poseSemArquivo
     evita. */""")
troca("""    { /* 2.45.0 cursor do preload: alterna o par, cobre as
         poses com arquivo (Darkness 186, os outros 173 --
         2026-12-22: sem carregar as 13 variantes que so o
         Darkness tem no disco, par 359 <= teto 360) */""",
"""    { /* 2.45.0 cursor do preload: alterna o par, cobre as
         poses com arquivo (Darkness 186, os outros 179 --
         2.64.0: sem carregar as 7 variantes so-Darkness,
         par 365 <= teto 366) */""")
troca("      if(conta[0]!=186||conta[1]!=173||ultima!=NPOSE-1) ok=0;",
      "      if(conta[0]!=186||conta[1]!=179||ultima!=NPOSE-1) ok=0;")
troca("      if(conta[0]!=173) ok=0; /* espelho nao duplica */ }",
      "      if(conta[0]!=179) ok=0; /* espelho nao duplica */ }")

# 5) bloco interno novo (antes dos cards 2.52.0, como os anteriores)
troca("  /* 2.52.0 cards que giram: frente -> verso -> frente,",
"""  /* 2.64.0 variantes dash/virar com arquivo pra todos:
     poseSemArquivo so pula as 7 so-Darkness; as 6 geradas
     (dash_b/dash2_b/dash4_b/dash3_c/virar_b/virar2_b) nao
     sao puladas pra nenhum ch e o par residente cabe no
     teto 366 (186+179=365) */
  { int ok=1,c; static const int GERADAS[6]={POSE_DASH_B,
      POSE_DASH2_B,POSE_DASH4_B,POSE_DASH3_C,POSE_VIRAR_B,
      POSE_VIRAR2_B};
    static const int SO_DARK[7]={POSE_ESQUIVA2_C,POSE_CORRER_C,
      POSE_ESQUIVA_C,POSE_DASH4_C,POSE_CAIR15_C,POSE_CAIR25_C,
      POSE_CAIR_C};
    int gi,si,conta[2]={0,0},ch,pose;
    if(strcmp(VERSAO,"2.64.0")) ok=0;
    if(TEX_MAX!=366||186+179>TEX_MAX) ok=0;
    for(c=0;c<=CH_SOMBRA;c++){
      for(gi=0;gi<6;gi++) if(poseSemArquivo(c,GERADAS[gi])) ok=0;
      for(si=0;si<7;si++)
        if(poseSemArquivo(c,SO_DARK[si])!=(c!=0)) ok=0; }
    preloadPose=0; preloadLado=0; preloadCh[0]=0; preloadCh[1]=4;
    while(preloadProximo(&ch,&pose)) conta[ch==4]++;
    if(conta[0]!=186||conta[1]!=179) ok=0;
    preloadPose=0; preloadLado=0; preloadCh[0]=preloadCh[1]=1;
    conta[0]=0;
    while(preloadProximo(&ch,&pose)) conta[0]++;
    if(conta[0]!=179) ok=0; /* espelho Batuta: 179 com arquivo */
    printf("variantes dash/virar 2.64.0: 6 geradas pra "
           "todos, 7 so-Darkness puladas, par 186+179=365 "
           "<= teto %d, ok %d\\n",TEX_MAX,ok);
    if(!ok){ printf("FALHA: 2.64.0 variantes dash/virar\\n");
      erros++; }
  }
  /* 2.52.0 cards que giram: frente -> verso -> frente,""")

p.write_text(s)

# README: titulo + bloco novo no topo
rp = BASE / "README.md"
r = rp.read_text()
assert "(v2.63.0)" in r.splitlines()[0]
r = r.replace("(v2.63.0)", "(v2.64.0)", 1)
bloco = ("> **v2.64.0 LOCAL (VARIANTES DASH/VIRAR PRA TODOS, 2026-12-23, "
         "sem subir, não declara pronto):** as 6 variantes que os clips "
         "dos principais e os genéricos pediam sem arquivo (`dash_b`, "
         "`dash2_b`, `dash4_b`, `dash3_c`, `virar_b`, `virar2_b`) ganham "
         "PNG derivado pros 11 que não tinham (173→179 poses; Darkness "
         "segue 186) — o slot do meio do dash frente/trás, freio e virar "
         "não cai mais na pose-base repetindo a silhueta vizinha (7 slots "
         "por principal). Mesma receita das variantes `_b/_c` existentes "
         "(mesma pose/canvas/roupa, pele/rosto/mãos pixel-idênticos, "
         "silhueta intacta); nenhum clip tocado, ticks/hitbox/dano/"
         "resposta ao botão intactos. Cache de sprites medido nos PNGs "
         "reais: `TEX_MAX` 360→366 (pior par Darkness 186 + outro 179 = "
         "365; pior par em bytes Jonathan × Mushi 358 texturas/181,38 MiB "
         "RGBA, antes 175,06 MiB) e o preload da tela VS passa a carregar "
         "as variantes; sobram sem arquivo as 7 que só os clips do "
         "Darkness pedem (esquiva/cair/correr `_c`). Intermediário "
         "derivado declarado, **não** desenho à mão nem igual ao vídeo. "
         "Gerador `tools/gerar_variantes_dash_virar_v264_2026_12_23.py`, "
         "teste `tools/testar_variantes_dash_virar_2.64.0_2026_12_23.py`.\n>\n")
linhas = r.split("\n", 2)
r = linhas[0] + "\n\n" + bloco + "\n".join(linhas[2:]).lstrip("\n")
rp.write_text(r)

# port.json: desc nova na frente
pp = BASE / "port.json"
dados = json.loads(pp.read_text())
desc = dados["attr"]["desc"]
assert desc.startswith("v2.63.0")
dados["attr"]["desc"] = (
    "v2.64.0 LOCAL (sem subir): variantes dash/virar com arquivo pra "
    "todos (dash_b/dash2_b/dash4_b/dash3_c/virar_b/virar2_b, 66 PNGs "
    "derivados, 173->179 poses nos 11; slot do meio do dash/freio/"
    "virar nao repete mais a pose-base), nenhum clip tocado, "
    "ticks/hitbox intactos, cache TEX_MAX 360->366 medido (pior par "
    "186+179=365, pior bytes 181,38 MiB RGBA). | " + desc)
pp.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")

# medir_cache.py: esperado/teto/total novos
mp = BASE / "tools/medir_cache.py"
m = mp.read_text()
m = m.replace('ESPERADO = {ch: (186 if ch == "guigo" else 173) for ch in CHARS}',
              'ESPERADO = {ch: (186 if ch == "guigo" else 179) for ch in CHARS}')
m = m.replace("TETO = 360", "TETO = 366")
m = m.replace("assert len(sombra) == 173, len(sombra)",
              "assert len(sombra) == 179, len(sombra)")
m = m.replace("assert total == 2089, total", "assert total == 2155, total")
m = m.replace("(359 texturas", "(365 texturas")
m = m.replace("(346 texturas", "(358 texturas")
m = m.replace("total dos 2089 sprites", "total dos 2155 sprites")
m = m.replace("== 359", "== 365").replace("200 * 359", "200 * 365")
m = m.replace("% (359, acertos", "% (365, acertos")
m = m.replace("cargas - 359", "cargas - 365")
mp.write_text(m)
print("aplicado 2.64.0")
