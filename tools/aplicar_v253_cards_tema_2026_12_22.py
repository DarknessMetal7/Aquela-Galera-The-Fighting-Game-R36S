#!/usr/bin/env python3
"""v2.53.0: cards todos iguais, so muda personagem/info/cor.

Correcoes do Guigo (2026-12-22): mesmo molde de card pros 12
(frente ilustracao / verso informacoes), cada um com sua cor
de tema; Rafael Magrao estilo bebado tipo Chin; PV Pvoi
muay thai tipo Joe; Gil e GIL KURTINHO (nao Kurtinho Gil);
Jao Sequela com visual aprovado (sem selo provisorio);
Darkness na ilustracao da opcao D (a de antes, mais parecida
com ele: cabelao roxo, bracos cruzados, magrinho)."""
import pathlib, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
main = RAIZ / "src" / "main.c"
s = main.read_text(encoding="utf-8")

def troca(velho, novo, n=1):
    global s
    c = s.count(velho)
    if c != n:
        sys.exit(f"esperava {n}, achei {c}: {velho[:90]!r}")
    s = s.replace(velho, novo)

troca('#define VERSAO "2.52.0"', '#define VERSAO "2.53.0"')
s = s.replace('"2.52.0"', '"2.53.0"')
troca("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.52.0 CARDS QUE GIRAM""",
"""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.53.0 CARDS IGUAIS, COR DE CADA UM (local, sem subir,
   2026-12-22): mesmo molde de card pros 12 (frente
   ilustracao, verso informacoes, mesmo tamanho/layout),
   mudando so o personagem, as informacoes e a COR DE TEMA
   de cada um (painel/linhas/titulos tingidos pelo tema nos
   dois lados). Correcoes do Guigo: Rafael Magrao luta no
   estilo bebado tipo Chin (cambaleia/gira/cai batendo);
   PV Pvoi e muay thai tipo Joe (joelhada/chute giratorio/
   furacao); o Gil se chama GIL KURTINHO; Jao Sequela esta
   com o visual aprovado (sem selo de provisorio, os outros
   novos seguem marcados); Darkness na ilustracao da opcao
   D, a de antes e mais parecida com ele (cabelao cacheado
   roxo, bracos cruzados, magrinho, garras).
   2.52.0 CARDS QUE GIRAM""")

# --- nomes: Gil Kurtinho ---
troca('"JÃO","JHONATAN","RAFAEL","KURTINHO","PV PVOI"}; /* 2.51.0 nomes do Guigo */',
      '"JÃO","JHONATAN","RAFAEL","GIL","PV PVOI"}; /* 2.53.0 Gil Kurtinho */')
troca('"RAFAEL MAGRÃO","KURTINHO GIL","PV PVOI"}; /* 2.51.0 exatos */',
      '"RAFAEL MAGRÃO","GIL KURTINHO","PV PVOI"}; /* 2.53.0 exatos */')
troca('strcmp(CHAR_FULL[9],"KURTINHO GIL")',
      'strcmp(CHAR_FULL[9],"GIL KURTINHO")')

# --- estilos: Rafael bebado Chin, PV Joe ---
troca('"ESPECIAIS: CUTUCADA/PERNA/FALA",',
      '"ESPECIAL: ESTILO BÊBADO CHIN",')
troca('"ESPECIAIS: ACELERADO/MARCHA/CORTE"}; /* 2.38.0 */',
      '"ESPECIAL: MUAY THAI TIPO JOE"}; /* 2.53.0 */')
troca('"ESPECIAL: NEUTRO CUTUCADA, FRENTE PERNA, TRAS FALA MAIS (30)",',
      '"ESPECIAL BÊBADO: CAMBALEIA, GIRA E CAI BATENDO (30)",')
troca('"ESPECIAL: NEUTRO ACELERADO, FRENTE MARCHA (40), TRAS CORTE (30)"};',
      '"ESPECIAL MUAY THAI: JOELHADA, CHUTE GIRATÓRIO, FURACÃO (30)"};')
