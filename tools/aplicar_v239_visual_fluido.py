#!/usr/bin/env python3
"""2.39.0 visual/fluidez R36S: lote de retangulos + culling, loop com
relogio de performance e aperto travado ate o passo de simulacao,
lutadores maiores (238), luz neon/quente por cenario, vinheta/poeira,
HUD segmentado, combo grande pt-BR, energia azul, placa do cenario,
ambiente de plateia no callback. Sem frame data/dano/caixas/save."""
import pathlib, sys
BASE = pathlib.Path(__file__).resolve().parent.parent
def troca(path, pares):
    s = path.read_text()
    for velho, novo, n in pares:
        c = s.count(velho)
        if c != n:
            sys.exit(f"{path.name}: esperado {n}x, achei {c}x: {velho[:90]!r}")
        s = s.replace(velho, novo)
    path.write_text(s)

main = BASE / "src/main.c"
s = main.read_text()
# wrappers: toda troca de mistura/copia passa pelo descarrego do lote
n_blend = s.count("SDL_SetRenderDrawBlendMode(ren,")
s = s.replace("SDL_SetRenderDrawBlendMode(ren,", "modoMistura(")
n_copyex = s.count("SDL_RenderCopyEx(ren,")
s = s.replace("SDL_RenderCopyEx(ren,", "copiaTexEx(")
n_copy = s.count("SDL_RenderCopy(ren,")
s = s.replace("SDL_RenderCopy(ren,", "copiaTex(")
print(f"blend {n_blend} copyEx {n_copyex} copy {n_copy}")
main.write_text(s)

