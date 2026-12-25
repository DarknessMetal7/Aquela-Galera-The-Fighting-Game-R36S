#!/usr/bin/env python3
"""v2.52.0: cards que giram (frente ilustracao / verso info).

Aplica sobre a v2.51.0: confirmar (A/START) ou tocar/clicar
gira o card animado (18 quadros, largura cos, troca de lado
no meio); confirmar de novo gira de volta pra frente.
Desbloqueio continua sendo zerar o Arcade com o personagem
(2.51.0 intacto: persistente, sem relock)."""
import pathlib, re, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
main = RAIZ / "src" / "main.c"
s = main.read_text(encoding="utf-8")

def troca(velho, novo, n=1):
    global s
    c = s.count(velho)
    if c != n:
        sys.exit(f"esperava {n} ocorrencia(s), achei {c}: {velho[:90]!r}")
    s = s.replace(velho, novo)

# --- versao + changelog ---
troca('#define VERSAO "2.51.0"', '#define VERSAO "2.52.0"')
s = s.replace('"2.51.0"', '"2.52.0"')  # strcmp(VERSAO,...) dos testes
troca("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.51.0 INTERMEDIARIO MORPH""",
"""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.52.0 CARDS QUE GIRAM (local, sem subir, 2026-12-22):
   na galeria das Opcoes o card mostra a FRENTE (ilustracao
   grande + nome); confirmar (A/START) ou tocar/clicar gira
   o card animado em 18 quadros (largura em cosseno, lado
   troca no meio do giro, conteudo recortado no card) pro
   VERSO com as informacoes (estilo/golpes/super/historia,
   ou como libera se bloqueado); confirmar/tocar de novo
   gira de volta pra frente. Trocar de ficha volta pra
   frente; B sai. Desbloqueio igual a 2.51.0: so zerar o
   Arcade com o personagem, persistente sem relock.
   2.51.0 INTERMEDIARIO MORPH""")

# --- estado do giro junto do fichasSel ---
troca("static int fichasSel; /* 2.51.0 galeria de fichas nas Opcoes */",
"""static int fichasSel; /* 2.51.0 galeria de fichas nas Opcoes */
/* 2.52.0 card que gira: fichasVerso e o lado DESTINO (0
   frente/ilustracao, 1 verso/informacoes); fichasGiroT>0
   conta os quadros que faltam do giro (18 = 0,3s a 60Hz).
   O lado visivel troca no meio do giro e a largura segue
   |cos(pi*progresso)|, igual a um card virando de verdade. */
#define FICHAS_GIRO_FRAMES 18
static int fichasVerso,fichasGiroT;
static float fichasGiroProgresso(void){
  if(fichasGiroT<=0) return 1.0f;
  return 1.0f-(float)fichasGiroT/(float)FICHAS_GIRO_FRAMES; }
static int fichasLadoVisivel(void){
  if(fichasGiroT<=0) return fichasVerso;
  return fichasGiroProgresso()<0.5f?!fichasVerso:fichasVerso; }
static float fichasEscalaX(void){
  float e=cosf(3.14159265f*fichasGiroProgresso());
  if(e<0) e=-e;
  return e<0.04f?0.04f:e; }
static void fichasVira(void){
  if(fichasGiroT>0) return; /* giro em curso: nao empilha */
  fichasVerso=!fichasVerso;
  fichasGiroT=FICHAS_GIRO_FRAMES; somConfirma(); }
static void fichasResetaFrente(void){
  fichasVerso=0; fichasGiroT=0; }""")