troca('"FORMATAÇÃO GERAL","BEATBOX DO TURNO","NÃO PARA DE FALAR",\n  "KURTINHO TOTAL","PVOI NO TALO"}; /* 2.51.0 */',
      '"FORMATAÇÃO GERAL","BEATBOX DO TURNO","PORRE MAGRÃO TOTAL",\n  "GIL KURTINHO TOTAL","FURACÃO PVOI"}; /* 2.53.0 */')
troca('"5 PECAS E FAISCAS","5 BATIDAS NO RITMO","5 CUTUCADAS FALANDO",\n  "5 PASSOS NO RITMO","5 ACELERADAS NO TALO"};',
      '"5 PECAS E FAISCAS","5 BATIDAS NO RITMO","5 TOMBOS CAMBALEANDO",\n  "5 PASSOS NO RITMO","5 CHUTES NO FURACÃO"};')
# tabela canonica do teste do super acompanha
troca('"FORMATAÇÃO GERAL","BEATBOX DO TURNO","NÃO PARA DE FALAR",\n      "KURTINHO TOTAL","PVOI NO TALO"};',
      '"FORMATAÇÃO GERAL","BEATBOX DO TURNO","PORRE MAGRÃO TOTAL",\n      "GIL KURTINHO TOTAL","FURACÃO PVOI"};')

# --- ficha: apelido/estilo/historia + cor de tema ---
troca('''  "O AGENTE SECO","O BEAT BOX DO TURNO",
  "O MAGRÃO CHATO","O DO RITMO DA TURMA",
  "O ACELERADO","O CHEFÃO DAS TREVAS"};''',
'''  "O AGENTE SECO","O BEAT BOX DO TURNO",
  "O MAGRÃO BÊBADO CHATO","O KURTINHO DO RITMO",
  "O JOE ACELERADO","O CHEFÃO DAS TREVAS"};''')
troca('"Keepaway magrao: cutuca de longe falando sem parar.",',
      '"Estilo bebado tipo Chin: cambaleia imprevisivel, gira e cai batendo.",')
troca('"All-rounder de ritmo: passo, subida e virada limpos.",',
      '"Ritmo da turma: passo, subida e virada limpos, sem perder o compasso.",')
troca('"Rushdown veloz: acelerado, marcha e corte sem freio.",',
      '"Muay thai tipo Joe: joelhada voadora, chute giratorio e furacao.",')
troca('{"Magrão chato pra caramba, membros compridos:","cutuca de longe e nao para de falar."},',
      '{"Magrão chato pra caramba, no estilo bebado:","cambaleia, gira, cai e acerta sem querer."},')
troca('{"Acelerado do comeco ao fim, sem tirar o pe:","ninguem acompanha a troca de marcha dele."},',
      '{"Acelerado do comeco ao fim, muay thai tipo Joe:","joelhada, chute giratorio e furacao."},')
troca("""/* 2.51.0 FICHA TECNICA (card): nome REAL completo (o nome
   de luta e o CHAR_FULL), apelido/estilo e historia
   resumida pt-BR. Novos: visual PROVISORIO derivado sem
   folha aprovada, nenhum rosto inventado; Gil/PV e os
   demais novos marcados na ficha ate a folha A-E. */""",
"""/* 2.51.0 FICHA TECNICA (card): nome REAL completo (o nome
   de luta e o CHAR_FULL), apelido/estilo e historia
   resumida pt-BR. 2.53.0: Jao Sequela com visual aprovado
   (sem selo); Jhonatan/Rafael/Gil/PV seguem PROVISORIOS
   marcados ate a folha de cada um, nenhum rosto inventado.
   Darkness: ilustracao da opcao D aprovada (a de antes,
   mais parecida com ele). */""")
