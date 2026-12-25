#!/usr/bin/env python3
"""v2.51.0 R36S/R36H (local, sem subir, 2026-12-22):
1) INTERMEDIARIO MORPH real entre poses consecutivas dos
   clips (fluxo por blocos em quarto de resolucao sobre a
   silhueta normalizada no retangulo de exibicao da luta),
   1 quadro opaco no lugar do fantasma crossfade quando a
   pose-base troca; cache LRU proprio de 64 texturas,
   pre-aquecido nos ciclos na tela VS; frame data/hitbox
   ativa intactos (snap do ativo continua seco, sem morph).
   Intermediario DERIVADO declarado: nao e desenho a mao
   nem igual ao video.
2) DIFICULDADE depois de escolher o modo (tela propria
   entre menu/formato e selecao; mesma dificuldadeOpcao
   das Opcoes, salva no config de sempre).
3) FICHAS/CARDS nas Opcoes: galeria com os 12 cards;
   bloqueado = silhueta + ???; liberado = ilustracao,
   nome de luta, nome real completo, estilo, golpes,
   super e historia resumida pt-BR. Desbloqueia ao zerar
   o Arcade jogando com ele (1x por corrida, no mesmo
   ponto da zerada/Sombra), persistente e monotonico
   (uniao sessao/slots/arquivo/placar antigo, sem relock).
4) Nomes novos exatos do Guigo (2026-12-22 19:48):
   Rafael Magrao, Jhonatan Beat Box, Kurtinho Gil,
   Jao Sequela, PV Pvoi; ficha mantem o nome real
   completo; Beat Box = estilo ritmo/beatbox, sem
   inventar rosto (visual provisorio marcado).
"""
import os, shutil, sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MAIN = os.path.join(BASE, "src/main.c")
src = open(MAIN, encoding="utf-8").read()
orig = src

def troca(velho, novo, quantas=1):
    global src
    n = src.count(velho)
    if n != quantas:
        sys.exit("FALHA troca (%d != %d): %r" % (n, quantas, velho[:90]))
    src = src.replace(velho, novo)

def troca_todas(velho, novo, minimo=1):
    global src
    n = src.count(velho)
    if n < minimo:
        sys.exit("FALHA troca_todas (%d): %r" % (n, velho[:90]))
    src = src.replace(velho, novo)
    return n

# ---------- versao ----------
troca('#define VERSAO "2.50.0"', '#define VERSAO "2.51.0"')
troca_todas('strcmp(VERSAO,"2.50.0")', 'strcmp(VERSAO,"2.51.0")', 100)
troca("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.50.0 TODOS SELECIONAVEIS + PROPORCAO DO DARKNESS""",
"""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.51.0 INTERMEDIARIO MORPH + DIFICULDADE POS-MODO +
   FICHAS/CARDS + NOMES NOVOS (local, sem subir,
   2026-12-22): toda troca de pose-base com a familia
   anterior segurada >=2 quadros mostra 1 quadro
   intermediario DERIVADO opaco (morph por fluxo de
   blocos sobre a silhueta no retangulo de exibicao,
   sem crossfade fantasma e sem repetir pose) no lugar
   do 1o quadro da pose nova; pose pura do quadro
   seguinte, snap startup->ativo seco sem morph (frame
   data/hitbox ativa intactos), cache LRU proprio de 32
   texturas com pre-aquecimento dos ciclos na tela VS.
   Nao e desenho a mao nem igual ao video. Dificuldade
   em tela propria DEPOIS de escolher o modo (mesma
   dificuldadeOpcao das Opcoes). Fichas/cards na galeria
   das Opcoes: bloqueado silhueta/???, liberado ao zerar
   o Arcade com o personagem (persistente monotonico,
   sem relock; migra do placar antigo). Nomes novos
   exatos: Rafael Magrao, Jhonatan Beat Box (ritmo/
   beatbox, sem rosto inventado), Kurtinho Gil, Jao
   Sequela, PV Pvoi; ficha com nome real completo.
   2.50.0 TODOS SELECIONAVEIS + PROPORCAO DO DARKNESS""")

# ---------- nomes/estilos dos novos ----------
troca('''static const char* CHAR_NAME[NCHAR] = {"DARKNESS","BATUTA","NUSCAS","PIU","MUSHI","ALEX",
  "JOAO","JONATHAN","RAFAEL","GIL","PV"};''',
'''static const char* CHAR_NAME[NCHAR] = {"DARKNESS","BATUTA","NUSCAS","PIU","MUSHI","ALEX",
  "JÃO","JHONATAN","RAFAEL","KURTINHO","PV PVOI"}; /* 2.51.0 nomes do Guigo */''')
troca('''  "JOAO SEQUELA","JONATHAN COUTINHO",
  "RAFAEL NAZÁRIO","GIL MARVILA JUNIOR","PAULO VITOR (PV)"};''',
'''  "JÃO SEQUELA","JHONATAN BEAT BOX",
  "RAFAEL MAGRÃO","KURTINHO GIL","PV PVOI"}; /* 2.51.0 exatos */''')
troca('''  "ESPECIAIS: DIAGNOST/UPGRADE/CONTRA",
  "ESPECIAIS: ABRACO/OMBRO/PISADA",''',
'''  "ESPECIAIS: DIAGNOST/UPGRADE/CONTRA",
  "BEATBOX: GRAVE, PALMA E CAIXA",''')
troca('''  "ESPECIAL: NEUTRO DIAGNÓSTICO, FRENTE UPGRADE, TRAS CONTRA (30)",
  "ESPECIAL: NEUTRO ABRACO, FRENTE OMBRO, TRAS PISADA (30)",''',
'''  "ESPECIAL: NEUTRO DIAGNÓSTICO, FRENTE UPGRADE, TRAS CONTRA (30)",
  "ESPECIAL BEATBOX: NEUTRO GRAVE, FRENTE PALMA, TRAS CAIXA (30)",''')
troca('''  "FORMATAÇÃO GERAL","TURNO COMPLETO","NÃO PARA DE FALAR",
  "MARVILA TOTAL","PV NO TALO"};''',
'''  "FORMATAÇÃO GERAL","BEATBOX DO TURNO","NÃO PARA DE FALAR",
  "KURTINHO TOTAL","PVOI NO TALO"}; /* 2.51.0 */''')
troca('''  "5 PECAS E FAISCAS","5 IMPACTOS DE TURNO","5 CUTUCADAS FALANDO",
  "5 PASSOS NO RITMO","5 ACELERADAS NO TALO"};''',
'''  "5 PECAS E FAISCAS","5 BATIDAS NO RITMO","5 CUTUCADAS FALANDO",
  "5 PASSOS NO RITMO","5 ACELERADAS NO TALO"};''')
# canon do teste do super acompanha os nomes novos
troca('''      "FORMATAÇÃO GERAL","TURNO COMPLETO","NÃO PARA DE FALAR",
      "MARVILA TOTAL","PV NO TALO"};''',
'''      "FORMATAÇÃO GERAL","BEATBOX DO TURNO","NÃO PARA DE FALAR",
      "KURTINHO TOTAL","PVOI NO TALO"};''')

# ---------- historias (final/vitoria) com nomes novos ----------
troca('''  "Turno completo, sem mimimi!",
  "Falei, falei e ganhei!",
  "No ritmo, até o fim!",
  "PV no talo, sem freio!",''',
'''  "Beatbox do turno, sem mimimi!",
  "Falei, falei e ganhei!",
  "No ritmo, até o fim!",
  "Pvoi no talo, sem freio!",''')
troca('''  {"João Sequela, o Agente Seco, diagnosticou",''',
'''  {"Jão Sequela, o Agente Seco, diagnosticou",''')
troca('''  {"Jonathan Coutinho trabalhou o turno todo:",
   "abraço de obra, ombro sem mimimi e a",
   "pisada de pai que tremeu o chão da praça.",
   "Gordinho, forte e sem reclamar de nada:",
   "turno completo, vitória da turma."},''',
'''  {"Jhonatan Beat Box trabalhou o turno todo",
   "no ritmo: grave, palma e caixa na boca,",
   "pisada de pai que tremeu o chão da praça.",
   "Gordinho, forte e sem reclamar de nada:",
   "beatbox do turno, vitória da turma."},''')
troca('''  {"Rafael Nazário cutucou de longe, com os",''',
'''  {"Rafael Magrão cutucou de longe, com os",''')
troca('''  {"Gil Marvila Junior entrou no ritmo da",
   "turma: passo rápido, subida limpa e a",
   "virada de ritmo na hora certa.",
   "A galera comemorou junto na praça:",
   "Marvila total, vitória de todo mundo."},''',
'''  {"Kurtinho Gil entrou no ritmo da turma:",
   "passo rápido, subida limpa e a",
   "virada de ritmo na hora certa.",
   "A galera comemorou junto na praça:",
   "Kurtinho total, vitória de todo mundo."},''')
troca('''  {"Paulo Vitor, o PV, acelerou do começo",
   "ao fim: troca de marcha, corte rápido",
   "e ninguém conseguiu acompanhar.",
   "PV no talo, sem tirar o pé:",
   "vitória acelerada pra turma inteira."},''',
'''  {"PV Pvoi acelerou do começo ao fim:",
   "troca de marcha, corte rápido",
   "e ninguém conseguiu acompanhar.",
   "Pvoi no talo, sem tirar o pé:",
   "vitória acelerada pra turma inteira."},''')