troca(main, [
('#define VERSAO "2.38.0"', '#define VERSAO "2.39.0"', 1),
('strcmp(VERSAO,"2.38.0")', 'strcmp(VERSAO,"2.39.0")', s.count('strcmp(VERSAO,"2.38.0")')),
("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)""",
 """/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.39.0 VISUAL/FLUIDEZ (local, sem subir): lote de retangulos da
   mesma cor (SDL_RenderFillRects) + culling fora da tela, loop com
   relogio de performance, aperto travado ate o passo de 60Hz
   consumir (nada some em tela >60Hz), vsync detectado e ritmo sem
   vsync sem SDL_Delay fixo; lutadores 216->238 de presenca (caixas/
   frame data iguais), luz neon roxa + quente por cenario, cones,
   pilares de moldura, vinheta, poeira no feixe, rim neon no sprite
   aprovado, sombra/glow no chao; HUD vida/energia segmentados,
   energia azul, combo grande "N GOLPES!" + narrador pt-BR, placa
   do cenario; plateia ambiente no callback de audio. Sem PNG novo,
   sem copiar o video de referencia: so direcao de luz/HUD.""", 1),

# ---- desenho basico: lote + culling + contadores ----
("""static int cenaDX, cenaDY;
static void cor(int r,int g,int b,int a){ SDL_SetRenderDrawColor(ren,(Uint8)r,
  (Uint8)g,(Uint8)b,(Uint8)a); }
static void ret(int x,int y,int w,int h){ SDL_Rect q={x+cenaDX,y+cenaDY,w,h};
  SDL_RenderFillRect(ren,&q); }
static void moldura(int x,int y,int w,int h,int t){ ret(x,y,w,t); ret(x,y+h-t,w,t);
  ret(x,y,t,h); ret(x+w-t,y,t,h); }
static void linha(int x1,int y1,int x2,int y2,int t){
  int i; for(i=0;i<t;i++)
    SDL_RenderDrawLine(ren,x1+cenaDX,y1+i+cenaDY,x2+cenaDX,y2+i+cenaDY); }""",
 """static int cenaDX, cenaDY;
/* 2.39.0 lote de retangulos: ret() acumula retangulos da MESMA cor
   e descarrega num SDL_RenderFillRects so (a cena procedural faz
   milhares de retangulos por quadro; no R36S cada chamada custa).
   A ordem de desenho nao muda: trocar de cor, de mistura, desenhar
   linha/textura ou apresentar descarrega o lote antes. Retangulo
   fora da tela logica nem entra no lote. Zero alocacao por quadro
   (lote fixo). Contadores pro benchmark/teste de orcamento. */
static SDL_Rect loteRet[256]; static int loteN;
static int loteCor[4]={-1,-1,-1,-1};
static long desenhoChamadas, desenhoRetangulos;
static void descarregaLote(void){
  if(!loteN) return;
  SDL_SetRenderDrawColor(ren,(Uint8)loteCor[0],(Uint8)loteCor[1],
                         (Uint8)loteCor[2],(Uint8)loteCor[3]);
  SDL_RenderFillRects(ren,loteRet,loteN);
  desenhoChamadas++; loteN=0; }
static void cor(int r,int g,int b,int a){
  if(r!=loteCor[0]||g!=loteCor[1]||b!=loteCor[2]||a!=loteCor[3]){
    descarregaLote();
    loteCor[0]=r; loteCor[1]=g; loteCor[2]=b; loteCor[3]=a;
    SDL_SetRenderDrawColor(ren,(Uint8)r,(Uint8)g,(Uint8)b,(Uint8)a); } }
static void ret(int x,int y,int w,int h){
  SDL_Rect*q;
  x+=cenaDX; y+=cenaDY;
  if(w<=0||h<=0||x>=LW||y>=LH||x+w<=0||y+h<=0) return;
  if(loteN>=256) descarregaLote();
  q=&loteRet[loteN++]; q->x=x; q->y=y; q->w=w; q->h=h;
  desenhoRetangulos++; }
static void modoMistura(int m){
  descarregaLote(); SDL_SetRenderDrawBlendMode(ren,m); }
static int copiaTexEx(SDL_Texture*t,const SDL_Rect*src,
    const SDL_Rect*dst,double ang,const SDL_Point*centro,
    SDL_RendererFlip flip){
  descarregaLote(); desenhoChamadas++;
  return SDL_RenderCopyEx(ren,t,src,dst,ang,centro,flip); }
static int copiaTex(SDL_Texture*t,const SDL_Rect*src,
    const SDL_Rect*dst){
  descarregaLote(); desenhoChamadas++;
  return SDL_RenderCopy(ren,t,src,dst); }
static void moldura(int x,int y,int w,int h,int t){ ret(x,y,w,t); ret(x,y+h-t,w,t);
  ret(x,y,t,h); ret(x+w-t,y,t,h); }
static void linha(int x1,int y1,int x2,int y2,int t){
  int i; x1+=cenaDX; x2+=cenaDX; y1+=cenaDY; y2+=cenaDY;
  if((x1<-96&&x2<-96)||(x1>LW+96&&x2>LW+96)||
     (y1<-96&&y2<-96)||(y1>LH+96&&y2>LH+96)) return;
  descarregaLote(); desenhoChamadas+=t>0?t:1;
  for(i=0;i<t;i++) SDL_RenderDrawLine(ren,x1,y1+i,x2,y2+i); }""", 1),

# ---- ambiente de plateia no callback (sem alocacao) ----
("""static void audioCallback(void*userdata,Uint8*stream,int len){
  Sint16*out=(Sint16*)stream; int n=len/2,feito=0;
  (void)userdata;
  while(feito<n){ float buf[1024]; int i,m=n-feito;
    if(m>1024) m=1024;
    if(musicaLigada) musicaGera(buf,m,musicaIntensidade);
    else memset(buf,0,sizeof(float)*(size_t)m);
    misturaVozes(buf,m);""",
 """/* 2.39.0 ambiente: murmureio de plateia (ruido filtrado bem baixo,
   sobe com plateiaAnim apos impacto) e, no Terror, vento grave.
   Estado fixo, zero alocacao; nao e voz nem sample de fora. */
static float ambienteFiltro; static unsigned ambienteRuido=987654321u;
static int ambientePlateia; /* espelho de plateiaAnim (luta) */
static void ambienteGera(float*buf,int n){
  int i; float alvo=0.012f+ambientePlateia*0.0016f;
  if(musicaTema==3) alvo=0.020f; /* Terror: vento no corredor */
  if(alvo>0.085f) alvo=0.085f;
  for(i=0;i<n;i++){
    ambienteRuido^=ambienteRuido<<13; ambienteRuido^=ambienteRuido>>17;
    ambienteRuido^=ambienteRuido<<5;
    ambienteFiltro+=( (float)(ambienteRuido%2000u)/1000.0f-1.0f
                      -ambienteFiltro)*0.045f;
    buf[i]+=ambienteFiltro*alvo; } }
static void audioCallback(void*userdata,Uint8*stream,int len){
  Sint16*out=(Sint16*)stream; int n=len/2,feito=0;
  (void)userdata;
  while(feito<n){ float buf[1024]; int i,m=n-feito;
    if(m>1024) m=1024;
    if(musicaLigada) musicaGera(buf,m,musicaIntensidade);
    else memset(buf,0,sizeof(float)*(size_t)m);
    if(efeitosLigados) ambienteGera(buf,m); /* 2.39.0 */
    misturaVozes(buf,m);""", 1),

# ---- aperto travado ate o passo consumir ----
("""static void aplicaAtalhosControles(Input*log){""",
 """/* 2.39.0 aperto travado: OR dos apertos (edges) ate um passo de
   simulacao consumir. Em tela acima de 60Hz (ou quadro sem passo)
   o aperto nao some mais entre a leitura e o passo; o segurado
   continua sendo o estado mais recente. Frame data igual: o passo
   que consome e o mesmo de sempre, so nao perde o aperto. */
static void travaApertos(Input*pend,const Input*in){
  int k;
  pend->pl|=in->pl; pend->pr|=in->pr; pend->pu|=in->pu;
  pend->pd|=in->pd; pend->ppunch|=in->ppunch;
  pend->pkick|=in->pkick; pend->pspecial|=in->pspecial;
  pend->ptaunt|=in->ptaunt; pend->pstart|=in->pstart;
  pend->pback|=in->pback; pend->pcd|=in->pcd;
  pend->pmax|=in->pmax; pend->maxAtalho|=in->maxAtalho;
  for(k=0;k<ACAO_N;k++) pend->pslot[k]|=in->pslot[k]; }
static void aplicaAtalhosControles(Input*log){""", 1),

# ---- sombra de contato maior + glow no chao ----
("  int larg=(int)(76*esc); /* 1.2.0 Batuta = Mushi */",
 "  int larg=(int)(90*esc); /* 2.39.0 presenca 238 (1.2.0 igual p/ todos) */", 1),
("""        ret((int)f->x-meia,FLOOR_Y+3+yy,meia*2,2); } }
  }
}""",
 """        ret((int)f->x-meia,FLOOR_Y+3+yy,meia*2,2); } }
  }
  /* 2.39.0 brilho neon rente ao chao sob os pes (reflexo da luz
     do palco), encolhe e apaga com a altura do pulo igual a sombra */
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(168,85,247,(int)(44*esc));
  ret((int)f->x-larg/2,FLOOR_Y+12,larg,3);
  cor(249,170,60,(int)(26*esc));
  ret((int)f->x-larg/3,FLOOR_Y+16,larg*2/3,2);
}""", 1),

# ---- rim neon atras do sprite aprovado ----
("""  if(f->shadow&&!propria) SDL_SetTextureColorMod(t,36,30,58);
  else SDL_SetTextureColorMod(t,255,255,255);
  { SDL_Rect dst={dx+cenaDX,dy+cenaDY,dw,dh};""",
 """  /* 2.39.0 rim de luz do palco: duas copias tingidas bem fracas
     deslocadas 3px (roxo neon atras, ambar quente na frente),
     ATRAS do sprite aprovado opaco - separa o lutador do fundo
     detalhado sem borrar rosto nem mudar silhueta/proporcao */
  { SDL_Rect dst={dx-3+cenaDX,dy+cenaDY,dw,dh};
    SDL_SetTextureColorMod(t,168,85,247);
    SDL_SetTextureAlphaMod(t,46);
    copiaTexEx(t,NULL,&dst,angEsq,NULL,
               f->facing<0?SDL_FLIP_HORIZONTAL:SDL_FLIP_NONE);
    dst.x=dx+3+cenaDX;
    SDL_SetTextureColorMod(t,249,170,60);
    SDL_SetTextureAlphaMod(t,28);
    copiaTexEx(t,NULL,&dst,angEsq,NULL,
               f->facing<0?SDL_FLIP_HORIZONTAL:SDL_FLIP_NONE);
    SDL_SetTextureAlphaMod(t,255); }
  if(f->shadow&&!propria) SDL_SetTextureColorMod(t,36,30,58);
  else SDL_SetTextureColorMod(t,255,255,255);
  { SDL_Rect dst={dx+cenaDX,dy+cenaDY,dw,dh};""", 1),
("      int ey=FLOOR_Y-232+(int)(sinf(a)*7.0f);",
 "      int ey=FLOOR_Y-256+(int)(sinf(a)*7.0f); /* 2.39.0 presenca 238 */", 1),

# ---- HUD segmentado ----
("""  { int fw=(int)(w*clampf(u,0,1));
    cor(r,g,b,255); ret(espelho?x+w-fw:x,y,fw,h);
    cor(255,255,255,90); ret(espelho?x+w-fw:x,y,fw,3); }""",
 """  { int fw=(int)(w*clampf(u,0,1)),seg;
    cor(r,g,b,255); ret(espelho?x+w-fw:x,y,fw,h);
    cor(255,255,255,110); ret(espelho?x+w-fw:x,y,fw,3);
    cor(10,6,20,170); /* 2.39.0 segmentos da energia */
    for(seg=1;seg<10;seg++) ret(x+seg*w/10-1,y,2,h); }""", 1),
("""  cor(r,g,60,255); ret(espelho?x+w-fw:x,y,fw,h);
  cor(255,255,255,90); ret(espelho?x+w-fw:x,y,fw,3);""",
 """  cor(r,g,60,255); ret(espelho?x+w-fw:x,y,fw,h);
  cor(255,255,255,110); ret(espelho?x+w-fw:x,y,fw,3);
  { int seg; cor(10,6,20,170); /* 2.39.0 segmentos da vida */
    for(seg=1;seg<10;seg++) ret(x+seg*w/10-1,y,2,h); }""", 1),
("    barra(x,448,220,12,f->energy/100.0f,168,85,247,p);",
 "    barra(x,448,220,12,f->energy/100.0f,56,189,248,p); /* 2.39.0 azul */", 1),

# ---- combo grande com pop + narrador pt-BR ----
("""    if(f->combo>=2&&f->comboT>0&&
       !(modo==MODO_TREINO&&!desafiosAtivo&&treinoDados&&p==0)){
       /* 1.48.0 painel de dados ja mostra o combo do jogador */
      char buf[48]; int w,cx;
      textoComboNarrador(buf,sizeof buf,f->combo); /* 2.36.0 */
      w=textoLarg(buf,2);
      cx=p?636-w/2:4+w/2; /* encosta na borda do lado dele */
      textoCSombra(cx,148,2,buf,250,204,21);
    }""",
 """    if(f->combo>=2&&f->comboT>0&&
       !(modo==MODO_TREINO&&!desafiosAtivo&&treinoDados&&p==0)){
       /* 1.48.0 painel de dados ja mostra o combo do jogador;
          2.39.0 combo GRANDE estilo arcade: numero enorme com
          pop nos primeiros quadros, placa vermelha inclinada e
          a frase do narrador em pt-BR embaixo (texto; a chamada
          sintetizada continua nos marcos de 5 em 5, sem fingir
          voz gravada) */
      char buf[48],grande[24]; int w,cx,pop=f->comboT>43;
      int tam=pop?5:4, gx;
      textoComboNarrador(buf,sizeof buf,f->combo); /* 2.36.0 */
      snprintf(grande,sizeof grande,"%d GOLPES!",f->combo);
      w=textoLarg(buf,2);
      cx=p?636-w/2:4+w/2; /* encosta na borda do lado dele */
      gx=p?636-textoLarg(grande,tam):4;
      modoMistura(SDL_BLENDMODE_BLEND);
      cor(160,18,28,215); /* placa vermelha atras do numero */
      { int py=112-(pop?5:0),ph=tam*7+12,i2;
        for(i2=0;i2<ph;i2+=4)
          ret(gx-6+i2/3,py+i2,textoLarg(grande,tam)+16-i2/2,4); }
      textoSombra(gx,118-(pop?5:0),tam,grande,255,214,64);
      textoCSombra(cx,118+tam*7+8,2,buf,255,255,255);
    }""", 1),

# ---- placa do cenario no centro inferior (modos livres) ----
("""  if(modo==MODO_ARCADE){
    char buf[48]; snprintf(buf,sizeof buf,"ETAPA %d DE %d",""",
 """  if(modo!=MODO_ARCADE&&modo!=MODO_SOBREVIVENCIA){
    /* 2.39.0 placa do cenario no centro inferior, entre as
       barras de energia (Arcade/Sobrevivencia tem placa propria) */
    static const char*NOME_CEN[4]={"USINA DO METAL",
      "PRAÇA DA ROLDÃO","SALA DE PRÁTICA","CORREDOR DO TERROR"};
    const char*nm=NOME_CEN[clampi(cenarioAtual,0,3)];
    int w=textoLarg(nm,1)+16;
    modoMistura(SDL_BLENDMODE_BLEND);
    cor(8,4,16,165); ret(320-w/2,458,w,16);
    cor(168,85,247,200); moldura(320-w/2,458,w,16,1);
    textoCSombra(320,462,1,nm,216,180,254);
  }
  if(modo==MODO_ARCADE){
    char buf[48]; snprintf(buf,sizeof buf,"ETAPA %d DE %d",""", 1),
])