# --- entrada da galeria: confirmar/tocar gira, B volta ---
troca("""  if(opcoesPagina==4){ /* 2.51.0 galeria de fichas */
    if(in->pl){ fichasSel=(fichasSel+11)%12; somMenu(); }
    if(in->pr){ fichasSel=(fichasSel+1)%12; somMenu(); }
    if(in->pu||in->pd){ fichasSel=(fichasSel+6)%12; somMenu(); }
    if(in->pkick||in->pback||in->ppunch||in->pstart){
      opcoesPagina=0; somMenu(); }
    return;
  }""",
"""  if(opcoesPagina==4){ /* 2.52.0 galeria de cards que giram */
    if(fichasGiroT>0){ fichasGiroT--; return; } /* animando */
    if(in->pl){ fichasSel=(fichasSel+11)%12;
      fichasResetaFrente(); somMenu(); }
    if(in->pr){ fichasSel=(fichasSel+1)%12;
      fichasResetaFrente(); somMenu(); }
    if(in->pu||in->pd){ fichasSel=(fichasSel+6)%12;
      fichasResetaFrente(); somMenu(); }
    /* confirmar (A/START, e o toque/clique vira ppunch no
       loop) gira frente->verso e verso->frente */
    if(in->ppunch||in->pstart) fichasVira();
    else if(in->pkick||in->pback){
      fichasResetaFrente(); opcoesPagina=0; somMenu(); }
    return;
  }""")
troca("    opcoesPagina=4; fichasSel=0; somMenu(); return; }",
      "    opcoesPagina=4; fichasSel=0; fichasResetaFrente();\n"
      "    somMenu(); return; }")

# --- toque/clique na galeria vale confirmar (gira o card) ---
troca("""        /* 2.48.0 toque/clique vale START no titulo e no menu
           (o R36S nao tem toque; desktop/celular sim) */
        if((ev.type==SDL_FINGERDOWN||
            ev.type==SDL_MOUSEBUTTONDOWN)&&
           (tela==TELA_INTRO||tela==TELA_MENU))
          pendFis[0].pstart=1;""",
"""        /* 2.48.0 toque/clique vale START no titulo e no menu
           (o R36S nao tem toque; desktop/celular sim);
           2.52.0 na galeria de cards o toque vale confirmar:
           gira o card frente<->verso */
        if(ev.type==SDL_FINGERDOWN||
           ev.type==SDL_MOUSEBUTTONDOWN){
          if(tela==TELA_INTRO||tela==TELA_MENU)
            pendFis[0].pstart=1;
          else if(tela==TELA_OPCOES&&opcoesPagina==4)
            pendFis[0].ppunch=1;
        }""")