# dados da ficha (nome real, apelido/estilo, historia curta)
troca('''#define SEL_ALEATORIO NCHAR /* 1.27.0 celula ? da grade (indice 6) */''',
'''#define SEL_ALEATORIO NCHAR /* 1.27.0 celula ? da grade (indice 6) */
/* 2.51.0 FICHA TECNICA (card): nome REAL completo (o nome
   de luta e o CHAR_FULL), apelido/estilo e historia
   resumida pt-BR. Novos: visual PROVISORIO derivado sem
   folha aprovada, nenhum rosto inventado; Gil/PV e os
   demais novos marcados na ficha ate a folha A-E. */
static const char* CARD_REAL[NCHAR+1] = {
  "DARKNESS OF THE MOON","BATUTA, O BARBUDO",
  "NUSCAS SAMAMBAIA","PIU POI PANGUA (VICTOR SAGA)",
  "MUSHI SALES MUSHIMBA","ALEX FREIRE",
  "JOÃO MONTEIRO","JONATHAN COUTINHO","RAFAEL NAZARIO",
  "GIL MARVILA JUNIOR","PAULO VITOR","SOMBRA"};
static const char* CARD_APELIDO[NCHAR+1] = {
  "O DAS GARRAS DAS TREVAS","O BARBUDO DO DEATH METAL",
  "O GIRO SAMAMBAIA","O DO BEAT E DO QUACK",
  "O JUDÔ QUE FALA MUITO","O QUE SOME PELAS COSTAS",
  "O AGENTE SECO","O BEAT BOX DO TURNO",
  "O MAGRÃO CHATO","O DO RITMO DA TURMA",
  "O ACELERADO","O CHEFÃO DAS TREVAS"};
static const char* CARD_ESTILO[NCHAR+1] = {
  "Rushdown de garras: sequencia de 3, a 2a baixa e a 3a derruba.",
  "Tanque lento: Punho Sismico de longe e peso de perto.",
  "Giro Samambaia: avanca girando, 2 acertos, troca de lado.",
  "Beat aceso: o 3o uso do especial acende e derruba.",
  "Agarrador de judo: de perto nao defende, joga longe.",
  "Some pelas costas: some e ataca por tras, dramatico.",
  "Zoner tecnico: diagnostico, upgrade e contra secos.",
  "Beatbox pesado: grave, palma e caixa no ritmo do turno.",
  "Keepaway magrao: cutuca de longe falando sem parar.",
  "All-rounder de ritmo: passo, subida e virada limpos.",
  "Rushdown veloz: acelerado, marcha e corte sem freio.",
  "Copia o estilo de quem enfrenta, em versao das trevas."};
static const char* CARD_HISTORIA[NCHAR+1][2] = {
  {"Cabelao cacheado roxo e garras das trevas:","vence pelo sonho de dez anos, com a turma."},
  {"Barbudo do death metal e punk:","o riff final ecoa na Usina do Metal."},
  {"Entende de computacao e gira sem se prender:","ninguem sabe de onde vem o proximo chute."},
  {"Rap, rimas e producao, bobo e de mordomia:","no fim, um quack de pato do nada. Qua!"},
  {"Falante, birrento, inteligente e talentoso:","o drama passa, o talento fica, amigo!"},
  {"Dramatico e poser do rock, estressa com bobeira:","dessa vez ele ficou ate o fim, sem pose."},
  {"Chato e esnobe, joga as coisas na cara,","mas foi quem mais ajudou a turma a chegar."},
  {"Trabalhador sem mimimi, pai orgulhoso:","faz o beat com a boca e cumpre o turno."},
  {"Magrão chato pra caramba, membros compridos:","cutuca de longe e nao para de falar."},
  {"Entrou no ritmo da turma na praca:","passo rapido e virada na hora certa."},
  {"Acelerado do comeco ao fim, sem tirar o pe:","ninguem acompanha a troca de marcha dele."},
  {"A sombra de quem ousar enfrenta-la:","olhos vermelhos no corredor escuro."}};''')

