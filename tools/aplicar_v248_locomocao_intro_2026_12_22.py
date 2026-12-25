#!/usr/bin/env python3
"""v2.48.0 local (Guigo 2026-12-22, sem subir):
1) LOCOMOCAO NATURAL Darkness/Batuta/Sombra (e irmaos DLC):
   diagnostico medido -- passada fixa 72/120px pra todos fazia o
   ciclo de 2 passos durar 23f andando e 19f correndo no
   Darkness (passo de 9-12f, 5-6 passos/s) e os limiares
   desiguais dos 16 tempos pulavam 2-3 subquadros por frame
   correndo (397/599 saltos) com troca de pose quase todo frame.
   Correcao sem sprite novo (cache teto 360 intacto): passada
   por personagem (ciclo andar 44f, correr 30f na velocidade
   cheia), tempos uniformes nos 32 subquadros e interpolacao
   continua das transformacoes (dy/esc/rot/dx/ghost) no desenho
   do andar/correr/pulo da dupla (Sombra herda pelo estilo
   copiado). Frame data/dano/caixas/save/PvP/replay intactos.
2) INTRO SHOW DE METAL + TITULO FORTE: turma curtindo o show
   (headbang), depois preocupada (luz vermelha fraca, plateia
   para, baloes), Alex agride o Mushi (POW com recuo), camera
   sobe e o titulo entra grande no centro com
   "TOQUE OU APERTE START" (toque/clique = START na intro/menu).
3) --captura-real-cena/--video-real: prova do framebuffer real
   (SDL dummy+software+RenderReadPixels) das cenas intro/loco/
   sombra, PNG unico ou sequencia pra montar video.
"""
import re
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
P = BASE / "src/main.c"
s = P.read_text()
orig = s
bak = BASE / "tools/main-antes-v248-locomocao-intro.c.bak"
if not bak.exists():
    shutil.copyfile(P, bak)


def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, f"nao achei: {old[:90]!r} ({s.count(old)})"
    s = s.replace(old, new, n)


def rep_all(old, new, minimo=1):
    global s
    assert s.count(old) >= minimo, f"nao achei: {old[:90]!r} ({s.count(old)})"
    s = s.replace(old, new)


# ---------------- versao ----------------
rep('#define VERSAO "2.47.0"', '#define VERSAO "2.48.0"')
rep_all('strcmp(VERSAO,"2.47.0")', 'strcmp(VERSAO,"2.48.0")', 100)
rep("/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n",
    "/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n"
    "   2.48.0 LOCOMOCAO NATURAL + INTRO SHOW DE METAL (local, sem\n"
    "   subir, 2026-12-22): andar/correr/pulo da dupla do video\n"
    "   (Darkness/Batuta, Sombra herda) sem o ciclo curto que\n"
    "   pulava subquadros -- passada por personagem (ciclo 44f\n"
    "   andar/30f correr), tempos uniformes e transformacao\n"
    "   interpolada quadro a quadro, sem sprite novo (cache 360).\n"
    "   Intro: turma curtindo o show de metal, depois preocupada,\n"
    "   Alex agride o Mushi, titulo grande no centro com TOQUE OU\n"
    "   APERTE START (toque/clique vale START). Sem CI/aparelho.\n")

# ---------------- passada por personagem ----------------
rep('#define PASSADA_ANDAR 72.0f   /* 1.24.0 px por ciclo de 8 tempos */\n'
    '#define PASSADA_CORRER 120.0f /* 1.24.0 px por ciclo de 8 tempos */',
    '/* 2.48.0 passada por personagem: o ciclo de 2 passos dura\n'
    '   44f andando e 30f correndo na velocidade cheia de cada um\n'
    '   (antes 72/120px fixos: Darkness a 23f/19f por ciclo, passo\n'
    '   de 9-12f, perna girando sem sair do lugar). O px do ciclo\n'
    '   sai da velocidade real (passadaPx), entao o pe de apoio\n'
    '   continua sincronizado com o deslocamento. */\n'
    '#define PASSADA_ANDAR_FRAMES 44.0f\n'
    '#define PASSADA_CORRER_FRAMES 30.0f')
rep("""static const float CHAR_JMP[NCHAR] = {1.0f,0.86f,0.92f,1.12f,1.05f,1.08f,
                                      0.98f,0.84f,1.05f,1.0f,1.10f};""",
    """static const float CHAR_JMP[NCHAR] = {1.0f,0.86f,0.92f,1.12f,1.05f,1.08f,
                                      0.98f,0.84f,1.05f,1.0f,1.10f};
/* 2.48.0 px por ciclo (2 passos) do andar/correr deste lutador:
   velocidade cheia x duracao alvo do ciclo. Darkness 136/191px,
   Batuta 101/141px (a Sombra copia o estilo, logo a passada). */
static float passadaPx(int ch,int running){
  return CHAR_SPD[ch]*(running?2.05f*PASSADA_CORRER_FRAMES
                               :PASSADA_ANDAR_FRAMES); }""")