# cor de tema + selo provisorio logo apos CARD_HISTORIA
troca("/* vida, velocidade andar, dano x100, altura do pulo x100 */",
"""/* 2.53.0 cor de tema de cada card: o molde e o MESMO pros
   12 (tamanho/layout/frente/verso), muda so o personagem,
   as informacoes e esta cor (painel, linhas e titulos). */
static const int CARD_TEMA[NCHAR+1][3] = {
  {168,85,247},   /* Darkness: roxo das trevas */
  {220,38,38},    /* Batuta: vermelho death metal */
  {74,222,128},   /* Nuscas: verde samambaia */
  {56,189,248},   /* Piu: azul do beat */
  {251,146,60},   /* Mushi: laranja do judo falante */
  {99,102,241},   /* Alex: indigo da bandana */
  {45,212,191},   /* Jao: teal do xadrez geek (aprovado) */
  {236,72,153},   /* Jhonatan: rosa do beat box */
  {245,197,66},   /* Rafael: ambar do estilo bebado */
  {163,230,53},   /* Gil Kurtinho: lima do ritmo */
  {249,115,22},   /* PV: laranja muay thai tipo Joe */
  {255,40,50}};   /* Sombra: vermelho sangue */
/* selo de visual provisorio: Jao (6) aprovado nao leva */
static int cardVisualProvisorio(int idx){
  return idx>=7&&idx<=10; }
/* vida, velocidade andar, dano x100, altura do pulo x100 */""")

# --- desenho: painel tingido pelo tema, mesmo molde ---
troca("""static void desenhaFichaFrente(int idx,int liberado,float escX){
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(88,28,140,150); linha(150,296,490,84,4);
  cor(168,85,247,180); linha(150,308,490,96,2);
  cor(120,20,36,140); linha(490,296,150,84,4);""",
"""/* 2.53.0 painel do card tingido pela cor de tema do
   personagem: mesmo molde pros 12, frente e verso */
static void painelCard(int x,int y,int w,int h,int idx,
                       int verso){
  const int*t=CARD_TEMA[clampi(idx,0,11)]; int yy;
  modoMistura(SDL_BLENDMODE_BLEND);
  for(yy=0;yy<h;yy++){
    int corte=yy<10?10-yy:(yy>=h-10?yy-(h-11):0);
    int u=h>1?yy*100/(h-1):0;
    int base=verso?34:26;
    cor(10+t[0]*(base-u/6)/100,6+t[1]*(base-u/6)/100,
        16+t[2]*(base-u/6)/100,246);
    ret(x+corte,y+yy,w-2*corte,1);
  }
  cor(t[0],t[1],t[2],255);
  linha(x+10,y,x+w-11,y,3);
  linha(x+10,y+h-2,x+w-11,y+h-2,2);
  linha(x+1,y+10,x+10,y,2); linha(x+w-11,y,x+w-2,y+10,2);
  linha(x+1,y+h-11,x+10,y+h-2,2);
  linha(x+w-11,y+h-2,x+w-2,y+h-11,2);
  linha(x+14,y+h-6,x+w-15,y+h-6,2);
}
static void desenhaFichaFrente(int idx,int liberado,float escX){
  const int*t=CARD_TEMA[clampi(idx,0,11)];
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(t[0]/2,t[1]/2,t[2]/2,150); linha(150,296,490,84,4);
  cor(t[0],t[1],t[2],180); linha(150,308,490,96,2);
  cor(t[0]/3,t[1]/3,t[2]/3,140); linha(490,296,150,84,4);""")
troca("    textoCSombra(320,334,1,CARD_APELIDO[idx],255,120,180);",
      "    textoCSombra(320,334,1,CARD_APELIDO[idx],t[0],t[1],t[2]);")
troca("""    if(idx>=6&&idx<=10)
      textoCSombra(320,366,1,"VISUAL PROVISÓRIO",""",
"""    if(cardVisualProvisorio(idx))
      textoCSombra(320,366,1,"VISUAL PROVISÓRIO",""")
troca("""static void desenhaFichaVerso(int idx,int liberado,float escX){
  char buf[96]; int x=146;""",
"""static void desenhaFichaVerso(int idx,int liberado,float escX){
  char buf[96]; int x=146;
  const int*t=CARD_TEMA[clampi(idx,0,11)];""")
for titulo in ["ESTILO", "GOLPES", "SUPER", "HISTÓRIA", "COMO LIBERA"]:
    troca(f'textoSombra(x,{{}},1,"{titulo}",250,204,21);'.format(
        {"ESTILO":116,"GOLPES":172,"SUPER":228,
         "HISTÓRIA":284,"COMO LIBERA":124}[titulo]),
        f'textoSombra(x,{{}},1,"{titulo}",t[0],t[1],t[2]);'.format(
        {"ESTILO":116,"GOLPES":172,"SUPER":228,
         "HISTÓRIA":284,"COMO LIBERA":124}[titulo]))