# --- desenho: frente ilustracao / verso informacoes ---
novo_desenho = r'''static void desenhaFichaSpriteEscala(int idx,int cx,int chao,
                               int altura,int liberado,
                               float escX){
  int ch=idx==11?0:idx,w=0,h=0,dh,dw,anc;
  SDL_Texture*t=spriteTex(ch,POSE_IDLE,&w,&h);
  SDL_Rect r;
  if(!t||h<=0) return;
  dh=alturaPose(ch,POSE_IDLE,altura);
  dw=(int)(larguraPose(ch,POSE_IDLE,dh)*escX);
  if(dw<2) dw=2;
  anc=ancoraPose(ch,POSE_IDLE);
  r.x=cx-dw*anc/100; r.y=chao-dh; r.w=dw; r.h=dh;
  modoMistura(SDL_BLENDMODE_BLEND);
  if(!liberado) SDL_SetTextureColorMod(t,16,12,30);
  else if(idx==11) SDL_SetTextureColorMod(t,92,70,126);
  copiaTex(t,NULL,&r);
  SDL_SetTextureColorMod(t,255,255,255);
  if(idx==11&&liberado&&escX>0.35f){
    int ex=cx-dw/16,ey=chao-dh+dh/8;
    cor(255,40,50,255);
    ret(ex-7,ey,5,3); ret(ex+3,ey,5,3);
  }
}
static void desenhaFichaSprite(int idx,int cx,int chao,
                               int altura,int liberado){
  desenhaFichaSpriteEscala(idx,cx,chao,altura,liberado,1.0f);
}
/* 2.52.0 FRENTE do card: ilustracao grande e nome. Texto so
   aparece com o card aberto o bastante (escX>0,35); no meio
   do giro quem conta a historia e a silhueta estreitando. */
static void desenhaFichaFrente(int idx,int liberado,float escX){
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(88,28,140,150); linha(150,296,490,84,4);
  cor(168,85,247,180); linha(150,308,490,96,2);
  cor(120,20,36,140); linha(490,296,150,84,4);
  desenhaFichaSpriteEscala(idx,320,298,224,liberado,escX);
  if(escX<=0.35f) return;
  if(liberado){
    textoCGrosso(320,306,2,idx==11?"SOMBRA":CHAR_FULL[idx],
                 255,255,255);
    textoCSombra(320,334,1,CARD_APELIDO[idx],255,120,180);
    textoCSombra(320,350,1,CARD_REAL[idx],216,180,254);
    if(idx>=6&&idx<=10)
      textoCSombra(320,366,1,"VISUAL PROVISÓRIO",
                   250,204,21);
  } else {
    textoCGrosso(320,306,2,"???",160,150,190);
    textoCSombra(320,334,1,"FICHA BLOQUEADA",216,180,254);
    textoCSombra(320,350,1,"SILHUETA SEM NOME, POR ENQUANTO",
                 160,150,190);
  }
  textoCSombra(320,382,1,"A OU TOQUE: VIRAR O CARD",
               250,204,21);
}
/* 2.52.0 VERSO do card: as informacoes da ficha (ou como
   libera, se ainda bloqueada - virar nao desbloqueia nada,
   quem libera e zerar o Arcade com o personagem). */
static void desenhaFichaVerso(int idx,int liberado,float escX){
  char buf[96]; int x=146;
  if(escX<=0.35f) return;
  textoCGrosso(320,82,2,liberado?
    (idx==11?"SOMBRA":CHAR_FULL[idx]):"???",
    255,255,255);
  if(liberado){
    textoSombra(x,116,1,"ESTILO",250,204,21);
    textoQuebra(x,132,54,CARD_ESTILO[idx],255,255,255);
    textoSombra(x,172,1,"GOLPES",250,204,21);
    if(idx==11)
      textoQuebra(x,188,54,
        "COPIA OS GOLPES DE QUEM ENFRENTA, VERSAO TREVAS.",
        255,255,255);
    else
      textoQuebra(x,188,54,COMANDO_ESTILO[idx],
                  255,255,255);
    textoSombra(x,228,1,"SUPER",250,204,21);
    if(idx==11)
      textoQuebra(x,244,54,
        "O SUPER DE QUEM ELA COPIOU, NAS TREVAS.",
        255,255,255);
    else {
      snprintf(buf,sizeof buf,"%s: %s",
               SUPER_NOME[idx],SUPER_CURTO[idx]);
      textoQuebra(x,244,54,buf,255,255,255);
    }
    textoSombra(x,284,1,"HISTÓRIA",250,204,21);
    textoSombra(x,300,1,CARD_HISTORIA[idx][0],255,255,255);
    textoSombra(x,315,1,CARD_HISTORIA[idx][1],255,255,255);
    textoSombra(x,338,1,"LIBERADA: VOCÊ ZEROU COM ELE!",
                74,222,128);
    if(idx>=6)
      textoSombra(x,354,1,
        "VISUAL PROVISÓRIO, FOLHA AINDA NAO APROVADA",
        250,204,21);
  } else {
    textoSombra(x,124,1,"COMO LIBERA",250,204,21);
    textoQuebra(x,140,54,
      "ZERE O ARCADE JOGANDO COM ESTE PERSONAGEM "
      "PRA LIBERAR A FICHA DELE PRA SEMPRE.",
      255,255,255);
    if(idx==11)
      textoQuebra(x,196,54,
        "A SOMBRA SO FICA JOGAVEL DEPOIS DA 1A "
        "ZERADA. AI ZERE JOGANDO COM ELA.",255,255,255);
    textoSombra(x,338,1,"BLOQUEADA",255,90,90);
  }
  textoCSombra(320,382,1,"A OU TOQUE: VOLTAR PRA FRENTE",
               250,204,21);
}
static void desenhaFichas(void){
  int idx=clampi(fichasSel,0,11),liberado=cardsLiberados[idx];
  int i,cw,cx0,lado=fichasLadoVisivel();
  float escX=fichasEscalaX();
  char buf[96];
  fundoTelas(1);
  painelDiagonal(170,8,300,44,1,1);
  textoCSombra(320,17,3,"FICHAS TÉCNICAS",250,204,21);
  snprintf(buf,sizeof buf,"%d/12 FICHAS LIBERADAS",
           cardsConta());
  textoCSombra(320,58,1,buf,250,204,21);
  /* o card em si: largura em cosseno durante o giro, com
     sombra, painel roxo na frente e vermelho no verso e o
     conteudo recortado dentro dele */
  cw=(int)(380.0f*escX); if(cw<16) cw=16;
  cx0=320-cw/2;
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(2,0,8,120); ret(cx0+6,80,cw,326);
  painelDiagonal(cx0,72,cw,326,lado,lado);
  descarregaLote();
  { SDL_Rect clip={cx0,72,cw,326};
    SDL_RenderSetClipRect(ren,&clip); }
  if(lado) desenhaFichaVerso(idx,liberado,escX);
  else desenhaFichaFrente(idx,liberado,escX);
  descarregaLote();
  SDL_RenderSetClipRect(ren,NULL);
  if(escX<=0.35f){ /* a quina do card no meio do giro */
    cor(250,204,21,255); ret(318,72,4,326); }
  for(i=0;i<12;i++){
    int x=24+i*50,sel=(i==idx);
    painelDiagonal(x,404,46,44,sel,i%2);
    if(cardsLiberados[i])
      desenhaFichaSprite(i,x+23,442,36,1);
    else
      textoCSombra(x+23,420,1,"???",160,150,190);
  }
  textoCSombra(320,458,1,
    "ESQ/DIR TROCA - A/TOQUE VIRA O CARD - B VOLTA",
    255,255,255);
}
'''
padrao = re.compile(
    r"static void desenhaFichaSprite\(int idx,int cx,int chao,.*?"
    r"(?=static void desenhaOpcoes\(void\)\{)", re.S)