rep("      float passada=f->running?PASSADA_CORRER:PASSADA_ANDAR;",
    "      float passada=passadaPx(f->ch,f->running); /* 2.48.0 */")
rep_all("esperado=F[0].animFase*PASSADA_ANDAR;",
        "esperado=F[0].animFase*passadaPx(F[0].ch,0);", 2)
rep("esperado=F[0].animFase*PASSADA_CORRER;",
    "esperado=F[0].animFase*passadaPx(F[0].ch,1);")
rep_all("fabsf((F[0].x-x0)-F[0].animFase*PASSADA_ANDAR)",
        "fabsf((F[0].x-x0)-F[0].animFase*passadaPx(F[0].ch,0))", 6)
rep_all("if(PASSADA_ANDAR!=72.0f||PASSADA_CORRER!=120.0f) ok=0;",
        "if(PASSADA_ANDAR_FRAMES!=44.0f||PASSADA_CORRER_FRAMES!=30.0f||"
        "fabsf(passadaPx(0,0)-136.4f)>0.01f||"
        "fabsf(passadaPx(0,1)-190.65f)>0.01f||"
        "fabsf(passadaPx(1,0)-101.2f)>0.01f||"
        "fabsf(passadaPx(1,1)-141.45f)>0.01f) ok=0;", 2)

# ---------------- tempos uniformes (6 clips + generico) ----------------
padrao_loco = re.compile(
    r"    static const int LIM_ANDAR\[15\]=\{90,140,200,250,340,390,\n"
    r"      450,500,590,640,700,750,840,890,950\};\n"
    r"    static const int LIM_CORRER\[15\]=\{60,100,150,190,350,390,\n"
    r"      440,500,560,600,650,690,850,890,940\};\n"
    r"    const int\*lim=f->running\?LIM_CORRER:LIM_ANDAR;\n"
    r"    float frac=f->animFase-\(float\)floor\(\(double\)f->animFase\);\n"
    r"    int pm=\(int\)\(frac\*1000\.0f\),passo=0,ini,fim,sub;\n"
    r"    if\(pm<0\) pm=0;\n"
    r"    if\(pm>999\) pm=999;\n"
    r"    while\(passo<15&&pm>=lim\[passo\]\) passo\+\+;\n"
    r"    ini=passo\?lim\[passo-1\]:0;\n"
    r"    fim=passo<15\?lim\[passo\]:1000;\n"
    r"    sub=\(pm-ini\)\*2/\(fim-ini\);\n"
    r"    if\(sub>1\) sub=1;\n"
    r"    return f->running\?&CLIP_CORRER_(\w+)\[passo\*2\+sub\]\n"
    r"                      :&CLIP_ANDAR_\w+\[passo\*2\+sub\]; \}")


def loco_uniforme(m):
    nome = m.group(1)
    return ("    /* 2.48.0 tempos uniformes: os limiares desiguais\n"
            "       pulavam subquadros nos tempos curtos e seguravam\n"
            "       demais no voo; agora cada um dos 32 subquadros\n"
            "       dura o mesmo pedaco do ciclo */\n"
            "    float frac=f->animFase-(float)floor((double)f->animFase);\n"
            "    int idx=(int)(frac*32.0f);\n"
            "    if(idx<0) idx=0;\n"
            "    if(idx>31) idx=31;\n"
            f"    return f->running?&CLIP_CORRER_{nome}[idx]\n"
            f"                      :&CLIP_ANDAR_{nome}[idx]; }}")


s, n_loco = padrao_loco.subn(loco_uniforme, s)
assert n_loco == 6, n_loco

rep("""    static const int LIM_ANDAR[15]={90,140,200,250,340,390,450,500,
      590,640,700,750,840,890,950};
    static const int LIM_CORRER[15]={60,100,150,190,350,390,440,500,
      560,600,650,690,850,890,940};""",
    "    /* 2.48.0 tempos uniformes tambem no generico (16 tempos) */")
rep("""    const int*lim=f->running?LIM_CORRER:LIM_ANDAR;
    float frac=f->animFase-(float)floor((double)f->animFase);
    int pm=(int)(frac*1000.0f),passo=0;
    while(passo<15&&pm>=lim[passo]) passo++;""",
    """    float frac=f->animFase-(float)floor((double)f->animFase);
    int passo=(int)(frac*16.0f);
    if(passo<0) passo=0;
    if(passo>15) passo=15;""")