troca("""    if(idx>=6)
      textoSombra(x,354,1,""",
"""    if(cardVisualProvisorio(idx))
      textoSombra(x,354,1,""")
troca("""  /* o card em si: largura em cosseno durante o giro, com
     sombra, painel roxo na frente e vermelho no verso e o
     conteudo recortado dentro dele */
  cw=(int)(380.0f*escX); if(cw<16) cw=16;
  cx0=320-cw/2;
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(2,0,8,120); ret(cx0+6,80,cw,326);
  painelDiagonal(cx0,72,cw,326,lado,lado);""",
"""  /* o card em si: largura em cosseno durante o giro, com
     sombra e painel tingido pela cor de tema do personagem
     (mesmo molde frente/verso pros 12), conteudo recortado */
  cw=(int)(380.0f*escX); if(cw<16) cw=16;
  cx0=320-cw/2;
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(2,0,8,120); ret(cx0+6,80,cw,326);
  painelCard(cx0,72,cw,326,idx,lado);""")
troca("""  if(escX<=0.35f){ /* a quina do card no meio do giro */
    cor(250,204,21,255); ret(318,72,4,326); }""",
"""  if(escX<=0.35f){ /* a quina do card, na cor do tema */
    const int*t=CARD_TEMA[idx];
    cor(t[0],t[1],t[2],255); ret(318,72,4,326); }""")

# --- cenas de captura novas ---
troca("""    for(i=0;i<12;i++) cardsLiberados[i]=0;
    cardsLiberados[0]=cardsLiberados[1]=1;
    cardsLiberados[7]=1; /* Jhonatan Beat Box liberado */
    tela=TELA_OPCOES; opcoesPagina=4;
    fichasResetaFrente();
    /* 5 frente liberado, 7 frente bloqueado, 8 meio do giro,
       9 verso liberado (e volta no video), 10 verso bloqueado */
    fichasSel=(cena==7||cena==10)?8:7;
    return; }""",
"""    for(i=0;i<12;i++) cardsLiberados[i]=cena>=11;
    if(cena<11){
      cardsLiberados[0]=cardsLiberados[1]=1;
      cardsLiberados[7]=1; /* Jhonatan Beat Box liberado */
    }
    tela=TELA_OPCOES; opcoesPagina=4;
    fichasResetaFrente();
    /* 5 frente liberado, 7 frente bloqueado, 8 meio do giro,
       9 verso liberado (e volta no video), 10 verso bloqueado;
       2.53.0: 11 Darkness D frente, 12 Jao aprovado frente,
       13 Rafael bebado verso, 14 PV Joe verso, 15 Gil frente */
    fichasSel=(cena==7||cena==10)?8:
      cena==11?0:cena==12?6:cena==13?8:cena==14?10:
      cena==15?9:7;
    return; }""")
troca("""      if(((cena==8||cena==10)&&fr==0)||
         (cena==9&&(fr==15||fr==60))) fi.ppunch=1;""",
"""      if(((cena==8||cena==10||cena==13||cena==14)&&fr==0)||
         (cena==9&&(fr==15||fr==60))) fi.ppunch=1;""")
troca("      if(cena<0||cena>10||frames<=0) return 2; /* 2.52.0 */",
      "      if(cena<0||cena>15||frames<=0) return 2; /* 2.53.0 */")