# ---- luz de cena + pos + presenca 238 ----
troca(main, [
("""static void desenhaLuta(void){""",
 """/* 2.39.0 LUZ DE CENA (direcao do video de referencia, desenho
   nosso): neon roxo no topo, luz quente no centro, cones de palco,
   pilares de moldura nas bordas e brilho no chao - paleta por
   cenario aprovado. So desenho, zero alocacao, atras dos
   lutadores; acessibilidade contraste desliga o veu. */
static void desenhaLuzCena(void){
  static const int NEON[4][3]={{168,85,247},{196,120,255},
                               {96,200,250},{120,220,160}};
  static const int QUENTE[4][3]={{249,170,60},{249,140,80},
                                 {200,220,255},{150,180,200}};
  const int*ne=NEON[clampi(cenarioAtual,0,3)];
  const int*qu=QUENTE[clampi(cenarioAtual,0,3)];
  int i;
  if(acessContraste) return;
  modoMistura(SDL_BLENDMODE_BLEND);
  for(i=0;i<9;i++){ /* veu neon descendo do topo */
    cor(ne[0],ne[1],ne[2],34-i*4); ret(-24,i*11,LW+48,11); }
  for(i=0;i<12;i++){ /* luz quente central (elipse em faixas) */
    int y=150+i*15, meia=300-i*i*2;
    if(meia<60) meia=60;
    cor(qu[0],qu[1],qu[2],13);
    ret(320-meia,y,meia*2,15); }
  /* cones de palco varrendo devagar */
  { int alvo=320+(int)(sinf(cenaFrame*0.011f)*150.0f);
    cor(ne[0],ne[1],ne[2],20); linha(64,-8,alvo,FLOOR_Y,42);
    cor(qu[0],qu[1],qu[2],14); linha(LW-64,-8,640-alvo,FLOOR_Y,34);
    cor(255,255,255,26); linha(64,-8,alvo,FLOOR_Y,7);
    linha(LW-64,-8,640-alvo,FLOOR_Y,6); }
  /* pilares de moldura nas bordas (profundidade) */
  for(i=0;i<2;i++){ int x=i?LW-15:-1;
    cor(10,6,20,225); ret(x,0,16,LH);
    cor(ne[0],ne[1],ne[2],150); ret(i?LW-17:15,0,2,LH);
    cor(qu[0],qu[1],qu[2],70); ret(i?LW-20:18,0,2,LH);
    { int k; for(k=0;k<8;k++){ cor(70,52,100,255);
        ret(x+5,36+k*58,5,5); } } }
  /* brilho do chao refletindo o neon */
  for(i=0;i<6;i++){ cor(ne[0],ne[1],ne[2],30-i*4);
    ret(70+i*18,FLOOR_Y+8+i*8,LW-140-i*36,4); }
}
/* 2.39.0 POS-CENA: vinheta das bordas + poeira flutuando no feixe
   de luz (deterministica pelo relogio da cena). Por cima dos
   lutadores so nas bordas; HUD desenha depois, sempre legivel. */
static void desenhaPosCena(void){
  int i;
  if(acessContraste) return;
  modoMistura(SDL_BLENDMODE_BLEND);
  for(i=0;i<7;i++){ int a=64-i*9;
    cor(4,2,12,a); ret(i*7,0,7,LH); ret(LW-7-i*7,0,7,LH); }
  for(i=0;i<4;i++){ int a=44-i*10;
    cor(4,2,12,a); ret(0,i*6,LW,6); ret(0,LH-6-i*6,LW,6); }
  for(i=0;i<36;i++){ unsigned h=hashInt((unsigned)i*131u+17u);
    int x=(int)((h%600)+(cenaFrame/(3+(int)(h%4)))+i*7)%LW;
    int y=90+(int)((h>>8)%300)+((cenaFrame/9+i)%5)-2;
    int brilho=40+(int)((h>>16)%70);
    cor(255,236,200,brilho); ret(x,y,2,2); }
}
static void desenhaLuta(void){""", 1),
("""  else desenhaFundo(0,camX); /* 2.37.3 palco da partida */
  cenaDX=sx-(int)camX; cenaDY=sy;
  desenhaLutador(&F[1],216);
  desenhaLutador(&F[0],216);""",
 """  else desenhaFundo(0,camX); /* 2.37.3 palco da partida */
  desenhaLuzCena(); /* 2.39.0 neon/quente/cones/pilares */
  cenaDX=sx-(int)camX; cenaDY=sy;
  desenhaLutador(&F[1],238); /* 2.39.0 presenca maior, caixas iguais */
  desenhaLutador(&F[0],238);""", 1),
("""  desenhaCaixas();
  cenaDX=0; cenaDY=0;
  desenhaSpeedlines();""",
 """  desenhaCaixas();
  cenaDX=0; cenaDY=0;
  desenhaPosCena(); /* 2.39.0 vinheta + poeira no feixe */
  desenhaSpeedlines();""", 1),
])