# ---------------- interpolacao continua (dupla + Sombra) ----------------
rep("static int guardaNaTela(Fighter*f); /* def. junto do freadaSaidaNaTela */",
    """/* 2.48.0 LOCOMOCAO SUAVE da dupla do video (Darkness ch0,
   Batuta ch1; a Sombra herda por copiar o estilo): a pose segue
   discreta (quadro a quadro de verdade), mas a transformacao
   (dy/escX/escY/rot/dx/ghost) interpola entre o subquadro atual
   e o proximo pela posicao continua no ciclo (animFase) ou no
   voo (vy dentro da faixa). Sem isso o corpo saltava de
   inclinacao/bob a cada troca de pose -- o "travado" que o
   Guigo viu. So desenho: pose/caixa/frame data nao leem daqui,
   zero alocacao, nenhum sprite novo (cache teto 360 igual). */
static int locoSuave(Fighter*f,QuadroClip*out){
  const QuadroClip*clip; int n,i,j; float u,t;
  if(f->ch!=0&&f->ch!=1) return 0;
  if(f->y<0){
    static const float LO[11]={-16.0f,-12.0f,-9.0f,-6.0f,
      -3.5f,-1.5f,1.5f,4.0f,6.5f,9.0f,11.5f};
    static const float HI[11]={-12.0f,-9.0f,-6.0f,-3.5f,
      -1.5f,1.5f,4.0f,6.5f,9.0f,11.5f,15.5f};
    int b=f->vy<-12.0f?0:f->vy<-9.0f?1:f->vy<-6.0f?2:
          f->vy<-3.5f?3:f->vy<-1.5f?4:f->vy<=1.5f?5:
          f->vy<=4.0f?6:f->vy<=6.5f?7:f->vy<=9.0f?8:
          f->vy<=11.5f?9:10;
    u=b*3.0f+(f->vy-LO[b])*3.0f/(HI[b]-LO[b]);
    clip=f->ch?CLIP_PULO_BATUTA:CLIP_PULO_DARK; n=33;
  } else if(f->running||f->walkAnim>0){
    float frac=f->animFase-(float)floor((double)f->animFase);
    u=frac*32.0f;
    clip=f->ch?(f->running?CLIP_CORRER_BATUTA:CLIP_ANDAR_BATUTA)
              :(f->running?CLIP_CORRER_DARK:CLIP_ANDAR_DARK);
    n=32;
  } else return 0;
  if(u<0) u=0;
  if(u>n-0.001f) u=n-0.001f;
  i=(int)u; t=u-(float)i;
  j=n==32?(i+1)%32:(i+1<33?i+1:32);
  out->pose=clip[i].pose;
  out->dy=clip[i].dy+(clip[j].dy-clip[i].dy)*t;
  out->escX=clip[i].escX+(clip[j].escX-clip[i].escX)*t;
  out->escY=clip[i].escY+(clip[j].escY-clip[i].escY)*t;
  out->rot=clip[i].rot+(clip[j].rot-clip[i].rot)*t;
  out->ghost=clip[i].ghost+(clip[j].ghost-clip[i].ghost)*t;
  out->dx=clip[i].dx+(clip[j].dx-clip[i].dx)*t;
  return 1; }
static int guardaNaTela(Fighter*f); /* def. junto do freadaSaidaNaTela */""")

# desenho principal + fantasma usam a transformacao interpolada
rep("""      locoDarkNaTela(f)?quadroLocoDark(f):
      quadroSuperDark(f);
    int cx=dx+dw/2, cy=dy+dh/2;""",
    """      locoDarkNaTela(f)?quadroLocoDark(f):
      quadroSuperDark(f);
    QuadroClip suave;
    if((locoDarkNaTela(f)||locoBatutaNaTela(f))&&
       locoSuave(f,&suave)) q=&suave; /* 2.48.0 sem salto */
    int cx=dx+dw/2, cy=dy+dh/2;""")
rep("""      locoDarkNaTela(f)?quadroLocoDark(f):
      quadroSuperDark(f);
          int cx2=dst.x+dst.w/2, cy2=dst.y+dst.h/2;""",
    """      locoDarkNaTela(f)?quadroLocoDark(f):
      quadroSuperDark(f);
          QuadroClip suave;
          if((locoDarkNaTela(f)||locoBatutaNaTela(f))&&
             locoSuave(f,&suave)) q=&suave; /* 2.48.0 idem */
          int cx2=dst.x+dst.w/2, cy2=dst.y+dst.h/2;""")