# --- teste novo 2.53.0 ---
troca("""  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n":"TESTE HEADLESS: OK\\n",erros);""",
"""  /* 2.53.0 cards iguais/cor de tema + correcoes do Guigo */
  { int ok=1,i,j; Input in;
    int cardsAntes[12];
    if(strcmp(CHAR_FULL[9],"GIL KURTINHO")||
       strcmp(CHAR_NAME[9],"GIL")) ok=0;
    if(!strstr(CARD_ESTILO[8],"bebado")||
       !strstr(CARD_ESTILO[8],"Chin")||
       !strstr(COMANDO_ESTILO[8],"BÊBADO")) ok=0;
    if(!strstr(CARD_ESTILO[10],"Joe")||
       !strstr(COMANDO_ESTILO[10],"MUAY THAI")) ok=0;
    if(cardVisualProvisorio(6)) ok=0; /* Jao aprovado */
    if(!cardVisualProvisorio(7)||!cardVisualProvisorio(8)||
       !cardVisualProvisorio(9)||!cardVisualProvisorio(10))
      ok=0;
    if(cardVisualProvisorio(0)||cardVisualProvisorio(11))
      ok=0; /* Darkness D aprovado */
    for(i=0;i<12;i++) for(j=i+1;j<12;j++)
      if(CARD_TEMA[i][0]==CARD_TEMA[j][0]&&
         CARD_TEMA[i][1]==CARD_TEMA[j][1]&&
         CARD_TEMA[i][2]==CARD_TEMA[j][2]) ok=0;
    /* mesmo molde: os 12 desenham frente e verso */
    memcpy(cardsAntes,cardsLiberados,sizeof cardsAntes);
    for(i=0;i<12;i++) cardsLiberados[i]=1;
    tela=TELA_OPCOES; opcoesPagina=4;
    for(i=0;i<12;i++){
      fichasSel=i; fichasResetaFrente();
      desenhaOpcoes();
      memset(&in,0,sizeof in); in.ppunch=1;
      opcoesAtualiza(&in);
      memset(&in,0,sizeof in);
      for(j=0;j<FICHAS_GIRO_FRAMES;j++) opcoesAtualiza(&in);
      if(!fichasVerso||!fichasLadoVisivel()) ok=0;
      desenhaOpcoes();
    }
    memcpy(cardsLiberados,cardsAntes,sizeof cardsAntes);
    fichasResetaFrente(); opcoesPagina=0;
    if(strcmp(VERSAO,"2.53.0")) ok=0;
    printf("cards iguais/tema 2.53.0: 12 moldes, cores "
           "distintas, Rafael bebado Chin, PV Joe, "
           "Gil Kurtinho, Jao aprovado, ok %d\\n",ok);
    if(!ok){ printf("FALHA: 2.53.0 cards iguais/tema\\n");
      erros++; }
  }
  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n":"TESTE HEADLESS: OK\\n",erros);""")

main.write_text(s, encoding="utf-8")
print("main.c v2.53.0 aplicado")

readme = RAIZ / "README.md"
r = readme.read_text(encoding="utf-8")
r = r.replace("(v2.52.0)", "(v2.53.0)", 1)
nota = ("> **v2.53.0 LOCAL (CARDS IGUAIS, COR DE CADA UM, 2026-12-22, sem subir):** "
        "mesmo molde de card pros 12 — frente com ilustração, verso com informações, "
        "mesmo tamanho/layout — mudando só o personagem, as informações e a **cor de "
        "tema de cada um** nos dois lados. Correções do Guigo: **Rafael Magrão** no "
        "estilo bêbado tipo Chin, **PV Pvoi** muay thai tipo Joe, o Gil se chama "
        "**Gil Kurtinho**, **Jão Sequela** com visual aprovado (sem selo de "
        "provisório; Jhonatan/Rafael/Gil/PV seguem marcados) e **Darkness** na "
        "ilustração da opção D, a de antes e mais parecida com ele. Provas do "
        "framebuffer SDL real em `capturas-reais/2026-12-22-v253-card-*`.\n>\n")
if "v2.53.0 LOCAL" not in r:
    r = r.replace("> **v2.52.0 LOCAL", nota + "> **v2.52.0 LOCAL", 1)
readme.write_text(r, encoding="utf-8")
print("README v2.53.0 aplicado")

port = RAIZ / "port.json"
p = port.read_text(encoding="utf-8")
desc = ("v2.53.0 LOCAL (sem subir): cards todos iguais, so muda personagem, "
        "informacoes do verso e cor de tema de cada um; Rafael estilo bebado "
        "tipo Chin, PV muay thai tipo Joe, Gil Kurtinho, Jao visual aprovado, "
        "Darkness ilustracao opcao D. | ")
if "v2.53.0 LOCAL" not in p:
    p = p.replace('"desc": "', '"desc": "' + desc, 1)
port.write_text(p, encoding="utf-8")
print("port.json v2.53.0 aplicado")
