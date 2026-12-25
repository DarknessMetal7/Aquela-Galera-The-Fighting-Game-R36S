#!/usr/bin/env python3
"""2.40.0 EFEITOS PROFISSIONAIS (so R36S/R36H, local, sem subir).

Hierarquia de impacto por forca do golpe, so desenho:
- fagulhas finas deterministicas (FX_FAGULHA, slot morto do enum)
  em leque fixo, 3/6/9/12 por forca 0/1/2/3, sem rnd (o rng da
  luta nao muda), segunda escala de detalhe alem das lascas;
- poeira baixa deterministica no chao em impacto pesado/K.O.
  perto do solo (peso sem cobrir rosto/HUD);
- bloqueio hierarquico: defender golpe medio/pesado ganha
  fagulhas ciano extras e tremor maior (antes era tudo forca 0);
- tremor por forca 3/5/8 (antes 4/6/7: leve grande demais,
  pesado perto do medio), golpe final do super 9, K.O. 9/18
  segue o pico; duracoes iguais (desenho nao consome rnd novo);
- pool de 220 com prioridade: cheio, impacto novo despeja
  poeira/rastro velho em vez de sumir em silencio.
Hitstop/frame data/dano/caixas/balanceamento/save/PvP/replay
intactos. Zero alocacao, sem asset externo.
"""
import pathlib, sys

P = pathlib.Path(__file__).resolve().parent.parent / "src" / "main.c"
s = P.read_text(encoding="utf-8")

def troca(velho, novo, n=1):
    global s
    c = s.count(velho)
    assert c == n, f"ancora {c}x (esperado {n}): {velho[:90]!r}"
    s = s.replace(velho, novo)

# 1) cabecalho + versao
troca("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.39.0 VISUAL/FLUIDEZ""",
"""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.40.0 EFEITOS PROFISSIONAIS (local, sem subir): hierarquia de
   impacto por forca do golpe, so desenho -- fagulhas finas
   deterministicas (FX_FAGULHA) 3/6/9/12 por forca 0/1/2/3 sem
   rnd novo (rng da luta intacto), poeira baixa no chao em golpe
   pesado/K.O. perto do solo, bloqueio medio/pesado com fagulhas
   ciano e tremor maior (antes tudo forca 0), tremor 3/5/8 por
   forca (final do super 9, K.O. 9/18 segue o pico; duracoes
   iguais) e pool de 220 com prioridade (impacto novo despeja
   poeira/rastro velho em vez de sumir). Hitstop/frame data/
   dano/caixas/balanceamento/save/PvP/replay intactos, zero
   alocacao, sem cobrir rosto/HUD, sem asset externo.
   2.39.0 VISUAL/FLUIDEZ""")
troca('#define VERSAO "2.39.0"', '#define VERSAO "2.40.0"')
n = s.count('strcmp(VERSAO,"2.39.0")')
assert n > 100, n
s = s.replace('strcmp(VERSAO,"2.39.0")', 'strcmp(VERSAO,"2.40.0")')
print("asserts de versao atualizados:", n)