# ---------------- intro show de metal ----------------
rep("""#define INTRO_POW_T 150
#define INTRO_CAMERA_T 455
#define INTRO_TITULO_T 575
static int introEtapa(int t){
  if(t<INTRO_POW_T) return 0;
  if(t<INTRO_CAMERA_T) return 1;
  if(t<INTRO_TITULO_T) return 2;
  return 3;
}
static int introBalao(int t){ /* -1 nenhum; 0..3 na ordem da turma */
  if(t<175||t>=INTRO_CAMERA_T) return -1;
  return (t-175)/70>3?3:(t-175)/70;
}""",
    """/* 2.48.0 intro show de metal (Guigo): 0 turma curtindo o show,
   1 turma preocupada (Alex estranho, luz tensa), 2 Alex agride
   o Mushi (POW + baloes), 3 titulo forte no centro. A camera
   sobe de INTRO_CAMERA_T ao titulo, como antes. */
#define INTRO_PREOCUPA_T 210
#define INTRO_POW_T 330
#define INTRO_CAMERA_T 455
#define INTRO_TITULO_T 575
static int introEtapa(int t){
  if(t<INTRO_PREOCUPA_T) return 0;
  if(t<INTRO_POW_T) return 1;
  if(t<INTRO_TITULO_T) return 2;
  return 3;
}
static int introBalao(int t){ /* -1 nenhum; 0..3 na ordem da turma */
  if(t<INTRO_PREOCUPA_T||t>=INTRO_CAMERA_T) return -1;
  if(t<270) return 0;          /* Darkness, preocupado */
  if(t<INTRO_POW_T) return 1;  /* Batuta, preocupado */
  if(t<392) return 2;          /* Nuscas, depois do POW */
  return 3;                    /* Piu, depois do POW */
}""")
rep("""  if(introT==INTRO_POW_T) somSoco();""",
    """  if(introT==INTRO_PREOCUPA_T) somBloqueio(); /* clima pesa */
  if(introT==INTRO_POW_T) somSoco();""")

# palco tenso na fase preocupada: luz fraca vermelha, plateia para
rep("static void desenhaPracaIntro(int dy,int t){\n  int i,x,y;",
    "static void desenhaPracaIntro(int dy,int t){\n  int i,x,y;\n"
    "  int tenso=(t>=INTRO_PREOCUPA_T&&t<INTRO_POW_T); /* 2.48.0 */")
rep("      int acesa=((t/18)+i)%5!=3;",
    "      int acesa=tenso?(i==2):(((t/18)+i)%5!=3);")
rep("""        for(y=0;y<150;y+=6){ int hw=8+y/4;
          cor(i%2?168:255,i%2?85:60,i%2?247:60,34-y/6);""",
    """        for(y=0;y<150;y+=6){ int hw=8+y/4;
          if(tenso) cor(220,38,38,26-y/8);
          else cor(i%2?168:255,i%2?85:60,i%2?247:60,34-y/6);""")
rep("      int pulo=(int)(fabsf(sinf(t*0.14f+i*0.9f))*7.0f);",
    "      int pulo=tenso?0:(int)(fabsf(sinf(t*0.14f+i*0.9f))*7.0f);")