# ---------- intermediario morph (modulo apos spriteTex) ----------
MORPH_C = r'''
/* ---------- 2.51.0 INTERMEDIARIO MORPH ENTRE POSES ----------
   O Guigo cobrou (2026-12-22 19:39-19:41): animacoes
   pulando pose a pose, sem quadros do meio. Os clips ja
   tem subquadros com transformacao interpolada, mas a
   POSE-BASE salta. Aqui nasce um quadro intermediario
   DERIVADO de verdade entre a pose anterior e a nova:
   as duas sao normalizadas pro retangulo de exibicao da
   luta (altura 274, ancora no corpo, pes no chao, mesma
   larguraPose/alturaPose do desenho), o fluxo optico
   por blocos (quarto de resolucao, busca 19x19, bloco
   6x6) estima o deslocamento de cada membro e o quadro
   do meio deforma as duas silhuetas ate metade do
   caminho e funde a cor ja alinhada: UMA silhueta opaca
   no meio, sem crossfade fantasma e sem repetir pose.
   Ele ocupa o 1o quadro da pose nova (a pose pura vem
   do quadro seguinte, o fantasma some nessa transicao)
   e NUNCA entra no snap startup->ativo nem nos quadros
   ativos do golpe: frame data/hitbox ativa intactos.
   Cache LRU proprio de 32 texturas (fora do TEX_MAX das
   poses), geracao medida em morphMsMax e pre-aquecida
   nos ciclos de locomocao/idle na tela VS (preload).
   Honestidade: intermediario derivado por fluxo, nao e
   desenho a mao quadro a quadro nem igual ao video; o
   visual aprovado das poses nao muda. */
#define MORPH_MAX 64
#define MORPH_W_MAX 448
#define MORPH_H_MAX 320
typedef struct { int ch,a,b,w,h,offX,offY,uso;
                 SDL_Texture*t; } MorphTex;
static MorphTex morphCache[MORPH_MAX];
static int morphRelogio,morphTotal;
static long morphBytes,morphGeracoes,morphAcertos,morphFalhas;
static double morphMsMax,morphMsTotal;
static float morphSaltoAnt,morphSaltoMeioA,morphSaltoMeioB;
static unsigned char morphCanvasA[MORPH_W_MAX*MORPH_H_MAX*4];
static unsigned char morphCanvasB[MORPH_W_MAX*MORPH_H_MAX*4];
static unsigned char morphSaida[MORPH_W_MAX*MORPH_H_MAX*4];
static float morphFx[MORPH_W_MAX*MORPH_H_MAX];
static float morphFy[MORPH_W_MAX*MORPH_H_MAX];
static float morphFeatA[112*80*4],morphFeatB[112*80*4];
static float morphGridX[40*30],morphGridY[40*30];
static float morphGridC[40*30],morphGridT[40*30];
/* pixels do PNG da pose (mesma reserva do spriteTex:
   pose-base da familia, depois idle) */
static unsigned char* morphPixelsPose(int ch,int pose,
                                      int*ow,int*oh){
  char path[768]; int tent;
  for(tent=0;tent<3;tent++){
    int p=tent==0?pose:(tent==1?poseBaseB(pose):POSE_IDLE);
    FILE*f; size_t n; unsigned w=0,h=0; unsigned char*px=NULL;
    LodePNGState st;
    if(tent==1&&p==pose) continue;
    snprintf(path,sizeof path,"%s/sprites/%s/skin1/%s.png",
             baseDir,CHAR_DIR[ch],POSE_NAME[p]);
    f=fopen(path,"rb"); if(!f) continue;
    n=fread(dadosPNG,1,PNG_MAX_BYTES+1,f); fclose(f);
    if(n>PNG_MAX_BYTES) continue;
    lodepng_state_init(&st);
    if(lodepng_inspect(&w,&h,&st,dadosPNG,n)!=0||
       !pngDimensaoSadia(w,h)){
      lodepng_state_cleanup(&st); continue; }
    lodepng_state_cleanup(&st);
    if(lodepng_decode32(&px,&w,&h,dadosPNG,n)!=0||!px){
      free(px); continue; }
    *ow=(int)w; *oh=(int)h; return px;
  }
  return NULL;
}
/* desenha a pose normalizada (premultiplicado) no canvas */
static void morphNormaliza(unsigned char*canvas,int W,int H,
                           int ox,int oy,int ch,int pose){
  int iw=0,ih=0,dh,dw,anc,x0,y0,x,y;
  unsigned char*img=morphPixelsPose(ch,pose,&iw,&ih);
  if(!img) return;
  dh=alturaPose(ch,pose,274); dw=larguraPose(ch,pose,dh);
  anc=ancoraPose(ch,pose);
  x0=ox-dw*anc/100; y0=oy-dh;
  for(y=0;y<dh;y++){
    float sy=((y+0.5f)*ih/dh)-0.5f;
    int y1=(int)floor((double)sy); float fy=sy-y1;
    for(x=0;x<dw;x++){
      float sx=((x+0.5f)*iw/dw)-0.5f;
      int x1=(int)floor((double)sx),cx=x0+x,cy=y0+y,c;
      float fx=sx-x1;
      unsigned char*dst;
      if(cx<0||cy<0||cx>=W||cy>=H) continue;
      dst=canvas+(cy*W+cx)*4;
      for(c=0;c<4;c++){
        float v=0; int dx,dy;
        for(dy=0;dy<2;dy++) for(dx=0;dx<2;dx++){
          int px=x1+dx,py=y1+dy; float peso;
          if(px<0||py<0||px>=iw||py>=ih) continue;
          peso=(dx?fx:1-fx)*(dy?fy:1-fy);
          v+=peso*img[(py*iw+px)*4+c];
        }
        dst[c]=(unsigned char)(v+0.5f);
      }
      /* premultiplica a cor pelo alfa amostrado */
      { float a=dst[3]/255.0f;
        dst[0]=(unsigned char)(dst[0]*a+0.5f);
        dst[1]=(unsigned char)(dst[1]*a+0.5f);
        dst[2]=(unsigned char)(dst[2]*a+0.5f); }
    }
  }
  free(img);
}
/* caracteristica em quarto de resolucao: cor premulti-
   plicada + alfa x1,5 (a silhueta manda no fluxo) */
static void morphCaracteristica(const unsigned char*canvas,
                                int W,int H,float*feat,
                                int fw,int fh){
  int x,y,c;
  for(y=0;y<fh;y++) for(x=0;x<fw;x++){
    float soma[4]={0,0,0,0}; int n=0,dx,dy;
    for(dy=0;dy<4;dy++) for(dx=0;dx<4;dx++){
      int px=x*4+dx,py=y*4+dy;
      if(px>=W||py>=H) continue;
      for(c=0;c<4;c++) soma[c]+=canvas[(py*W+px)*4+c];
      n++;
    }
    for(c=0;c<3;c++) feat[(y*fw+x)*4+c]=n?soma[c]/n:0;
    feat[(y*fw+x)*4+3]=n?soma[3]/n*1.5f:0;
  }
}
static void morphBorraGrade(float*v,const float*conf,
                            int gw,int gh,float*tmp){
  int x,y,passo;
  for(passo=0;passo<2;passo++){
    for(y=0;y<gh;y++) for(x=0;x<gw;x++){
      float num=0,den=0; int dx,dy;
      for(dy=-1;dy<=1;dy++) for(dx=-1;dx<=1;dx++){
        int px=x+dx,py=y+dy; float peso;
        if(px<0||py<0||px>=gw||py>=gh) continue;
        peso=conf[py*gw+px];
        num+=v[py*gw+px]*peso; den+=peso;
      }
      tmp[y*gw+x]=den>0.0001f?num/den:0;
    }
    memcpy(v,tmp,(size_t)gw*gh*sizeof(float));
  }
}
static void morphBorraFluxo(float*v,int W,int H){
  static float tmp[MORPH_W_MAX*MORPH_H_MAX];
  int x,y,d;
  for(y=0;y<H;y++) for(x=0;x<W;x++){
    float soma=0; int n=0;
    for(d=-4;d<=4;d++){ int px=x+d;
      if(px<0||px>=W) continue;
      soma+=v[y*W+px]; n++; }
    tmp[y*W+x]=soma/n;
  }
  for(y=0;y<H;y++) for(x=0;x<W;x++){
    float soma=0; int n=0;
    for(d=-4;d<=4;d++){ int py=y+d;
      if(py<0||py>=H) continue;
      soma+=tmp[py*W+x]; n++; }
    v[y*W+x]=soma/n;
  }
}
static void morphAmostra4(const unsigned char*canvas,int W,int H,
                          float x,float y,float out[4]){
  int x1=(int)floor((double)x),y1=(int)floor((double)y);
  float fx=x-x1,fy=y-y1; int dx,dy,c;
  out[0]=out[1]=out[2]=out[3]=0;
  for(dy=0;dy<2;dy++) for(dx=0;dx<2;dx++){
    int px=x1+dx,py=y1+dy; float peso;
    const unsigned char*s;
    if(px<0||py<0||px>=W||py>=H) continue;
    peso=(dx?fx:1-fx)*(dy?fy:1-fy);
    s=canvas+(py*W+px)*4;
    for(c=0;c<4;c++) out[c]+=peso*s[c];
  }
}
static float morphSaltoSilhueta(const unsigned char*X,
                                const unsigned char*Y,int n){
  long uniao=0,dif=0; int i;
  for(i=0;i<n;i++){
    int a=X[i*4+3]>127,b=Y[i*4+3]>127;
    if(a||b) uniao++;
    if(a!=b) dif++;
  }
  return uniao?(float)dif/(float)uniao:0;
}
/* gera a textura do intermediario A->B (t=0,5) ou NULL */
static MorphTex* morphGera(int ch,int a,int b){
  int dhA,dhB,dwA,dwB,ancA,ancB,esqA,esqB,esq,dir,topo,W,H,ox,oy;
  int fw,fh,gw,gh,gx,gy,x,y,i,vitima=-1;
  Uint64 ini,freq; MorphTex*m;
  dhA=alturaPose(ch,a,274); dwA=larguraPose(ch,a,dhA);
  ancA=ancoraPose(ch,a); esqA=-dwA*ancA/100;
  dhB=alturaPose(ch,b,274); dwB=larguraPose(ch,b,dhB);
  ancB=ancoraPose(ch,b); esqB=-dwB*ancB/100;
  esq=(esqA<esqB?esqA:esqB)-6;
  dir=(esqA+dwA>esqB+dwB?esqA+dwA:esqB+dwB)+6;
  topo=-(dhA>dhB?dhA:dhB)-6;
  W=dir-esq; H=6-topo; ox=-esq; oy=-topo;
  if(W<8||H<8||W>MORPH_W_MAX||H>MORPH_H_MAX){
    morphFalhas++; return NULL; }
  ini=SDL_GetPerformanceCounter();
  memset(morphCanvasA,0,(size_t)W*H*4);
  memset(morphCanvasB,0,(size_t)W*H*4);
  morphNormaliza(morphCanvasA,W,H,ox,oy,ch,a);
  morphNormaliza(morphCanvasB,W,H,ox,oy,ch,b);
  fw=(W+3)/4; fh=(H+3)/4;
  morphCaracteristica(morphCanvasA,W,H,morphFeatA,fw,fh);
  morphCaracteristica(morphCanvasB,W,H,morphFeatB,fw,fh);
  /* fluxo por blocos: bloco 6, passo 3, busca +-9
     (quarto de resolucao = deslocamento de ate 36px) */
  gw=0; gh=0;
  for(gy=0;gy+6<=fh;gy+=3) gh++;
  for(gx=0;gx+6<=fw;gx+=3) gw++;
  if(gw<1||gh<1||gw>40||gh>30){ morphFalhas++; return NULL; }
  for(gy=0;gy<gh;gy++) for(gx=0;gx<gw;gx++){
    int bx=gx*3,by=gy*3,dx,dy,c,melhorDx=0,melhorDy=0;
    float alfaMax=0,melhor=1e18f;
    for(dy=0;dy<6;dy++) for(dx=0;dx<6;dx++){
      float al=morphFeatA[((by+dy)*fw+bx+dx)*4+3];
      if(al>alfaMax) alfaMax=al;
    }
    if(alfaMax<12){
      morphGridX[gy*gw+gx]=0; morphGridY[gy*gw+gx]=0;
      morphGridC[gy*gw+gx]=0; continue;
    }
    for(dy=-8;dy<=8;dy++) for(dx=-8;dx<=8;dx++){
      float soma=0; int fora=0;
      for(y=0;y<6&&!fora;y++) for(x=0;x<6;x++){
        int px=bx+x+dx,py=by+y+dy;
        const float*fa=&morphFeatA[((by+y)*fw+bx+x)*4];
        if(px<0||py<0||px>=fw||py>=fh){
          soma+=fa[0]+fa[1]+fa[2]+fa[3];
        } else {
          const float*fb=&morphFeatB[(py*fw+px)*4];
          for(c=0;c<4;c++){
            float d=fa[c]-fb[c]; soma+=d<0?-d:d;
          }
        }
        if(soma>=melhor){ fora=1; break; }
      }
      if(soma<melhor){ melhor=soma; melhorDx=dx; melhorDy=dy; }
    }
    morphGridX[gy*gw+gx]=melhorDx*4.0f;
    morphGridY[gy*gw+gx]=melhorDy*4.0f;
    morphGridC[gy*gw+gx]=1.0f/(1.0f+(melhor/144.0f)/14.0f);
  }
  morphBorraGrade(morphGridX,morphGridC,gw,gh,morphGridT);
  morphBorraGrade(morphGridY,morphGridC,gw,gh,morphGridT);
  /* sobe o fluxo pro canvas e borra (sigma ~4) */
  for(y=0;y<H;y++) for(x=0;x<W;x++){
    float gu=((x+0.5f)/4.0f-3.0f)/3.0f;
    float gv=((y+0.5f)/4.0f-3.0f)/3.0f;
    int x1,y1; float fx,fy;
    if(gu<0) gu=0; if(gu>gw-1) gu=gw-1.001f;
    if(gv<0) gv=0; if(gv>gh-1) gv=gh-1.001f;
    x1=(int)gu; y1=(int)gv; fx=gu-x1; fy=gv-y1;
    if(x1>gw-2) x1=gw-2; if(y1>gh-2) y1=gh-2;
    if(x1<0) x1=0; if(y1<0) y1=0;
    morphFx[y*W+x]=
      morphGridX[y1*gw+x1]*(1-fx)*(1-fy)+
      morphGridX[y1*gw+x1+1]*fx*(1-fy)+
      morphGridX[(y1+1)*gw+x1]*(1-fx)*fy+
      morphGridX[(y1+1)*gw+x1+1]*fx*fy;
    morphFy[y*W+x]=
      morphGridY[y1*gw+x1]*(1-fx)*(1-fy)+
      morphGridY[y1*gw+x1+1]*fx*(1-fy)+
      morphGridY[(y1+1)*gw+x1]*(1-fx)*fy+
      morphGridY[(y1+1)*gw+x1+1]*fx*fy;
  }
  morphBorraFluxo(morphFx,W,H);
  morphBorraFluxo(morphFy,W,H);
  /* quadro do meio: deforma A e B ate metade e funde a
     cor ja alinhada; alfa = uniao das silhuetas deformadas
     (uma silhueta opaca, sem fantasma) */
  for(y=0;y<H;y++) for(x=0;x<W;x++){
    float fx=morphFx[y*W+x],fy=morphFy[y*W+x];
    float pa[4],pb[4],alfa,den;
    unsigned char*dst=&morphSaida[(y*W+x)*4];
    morphAmostra4(morphCanvasA,W,H,x-fx*0.5f,y-fy*0.5f,pa);
    morphAmostra4(morphCanvasB,W,H,x+fx*0.5f,y+fy*0.5f,pb);
    alfa=pa[3]>pb[3]?pa[3]:pb[3];
    den=(pa[3]+pb[3])*0.5f;
    if(alfa<24){ dst[0]=dst[1]=dst[2]=dst[3]=0; continue; }
    for(i=0;i<3;i++){
      /* pa/pb premultiplicados: (pa+pb)/2 / (alfaMedio/255) */
      float v=den>0.001f?(pa[i]+pb[i])*0.5f/(den/255.0f):0;
      dst[i]=(unsigned char)clampf(v,0,255);
    }
    dst[3]=(unsigned char)clampf(alfa,0,255);
  }
  morphSaltoAnt=morphSaltoSilhueta(morphCanvasA,morphCanvasB,W*H);
  morphSaltoMeioA=morphSaltoSilhueta(morphCanvasA,morphSaida,W*H);
  morphSaltoMeioB=morphSaltoSilhueta(morphSaida,morphCanvasB,W*H);
  /* vaga no cache LRU proprio */
  for(i=0;i<MORPH_MAX;i++) if(!morphCache[i].t){ vitima=i; break; }
  if(vitima<0){
    int melhorUso=0x7fffffff;
    for(i=0;i<MORPH_MAX;i++)
      if(morphCache[i].uso<melhorUso){
        melhorUso=morphCache[i].uso; vitima=i; }
    SDL_DestroyTexture(morphCache[vitima].t);
    morphBytes-=(long)morphCache[vitima].w*morphCache[vitima].h*4;
    morphCache[vitima].t=NULL; morphTotal--;
  }
  m=&morphCache[vitima];
  m->t=SDL_CreateTexture(ren,SDL_PIXELFORMAT_RGBA32,
                         SDL_TEXTUREACCESS_STATIC,W,H);
  if(m->t&&SDL_UpdateTexture(m->t,NULL,morphSaida,W*4)!=0){
    SDL_DestroyTexture(m->t); m->t=NULL; }
  if(!m->t){
    m->t=SDL_CreateTexture(ren,SDL_PIXELFORMAT_RGBA32,
                           SDL_TEXTUREACCESS_STREAMING,W,H);
    if(m->t&&SDL_UpdateTexture(m->t,NULL,morphSaida,W*4)!=0){
      SDL_DestroyTexture(m->t); m->t=NULL; }
  }
  if(!m->t){ morphFalhas++; return NULL; }
  SDL_SetTextureBlendMode(m->t,SDL_BLENDMODE_BLEND);
  m->ch=ch; m->a=a; m->b=b; m->w=W; m->h=H;
  m->offX=esq; m->offY=topo; m->uso=++morphRelogio;
  morphTotal++; morphBytes+=(long)W*H*4; morphGeracoes++;
  freq=SDL_GetPerformanceFrequency();
  if(freq){
    double ms=(double)(SDL_GetPerformanceCounter()-ini)*1000.0/
              (double)freq;
    morphMsTotal+=ms;
    if(ms>morphMsMax) morphMsMax=ms;
  }
  return m;
}
static MorphTex* morphTex(int ch,int a,int b){
  int i;
  if(ch<0||ch>CH_SOMBRA||a<0||a>=NPOSE||b<0||b>=NPOSE||a==b)
    return NULL;
  for(i=0;i<MORPH_MAX;i++)
    if(morphCache[i].t&&morphCache[i].ch==ch&&
       morphCache[i].a==a&&morphCache[i].b==b){
      morphCache[i].uso=++morphRelogio; morphAcertos++;
      return &morphCache[i];
    }
  return morphGera(ch,a,b);
}
static int morphEmCache(int ch,int a,int b){
  int i;
  for(i=0;i<MORPH_MAX;i++)
    if(morphCache[i].t&&morphCache[i].ch==ch&&
       morphCache[i].a==a&&morphCache[i].b==b) return 1;
  return 0;
}
'''
troca("/* ---------- entrada ---------- */",
      MORPH_C + "\n/* ---------- entrada ---------- */")