# 2) pool com prioridade + helpers de hierarquia (antes de fxImpactoEx)
troca("""typedef struct { int ativo,t,vida,tam,tipo,cor,dir;
                 float x,y,vx,vy,grav,ang; } Particula;
static Particula part[MAXPART];
static void fxParticula(int tipo,float x,float y,float vx,float vy,
                        int vida,int tam,int cor,float grav,float ang,int dir){
  int i; for(i=0;i<MAXPART;i++) if(!part[i].ativo){
    part[i].ativo=1; part[i].t=0; part[i].vida=vida; part[i].tam=tam;
    part[i].tipo=tipo; part[i].cor=cor; part[i].dir=dir;
    part[i].x=x; part[i].y=y; part[i].vx=vx; part[i].vy=vy;
    part[i].grav=grav; part[i].ang=ang; return; }
}""",
"""typedef struct { int ativo,t,vida,tam,tipo,cor,dir;
                 float x,y,vx,vy,grav,ang; } Particula;
static Particula part[MAXPART];
/* 2.40.0 prioridade do pool: nucleo/anel/garra do impacto sao o
   que o olho le no contato; poeira/rastro/fagulha sao tempero.
   Pool cheio, o novo despeja o tempero mais velho em vez de
   sumir em silencio bem no pico (super/K.O.). Deterministico,
   zero alocacao; so varre o pool quando ele esta cheio. */
static int fxPrioridade(int tipo){
  switch(tipo){
    case FX_NUCLEO: case FX_ANEL: case FX_GARRA: return 5;
    case FX_LASCA: case FX_CORTE: case FX_SISMICO: return 4;
    case FX_SPEED: case FX_FOLHA: case FX_BOUNCE:
    case FX_TATAME: return 3;
    case FX_ESTILO: case FX_RASTRO_PE: return 2;
    default: return 1; /* FX_POEIRA, FX_FAGULHA */
  }
}
static void fxParticula(int tipo,float x,float y,float vx,float vy,
                        int vida,int tam,int cor,float grav,float ang,int dir){
  int i,vitima=-1,pri=fxPrioridade(tipo);
  for(i=0;i<MAXPART;i++) if(!part[i].ativo){ vitima=i; break; }
  if(vitima<0){ /* cheio: despeja o de menor prioridade/mais velho */
    int piorPri=99; float piorU=-1.0f;
    for(i=0;i<MAXPART;i++){ int pp=fxPrioridade(part[i].tipo);
      float u=part[i].vida>0?(float)part[i].t/part[i].vida:1.0f;
      if(pp<piorPri||(pp==piorPri&&u>piorU)){
        piorPri=pp; piorU=u; vitima=i; } }
    if(pri<=piorPri) return; /* tempero nao despeja impacto */
  }
  part[vitima].ativo=1; part[vitima].t=0; part[vitima].vida=vida;
  part[vitima].tam=tam; part[vitima].tipo=tipo; part[vitima].cor=cor;
  part[vitima].dir=dir; part[vitima].x=x; part[vitima].y=y;
  part[vitima].vx=vx; part[vitima].vy=vy; part[vitima].grav=grav;
  part[vitima].ang=ang;
}
/* 2.40.0 hierarquia do tremor (so amplitude; duracao igual pra
   o desenho nao consumir rnd novo): leve seco, medio claro,
   pesado grande, final do super no nivel do K.O. (9, mas o
   K.O. dura 18f e tem clarao/lenta: continua o pico). */
static int ampTremeImpacto(int forca,int superFinal){
  if(superFinal) return 9;
  return forca>=2?8:(forca==1?5:3);
}
static int ampTremeBloqueio(int forca){
  return forca>=2?4:(forca==1?3:2);
}
/* 2.40.0 fagulhas finas deterministicas: leque fixo por indice,
   sem rnd (o rng da luta e o balanceamento nao mudam), segunda
   escala de detalhe alem das lascas grossas -- e o que separa
   impacto de arcade de borrao. Quantidade/tamanho/velocidade
   crescem com a forca; vida curta, nao cobre rosto nem HUD. */
static void fxFagulhas(float x,float y,int dir,int cor,int forca){
  int i,n=3+forca*3;
  for(i=0;i<n;i++){
    float desvio=(n>1?(float)i/(n-1)-0.5f:0.0f)*1.75f; /* +-50 graus */
    float a=(dir>0?0.0f:3.14159f)+desvio*(dir>0?1:-1);
    float v=3.6f+(i%3)*1.35f+forca*0.75f;
    fxParticula(FX_FAGULHA,x,y,cosf(a)*v,sinf(a)*v-0.9f,
                9+(i%4)+forca,10+forca*3,cor,0.22f,a,dir);
  }
}
/* 2.40.0 poeira baixa do impacto pesado: anel de poeira rente ao
   chao, deterministico, so quando o contato e perto do solo --
   da peso ao golpe sem subir pro rosto. */
static void fxPoeiraImpactoPesado(float x,int dir,int forca){
  int i,n=4+forca*2;
  for(i=0;i<n;i++){ int lado=(i%2)?1:-1;
    fxParticula(FX_POEIRA,x+lado*(8+i*11),
                (float)FLOOR_Y-3-(i%3)*4,
                lado*(0.9f+0.22f*i),-(0.35f+0.14f*(i%3)),
                16+forca*4+i,5+forca,5,-0.012f,0,dir); }
}""")