# ---- benchmark: contadores de desenho no simula ----
troca(main, [
("""  preparaTesteEstilo(0,430,560,80); fase=FASE_LUTA;
  t0=clock();
  { int i; for(i=0;i<2000;i++){ frameCount++; cenaFrame++;
      desenhaLuta(); } }
  seg=(double)(clock()-t0)/(double)CLOCKS_PER_SEC;
  printf("desenhaLuta (stub, sem GPU): %.1f us/frame de logica\\n",
         seg*1e6/2000.0);""",
 """  preparaTesteEstilo(0,430,560,80); fase=FASE_LUTA;
  desenhoChamadas=0; desenhoRetangulos=0;
  t0=clock();
  { int i; for(i=0;i<2000;i++){ frameCount++; cenaFrame++;
      desenhaLuta(); descarregaLote(); } }
  seg=(double)(clock()-t0)/(double)CLOCKS_PER_SEC;
  printf("desenhaLuta (stub, sem GPU): %.1f us/frame de logica\\n",
         seg*1e6/2000.0);
  printf("desenho 2.39.0: %.0f retangulos/frame em %.0f "
         "chamadas/frame (lote da mesma cor + culling)\\n",
         desenhoRetangulos/2000.0,desenhoChamadas/2000.0);""", 1),
])