# ---------- Fighter: relogios da familia/morph ----------
# relogios do morph FORA do Fighter (snapshot 3380 intacto)
troca("static Fighter F[2];",
"""static Fighter F[2];
/* 2.51.0 relogios do morph FORA do Fighter: o snapshot do
   replay (3380) nao muda de tamanho nem de formato */
static int morphFamT[2]={99,99},morphFamAntT[2]={99,99};
static int morphPoseF[2]={-1,-1};
static int morphLado(Fighter*f){ return f==&F[1]?1:0; }""")
troca("""  for(p=0;p<2;p++){ int atual=poseAtual(&F[p]);
    if(atual!=F[p].poseVista){ F[p].poseAnt=F[p].poseVista;
      F[p].poseVista=atual; F[p].poseTransT=0; }
    else if(F[p].poseTransT<99) F[p].poseTransT++;
  }""",
"""  for(p=0;p<2;p++){ int atual=poseAtual(&F[p]);
    if(atual!=F[p].poseVista){
      /* 2.51.0 morph: guarda quanto a pose-base anterior
         ficou na tela (familia segurada >=2 quadros) */
      if(poseBaseB(atual)!=poseBaseB(F[p].poseVista)){
        morphFamAntT[p]=morphFamT[p];
        morphFamT[p]=0;
      } else if(morphFamT[p]<99) morphFamT[p]++;
      F[p].poseAnt=F[p].poseVista;
      F[p].poseVista=atual; F[p].poseTransT=0; }
    else { if(F[p].poseTransT<99) F[p].poseTransT++;
      if(morphFamT[p]<99) morphFamT[p]++; }
  }""")
troca("  f->poseAnt=f->poseVista=POSE_IDLE; f->poseTransT=99; f->pousoT=99;",
"""  f->poseAnt=f->poseVista=POSE_IDLE; f->poseTransT=99; f->pousoT=99;
  morphFamT[morphLado(f)]=morphFamAntT[morphLado(f)]=99;
  morphPoseF[morphLado(f)]=-1; /* 2.51.0 */""")

# ---------- desenho: morph no 1o quadro da pose nova ----------
troca("static void desenhaLutador(Fighter*f,int altura){",
"""/* 2.51.0 pode mostrar o intermediario morph nesta troca?
   So no 1o quadro da pose nova, com a pose-base anterior
   segurada >=2 quadros, fora da virada e do snap/ativo
   do golpe (alfaInbetween==0 e o snap seco de sempre;
   quadro ativo nunca vira morph: hitbox legivel). */
static int morphPode(Fighter*f,int pose){
  if(f->poseTransT!=0||f->poseAnt==pose) return 0;
  if(poseBaseB(f->poseAnt)==poseBaseB(pose)) return 0;
  if(morphFamAntT[morphLado(f)]<1) return 0;
  if(f->viraT<VIRAR_FRAMES) return 0;
  if(alfaInbetween(f,f->poseAnt,pose,0)<=0) return 0;
  if(f->act==ACT_PUNCH||f->act==ACT_KICK||
     f->act==ACT_SPECIAL||f->act==ACT_GARRA||
     f->act==ACT_SUPER){
    Golpe g=golpeLutador(f);
    if(f->actT>=g.startup&&f->actT<g.startup+g.active)
      return 0;
  }
  return 1;
}
static void desenhaLutador(Fighter*f,int altura){""")
troca("""  anc=ancoraPose(chD,pose);
  dx=f->facing>0? (int)f->x-dw*anc/100 : (int)f->x-dw*(100-anc)/100;
  dy=FLOOR_Y-dh+(int)f->y;   /* pes no chao (pose caida rente ao chao) */""",
"""  anc=ancoraPose(chD,pose);
  dx=f->facing>0? (int)f->x-dw*anc/100 : (int)f->x-dw*(100-anc)/100;
  dy=FLOOR_Y-dh+(int)f->y;   /* pes no chao (pose caida rente ao chao) */
  /* 2.51.0 intermediario morph: 1 quadro opaco entre a
     pose anterior e a nova (a pura vem do proximo), com
     a mesma transformacao do clip por cima; reflexo,
     rim, rastro e flash usam a mesma textura */
  if(morphPode(f,pose)){
    MorphTex*m=morphTex(chD,f->poseAnt,pose);
    if(m){
      t=m->t;
      dw=m->w*altura/274; dh=m->h*altura/274;
      dx=f->facing>0?(int)f->x+m->offX*altura/274
                    :(int)f->x-(m->w+m->offX)*altura/274;
      dy=FLOOR_Y+(int)f->y+m->offY*altura/274;
      anc=m->w?(-m->offX)*100/m->w:50;
      morphPoseF[morphLado(f)]=pose;
    }
  }""")
troca("  { int alfaIb=alfaInbetween(f,f->poseAnt,pose,f->poseTransT);",
"""  { int alfaIb=alfaInbetween(f,f->poseAnt,pose,f->poseTransT);
    if(morphPoseF[morphLado(f)]==pose&&f->poseTransT<4) alfaIb=0; /* 2.51.0
      morph ja fez a transicao: sem fantasma crossfade */""")

# ---------- pre-aquecimento dos ciclos na tela VS ----------
troca("static void vsAtualiza(void){\n  preloadParPasso();",
"""/* 2.51.0 pre-aquece os intermediarios dos ciclos que
   rodam o tempo todo (andar/correr/idle/pulo/agachar/
   bloquear/taunt/vitoria) pros dois lutadores, 1 por
   quadro da tela VS: na luta o morph dos ciclos ja esta
   no cache e nao gera nada no meio do quadro. Fora dos
   ciclos, a 1a ocorrencia gera uma vez e fica no LRU. */
static const int MORPH_PRE[][2]={
  {POSE_ANDAR_B,POSE_ANDAR15},{POSE_ANDAR15_B,POSE_ANDAR2},
  {POSE_ANDAR2_B,POSE_ANDAR25},{POSE_ANDAR25_B,POSE_ANDAR3},
  {POSE_ANDAR3_B,POSE_ANDAR25},{POSE_ANDAR25_B,POSE_ANDAR2},
  {POSE_ANDAR2_B,POSE_ANDAR15},{POSE_ANDAR15_B,POSE_ANDAR},
  {POSE_CORRER_B,POSE_CORRER15},{POSE_CORRER15_B,POSE_CORRER2},
  {POSE_CORRER2_B,POSE_CORRER25},{POSE_CORRER25_B,POSE_CORRER3},
  {POSE_CORRER3_B,POSE_CORRER25},{POSE_CORRER25_B,POSE_CORRER2},
  {POSE_CORRER2_B,POSE_CORRER15},{POSE_CORRER15_B,POSE_CORRER},
  {POSE_IDLE_B,POSE_IDLE15},{POSE_IDLE15_B,POSE_IDLE2},
  {POSE_IDLE2_B,POSE_IDLE25},{POSE_IDLE25_B,POSE_IDLE3},
  {POSE_IDLE3_B,POSE_IDLE25},{POSE_IDLE25_B,POSE_IDLE2},
  {POSE_IDLE2_B,POSE_IDLE15},{POSE_IDLE15_B,POSE_IDLE},
  {POSE_PULAR_B,POSE_PULAR},{POSE_PULAR15_B,POSE_PULAR2},
  {POSE_PULAR2_B,POSE_PULAR25},{POSE_PULAR25_B,POSE_PULAR},
  {POSE_AGACH_B,POSE_AGACH15},{POSE_AGACH15_B,POSE_AGACH2},
  {POSE_AGACH2_B,POSE_AGACH25},{POSE_AGACH25_B,POSE_AGACH},
  {POSE_BLOQ_B,POSE_BLOQ15},{POSE_BLOQ15_B,POSE_BLOQ2},
  {POSE_BLOQ2_B,POSE_BLOQ25},{POSE_BLOQ25_B,POSE_BLOQ},
  {POSE_TAUNT_B,POSE_TAUNT15},{POSE_TAUNT15_B,POSE_TAUNT2},
  {POSE_TAUNT25_B,POSE_TAUNT},{POSE_VITORIA_B,POSE_VITORIA15},
  {POSE_VITORIA15_B,POSE_VITORIA2},{POSE_VITORIA25_B,POSE_VITORIA}};
#define MORPH_PRE_N ((int)(sizeof MORPH_PRE/sizeof MORPH_PRE[0]))
static int morphPreIdx,morphPreCh[2]={-1,-1};
static void morphPreaquecePasso(void){
  int lado,idx;
  if(!preloadLiberado) return;
  if(morphPreCh[0]!=F[0].ch||morphPreCh[1]!=F[1].ch){
    morphPreCh[0]=F[0].ch; morphPreCh[1]=F[1].ch;
    morphPreIdx=0;
  }
  if(morphPreIdx>=MORPH_PRE_N*2) return;
  lado=morphPreIdx%2; idx=morphPreIdx/2; morphPreIdx++;
  if(!morphEmCache(F[lado].ch,MORPH_PRE[idx][0],MORPH_PRE[idx][1]))
    morphTex(F[lado].ch,MORPH_PRE[idx][0],MORPH_PRE[idx][1]);
}
static void vsAtualiza(void){
  preloadParPasso();
  morphPreaquecePasso(); /* 2.51.0 */""")

# ---------- fichas/cards: persistencia monotonica ----------
troca("""typedef struct { int existe,zeradas;
                 int desafios[12][5]; int sobrev[4]; } SlotSave; /* 2.38.0 */""",
"""typedef struct { int existe,zeradas;
                 int desafios[12][5]; int sobrev[4];
                 int cards[12]; } SlotSave; /* 2.51.0 +cards */""")