s, n = padrao.subn(novo_desenho, s, count=1)
if n != 1:
    sys.exit("bloco desenhaFichaSprite/desenhaFichas nao achado")
troca("""/* 2.51.0 galeria de fichas/cards (Opcoes > FICHAS/CARDS):
   bloqueado = silhueta + ???; liberado = ilustracao,
   nome de luta, nome real completo, estilo, golpes,
   super e historia resumida pt-BR. Novos marcados
   VISUAL PROVISORIO (sem rosto inventado). */""",
"""/* 2.51.0 galeria de fichas/cards (Opcoes > FICHAS/CARDS):
   bloqueado = silhueta + ???; liberado = ilustracao,
   nome de luta, nome real completo, estilo, golpes,
   super e historia resumida pt-BR. Novos marcados
   VISUAL PROVISORIO (sem rosto inventado).
   2.52.0 o card GIRA: frente = ilustracao, verso =
   informacoes; confirmar/tocar vira, confirmar/tocar
   de novo volta pra frente. */""")

# --- cenas de captura: 8 meio do giro, 9 verso, 10 verso bloq. ---
troca("""    for(i=0;i<12;i++) cardsLiberados[i]=0;
    cardsLiberados[0]=cardsLiberados[1]=1;
    cardsLiberados[7]=1; /* Jhonatan Beat Box liberado */
    tela=TELA_OPCOES; opcoesPagina=4;
    fichasSel=(cena==5)?7:8; /* 5 liberado, 7 bloqueado */
    return; }""",
"""    for(i=0;i<12;i++) cardsLiberados[i]=0;
    cardsLiberados[0]=cardsLiberados[1]=1;
    cardsLiberados[7]=1; /* Jhonatan Beat Box liberado */
    tela=TELA_OPCOES; opcoesPagina=4;
    fichasResetaFrente();
    /* 5 frente liberado, 7 frente bloqueado, 8 meio do giro,
       9 verso liberado (e volta no video), 10 verso bloqueado */
    fichasSel=(cena==7||cena==10)?8:7;
    return; }""")