# ---- loop principal: renderer/vsync/relogio/apertos/ritmo ----
troca(main, [
("""  ren=SDL_CreateRenderer(win,-1,SDL_RENDERER_ACCELERATED|
                               SDL_RENDERER_PRESENTVSYNC);
  if(!ren) ren=SDL_CreateRenderer(win,-1,SDL_RENDERER_SOFTWARE);
  if(!ren){ fprintf(stderr,"renderer falhou: %s\\n",SDL_GetError()); return 1; }
  SDL_RenderSetLogicalSize(ren,LW,LH); /* letterbox, sem esticar */
  modoMistura(SDL_BLENDMODE_BLEND);""",
 """  /* 2.39.0 escala linear dos sprites (presenca suave igual a
     referencia; o letterbox continua sem esticar) e lote do SDL */
  SDL_SetHint(SDL_HINT_RENDER_SCALE_QUALITY,"1");
  SDL_SetHint(SDL_HINT_RENDER_BATCHING,"1");
  ren=SDL_CreateRenderer(win,-1,SDL_RENDERER_ACCELERATED|
                               SDL_RENDERER_PRESENTVSYNC);
  if(!ren) ren=SDL_CreateRenderer(win,-1,SDL_RENDERER_ACCELERATED);
  if(!ren) ren=SDL_CreateRenderer(win,-1,SDL_RENDERER_SOFTWARE);
  if(!ren){ fprintf(stderr,"renderer falhou: %s\\n",SDL_GetError()); return 1; }
  { SDL_RendererInfo info; /* vsync de verdade ou ritmo por relogio */
    vsyncAtivo=SDL_GetRendererInfo(ren,&info)==0&&
               (info.flags&SDL_RENDERER_PRESENTVSYNC)!=0; }
  SDL_RenderSetLogicalSize(ren,LW,LH); /* letterbox, sem esticar */
  modoMistura(SDL_BLENDMODE_BLEND);""", 1),
("""  { Input prevFis[2],prevLog[2]; int rodando=1;
    Uint32 ultimo=SDL_GetTicks();
    long accUs=0; /* acumulador do timestep fixo de 60Hz */
    memset(prevFis,0,sizeof prevFis);
    memset(prevLog,0,sizeof prevLog);""",
 """  { Input prevFis[2],prevLog[2],pendFis[2],pendLog[2];
    int rodando=1;
    /* 2.39.0 relogio de performance (microssegundos de verdade;
       SDL_GetTicks em ms tremia o acumulador de 16667us) */
    Uint64 freq=SDL_GetPerformanceFrequency();
    Uint64 ultimo=SDL_GetPerformanceCounter();
    long accUs=0; /* acumulador do timestep fixo de 60Hz */
    memset(prevFis,0,sizeof prevFis);
    memset(prevLog,0,sizeof prevLog);
    memset(pendFis,0,sizeof pendFis); /* 2.39.0 apertos travados */
    memset(pendLog,0,sizeof pendLog);""", 1),
("""      SDL_Event ev; Input fis[2],log[2]; Uint32 agora; int passos;""",
 """      SDL_Event ev; Input fis[2],log[2]; Uint64 agora; int passos;""", 1),
("""      aplicaAtalhosControles(&log[0]);
      aplicaAtalhosControles(&log[1]);""",
 """      aplicaAtalhosControles(&log[0]);
      aplicaAtalhosControles(&log[1]);
      /* 2.39.0 trava os apertos ate um passo consumir (tela
         >60Hz/quadro sem passo nao perde aperto) */
      travaApertos(&pendFis[0],&fis[0]);
      travaApertos(&pendFis[1],&fis[1]);
      travaApertos(&pendLog[0],&log[0]);
      travaApertos(&pendLog[1],&log[1]);
      travaApertos(&fis[0],&pendFis[0]);
      travaApertos(&fis[1],&pendFis[1]);
      travaApertos(&log[0],&pendLog[0]);
      travaApertos(&log[1],&pendLog[1]);""", 1),
("""      agora=SDL_GetTicks();
      accUs+=(long)(agora-ultimo)*1000L; ultimo=agora;""",
 """      agora=SDL_GetPerformanceCounter();
      accUs+=(long)((agora-ultimo)*1000000ULL/(freq?freq:1));
      ultimo=agora;
      ambientePlateia=plateiaAnim; /* 2.39.0 murmureio da plateia */""", 1),
("""      if(passos>=4) accUs=0;
      cor(4,2,10,255); SDL_RenderClear(ren);""",
 """      if(passos>=4) accUs=0;
      if(passos>0){ /* 2.39.0 apertos consumidos pelo passo */
        memset(pendFis,0,sizeof pendFis);
        memset(pendLog,0,sizeof pendLog); }
      descarregaLote();
      cor(4,2,10,255); descarregaLote(); SDL_RenderClear(ren);""", 1),
("""      else desenhaLuta();
      SDL_RenderPresent(ren);
      SDL_Delay(5);""",
 """      else desenhaLuta();
      descarregaLote(); /* 2.39.0 nada do lote fica pro proximo quadro */
      SDL_RenderPresent(ren);
      /* 2.39.0 sem vsync: dorme so ate o proximo passo vencer
         (antes SDL_Delay(5) fixo somava latencia e brigava com o
         vsync). Com vsync o Present ja espera o refresh. */
      if(!vsyncAtivo&&accUs<16667L){
        long faltaMs=(16667L-accUs)/1000L;
        if(faltaMs>0) SDL_Delay((Uint32)faltaMs); }""", 1),
])