troca("static void slotSincronizaAtivo(void){",
"""static int cardsLiberados[12]; /* 2.51.0 def. abaixo */
static void cardsUne(int destino[12],const int origem[12]);
static void slotSincronizaAtivo(void){""")
troca("static int sombraDesbloqueada(void){ return zeradasArcade>0; }",
"""static int sombraDesbloqueada(void){ return zeradasArcade>0; }
/* 2.51.0 FICHAS/CARDS: liberadas ao zerar o Arcade
   jogando com o personagem (indice 11 = Sombra).
   Monotonico igual as zeradas: vale a uniao entre
   sessao, os 3 slots, o arquivo e o placar antigo;
   trocar de slot nunca relocka. Save antigo sem a
   chave migra com os cards que o placar prova
   (venceu=1 com aquele lutador) e o resto bloqueado;
   a Sombra apos a 1a zerada nao muda. */
static int cardLiberadoNovo=-1; /* indice liberado nesta corrida */
static int cardsConta(void){
  int i,n=0; for(i=0;i<12;i++) if(cardsLiberados[i]) n++;
  return n; }
static void cardsFormata(const int cards[12],char out[13]){
  int i; for(i=0;i<12;i++) out[i]=cards[i]?'1':'0';
  out[12]=0; }
static int cardsParse(const char*q,int cards[12]){
  int i,n=0;
  while(q[n]=='0'||q[n]=='1') n++;
  if(n!=12) return 0;
  if(q[n]!=0&&!(q[n]=='\\r'&&q[n+1]==0)) return 0;
  for(i=0;i<12;i++) cards[i]=q[i]=='1';
  return 1; }
static void cardsUne(int destino[12],const int origem[12]){
  int i; for(i=0;i<12;i++) if(origem[i]) destino[i]=1; }""")
troca("""  slotsSave[slotAtivo].sobrev[0]=sobrevivenciaRecordeOndas;
  slotsSave[slotAtivo].sobrev[1]=sobrevivenciaRecordePontos;
  slotsSave[slotAtivo].sobrev[2]=sobrevivenciaRecordeLutador;
  slotsSave[slotAtivo].sobrev[3]=sobrevivenciaRecordeDificuldade;
}""",
"""  slotsSave[slotAtivo].sobrev[0]=sobrevivenciaRecordeOndas;
  slotsSave[slotAtivo].sobrev[1]=sobrevivenciaRecordePontos;
  slotsSave[slotAtivo].sobrev[2]=sobrevivenciaRecordeLutador;
  slotsSave[slotAtivo].sobrev[3]=sobrevivenciaRecordeDificuldade;
  for(s=0;s<SAVE_SLOTS;s++) /* 2.51.0 cards: uniao, sem relock */
    cardsUne(cardsLiberados,slotsSave[s].cards);
  cardsUne(slotsSave[slotAtivo].cards,cardsLiberados);
}""")
# slotLinhaParse: chave de cards por slot
troca("""    snprintf(chave,sizeof chave,
             "slot%d_sobrevivencia_recorde=",n+1);
    if(strncmp(linha,chave,strlen(chave))==0){
      if(slotSobrevParse(linha+strlen(chave),
                         slots[n].sobrev)) *viuSlot=1;
      return 1; }""",
"""    snprintf(chave,sizeof chave,
             "slot%d_sobrevivencia_recorde=",n+1);
    if(strncmp(linha,chave,strlen(chave))==0){
      if(slotSobrevParse(linha+strlen(chave),
                         slots[n].sobrev)) *viuSlot=1;
      return 1; }
    snprintf(chave,sizeof chave,"slot%d_cards_liberados=",n+1);
    if(strncmp(linha,chave,strlen(chave))==0){
      if(cardsParse(linha+strlen(chave),slots[n].cards))
        *viuSlot=1;
      return 1; }""")
# salvaConfig: chaves novas no fim
troca("""  char dzSlot[SAVE_SLOTS][61]; int s,salvou;""",
"""  char dzSlot[SAVE_SLOTS][61]; char cdSlot[SAVE_SLOTS][13];
  char cdTopo[13]; int s,salvou;""")
troca("""  for(s=0;s<SAVE_SLOTS;s++) slotFormataDesafios(s,dzSlot[s]);""",
"""  for(s=0;s<SAVE_SLOTS;s++){ slotFormataDesafios(s,dzSlot[s]);
    cardsFormata(slotsSave[s].cards,cdSlot[s]); }
  cardsFormata(cardsLiberados,cdTopo);""")
troca("""            "slot3_existe=%d\\nslot3_zeradas_arcade=%d\\n"
            "slot3_desafios_feitos=%s\\n"
            "slot3_sobrevivencia_recorde=%d,%d,%d,%d\\n",""",
"""            "slot3_existe=%d\\nslot3_zeradas_arcade=%d\\n"
            "slot3_desafios_feitos=%s\\n"
            "slot3_sobrevivencia_recorde=%d,%d,%d,%d\\n"
            /* 2.51.0 fichas/cards (chaves no fim: versao
               antiga le o resto e ignora estas) */
            "cards_liberados=%s\\n"
            "slot1_cards_liberados=%s\\n"
            "slot2_cards_liberados=%s\\n"
            "slot3_cards_liberados=%s\\n",""")
troca("""          slotsSave[2].sobrev[0],slotsSave[2].sobrev[1],
          slotsSave[2].sobrev[2],slotsSave[2].sobrev[3]);""",
"""          slotsSave[2].sobrev[0],slotsSave[2].sobrev[1],
          slotsSave[2].sobrev[2],slotsSave[2].sobrev[3],
          cdTopo,cdSlot[0],cdSlot[1],cdSlot[2]);""")
# carregaConfig: parse + uniao
troca("""  SlotSave slotsArquivo[SAVE_SLOTS];
  for(s=0;s<SAVE_SLOTS;s++) slotSaveLimpa(&slotsArquivo[s]);""",
"""  SlotSave slotsArquivo[SAVE_SLOTS];
  int cardsArquivo[12]={0};
  for(s=0;s<SAVE_SLOTS;s++) slotSaveLimpa(&slotsArquivo[s]);""")
troca("""    else if(configInt(linha,"zeradas_arcade",&v))
      zeradasArcade=clampi(v,0,999999); /* 2.28.0 */""",
"""    else if(configInt(linha,"zeradas_arcade",&v))
      zeradasArcade=clampi(v,0,999999); /* 2.28.0 */
    else if(strncmp(linha,"cards_liberados=",16)==0)
      cardsParse(linha+16,cardsArquivo); /* 2.51.0 */""")
troca("""    configMigrouSlots=0;
  } else {""",
"""    cardsUne(cardsLiberados,cardsArquivo); /* 2.51.0 uniao */
    for(s=0;s<SAVE_SLOTS;s++)
      cardsUne(cardsLiberados,slotsSave[s].cards);
    cardsUne(slotsSave[slotAtivo].cards,cardsLiberados);
    configMigrouSlots=0;
  } else {""")
troca("""    slotsSave[0].sobrev[2]=sobrevivenciaRecordeLutador;
    slotsSave[0].sobrev[3]=sobrevivenciaRecordeDificuldade;
    configMigrouSlots=1; /* gravar as chaves na abertura */""",
"""    slotsSave[0].sobrev[2]=sobrevivenciaRecordeLutador;
    slotsSave[0].sobrev[3]=sobrevivenciaRecordeDificuldade;
    cardsUne(cardsLiberados,cardsArquivo); /* 2.51.0 */
    cardsUne(slotsSave[0].cards,cardsLiberados);
    configMigrouSlots=1; /* gravar as chaves na abertura */""")
# carregaJogoSalvoSlot: cards da sessao nunca relockam
troca("""  int desafiosSessao[12][5];
  int sobrevSessao[4];""",
"""  int desafiosSessao[12][5];
  int sobrevSessao[4];
  int cardsSessao[12]; /* 2.51.0 */
  memcpy(cardsSessao,cardsLiberados,sizeof cardsSessao);""")
troca("""  zeradasArcade=maior; /* nunca diminui, nunca relocka */""",
"""  zeradasArcade=maior; /* nunca diminui, nunca relocka */
  cardsUne(cardsLiberados,cardsSessao); /* 2.51.0 idem cards */
  for(i=0;i<SAVE_SLOTS;i++)
    cardsUne(cardsLiberados,slotsSave[i].cards);
  cardsUne(slotsSave[slot].cards,cardsLiberados);""")
# migracao pelo placar + desbloqueio na zerada
troca("""static int migraZeradasDoPlacar(void){
  int v;
  if(!placarCarregado) placarCarrega();
  v=placarZeradasVisiveis();
  if(v>zeradasArcade){ zeradasArcade=v; salvaConfig();
    return 1; }
  return 0;
}""",
"""static int migraZeradasDoPlacar(void){
  int v,i,mudou=0;
  if(!placarCarregado) placarCarrega();
  v=placarZeradasVisiveis();
  if(v>zeradasArcade){ zeradasArcade=v; mudou=1; }
  /* 2.51.0 save antigo: registro venceu=1 prova a zerada
     COM aquele lutador, entao a ficha dele migra liberada */
  for(i=0;i<placarN;i++)
    if(placar[i].venceu&&placar[i].lutador>=0&&
       placar[i].lutador<NCHAR&&!cardsLiberados[placar[i].lutador]){
      cardsLiberados[placar[i].lutador]=1; mudou=1; }
  if(mudou){ salvaConfig(); return 1; }
  return 0;
}""")
troca("""  if(zeradasArcade<999999) zeradasArcade++;
  sombraDesbloqueioNovo=primeira;
  salvarAoVoltarMenu=1; /* 2.29.0 salva ao voltar ao menu */
  salvou=salvaConfig();
  if(primeira)
    anuncia(salvou?"SOMBRA DESBLOQUEADA! Y NA SELEÇÃO":
            "SOMBRA LIBERADA (SEM SALVAR NO CARTÃO)",300);
  else { snprintf(buf,sizeof buf,
             "VOCÊ ZEROU O ARCADE! (%dX)",zeradasArcade);
    anuncia(buf,300); }""",
"""  if(zeradasArcade<999999) zeradasArcade++;
  sombraDesbloqueioNovo=primeira;
  /* 2.51.0 ficha do personagem escolhido libera ao zerar
     com ele (Sombra jogavel = ficha da Sombra) */
  { int idx=F[0].shadow?11:clampi(F[0].ch,0,NCHAR-1);
    cardLiberadoNovo=cardsLiberados[idx]?-1:idx;
    cardsLiberados[idx]=1; }
  salvarAoVoltarMenu=1; /* 2.29.0 salva ao voltar ao menu */
  salvou=salvaConfig();
  if(primeira)
    anuncia(salvou?"SOMBRA DESBLOQUEADA! FICHA LIBERADA!":
            "SOMBRA LIBERADA (SEM SALVAR NO CARTÃO)",300);
  else if(cardLiberadoNovo>=0){
    snprintf(buf,sizeof buf,"FICHA LIBERADA: %s!",
             cardLiberadoNovo==11?"SOMBRA":
             CHAR_FULL[cardLiberadoNovo]);
    anuncia(buf,300); }
  else { snprintf(buf,sizeof buf,
             "VOCÊ ZEROU O ARCADE! (%dX)",zeradasArcade);
    anuncia(buf,300); }""")