troca("""    if(cena==4) cenaTodosTroca(fr);
    roteiroCenaCaptura(cena,fr,in);
    frameCount++;
    if(cena==1) introT=fr;
    else if(cena<5) atualizaLuta(in);""",
"""    if(cena==4) cenaTodosTroca(fr);
    roteiroCenaCaptura(cena,fr,in);
    frameCount++;
    if(cena==1) introT=fr;
    else if(cena<5) atualizaLuta(in);
    else if(cena!=6){ /* 2.52.0 cards: confirmar gira */
      Input fi; memset(&fi,0,sizeof fi);
      if((cena>=8&&fr==0)||(cena==9&&fr==15)||
         (cena==9&&fr==60)) fi.ppunch=1;
      if(cena==9&&fr==0) fi.ppunch=0; /* frente antes */
      opcoesAtualiza(&fi); }""")
# cena 9 confirma no quadro 15 (frente visivel antes) e no 60
# (volta pra frente); 8/10 confirmam no 0. Ajusta a regra:
troca("""      if((cena>=8&&fr==0)||(cena==9&&fr==15)||
         (cena==9&&fr==60)) fi.ppunch=1;
      if(cena==9&&fr==0) fi.ppunch=0; /* frente antes */""",
"""      if(((cena==8||cena==10)&&fr==0)||
         (cena==9&&(fr==15||fr==60))) fi.ppunch=1;""")
troca("      if(cena<0||cena>7||frames<=0) return 2; /* 2.51.0 */",
      "      if(cena<0||cena>10||frames<=0) return 2; /* 2.52.0 */")

# --- teste novo 2.52.0 antes do veredito do harness ---
troca("""  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n":"TESTE HEADLESS: OK\\n",erros);""",
"""  /* 2.52.0 cards que giram: frente -> verso -> frente,
     bloqueado vira mas nao libera, trocar volta pra frente */
  { int ok=1,i; Input in;
    int cardsAntes[12];
    memcpy(cardsAntes,cardsLiberados,sizeof cardsAntes);
    for(i=0;i<12;i++) cardsLiberados[i]=0;
    cardsLiberados[7]=1; /* Jhonatan liberado, Rafael nao */
    tela=TELA_OPCOES; opcoesPagina=0; opcoesSel=8;
    memset(&in,0,sizeof in); in.ppunch=1;
    opcoesAtualiza(&in);
    if(opcoesPagina!=4||fichasSel!=0||fichasVerso||
       fichasGiroT||fichasLadoVisivel()) ok=0;
    fichasSel=7;
    desenhaOpcoes(); /* frente: ilustracao */
    if(fichasEscalaX()<0.99f) ok=0;
    /* confirmar gira: comeca frente, meio troca, fim verso */
    memset(&in,0,sizeof in); in.ppunch=1;
    opcoesAtualiza(&in);
    if(!fichasVerso||fichasGiroT!=FICHAS_GIRO_FRAMES||
       fichasLadoVisivel()) ok=0;
    memset(&in,0,sizeof in);
    for(i=0;i<9;i++) opcoesAtualiza(&in);
    if(fichasGiroT!=9||!fichasLadoVisivel()||
       fichasEscalaX()>0.10f) ok=0; /* quina do card */
    desenhaOpcoes(); /* meio do giro desenha */
    for(i=0;i<9;i++) opcoesAtualiza(&in);
    if(fichasGiroT||!fichasVerso||!fichasLadoVisivel()||
       fichasEscalaX()<0.99f) ok=0;
    desenhaOpcoes(); /* verso: informacoes */
    /* confirmar de novo gira de volta pra frente */
    memset(&in,0,sizeof in); in.pstart=1;
    opcoesAtualiza(&in);
    if(fichasVerso||fichasGiroT!=FICHAS_GIRO_FRAMES||
       !fichasLadoVisivel()) ok=0;
    memset(&in,0,sizeof in);
    for(i=0;i<FICHAS_GIRO_FRAMES;i++) opcoesAtualiza(&in);
    if(fichasGiroT||fichasVerso||fichasLadoVisivel()) ok=0;
    /* toque vira ppunch no loop: mesmo caminho do confirmar.
       Bloqueado: vira pro verso (como libera) sem liberar */
    fichasSel=8;
    memset(&in,0,sizeof in); in.ppunch=1;
    opcoesAtualiza(&in);
    memset(&in,0,sizeof in);
    for(i=0;i<FICHAS_GIRO_FRAMES;i++) opcoesAtualiza(&in);
    if(!fichasVerso||cardsLiberados[8]||cardsConta()!=1)
      ok=0;
    desenhaOpcoes(); /* verso bloqueado */
    /* trocar de ficha volta pra frente na hora */
    memset(&in,0,sizeof in); in.pr=1;
    opcoesAtualiza(&in);
    if(fichasSel!=9||fichasVerso||fichasGiroT) ok=0;
    /* B sai e reseta; confirmar nao sai mais da galeria */
    memset(&in,0,sizeof in); in.ppunch=1;
    opcoesAtualiza(&in);
    if(opcoesPagina!=4) ok=0;
    memset(&in,0,sizeof in);
    for(i=0;i<FICHAS_GIRO_FRAMES;i++) opcoesAtualiza(&in);
    memset(&in,0,sizeof in); in.pkick=1;
    opcoesAtualiza(&in);
    if(opcoesPagina!=0||fichasVerso||fichasGiroT) ok=0;
    if(strcmp(VERSAO,"2.52.0")) ok=0;
    memcpy(cardsLiberados,cardsAntes,sizeof cardsAntes);
    printf("cards que giram 2.52.0: frente/verso/frente, "
           "giro %d quadros, bloqueado nao libera, ok %d\\n",
           FICHAS_GIRO_FRAMES,ok);
    if(!ok){ printf("FALHA: 2.52.0 cards que giram\\n");
      erros++; }
  }
  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n":"TESTE HEADLESS: OK\\n",erros);""")