# desenhaIntro nova: curtindo -> preocupada -> POW -> titulo forte
nova_intro = '''static void desenhaIntro(void){
  int t=introT,dy=introCamera(t),chao=402+dy,balao,etapa=introEtapa(t),i;
  /* 2.48.0 turma espalhada no palco (antes apertada na metade
     esquerda, com o POW longe do soco): Darkness, Batuta,
     Nuscas, Piu, Mushi e Alex fechando a fila */
  static const int CX[6]={66,154,242,332,438,542};
  desenhaPracaIntro(dy,t);
  if(etapa<3||dy<300){
    for(i=0;i<6;i++){
      int pose,px=CX[i],py=chao,face=1;
      if(etapa==0){ /* curtindo o show: headbang no ritmo */
        int quique=(int)(fabsf(sinf(t*0.21f+i*1.05f))*9.0f);
        static const int CURTE[4]={POSE_TAUNT,POSE_TAUNT2,
                                   POSE_VITORIA,POSE_IDLE2};
        pose=CURTE[((t/14)+i)%4]; py=chao-quique;
        if(i==5) face=-1;
      } else if(i<4){ /* preocupados, olhando pro Alex */
        pose=(i%2)?POSE_IDLE:POSE_IDLE3;
      } else if(i==4){ /* Mushi: recua quando o Alex levanta */
        pose=etapa==1?POSE_IDLE2:POSE_HIT;
        if(etapa==2){ int rec=(t-INTRO_POW_T)*2;
          px-=rec>38?38:rec;
          py=chao-(t<INTRO_POW_T+18?(t-INTRO_POW_T)/2:9); }
      } else { /* Alex: preparo tremendo, depois o soco */
        face=-1;
        if(etapa==1){ pose=POSE_SOC02; px+=((t/3)%2)?2:-2; }
        else pose=POSE_SOCO;
      }
      desenhaSpriteTela(i,pose,px,py,196,face,0);
    }
    if(t>=INTRO_POW_T&&t<INTRO_POW_T+62)
      estrelaPow(492,chao-146,54-(t-INTRO_POW_T)/3);
    balao=introBalao(t);
    if(balao==0) balaoFala(150,104+dy,"Alex, calma!",CX[0]+6,chao-182);
    else if(balao==1) balaoFala(238,88+dy,"Ele tá estranho...",
                                CX[1]+4,chao-186);
    else if(balao==2) balaoFala(330,104+dy,"Carregando...",
                                CX[2]+4,chao-182);
    else if(balao==3) balaoFala(420,88+dy,"Qua?!",CX[3]+4,chao-186);
    if(t<INTRO_CAMERA_T)
      textoCSombra(560,458,1,"TOQUE/START PULA",200,180,230);
  }
  if(introLogoAlfa(t)>0){
    int alfa=introLogoAlfa(t);
    /* 2.48.0 titulo FORTE no centro: logo grande, subtitulo
       grosso embaixo, sem competir com o palco */
    modoMistura(SDL_BLENDMODE_BLEND);
    cor(6,2,16,alfa*3/4); ret(0,40,LW,300);
    cor(168,85,247,alfa); ret(0,40,LW,3); ret(0,337,LW,3);
    if(texLogo){ int w=560,h=logoH*w/(logoW?logoW:1);
      SDL_Rect d={320-w/2,58,w,h};
      SDL_SetTextureAlphaMod(texLogo,(Uint8)alfa);
      copiaTex(texLogo,NULL,&d);
      SDL_SetTextureAlphaMod(texLogo,255); }
    else textoCGrosso(320,120,6,"AQUELA GALERA",250,204,21);
    if(alfa>200)
      textoCGrosso(320,282,3,"THE FIGHTING GAME",255,255,255);
  }
  if(etapa==3){
    if((t/30)%2==0)
      textoCGrosso(320,362,3,"TOQUE OU APERTE START",250,204,21);
    textoCSombra(320,408,2,"BY DARKNESSMETAL7",216,180,254);
    { char buf[32]; snprintf(buf,sizeof buf,"V%s  R36S/R36H",VERSAO);
      textoCSombra(320,434,1,buf,200,180,230); }
    textoCSombra(320,458,1,
      "SEM APERTAR NADA, ENTRA A DEMONSTRAÇÃO CPU X CPU",
      168,140,210); /* 1.27.0 attract anunciado no titulo */
  }
  if(t<40){ modoMistura(SDL_BLENDMODE_BLEND);
    cor(0,0,0,255-t*255/40); ret(0,0,LW,LH); }
}
'''
s, n_intro = re.subn(r"static void desenhaIntro\(void\)\{.*?\n\}\n(?=static void desenhaVS)",
                     nova_intro, s, count=1, flags=re.S)
assert n_intro == 1

# toque/clique = START na intro e no menu
rep("""      while(SDL_PollEvent(&ev)){
        if(ev.type==SDL_QUIT) rodando=0;""",
    """      while(SDL_PollEvent(&ev)){
        if(ev.type==SDL_QUIT) rodando=0;
        /* 2.48.0 toque/clique vale START no titulo e no menu
           (o R36S nao tem toque; desktop/celular sim) */
        if((ev.type==SDL_FINGERDOWN||
            ev.type==SDL_MOUSEBUTTONDOWN)&&
           (tela==TELA_INTRO||tela==TELA_MENU))
          pendFis[0].pstart=1;""")

# ---------------- captura/video real de cena ----------------
rep("""static int capturaReal(const char*saida,int frames){""",
    """/* 2.48.0 cenas da captura/video real: 0 luta deterministica,
   1 intro show de metal/titulo, 2 locomocao Darkness correndo
   x Batuta andando, 3 Sombra pulando x Darkness andando */
static void preparaCenaCaptura(int cena){
  if(cena==1){ configSalvarHabilitado=0;
    placarSalvarHabilitado=0; replaySalvarHabilitado=0;
    tela=TELA_INTRO; introT=0; return; }
  preparaCenaDeterministica();
  if(cena==2){
    iniciaLutador(&F[0],0,180,1,0,1,1);
    iniciaLutador(&F[1],1,820,-1,0,1,1);
    F[0].running=1;
  } else if(cena==3){
    iniciaLutador(&F[0],0,300,1,0,1,1);
    iniciaLutador(&F[1],1,700,-1,1,1,1); /* Sombra forma-Batuta */
  }
}
static void roteiroCenaCaptura(int cena,int fr,Input in[2]){
  if(cena==0){ roteiroCenaDeterministica(fr,in); return; }
  memset(in,0,sizeof(Input)*2);
  if(cena==2){ in[0].r=1; in[1].l=1;
    if(fr==55){ in[0].u=1; in[0].pu=1; } }
  else if(cena==3){ in[0].r=1; in[1].l=1;
    if(fr==25){ in[1].u=1; in[1].pu=1; } }
}
static int capturaRealCena(const char*saida,int frames,int cena,
                           const char*prefixoVideo){""")