# vsyncAtivo global (perto de ren/win)
s = main.read_text()
import re
m = re.search(r"static SDL_Renderer\*ren[^;]*;", s)
print("ren decl:", m.group(0) if m else None)
if m:
    s = s.replace(m.group(0), m.group(0) +
        "\nstatic int vsyncAtivo; /* 2.39.0 detectado no renderer */", 1)
    main.write_text(s)

# ---- stub SDL ----
troca(BASE/"src/sdl_stub/SDL.h", [
("typedef uint8_t Uint8; typedef uint16_t Uint16; typedef uint32_t Uint32;",
 "typedef uint8_t Uint8; typedef uint16_t Uint16; typedef uint32_t Uint32;\ntypedef uint64_t Uint64;", 1),
("""int SDL_RenderFillRect(SDL_Renderer*, const SDL_Rect*);""",
 """int SDL_RenderFillRect(SDL_Renderer*, const SDL_Rect*);
int SDL_RenderFillRects(SDL_Renderer*, const SDL_Rect*, int);
typedef struct { const char* name; Uint32 flags; Uint32 num_texture_formats;
  Uint32 texture_formats[16]; int max_texture_width;
  int max_texture_height; } SDL_RendererInfo;
int SDL_GetRendererInfo(SDL_Renderer*, SDL_RendererInfo*);
Uint64 SDL_GetPerformanceCounter(void);
Uint64 SDL_GetPerformanceFrequency(void);
SDL_bool SDL_SetHint(const char*, const char*);
#define SDL_HINT_RENDER_SCALE_QUALITY "SDL_RENDER_SCALE_QUALITY"
#define SDL_HINT_RENDER_BATCHING "SDL_RENDER_BATCHING\"""", 1),
])
troca(BASE/"src/sdl_stub/sdl_stub.c", [
('#include <string.h>', '#include <string.h>\n#include <time.h>', 1),
("""int SDL_RenderFillRect(SDL_Renderer*r,const SDL_Rect*q){(void)r;(void)q;return 0;}""",
 """int SDL_RenderFillRect(SDL_Renderer*r,const SDL_Rect*q){(void)r;(void)q;return 0;}
int SDL_RenderFillRects(SDL_Renderer*r,const SDL_Rect*q,int n){
  (void)r;(void)q;(void)n;return 0;}
int SDL_GetRendererInfo(SDL_Renderer*r,SDL_RendererInfo*info){
  (void)r; memset(info,0,sizeof*info); info->name="stub";
  info->flags=SDL_RENDERER_ACCELERATED|SDL_RENDERER_PRESENTVSYNC;
  return 0;}
Uint64 SDL_GetPerformanceCounter(void){
  struct timespec ts; clock_gettime(CLOCK_MONOTONIC,&ts);
  return (Uint64)ts.tv_sec*1000000ULL+(Uint64)ts.tv_nsec/1000ULL;}
Uint64 SDL_GetPerformanceFrequency(void){return 1000000ULL;}
SDL_bool SDL_SetHint(const char*n,const char*v){(void)n;(void)v;return SDL_TRUE;}""", 1),
])
print("ok")