main.write_text(s, encoding="utf-8")
print("main.c v2.52.0 aplicado")

readme = RAIZ / "README.md"
r = readme.read_text(encoding="utf-8")
r = r.replace("(v2.51.0)", "(v2.52.0)", 1)
nota = ("> **v2.52.0 LOCAL (CARDS QUE GIRAM, 2026-12-22, sem subir):** "
        "na galeria das Opções o card abre na **frente** (ilustração grande + nome); "
        "**confirmar (A/START) ou tocar/clicar gira o card animado** (18 quadros, "
        "largura em cosseno, lado troca no meio do giro) pro **verso com as "
        "informações** (estilo, golpes, super, história — ou como libera, se "
        "bloqueado); confirmar/tocar de novo gira de volta pra frente. Trocar de "
        "ficha volta pra frente, B sai. **Desbloqueio igual:** só zerar o Arcade "
        "jogando com o personagem (persistente, sem relock); virar o card não "
        "libera nada. Provas do framebuffer SDL real em "
        "`capturas-reais/2026-12-22-v252-card-*` (frente, meio do giro, verso, "
        "verso bloqueado e vídeo do giro de ida e volta).\n>\n")
if "v2.52.0 LOCAL" not in r:
    r = r.replace("> **v2.51.0 LOCAL", nota + "> **v2.51.0 LOCAL", 1)
readme.write_text(r, encoding="utf-8")
print("README v2.52.0 aplicado")

port = RAIZ / "port.json"
p = port.read_text(encoding="utf-8")
desc = ("v2.52.0 LOCAL (sem subir): cards que giram na galeria das Opcoes - "
        "frente com ilustracao, confirmar/toque gira animado pro verso com "
        "informacoes, confirmar gira de volta pra frente; desbloqueio "
        "continua sendo zerar o Arcade com o personagem. | ")
if "v2.52.0 LOCAL" not in p:
    p = p.replace('"desc": "', '"desc": "' + desc, 1)
port.write_text(p, encoding="utf-8")
print("port.json v2.52.0 aplicado")