rep("""    fprintf(stderr,"uso: --captura-real <saida.png> [frames]\\n");""",
    """    fprintf(stderr,"uso: --captura-real <saida.png> [frames]\\n");""")
rep("""  modoMistura(SDL_BLENDMODE_BLEND);
  preparaCenaDeterministica();""",
    """  modoMistura(SDL_BLENDMODE_BLEND);
  if(!texLogo){ char path[768];
    snprintf(path,sizeof path,"%s/logo.png",baseDir);
    texLogo=carregaPNG(path,&logoW,&logoH); }
  preparaCenaCaptura(cena);""")
rep("""  for(fr=0;fr<frames;fr++){ Input in[2];
    roteiroCenaDeterministica(fr,in);
    frameCount++; atualizaLuta(in);
    cor(4,2,10,255); descarregaLote(); SDL_RenderClear(ren);
    desenhaLuta(); descarregaLote();
    if(fr==frames-1){ SDL_Rect tudo={0,0,LW,LH}; long i,naoFundo=0;""",
    """  for(fr=0;fr<frames;fr++){ Input in[2];
    roteiroCenaCaptura(cena,fr,in);
    frameCount++;
    if(cena==1) introT=fr; else atualizaLuta(in);
    cor(4,2,10,255); descarregaLote(); SDL_RenderClear(ren);
    if(cena==1) desenhaIntro(); else desenhaLuta();
    descarregaLote();
    if(prefixoVideo||fr==frames-1){
      SDL_Rect tudo={0,0,LW,LH}; long i,naoFundo=0;""")
# dentro do bloco de leitura: nome do arquivo e fechamento
rep("""      erro=lodepng_encode32_file(saida,px,LW,LH);""",
    """      { char nome[1024];
        if(prefixoVideo) snprintf(nome,sizeof nome,"%s-%03d.png",
                                  prefixoVideo,fr);
        else snprintf(nome,sizeof nome,"%s",saida);
        erro=lodepng_encode32_file(nome,px,LW,LH); }""")
rep("""        fprintf(stderr,"captura-real: lodepng erro %u gravando "
                "%s\\n",erro,saida); goto fim; }
      printf("captura-real: %s | SDL %d.%d.%d driver=%s "
             "renderer=%s %dx%d frames=%d (quadro %d) combo=%d "
             "hp=%d/%d px-fora-do-fundo=%ld versao=%s\\n",
             saida,ver.major,ver.minor,ver.patch,driver,info.name,
             LW,LH,frames,frames-1,F[0].combo,F[0].hp,F[1].hp,
             naoFundo,VERSAO);
      rc=0;
    }""",
    """        fprintf(stderr,"captura-real: lodepng erro %u gravando "
                "%s\\n",erro,saida); goto fim; }
      if(fr==frames-1){
        printf("captura-real: %s | SDL %d.%d.%d driver=%s "
               "renderer=%s %dx%d frames=%d (quadro %d) cena=%d "
               "combo=%d hp=%d/%d px-fora-do-fundo=%ld versao=%s\\n",
               prefixoVideo?prefixoVideo:saida,ver.major,ver.minor,
               ver.patch,driver,info.name,LW,LH,frames,frames-1,cena,
               F[0].combo,F[0].hp,F[1].hp,naoFundo,VERSAO);
        rc=0; }
    }""")
rep("""    if(!strcmp(argv[i],"--captura-real")){
      const char*saida=(i+1<argc)?argv[i+1]:NULL;
      int frames=(i+2<argc)?atoi(argv[i+2]):156;
      achaBase(argv[0]);
      return capturaReal(saida,frames>0?frames:156);
    }""",
    """    if(!strcmp(argv[i],"--captura-real")){
      const char*saida=(i+1<argc)?argv[i+1]:NULL;
      int frames=(i+2<argc)?atoi(argv[i+2]):156;
      achaBase(argv[0]);
      return capturaRealCena(saida,frames>0?frames:156,0,NULL);
    }
    if(!strcmp(argv[i],"--captura-real-cena")||
       !strcmp(argv[i],"--video-real")){
      /* --captura-real-cena <saida.png> <cena> <frames>
         --video-real <prefixo> <cena> <frames> (PNG por quadro,
         framebuffer real; monte o video com ffmpeg) */
      const char*saida=(i+1<argc)?argv[i+1]:NULL;
      int cena=(i+2<argc)?atoi(argv[i+2]):1;
      int frames=(i+3<argc)?atoi(argv[i+3]):120;
      int video=!strcmp(argv[i],"--video-real");
      achaBase(argv[0]);
      if(cena<0||cena>3||frames<=0) return 2;
      return capturaRealCena(saida,frames,cena,
                             video?saida:NULL);
    }""")