# ---------- tela de dificuldade depois do modo ----------
troca("       TELA_FORMATO }; /* 2026-12-22 VS canonico (anexado) */",
      "       TELA_FORMATO,TELA_DIFICULDADE }; /* 2.51.0 dificuldade pos-modo */")
troca('''  static const char*nomes[]={"INTRO","MENU","SELECAO",
    "VS","LUTA","CREDITOS","OPCOES","ATTRACT","FINAL",
    "PLACAR","REPLAY","BIBLIOTECA","FORMATO"};
  return t>=0&&t<13?nomes[t]:"DESCONHECIDA";}''',
'''  static const char*nomes[]={"INTRO","MENU","SELECAO",
    "VS","LUTA","CREDITOS","OPCOES","ATTRACT","FINAL",
    "PLACAR","REPLAY","BIBLIOTECA","FORMATO","DIFICULDADE"};
  return t>=0&&t<14?nomes[t]:"DESCONHECIDA";}''')
troca("static int formatoSel; /* VS: 0 CPU 1 Jogador 2 Equipe 3v3 */",
"""static int formatoSel; /* VS: 0 CPU 1 Jogador 2 Equipe 3v3 */
static int dificuldadeSel,difModo,difDesafios,difVoltaFormato;
static int fichasSel; /* 2.51.0 galeria de fichas nas Opcoes */""")
troca("""static void formatoConfirma(void){
  static const int MODO_DO_FORMATO[3]={MODO_VSCPU,
    MODO_VS2P,MODO_EQUIPE};
  menuAbreSelecao(MODO_DO_FORMATO[clampi(formatoSel,0,2)],0);
  somConfirma(); }""",
"""/* 2.51.0 DIFICULDADE DEPOIS DE ESCOLHER O MODO (pedido
   do Guigo): tela propria entre menu/formato e a selecao.
   E a MESMA dificuldadeOpcao das Opcoes e do config de
   sempre; confirmar aplica e salva, B volta sem mudar
   nada. */
static void abreDificuldade(int md,int desafios,int voltaFormato){
  difModo=md; difDesafios=desafios;
  difVoltaFormato=voltaFormato;
  dificuldadeSel=clampi(dificuldadeOpcao,0,3);
  tela=TELA_DIFICULDADE; somConfirma();
}
static void dificuldadeConfirma(void){
  if(dificuldadeSel!=dificuldadeOpcao){
    dificuldadeOpcao=dificuldadeSel;
    salvaConfig();
  }
  menuAbreSelecao(difModo,difDesafios);
  somConfirma();
}
static void dificuldadeAtualiza(Input*in){
  if(in->pu){ dificuldadeSel=(dificuldadeSel+3)%4; somMenu(); }
  if(in->pd){ dificuldadeSel=(dificuldadeSel+1)%4; somMenu(); }
  if(in->pstart||in->ppunch) dificuldadeConfirma();
  else if(in->pback||in->pkick){
    tela=difVoltaFormato?TELA_FORMATO:TELA_MENU; somVolta(); }
}
static void formatoConfirma(void){
  static const int MODO_DO_FORMATO[3]={MODO_VSCPU,
    MODO_VS2P,MODO_EQUIPE};
  abreDificuldade(MODO_DO_FORMATO[clampi(formatoSel,0,2)],0,1);
}""")
troca("""  else if(menuSel==0) menuAbreSelecao(MODO_ARCADE,0);
  else if(menuSel==2) menuAbreSelecao(MODO_TREINO,0);
  else if(menuSel==3) menuAbreSelecao(MODO_TREINO,1);
  else menuAbreSelecao(MODO_SOBREVIVENCIA,0);""",
"""  else if(menuSel==0) abreDificuldade(MODO_ARCADE,0,0);
  else if(menuSel==2) abreDificuldade(MODO_TREINO,0,0);
  else if(menuSel==3) abreDificuldade(MODO_TREINO,1,0);
  else abreDificuldade(MODO_SOBREVIVENCIA,0,0);""")
# loop principal: atualiza + desenha a tela nova
troca("""        } else if(tela==TELA_FORMATO){
          formatoAtualiza(&fis[0]);""",
"""        } else if(tela==TELA_FORMATO){
          formatoAtualiza(&fis[0]);
        } else if(tela==TELA_DIFICULDADE){ /* 2.51.0 */
          dificuldadeAtualiza(&fis[0]);""")
troca("      else if(tela==TELA_FORMATO) desenhaFormato();",
"""      else if(tela==TELA_FORMATO) desenhaFormato();
      else if(tela==TELA_DIFICULDADE) desenhaDificuldade();""")

# ---------- desenhos: dificuldade + fichas ----------
troca("static void desenhaOpcoes(void){",
r'''static void desenhaDificuldade(void){
  static const char*DIFIC_NOME[4]={"FÁCIL","NORMAL",
    "DIFÍCIL","SOMBRA"};
  static const char*DESC[4]={
    "CPU calminha, pra aprender e zerar de boa.",
    "CPU no padrao da turma: desafio justo.",
    "CPU esperta: bloqueia, puni e nao perdoa.",
    "CPU das trevas: reflexo e dano no talo."};
  static const char*MODO_NOME[6]={"ARCADE","VS CPU",
    "VS JOGADOR","EQUIPE 3V3","TREINO","SOBREVIVÊNCIA"};
  int i; char buf[64];
  fundoTelas(1);
  painelDiagonal(170,14,300,50,1,1);
  textoCSombra(320,25,4,"DIFICULDADE",250,204,21);
  snprintf(buf,sizeof buf,"MODO: %s%s",
           MODO_NOME[clampi(difModo,0,5)],
           difDesafios?" (DESAFIOS)":"");
  textoCSombra(320,74,2,buf,255,255,255);
  textoCSombra(320,102,1,"ESCOLHA A DIFICULDADE DA CPU",
               216,180,254);
  for(i=0;i<4;i++){
    int y=124+i*62,sel=(i==dificuldadeSel);
    int x=sel?130:150;
    painelDiagonal(x,y,sel?380:340,54,sel,i%2);
    textoSombra(x+22,y+8,2,DIFIC_NOME[i],255,255,255);
    textoSombra(x+22,y+34,1,DESC[i],216,180,254);
    if(sel){ cor(250,204,21,255);
      linha(x-24,y+14,x-8,y+27,5);
      linha(x-8,y+27,x-24,y+40,5); }
  }
  textoCSombra(320,384,1,
    "CIMA/BAIXO ESCOLHE - A CONFIRMA - B VOLTA",
    255,255,255);
  textoCSombra(320,402,1,
    "E A MESMA DIFICULDADE DAS OPCOES, SALVA NO CARTAO",
    200,180,230);
  painelDiagonal(170,424,300,34,0,0);
  textoCSombra(320,432,2,"BORA LUTAR!",250,204,21);
}
/* 2.51.0 galeria de fichas/cards (Opcoes > FICHAS/CARDS):
   bloqueado = silhueta + ???; liberado = ilustracao,
   nome de luta, nome real completo, estilo, golpes,
   super e historia resumida pt-BR. Novos marcados
   VISUAL PROVISORIO (sem rosto inventado). */
static void textoQuebra(int x,int y,int maxChars,
                        const char*txt,int r,int g,int b){
  char linha[64]; int n=0;
  const char*p=txt;
  while(*p&&n<5){
    const char*esp=NULL; int i,len;
    if((int)strlen(p)<=maxChars) esp=p+strlen(p);
    else {
      for(i=0;i<maxChars;i++) if(p[i]==' ') esp=p+i;
      if(!esp||esp==p) esp=p+maxChars;
    }
    len=(int)(esp-p); if(len>63) len=63;
    memcpy(linha,p,len); linha[len]=0;
    textoSombra(x,y+n*15,1,linha,r,g,b); n++;
    p=esp+(*esp==' '?1:0);
  }
}
static void desenhaFichaSprite(int idx,int cx,int chao,
                               int altura,int liberado){
  int ch=idx==11?0:idx,w=0,h=0,dh,dw,anc;
  SDL_Texture*t=spriteTex(ch,POSE_IDLE,&w,&h);
  SDL_Rect r;
  if(!t||h<=0) return;
  dh=alturaPose(ch,POSE_IDLE,altura);
  dw=larguraPose(ch,POSE_IDLE,dh);
  anc=ancoraPose(ch,POSE_IDLE);
  r.x=cx-dw*anc/100; r.y=chao-dh; r.w=dw; r.h=dh;
  modoMistura(SDL_BLENDMODE_BLEND);
  if(!liberado) SDL_SetTextureColorMod(t,16,12,30);
  else if(idx==11) SDL_SetTextureColorMod(t,92,70,126);
  copiaTex(t,NULL,&r);
  SDL_SetTextureColorMod(t,255,255,255);
  if(idx==11&&liberado){
    int ex=cx-dw/16,ey=chao-dh+dh/8;
    cor(255,40,50,255);
    ret(ex-7,ey,5,3); ret(ex+3,ey,5,3);
  }
}
static void desenhaFichas(void){
  int idx=clampi(fichasSel,0,11),liberado=cardsLiberados[idx];
  int i; char buf[96];
  fundoTelas(1);
  painelDiagonal(170,8,300,44,1,1);
  textoCSombra(320,17,3,"FICHAS TÉCNICAS",250,204,21);
  snprintf(buf,sizeof buf,"%d/12 FICHAS LIBERADAS",
           cardsConta());
  textoCSombra(320,58,1,buf,250,204,21);
  painelDiagonal(24,72,272,326,0,0);
  desenhaFichaSprite(idx,160,300,212,liberado);
  if(liberado){
    textoCGrosso(160,308,2,idx==11?"SOMBRA":CHAR_FULL[idx],
                 255,255,255);
    textoCSombra(160,336,1,CARD_APELIDO[idx],255,120,180);
    textoCSombra(160,352,1,CARD_REAL[idx],216,180,254);
    if(idx>=6&&idx<=10)
      textoCSombra(160,370,1,"VISUAL PROVISÓRIO",
                   250,204,21);
  } else {
    textoCGrosso(160,308,2,"???",160,150,190);
    textoCSombra(160,336,1,"FICHA BLOQUEADA",216,180,254);
    textoCSombra(160,352,1,"SILHUETA SEM NOME, POR ENQUANTO",
                 160,150,190);
  }
  painelDiagonal(308,72,308,326,0,1);
  if(liberado){
    textoSombra(324,82,1,"ESTILO",250,204,21);
    textoQuebra(324,98,46,CARD_ESTILO[idx],255,255,255);
    textoSombra(324,146,1,"GOLPES",250,204,21);
    if(idx==11)
      textoQuebra(324,162,46,
        "COPIA OS GOLPES DE QUEM ENFRENTA, VERSAO TREVAS.",
        255,255,255);
    else
      textoQuebra(324,162,46,COMANDO_ESTILO[idx],
                  255,255,255);
    textoSombra(324,210,1,"SUPER",250,204,21);
    if(idx==11)
      textoQuebra(324,226,46,
        "O SUPER DE QUEM ELA COPIOU, NAS TREVAS.",
        255,255,255);
    else {
      snprintf(buf,sizeof buf,"%s: %s",
               SUPER_NOME[idx],SUPER_CURTO[idx]);
      textoQuebra(324,226,46,buf,255,255,255);
    }
    textoSombra(324,274,1,"HISTÓRIA",250,204,21);
    textoSombra(324,290,1,CARD_HISTORIA[idx][0],255,255,255);
    textoSombra(324,305,1,CARD_HISTORIA[idx][1],255,255,255);
    textoSombra(324,332,1,"LIBERADA: VOCÊ ZEROU COM ELE!",
                74,222,128);
    if(idx>=6)
      textoSombra(324,350,1,
        "VISUAL PROVISÓRIO, FOLHA AINDA NAO APROVADA",
        250,204,21);
  } else {
    textoSombra(324,82,1,"COMO LIBERA",250,204,21);
    textoQuebra(324,98,46,
      "ZERE O ARCADE JOGANDO COM ESTE PERSONAGEM "
      "PRA LIBERAR A FICHA DELE PRA SEMPRE.",
      255,255,255);
    if(idx==11)
      textoQuebra(324,162,46,
        "A SOMBRA SO FICA JOGAVEL DEPOIS DA 1A "
        "ZERADA. AI ZERE JOGANDO COM ELA.",255,255,255);
    textoSombra(324,332,1,"BLOQUEADA",255,90,90);
  }
  for(i=0;i<12;i++){
    int x=24+i*50,sel=(i==idx);
    painelDiagonal(x,404,46,44,sel,i%2);
    if(cardsLiberados[i])
      desenhaFichaSprite(i,x+23,442,36,1);
    else
      textoCSombra(x+23,420,1,"???",160,150,190);
  }
  textoCSombra(320,458,1,
    "ESQUERDA/DIREITA TROCA A FICHA - B VOLTA",
    255,255,255);
}
static void desenhaOpcoes(void){''')
# opcoes desenho: pagina 4 + 10 itens
troca("""  fundoTelas(1);
  if(opcoesPagina==1){ /* 1.44.0 CONTROLES pad/teclado */""",
"""  fundoTelas(1);
  if(opcoesPagina==4){ desenhaFichas(); return; } /* 2.51.0 */
  if(opcoesPagina==1){ /* 1.44.0 CONTROLES pad/teclado */""")