# 3) fxImpactoEx ganha fagulhas + poeira pesada (sem rnd novo)
troca("""  /* speedlines curtas atravessando o ponto de contato */
  for(i=0;i<5+forca*2;i++){
    float oy=(rnd(45)-22)*(0.7f+forca*0.25f);
    fxParticula(FX_SPEED,x-dir*(14+rnd(16)),y+oy,
                dir*(7.5f+rnd(40)/10.0f),oy*0.012f,5+rnd(3),
                20+rnd(18)+forca*7,cor,0,0,dir);
  }
}""",
"""  /* speedlines curtas atravessando o ponto de contato */
  for(i=0;i<5+forca*2;i++){
    float oy=(rnd(45)-22)*(0.7f+forca*0.25f);
    fxParticula(FX_SPEED,x-dir*(14+rnd(16)),y+oy,
                dir*(7.5f+rnd(40)/10.0f),oy*0.012f,5+rnd(3),
                20+rnd(18)+forca*7,cor,0,0,dir);
  }
  /* 2.40.0 detalhe fino + peso no chao, deterministicos */
  fxFagulhas(x,y,dir,cor,forca);
  if(forca>=2&&y>(float)FLOOR_Y-115)
    fxPoeiraImpactoPesado(x,dir,forca);
}""")

# 4) bloqueio hierarquico (forca ja calculada pelo dano do golpe)
troca("""    hitstop=4; treme(2,6);
    d->flashT=2; d->flashTipo=3;              /* flash de 1 frame */
    fxImpactoEx(contatoX,contatoY,dir,3,0,
                !ehProjetil&&a->act==ACT_KICK);""",
"""    hitstop=4; treme(ampTremeBloqueio(forca),6); /* 2.40.0 */
    d->flashT=2; d->flashTipo=3;              /* flash de 1 frame */
    fxImpactoEx(contatoX,contatoY,dir,3,0,
                !ehProjetil&&a->act==ACT_KICK);
    /* 2.40.0 defender golpe medio/pesado le mais pesado que
       defender jab (fagulhas ciano deterministicas, sem rnd),
       sempre abaixo do acerto limpo da mesma forca */
    if(forca>=1) fxFagulhas(contatoX,contatoY,dir,3,forca);""")

# 5) tremor do acerto limpo por forca + final do super
troca("""    treme(forca>=2?7:(forca==1?6:4),forca>=1?12:8);""",
"""    treme(ampTremeImpacto(forca,
          seqSuper&&etapaSuper>=SUPER_HITS),forca>=1?12:8);""")

# 6) desenho da fagulha (linha fina branca/colorida, alfa que
#    segura e cai no fim: punch de arcade sem cobrir o rosto)
troca("""    } else if(q->tipo==FX_POEIRA){""",
"""    } else if(q->tipo==FX_FAGULHA){
      /* 2.40.0 fagulha fina apontando pro rumo do voo: nucleo
         branco curto + cauda colorida, alfa sqrt (segura o
         brilho e apaga seco no fim da vida curta) */
      float vx=q->vx,vy=q->vy,vm=sqrtf(vx*vx+vy*vy);
      float ux=vm>0.01f?vx/vm:q->dir, uy=vm>0.01f?vy/vm:0;
      float comp=q->tam*(1.15f-u*0.55f);
      int af=(int)(255.0f*sqrtf(1.0f-u));
      cor(c[0],c[1],c[2],af);
      linha((int)q->x,(int)q->y,
            (int)(q->x-ux*comp),(int)(q->y-uy*comp),2);
      cor(255,255,255,af);
      linha((int)(q->x+ux*3),(int)(q->y+uy*3),
            (int)(q->x-ux*comp*0.45f),(int)(q->y-uy*comp*0.45f),2);
    } else if(q->tipo==FX_POEIRA){""")