# ---------------- testes: pins da intro + bloco 2.48 ----------------
rep("""    if(introEtapa(0)!=0||introEtapa(INTRO_POW_T-1)!=0||
       introEtapa(INTRO_POW_T)!=1||
       introEtapa(INTRO_CAMERA_T)!=2||
       introEtapa(INTRO_TITULO_T)!=3) ok=0;
    if(introBalao(174)!=-1||introBalao(175)!=0||
       introBalao(244)!=0||introBalao(245)!=1||
       introBalao(315)!=2||introBalao(385)!=3||
       introBalao(INTRO_CAMERA_T)!=-1) ok=0;""",
    """    if(introEtapa(0)!=0||introEtapa(INTRO_PREOCUPA_T-1)!=0||
       introEtapa(INTRO_PREOCUPA_T)!=1||
       introEtapa(INTRO_POW_T)!=2||
       introEtapa(INTRO_TITULO_T)!=3) ok=0;
    if(introBalao(INTRO_PREOCUPA_T-1)!=-1||
       introBalao(INTRO_PREOCUPA_T)!=0||
       introBalao(269)!=0||introBalao(270)!=1||
       introBalao(INTRO_POW_T)!=2||introBalao(392)!=3||
       introBalao(INTRO_CAMERA_T)!=-1) ok=0;""")