troca("""  for(i=0;i<9;i++){ int y=74+i*32, sel=(i==opcoesSel);
    int x=sel?118:130;
    painelDiagonal(x,y,392,27,sel,i%2);""",
"""  for(i=0;i<10;i++){ int y=70+i*29, sel=(i==opcoesSel);
    int x=sel?118:130;
    painelDiagonal(x,y,392,24,sel,i%2); /* 2.51.0 +FICHAS */""")
troca("""    else if(i==7) snprintf(buf,sizeof buf,
                           "Carregar jogo salvo");
    else snprintf(buf,sizeof buf,"VOLTAR");
    textoCSombra(x+196,y+6,2,buf,255,255,255);""",
"""    else if(i==7) snprintf(buf,sizeof buf,
                           "Carregar jogo salvo");
    else if(i==8) snprintf(buf,sizeof buf,
                           "FICHAS/CARDS (%d/12) >",
                           cardsConta());
    else snprintf(buf,sizeof buf,"VOLTAR");
    textoCSombra(x+196,y+5,2,buf,255,255,255);""")
# opcoes atualiza: pagina 4 + item 8/9 + modulo 10
troca("""static void opcoesAtualiza(Input*in){
  int mudou=0;
  if(opcoesPagina==1){ /* CONTROLES */""",
"""static void opcoesAtualiza(Input*in){
  int mudou=0;
  if(opcoesPagina==4){ /* 2.51.0 galeria de fichas */
    if(in->pl){ fichasSel=(fichasSel+11)%12; somMenu(); }
    if(in->pr){ fichasSel=(fichasSel+1)%12; somMenu(); }
    if(in->pu||in->pd){ fichasSel=(fichasSel+6)%12; somMenu(); }
    if(in->pkick||in->pback||in->ppunch||in->pstart){
      opcoesPagina=0; somMenu(); }
    return;
  }
  if(opcoesPagina==1){ /* CONTROLES */""")
troca("""  if(in->pu){ opcoesSel=(opcoesSel+8)%9; somMenu(); }
  if(in->pd){ opcoesSel=(opcoesSel+1)%9; somMenu(); }""",
"""  if(in->pu){ opcoesSel=(opcoesSel+9)%10; somMenu(); }
  if(in->pd){ opcoesSel=(opcoesSel+1)%10; somMenu(); }""")
troca("""  if(opcoesSel==7&&(in->ppunch||in->pstart)){
    abreCarregarSlots(); return; }
  if(mudou){ salvaConfig(); somMenu(); }
  if((opcoesSel==8&&(in->ppunch||in->pstart))||""",
"""  if(opcoesSel==7&&(in->ppunch||in->pstart)){
    abreCarregarSlots(); return; }
  if(opcoesSel==8&&(in->ppunch||in->pstart)){
    opcoesPagina=4; fichasSel=0; somMenu(); return; }
  if(mudou){ salvaConfig(); somMenu(); }
  if((opcoesSel==9&&(in->ppunch||in->pstart))||""")

# ---------- captura real: cenas 5/6/7 ----------
troca("""static void preparaCenaCaptura(int cena){
  if(cena==1){ configSalvarHabilitado=0;
    placarSalvarHabilitado=0; replaySalvarHabilitado=0;
    tela=TELA_INTRO; introT=0; return; }""",
"""static void preparaCenaCaptura(int cena){
  if(cena==1){ configSalvarHabilitado=0;
    placarSalvarHabilitado=0; replaySalvarHabilitado=0;
    tela=TELA_INTRO; introT=0; return; }
  if(cena>=5){ /* 2.51.0 telas novas, sem salvar nada */
    int i;
    configSalvarHabilitado=0;
    placarSalvarHabilitado=0; replaySalvarHabilitado=0;
    if(cena==6){ difModo=MODO_ARCADE; difDesafios=0;
      dificuldadeSel=1; tela=TELA_DIFICULDADE; return; }
    for(i=0;i<12;i++) cardsLiberados[i]=0;
    cardsLiberados[0]=cardsLiberados[1]=1;
    cardsLiberados[7]=1; /* Jhonatan Beat Box liberado */
    tela=TELA_OPCOES; opcoesPagina=4;
    fichasSel=(cena==5)?7:8; /* 5 liberado, 7 bloqueado */
    return; }""")
troca("""    frameCount++;
    if(cena==1) introT=fr; else atualizaLuta(in);
    cor(4,2,10,255); descarregaLote(); SDL_RenderClear(ren);
    if(cena==1) desenhaIntro(); else desenhaLuta();""",
"""    frameCount++;
    if(cena==1) introT=fr;
    else if(cena<5) atualizaLuta(in);
    cor(4,2,10,255); descarregaLote(); SDL_RenderClear(ren);
    if(cena==1) desenhaIntro();
    else if(cena==6) desenhaDificuldade();
    else if(cena>=5) desenhaOpcoes();
    else desenhaLuta();""")
troca("      if(cena<0||cena>4||frames<=0) return 2;",
      "      if(cena<0||cena>7||frames<=0) return 2; /* 2.51.0 */")

# ---------- harness: atravessa a tela de dificuldade ----------
cabeca,sep,cauda = src.partition("static int testeHeadless(void){")
if not sep: sys.exit("FALHA: testeHeadless nao achado")
cauda = cauda.replace(
  "menuConfirma();",
  "menuConfirma(); if(tela==TELA_DIFICULDADE) dificuldadeConfirma();")
cauda = cauda.replace(
  "formatoConfirma();",
  "formatoConfirma(); if(tela==TELA_DIFICULDADE) dificuldadeConfirma();")
src = cabeca+sep+cauda