# 7) bloco de teste 2.40.0 antes do veredito do harness
troca("""  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n":"TESTE HEADLESS: OK\\n",erros);""",
"""  { /* ===== 2.40.0: EFEITOS PROFISSIONAIS =====
       hierarquia por forca (fagulhas/poeira/tremor), bloqueio
       hierarquico, pool com prioridade; sem rnd novo, hitstop/
       frame data/dano/caixas/save/replay intactos. */
    int ok=1,f,tot[4],fag[4],nucTam[4]; unsigned rngAntes;
    /* hierarquia do tremor: monotona, K.O. (9) segue o pico,
       bloqueio sempre abaixo do acerto limpo da mesma forca */
    if(!(ampTremeImpacto(0,0)<ampTremeImpacto(1,0)&&
         ampTremeImpacto(1,0)<ampTremeImpacto(2,0)&&
         ampTremeImpacto(2,0)<ampTremeImpacto(0,1)&&
         ampTremeImpacto(0,1)==9)) ok=0;
    for(f=0;f<3;f++)
      if(ampTremeBloqueio(f)>=ampTremeImpacto(f,0)) ok=0;
    if(!(ampTremeBloqueio(0)<ampTremeBloqueio(1)&&
         ampTremeBloqueio(1)<ampTremeBloqueio(2))) ok=0;
    /* acessibilidade escala o tremor novo igual ao de sempre */
    { int salvoT=acessTremor;
      acessTremor=1; if(ampTremor(ampTremeImpacto(2,0))!=2) ok=0;
      acessTremor=2; if(ampTremor(ampTremeImpacto(2,0))!=0) ok=0;
      acessTremor=salvoT; }
    /* impacto por forca: total, fagulhas e nucleo crescem;
       poeira pesada so em forca>=2 perto do chao */
    for(f=0;f<4;f++){ int i;
      memset(part,0,sizeof part); rngState=240000+f;
      fxImpacto(500,(float)FLOOR_Y-100,1,0,f);
      tot[f]=contaParticulas(); fag[f]=contaFX(FX_FAGULHA);
      nucTam[f]=0;
      for(i=0;i<MAXPART;i++)
        if(part[i].ativo&&part[i].tipo==FX_NUCLEO)
          nucTam[f]=part[i].tam;
      if(fag[f]!=3+f*3) ok=0;
      if(f<2&&contaFX(FX_POEIRA)!=0) ok=0;
      if(f>=2&&contaFX(FX_POEIRA)!=4+f*2) ok=0;
    }
    if(!(tot[0]<tot[1]&&tot[1]<tot[2]&&tot[2]<tot[3])) ok=0;
    if(!(nucTam[0]<nucTam[1]&&nucTam[1]<nucTam[2]&&
         nucTam[2]<nucTam[3])) ok=0;
    /* impacto pesado longe do chao (aereo) nao levanta poeira */
    memset(part,0,sizeof part); rngState=240100;
    fxImpacto(500,(float)FLOOR_Y-220,1,2,2);
    if(contaFX(FX_POEIRA)!=0||contaFX(FX_FAGULHA)!=9) ok=0;
    /* fagulhas/poeira deterministicas: rng da luta intacto */
    memset(part,0,sizeof part); rngState=240200; rngAntes=rngState;
    fxFagulhas(500,320,1,3,2); fxPoeiraImpactoPesado(500,1,2);
    if(rngState!=rngAntes) ok=0;
    if(contaFX(FX_FAGULHA)!=9||contaFX(FX_POEIRA)!=8) ok=0;
    /* bloqueio hierarquico pelo motor de dano: defender golpe
       pesado gera mais fagulhas ciano que defender jab, sem
       mudar hitstop (4) nem vida alem do chip de sempre */
    { int fagBloq[2],hs[2],k;
      for(k=0;k<2;k++){
        preparaTesteEstilo(0,430,560,80); fase=FASE_LUTA;
        modo=MODO_VS2P; memset(part,0,sizeof part);
        F[1].blocking=1; F[1].blockCrouch=0; F[1].y=0;
        F[0].act=k?ACT_SPECIAL:ACT_PUNCH;
        aplicaDano(0,1,k?110:46,12,8,2.0f,0,k?2:0,ALT_MEDIO,
                   540,(float)FLOOR_Y-110);
        fagBloq[k]=contaFX(FX_FAGULHA); hs[k]=hitstop;
        if(F[1].act!=ACT_BLOCK) ok=0;
      }
      if(!(fagBloq[1]>fagBloq[0])) ok=0;
      if(hs[0]!=4||hs[1]!=4) ok=0; /* hitstop intacto */
    }
    /* pool com prioridade: cheio de poeira, nucleo entra
       despejando 1 poeira; cheio de nucleo, poeira nao entra */
    memset(part,0,sizeof part);
    { int i; for(i=0;i<MAXPART;i++)
        fxParticula(FX_POEIRA,100,100,0,0,60,4,5,0,0,1); }
    if(contaParticulas()!=MAXPART) ok=0;
    fxParticula(FX_NUCLEO,500,320,1,0,8,64,2,0,0,1);
    if(contaParticulas()!=MAXPART||contaFX(FX_NUCLEO)!=1||
       contaFX(FX_POEIRA)!=MAXPART-1) ok=0;
    memset(part,0,sizeof part);
    { int i; for(i=0;i<MAXPART;i++)
        fxParticula(FX_NUCLEO,100,100,0,0,60,40,0,0,0,1); }
    fxParticula(FX_POEIRA,500,420,0,0,20,4,5,0,0,1);
    fxParticula(FX_FAGULHA,500,320,3,0,10,16,0,0,0,1);
    if(contaFX(FX_POEIRA)!=0||contaFX(FX_FAGULHA)!=0||
       contaFX(FX_NUCLEO)!=MAXPART) ok=0;
    /* desenho com fagulhas/poeira sem mutar a luta */
    preparaTesteEstilo(0,430,560,80); fase=FASE_LUTA;
    modo=MODO_VSCPU; cenarioAtual=CEN_USINA;
    memset(part,0,sizeof part); rngState=240300;
    fxImpacto(500,(float)FLOOR_Y-100,1,2,3);
    { int hp0=F[0].hp,hp1=F[1].hp;
      desenhaParticulas(); desenhaLuta(); descarregaLote();
      if(F[0].hp!=hp0||F[1].hp!=hp1) ok=0; }
    memset(part,0,sizeof part);
    if(sizeof(ReplaySnap)!=3380||SUPER_CUSTO!=70||TEX_MAX!=142)
      ok=0;
    if(strcmp(VERSAO,"2.40.0")) ok=0;
    printf("efeitos profissionais 2.40.0: fagulhas 3/6/9/12 e "
           "total %d/%d/%d/%d por forca, poeira pesada so perto "
           "do chao, tremor 3/5/8 super-final 9 (K.O. pico), "
           "bloqueio pesado le mais pesado sem mudar hitstop, "
           "pool 220 com prioridade, sem rnd novo, snapshot "
           "3380, versao %s, ok %d\\n",
           tot[0],tot[1],tot[2],tot[3],VERSAO,ok);
    if(!ok){ printf("FALHA: efeitos profissionais 2.40.0\\n");
      erros++; }
    cenarioAtual=CEN_USINA; modo=MODO_VS2P; tela=TELA_MENU;
  }
  printf(erros?"TESTE HEADLESS: %d FALHA(S)\\n":"TESTE HEADLESS: OK\\n",erros);""")

P.write_text(s, encoding="utf-8")
print("ok, linhas:", s.count("\n"))