bloco_teste = """  /* 2.48.0 LOCOMOCAO NATURAL + INTRO SHOW DE METAL: passada por
     personagem (ciclo 44f/30f), tempos uniformes nos 32
     subquadros da dupla, interpolacao continua sem salto,
     Sombra herdando, e as etapas curtindo/preocupada/POW/titulo */
  { int ok=1,k,saltos,holds,ant;
    QuadroClip suave,antQ; float fase,vel;
    if(fabsf(passadaPx(0,0)/CHAR_SPD[0]-44.0f)>0.01f||
       fabsf(passadaPx(0,1)/(CHAR_SPD[0]*2.05f)-30.0f)>0.01f||
       fabsf(passadaPx(1,0)/CHAR_SPD[1]-44.0f)>0.01f||
       fabsf(passadaPx(1,1)/(CHAR_SPD[1]*2.05f)-30.0f)>0.01f) ok=0;
    preparaTesteEstilo(0,300,700,100); modo=MODO_VS2P;
    fase=FASE_LUTA; vencedor=-1;
    /* tempos uniformes: centro de cada subquadro cai nele */
    F[0].act=ACT_NONE; F[0].y=0; F[0].walkAnim=1; F[0].running=0;
    for(k=0;k<32;k++){ F[0].animFase=(k+0.5f)/32.0f;
      if(quadroLocoDark(&F[0])!=&CLIP_ANDAR_DARK[k]) ok=0; }
    F[0].ch=1;
    for(k=0;k<32;k++){ F[0].animFase=(k+0.5f)/32.0f;
      if(quadroLocoBatuta(&F[0])!=&CLIP_ANDAR_BATUTA[k]) ok=0; }
    F[0].ch=0; F[0].running=1;
    for(k=0;k<32;k++){ F[0].animFase=(k+0.5f)/32.0f;
      if(quadroLocoDark(&F[0])!=&CLIP_CORRER_DARK[k]) ok=0; }
    /* velocidade cheia: sem pular 2+ subquadros andando, e
       correndo no maximo o salto simples do ciclo de 30f */
    F[0].running=0; fase=0; ant=-1; saltos=0; holds=0;
    vel=CHAR_SPD[0]/passadaPx(0,0);
    for(k=0;k<600;k++){ int idx; fase+=vel;
      F[0].animFase=fase;
      idx=(int)(quadroLocoDark(&F[0])-CLIP_ANDAR_DARK);
      if(ant>=0){ int d=(idx-ant+32)%32;
        if(d==0) holds++; else if(d>1) saltos++; }
      ant=idx; }
    if(saltos!=0||holds<120||holds>260) ok=0;
    F[0].running=1; fase=0; ant=-1; saltos=0; holds=0;
    vel=CHAR_SPD[0]*2.05f/passadaPx(0,1);
    for(k=0;k<600;k++){ int idx; fase+=vel;
      F[0].animFase=fase;
      idx=(int)(quadroLocoDark(&F[0])-CLIP_CORRER_DARK);
      if(ant>=0){ int d=(idx-ant+32)%32;
        if(d==0) holds++; else if(d>2) saltos++; }
      ant=idx; }
    if(saltos!=0||holds>10) ok=0;
    /* interpolacao: no inicio do subquadro vale a tabela, no
       meio vale a media, e a varredura fina nao tem salto */
    F[0].running=1; F[0].animFase=8.0f/32.0f;
    if(!locoSuave(&F[0],&suave)||
       fabsf(suave.rot-CLIP_CORRER_DARK[8].rot)>0.001f||
       fabsf(suave.dy-CLIP_CORRER_DARK[8].dy)>0.001f) ok=0;
    F[0].animFase=8.5f/32.0f;
    if(!locoSuave(&F[0],&suave)||
       fabsf(suave.rot-(CLIP_CORRER_DARK[8].rot+
             CLIP_CORRER_DARK[9].rot)/2.0f)>0.001f) ok=0;
    antQ=suave;
    for(k=0;k<=3200;k++){ F[0].animFase=k/3200.0f;
      if(!locoSuave(&F[0],&suave)) ok=0;
      if(k&& (fabsf(suave.rot-antQ.rot)>0.05f||
              fabsf(suave.dy-antQ.dy)>0.05f||
              fabsf(suave.dx-antQ.dx)>0.05f)) ok=0;
      antQ=suave; }
    /* pulo: varredura do vy sem salto de transformacao */
    F[0].running=0; F[0].walkAnim=0; F[0].y=-100;
    F[0].vy=-16.0f;
    if(!locoSuave(&F[0],&antQ)) ok=0;
    for(k=1;k<=640;k++){ F[0].vy=-16.0f+k*0.05f;
      if(!locoSuave(&F[0],&suave)) ok=0;
      if(fabsf(suave.rot-antQ.rot)>0.08f||
         fabsf(suave.dy-antQ.dy)>0.08f) ok=0;
      antQ=suave; }
    F[0].y=0; F[0].vy=0;
    /* Sombra herda a suavidade do estilo copiado (0 e 1) */
    F[1].shadow=1; F[1].act=ACT_NONE; F[1].y=0;
    F[1].running=1; F[1].walkAnim=1; F[1].animFase=0.3f;
    F[1].ch=0; if(!locoSuave(&F[1],&suave)) ok=0;
    F[1].ch=1; if(!locoSuave(&F[1],&suave)) ok=0;
    F[1].shadow=0;
    /* intro: curtindo -> preocupada -> POW -> titulo */
    if(introEtapa(60)!=0||introEtapa(260)!=1||
       introEtapa(360)!=2||introEtapa(640)!=3) ok=0;
    { int tt; for(tt=0;tt<700;tt+=37){ introT=tt; desenhaIntro(); } }
    printf("locomocao/intro 2.48.0: passada Darkness %.0f/%.0fpx "
           "Batuta %.0f/%.0fpx (ciclo 44f/30f), tempos uniformes, "
           "interpolacao sem salto andar/correr/pulo, Sombra "
           "herda, intro curtindo/preocupada/POW/titulo toque-"
           "start, cache %d, snapshot 3380, versao %s, ok %d\\n",
           passadaPx(0,0),passadaPx(0,1),passadaPx(1,0),
           passadaPx(1,1),TEX_MAX,VERSAO,ok);
    if(!ok){ printf("FALHA: locomocao/intro 2.48.0\\n"); erros++; }
  }
"""
rep("  /* 2.47.0 FOCO VIDEO: Darkness/Batuta jogaveis, Sombra\n",
    bloco_teste +
    "  /* 2.47.0 FOCO VIDEO: Darkness/Batuta jogaveis, Sombra\n")

assert s != orig
P.write_text(s)

# stub SDL: valores reais dos eventos de toque/clique
stub = BASE / "src/sdl_stub/SDL.h"
t = stub.read_text()
if "SDL_FINGERDOWN" not in t:
    t = t.replace("#define SDL_QUIT 0x100u\n",
                  "#define SDL_QUIT 0x100u\n"
                  "#define SDL_MOUSEBUTTONDOWN 0x401u /* valor real SDL2 */\n"
                  "#define SDL_FINGERDOWN 0x700u /* valor real SDL2 */\n")
    stub.write_text(t)
print("v2.48.0 aplicada: locomocao suave + intro show de metal + "
      "titulo toque/start + captura/video de cena")