# ---------- bloco de testes 2.51.0 ----------
TESTE_251 = r'''
  /* 2.51.0 morph + dificuldade pos-modo + fichas/cards +
     nomes novos (2026-12-22) */
  { int ok=1,i; Input in;
    /* nomes exatos do Guigo + nome real na ficha */
    if(strcmp(CHAR_FULL[6],"JÃO SEQUELA")||
       strcmp(CHAR_FULL[7],"JHONATAN BEAT BOX")||
       strcmp(CHAR_FULL[8],"RAFAEL MAGRÃO")||
       strcmp(CHAR_FULL[9],"KURTINHO GIL")||
       strcmp(CHAR_FULL[10],"PV PVOI")) ok=0;
    if(strcmp(CARD_REAL[6],"JOÃO MONTEIRO")||
       strcmp(CARD_REAL[7],"JONATHAN COUTINHO")||
       strcmp(CARD_REAL[8],"RAFAEL NAZARIO")||
       strcmp(CARD_REAL[9],"GIL MARVILA JUNIOR")||
       strcmp(CARD_REAL[10],"PAULO VITOR")) ok=0;
    if(!strstr(CARD_ESTILO[7],"Beatbox")||
       !strstr(COMANDO_ESTILO[7],"BEATBOX")) ok=0;
    /* dificuldade DEPOIS do modo: Arcade e VS/formato */
    dificuldadeOpcao=1;
    tela=TELA_MENU; menuSel=0; menuConfirma();
    if(tela!=TELA_DIFICULDADE||difModo!=MODO_ARCADE) ok=0;
    memset(&in,0,sizeof in); in.pd=1;
    dificuldadeAtualiza(&in);
    if(dificuldadeSel!=2||dificuldadeOpcao!=1) ok=0;
    memset(&in,0,sizeof in); in.pkick=1;
    dificuldadeAtualiza(&in);
    if(tela!=TELA_MENU||dificuldadeOpcao!=1) ok=0; /* B nao aplica */
    menuSel=0; menuConfirma();
    memset(&in,0,sizeof in); in.pd=1;
    dificuldadeAtualiza(&in);
    memset(&in,0,sizeof in); in.ppunch=1;
    dificuldadeAtualiza(&in);
    if(tela!=TELA_SELECAO||modo!=MODO_ARCADE||
       dificuldadeOpcao!=2) ok=0;
    tela=TELA_MENU; menuSel=1; menuConfirma();
    if(tela!=TELA_FORMATO) ok=0;
    formatoSel=0; formatoConfirma();
    if(tela!=TELA_DIFICULDADE||difModo!=MODO_VSCPU) ok=0;
    memset(&in,0,sizeof in); in.pkick=1;
    dificuldadeAtualiza(&in);
    if(tela!=TELA_FORMATO) ok=0; /* B volta pro formato */
    formatoConfirma(); dificuldadeConfirma();
    if(tela!=TELA_SELECAO||modo!=MODO_VSCPU) ok=0;
    dificuldadeOpcao=1;
    /* fichas: so zerar com ele libera; persiste sem relock */
    { int cardsAntes[12],zeradasAntes=zeradasArcade;
      memcpy(cardsAntes,cardsLiberados,sizeof cardsAntes);
      for(i=0;i<12;i++) cardsLiberados[i]=0;
      modo=MODO_VSCPU; fase=FASE_LUTA;
      arcadeTotal=6; arcadeEtapa=5; vencedor=0;
      iniciaLutador(&F[0],7,300,1,0,1,1);
      iniciaLutador(&F[1],0,700,-1,0,1,1);
      registraZeradaArcade(); /* VS nao libera */
      if(cardsConta()!=0) ok=0;
      modo=MODO_ARCADE; arcadeEtapa=4;
      registraZeradaArcade(); /* etapa nao final nao libera */
      if(cardsConta()!=0) ok=0;
      arcadeEtapa=5; zeradaRegistradaCorrida=0;
      registraZeradaArcade(); /* zerou com Jhonatan: libera */
      if(!cardsLiberados[7]||cardsConta()!=1||
         cardLiberadoNovo!=7) ok=0;
      if(!strstr(anuncio,"FICHA LIBERADA: JHONATAN")) ok=0;
      registraZeradaArcade(); /* trava 1x por corrida */
      if(cardsConta()!=1) ok=0;
      /* persiste e relê sem relock, slot nao relocka */
      configSalvarHabilitado=1;
      if(!salvaConfig()) ok=0;
      cardsLiberados[7]=0;
      carregaConfig();
      if(!cardsLiberados[7]) ok=0;
      if(!carregaJogoSalvoSlot(1)||!cardsLiberados[7]) ok=0;
      if(!carregaJogoSalvoSlot(0)||!cardsLiberados[7]) ok=0;
      /* zerar com a Sombra libera a ficha da Sombra */
      modo=MODO_ARCADE; arcadeEtapa=5; vencedor=0;
      zeradaRegistradaCorrida=0;
      iniciaLutador(&F[0],0,300,1,1,1,1);
      registraZeradaArcade();
      if(!cardsLiberados[11]) ok=0;
      /* galeria nas Opcoes navega e volta */
      tela=TELA_OPCOES; opcoesPagina=0; opcoesSel=8;
      memset(&in,0,sizeof in); in.ppunch=1;
      opcoesAtualiza(&in);
      if(opcoesPagina!=4) ok=0;
      memset(&in,0,sizeof in); in.pr=1;
      opcoesAtualiza(&in);
      if(fichasSel!=1) ok=0;
      desenhaOpcoes(); /* galeria desenha sem travar */
      memset(&in,0,sizeof in); in.pkick=1;
      opcoesAtualiza(&in);
      if(opcoesPagina!=0) ok=0;
      memcpy(cardsLiberados,cardsAntes,sizeof cardsAntes);
      zeradasArcade=zeradasAntes;
      salvaConfig();
    }
    /* morph: intermediario distinto, salto menor, cache
       com teto, nunca no quadro ativo */
    { static const int pares[6][3]={
        {0,POSE_ANDAR_B,POSE_ANDAR15},
        {1,POSE_ANDAR_B,POSE_ANDAR15},
        {2,POSE_ANDAR_B,POSE_ANDAR15},
        {5,POSE_ANDAR_B,POSE_ANDAR15},
        {3,POSE_CORRER_B,POSE_CORRER15},
        {4,POSE_IDLE_B,POSE_IDLE15}};
      for(i=0;i<6;i++){
        MorphTex*m=morphTex(pares[i][0],pares[i][1],pares[i][2]);
        if(!m||!m->t) ok=0;
        else if(!(morphSaltoMeioA<morphSaltoAnt&&
                  morphSaltoMeioB<morphSaltoAnt)) ok=0;
        printf("morph 2.51.0 ch%d salto %.3f -> %.3f/%.3f\n",
               pares[i][0],morphSaltoAnt,morphSaltoMeioA,
               morphSaltoMeioB);
      }
      if(morphTotal>MORPH_MAX) ok=0;
      printf("morph 2.51.0 cache %d/%d tex %ld KB "
             "geracoes %ld acertos %ld falhas %ld "
             "ms-max %.2f ms-media %.2f (host)\n",
             morphTotal,MORPH_MAX,morphBytes/1024,
             morphGeracoes,morphAcertos,morphFalhas,
             morphMsMax,
             morphGeracoes?morphMsTotal/morphGeracoes:0);
      /* elegibilidade: familia segurada, snap e ativo fora */
      modo=MODO_VSCPU; fase=FASE_LUTA;
      iniciaLutador(&F[0],0,300,1,0,1,1);
      F[0].poseAnt=POSE_ANDAR_B; F[0].poseTransT=0;
      morphFamAntT[0]=1; F[0].viraT=VIRAR_FRAMES;
      if(!morphPode(&F[0],POSE_ANDAR15)) ok=0;
      morphFamAntT[0]=0;
      if(morphPode(&F[0],POSE_ANDAR15)) ok=0;
      morphFamAntT[0]=1;
      F[0].act=ACT_PUNCH;
      F[0].actT=golpeLutador(&F[0]).startup; /* ativo */
      F[0].poseAnt=POSE_SOC02_B;
      if(morphPode(&F[0],POSE_SOC015)) ok=0;
      F[0].act=ACT_NONE; F[0].actT=0;
    }
    printf("morph/dificuldade/fichas/nomes 2.51.0: ok %d\n",ok);
    if(!ok){ printf("FALHA: 2.51.0 morph/fichas\n"); erros++; }
  }
'''
troca('  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n"',
      TESTE_251 + '  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n"')


# assercoes antigas que a 2.51.0 muda de proposito:
# anuncio da 2a zerada pode ser a ficha nova; Opcoes tem
# 10 itens (FICHAS/CARDS entrou)
troca('    if(!strstr(anuncio,"ZEROU O ARCADE")) ok=0;',
      '    if(!strstr(anuncio,"ZEROU O ARCADE")&&\n'
      '       !strstr(anuncio,"FICHA LIBERADA")) ok=0; /* 2.51.0 */')
troca_todas("for(k=0;k<9;k++) opcoesAtualiza(&in);",
            "for(k=0;k<10;k++) opcoesAtualiza(&in);", 2)
troca("    if(opcoesSel!=2) ok=0; /* 2.29.0 ciclo de 9 itens fecha */",
      "    if(opcoesSel!=2) ok=0; /* 2.51.0 ciclo de 10 itens fecha */")

if src == orig:
    sys.exit("nada mudou")
bak = os.path.join(BASE, "tools",
                   "main-antes-v251-2026-12-22.c.bak")
if not os.path.exists(bak):
    shutil.copyfile(MAIN, bak)
open(MAIN, "w", encoding="utf-8").write(src)
print("main.c atualizado: %d -> %d bytes" % (len(orig), len(src)))

# ---------- README + port.json ----------
readme = os.path.join(BASE, "README.md")
r = open(readme, encoding="utf-8").read()
r = r.replace("(v2.50.0)", "(v2.51.0)", 1)
nota = ("> **v2.51.0 LOCAL (INTERMEDIÁRIO MORPH + DIFICULDADE "
        "PÓS-MODO + FICHAS/CARDS + NOMES NOVOS, 2026-12-22, "
        "sem subir):** Guigo cobrou animações pulando pose a "
        "pose: toda troca de pose-base com a família anterior "
        "segurada ≥2 quadros mostra **1 quadro intermediário "
        "derivado opaco** (morph por fluxo de blocos sobre a "
        "silhueta no retângulo de exibição da luta, sem "
        "crossfade fantasma e sem repetir pose; pose pura no "
        "quadro seguinte, snap startup→ativo seco, frame "
        "data/hitbox ativa intactos; cache LRU próprio de 64 "
        "texturas, pré-aquecido nos ciclos na tela VS). "
        "**Não é desenho à mão nem igual ao vídeo.** "
        "**Dificuldade** em tela própria depois de escolher o "
        "modo (mesma `dificuldadeOpcao` das Opções). "
        "**Fichas/cards** na galeria das Opções: bloqueado = "
        "silhueta + `???`; liberado ao zerar o Arcade com o "
        "personagem (persistente, sem relock, migra do placar "
        "antigo), com ilustração, nome de luta, nome real "
        "completo, estilo, golpes, super e história pt-BR. "
        "**Nomes novos exatos:** Rafael Magrão, Jhonatan Beat "
        "Box (ritmo/beatbox, sem rosto inventado), Kurtinho "
        "Gil, Jão Sequela, PV Pvoi; visual dos novos segue "
        "provisório marcado na ficha.\n>\n")
if "v2.51.0 LOCAL" not in r:
    i = r.index("\n\n") + 2
    r = r[:i] + nota + r[i:]
open(readme, "w", encoding="utf-8").write(r)
print("README atualizado")

pj = os.path.join(BASE, "port.json")
p = open(pj, encoding="utf-8").read()
if "v2.51.0" not in p:
    p = p.replace('"desc": "v2.50.0',
                  '"desc": "v2.51.0 LOCAL (sem subir): '
                  'intermediario morph derivado entre poses '
                  '(1 quadro opaco, sem fantasma, frame data/'
                  'hitbox intactos), dificuldade depois do '
                  'modo, fichas/cards nas Opcoes liberadas ao '
                  'zerar com o personagem (sem relock), nomes '
                  'novos Rafael Magrao/Jhonatan Beat Box/'
                  'Kurtinho Gil/Jao Sequela/PV Pvoi. | v2.50.0',
                  1)
    open(pj, "w", encoding="utf-8").write(p)
print("port.json atualizado")
