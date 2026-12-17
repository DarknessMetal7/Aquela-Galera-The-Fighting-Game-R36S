/* Aquela Galera The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   Motor SDL2 novo, luta estilo KOF (1v1 e Equipe 3v3 por eliminacao):
   chao, frente/tras, corrida, pulo curto/alto, combo, barra de
   energia e musica metal original sintetizada (riff proprio, sem
   arquivo e sem asset de fora). Cenario Usina do Metal vivo em
   pixel art por codigo, com parallax e camera que so anda pra frente/
   tras (sem zoom nem sobe/desce); hitbox/hurtbox/pushbox reais (a
   faisca arcade so nasce no contato hitbox x hurtbox, no centro da
   sobreposicao), hitstop proporcional congelando lutadores, efeitos
   e plateia, buffer de 8 frames, cancel so no acerto e K.O. em
   camera lenta. Logico 640x480 com letterbox
   (SDL_RenderSetLogicalSize): nao estica em 640x480, 720x720 nem desktop.
   Sprites fieis do projeto (sem alteracao), logo opcao 1, sem asset
   SNK/MUGEN. Tudo em pt-BR. By DarknessMetal7. */
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "lodepng.h"

#define LW 640
#define LH 480
#define FLOOR_Y 424
#define WORLD_W 1024          /* palco mais largo que a tela: camera anda */
#define CAM_MAX (WORLD_W-LW)  /* camera so frente/tras, sem zoom/vertical */
#define PASSADA_ANDAR 48.0f   /* px por ciclo completo de andar */
#define PASSADA_CORRER 84.0f  /* px por ciclo completo de correr */
#define NCHAR 6
#define NSKIN 5
#define NPOSE 30
#define VERSAO "1.3.0"
#define MUSICA_BPM 140        /* andamento do riff; o cenario pulsa junto */

static SDL_Window* win;
static SDL_Renderer* ren;
static SDL_AudioDeviceID audioDev;
static int frameCount;
static int cenaFrame; /* relogio da cena: congela no hitstop */
static unsigned rngState = 123456789u;
static int rnd(int n){ rngState ^= rngState<<13; rngState ^= rngState>>17;
  rngState ^= rngState<<5; return (int)(rngState % (unsigned)n); }
static float clampf(float v,float a,float b){ return v<a?a:(v>b?b:v); }
static int clampi(int v,int a,int b){ return v<a?a:(v>b?b:v); }

/* ---------- elenco ---------- */
static const char* CHAR_DIR[NCHAR]  = {"guigo","rodolpho","nuscas","piu","mushi","alex"};
static const char* CHAR_NAME[NCHAR] = {"DARKNESS","BATUTA","NUSCAS","PIU","MUSHI","ALEX"};
static const char* CHAR_FULL[NCHAR] = {"DARKNESS OF THE MOON","BATUTA, O BARBUDO",
  "NUSCAS SAMAMBAIA","PIU POI PANGUA","MUSHI SALES MUSHIMBA","ALEX FREIRE"};
/* vida, velocidade andar, dano x100, altura do pulo x100 */
static const int CHAR_HP[NCHAR]    = {1000,1180,1060, 920, 980, 960};
static const float CHAR_SPD[NCHAR] = {3.1f,2.3f,2.6f,3.7f,3.3f,3.5f};
static const float CHAR_DMG[NCHAR] = {1.0f,1.22f,1.08f,0.9f,0.97f,0.95f};
static const float CHAR_JMP[NCHAR] = {1.0f,0.86f,0.92f,1.12f,1.05f,1.08f};
/* 1.2.0 (Guigo 2026-12-17): Batuta NO TAMANHO DO MUSHI (sem o
   +7% de altura de antes: 216 na luta, igual ao Mushi) e MENOS
   MUSCULOSO: largura do sprite x0.88 (larguraPersonagem) e
   hurtbox de 58 -> 52, igual a dos outros. Pes no chao. */
static int alturaPersonagem(int ch,int altura){
  (void)ch; return altura; }
static int larguraPersonagem(int ch,int largura){
  return ch==1 ? largura*88/100 : largura; }

enum { POSE_IDLE,POSE_IDLE2,POSE_IDLE3,POSE_ANDAR,POSE_ANDAR2,POSE_ANDAR3,
  POSE_CORRER,POSE_CORRER2,POSE_CORRER3,POSE_PULAR,POSE_PULAR2,POSE_SOC02,
  POSE_SOCO,POSE_CHUTE2,POSE_CHUTE,POSE_ESP2,POSE_ESP,POSE_HIT2,POSE_HIT,
  POSE_BLOQ,POSE_BLOQ2,POSE_AGACH,POSE_AGACH2,POSE_CAIR,POSE_CAIR2,
  POSE_LEVANTAR,POSE_TAUNT,POSE_TAUNT2,POSE_VITORIA,POSE_VITORIA2 };
static const char* POSE_NAME[NPOSE] = {"idle","idle2","idle3","andar","andar2",
  "andar3","correr","correr2","correr3","pular","pular2","soco2","soco",
  "chute2","chute","especial2","especial","hit2","hit","bloquear","bloquear2",
  "agachar","agachar2","cair","cair2","levantar","taunt","taunt2","vitoria",
  "vitoria2"};
/* Escala/ancora por pose (o conserto do "personagem bugado"): as poses
   de origem tem zooms diferentes (bloquear 244px, bloquear2 440px,
   agachar 204px, cair 78px...). Esticar tudo pra mesma altura fazia
   agachar ficar em pe, cair virar gigante e o corpo pular de tamanho
   a cada troca de pose. Agora cada pose tem altura de exibicao propria
   (relativa aos 216 da luta: agachado baixo, caido rente ao chao) e
   ancora horizontal no centro do CORPO (nao no centro da imagem: no
   soco/chute o membro estendido nao empurra o corpo pra tras).
   ancora = fracao da largura, pose virada pra direita. */
static const int POSE_ALT[NPOSE] = {216,216,216, 212,212,212,
  198,208,208, 180,194, 214,202,210,206, 214,208, 212,208, 200,210,
  132,142, 46,154, 120, 208,214, 222,218};
static const int POSE_ANC[NPOSE] = {50,50,50, 48,48,48,
  48,48,48, 44,46, 50,43,44,37, 46,41, 50,50, 48,48,
  48,47, 48,52, 50, 45,47, 46,50};
static int alturaPose(int ch,int pose,int altura){
  return alturaPersonagem(ch,POSE_ALT[pose]*altura/216); }

/* ---------- desenho basico ---------- */
/* Deslocamento da cena (camera + tremor). O fundo desenha em coordenadas
   de tela com o proprio parallax e recebe so o tremor; lutadores,
   projeteis e particulas desenham em coordenadas do palco e recebem
   -camera + tremor. HUD/menus: deslocamento zero. */
static int cenaDX, cenaDY;
static void cor(int r,int g,int b,int a){ SDL_SetRenderDrawColor(ren,(Uint8)r,
  (Uint8)g,(Uint8)b,(Uint8)a); }
static void ret(int x,int y,int w,int h){ SDL_Rect q={x+cenaDX,y+cenaDY,w,h};
  SDL_RenderFillRect(ren,&q); }
static void moldura(int x,int y,int w,int h,int t){ ret(x,y,w,t); ret(x,y+h-t,w,t);
  ret(x,y,t,h); ret(x+w-t,y,t,h); }
static void linha(int x1,int y1,int x2,int y2,int t){
  int i; for(i=0;i<t;i++)
    SDL_RenderDrawLine(ren,x1+cenaDX,y1+i+cenaDY,x2+cenaDX,y2+i+cenaDY); }
static unsigned hashInt(unsigned n){ n^=n>>16; n*=0x7feb352du; n^=n>>15;
  n*=0x846ca68bu; n^=n>>16; return n; }

/* Fonte vetorial propria (segmentos numa grade 4x6): sem fonte externa. */
static const char* glifo(char c){
  switch(c){
    case 'A': return "GBBIDF"; case 'B': return "AGACCFFIIGDF";
    case 'C': return "CAAGGI"; case 'D': return "AGABBFFHHG";
    case 'E': return "CAAGGIDF"; case 'F': return "CAAGDF";
    case 'G': return "CAAGGIIFFE"; case 'H': return "AGCIDF";
    case 'I': return "ACBHGI"; case 'J': return "CIIGGD";
    case 'K': return "AGCDDI"; case 'L': return "AGGI";
    case 'M': return "GAAEECCI"; case 'N': return "GAAIIC";
    case 'O': return "ACCIIGGA"; case 'P': return "AGACCFFD";
    case 'Q': return "ACCIIGGAEI"; case 'R': return "AGACCFFDEI";
    case 'S': return "CAADDFFIIG"; case 'T': return "ACBH";
    case 'U': return "AGGIIC"; case 'V': return "AHHC";
    case 'W': return "AGGEEIIC"; case 'X': return "AICG";
    case 'Y': return "AECEEH"; case 'Z': return "ACCGGI";
    case '0': return "ACCIIGGAAI"; case '1': return "ABBHGI";
    case '2': return "ACCFFDGGGI"; case '3': return "ACCIIGDF";
    case '4': return "ADDFCCI"; case '5': return "CAADDFFIIG";
    case '6': return "CAAGGIIFFD"; case '7': return "ACCG";
    case '8': return "ACCIIGGADF"; case '9': return "FDDAACCIIG";
    case '.': return "HH"; case ',': return "HG"; case '!': return "BEHH";
    case '?': return "ACCFFEEHHH"; case ':': return "EEHH";
    case '-': return "DF"; case '+': return "BHDF"; case '/': return "GC";
    case '(': return "BDDH"; case ')': return "BFFH";
    case '<': return "CDDI"; case '>': return "AFFG";
    case '%': return "ADGCEI"; case '\'': return "BE";
    case '*': return "AICGBHDF"; default: return "";
  }
}
static void pontoGrade(char p,int x,int y,int s,int*ox,int*oy){
  int gx=(p=='A'||p=='D'||p=='G')?0:(p=='B'||p=='E'||p=='H')?2:4;
  int gy=(p=='A'||p=='B'||p=='C')?0:(p=='D'||p=='E'||p=='F')?3:6;
  *ox=x+gx*s; *oy=y+gy*s;
}
static int textoLarg(const char*t,int s){ return (int)strlen(t)*6*s-s; }
static void texto(int x,int y,int s,const char*t){
  int i; for(i=0;t[i];i++){
    char c=t[i]; const char*g;
    if(c>='a'&&c<='z') c=(char)(c-'a'+'A');
    if((unsigned char)c>=0xC0){ /* acento UTF-8 vira letra base (aprox.) */
      unsigned char n=(unsigned char)t[i+1];
      c = (n==0xA7||n==0x87)?'C':(n>=0xA0&&n<=0xA5)?'A':(n>=0xA8&&n<=0xAB)?'E':
          (n>=0xAC&&n<=0xAF)?'I':(n>=0xB2&&n<=0xB6)?'O':(n>=0xB9&&n<=0xBC)?'U':' ';
      i++;
    }
    g=glifo(c);
    { int j; for(j=0;g[j]&&g[j+1];j+=2){
        if(g[j]==' '){ j--; continue; }
        int x1,y1,x2,y2; pontoGrade(g[j],x,y,s,&x1,&y1);
        pontoGrade(g[j+1],x,y,s,&x2,&y2);
        if(x1==x2&&y1==y2) ret(x1-s/2,y1-s/2,s+1,s+1);
        else linha(x1,y1,x2,y2,s>1?s-1:1);
      } }
    x+=6*s;
  }
}
static void textoSombra(int x,int y,int s,const char*t,int r,int g,int b){
  cor(8,4,16,255); texto(x+s,y+s,s,t); cor(r,g,b,255); texto(x,y,s,t); }
static void textoCSombra(int cx,int y,int s,const char*t,int r,int g,int b){
  textoSombra(cx-textoLarg(t,s)/2,y,s,t,r,g,b); }

/* ---------- audio sintetizado (sem arquivo, sem crash sem audio) ----------
   1.3.0: MUSICA metal original + mixer de verdade. Um callback do SDL
   gera as amostras: sequenciador de 64 passos (4 compassos de
   semicolcheias a 140 BPM) com guitarra palm-mute distorcida, baixo,
   bumbo, caixa e chimbal - riff proprio em Mi menor, nenhum arquivo
   e nenhum trecho de musica de fora. Os efeitos (soco, menu, K.O.)
   sao vozes misturadas por cima no mesmo callback, entao nao ficam
   atrasados atras de uma fila de musica (o defeito de enfileirar
   musica com SDL_QueueAudio). Sem aparelho de audio, segue mudo.
   Intensidade: 0 menu/selecao (mais baixa, sem caixa), 1 luta,
   2 chefao (bumbo dobrado). Y no menu liga/desliga a musica. */
static int musicaLigada=1;
static int musicaIntensidade; /* 0 menu, 1 luta, 2 chefao */
static void alternaMusica(void){ musicaLigada=!musicaLigada; }
/* raizes dos 4 compassos (MIDI): Mi, Mi, Do, Re */
static const int MUS_RAIZ[4]={40,40,36,38};
/* desenho do riff por compasso (semitons sobre a raiz, -1 = abafado) */
static const int MUS_RIFF[16]={0,-1,0,0,-1,0,12,-1,0,-1,0,7,-1,10,7,3};
/* frase aguda esparsa por compasso (MIDI, 0 = silencio) */
static const int MUS_LEAD[4][16]={
  {0,0,0,0,64,0,0,67,0,0,71,0,0,0,0,0},
  {0,0,0,0,0,0,69,0,0,67,0,0,64,0,0,0},
  {0,0,0,0,72,0,0,71,0,0,67,0,0,0,0,0},
  {0,0,0,0,74,0,71,0,0,69,0,0,67,0,64,0}};
typedef struct {
  double faseG,faseB,faseL; float freqG,freqB,freqL;
  int gateG,gateL,desdeKick,desdeSnare,desdeHat;
  float filtroG; long amostra; int passo,posPasso; unsigned ruido;
} MusicaEstado;
static MusicaEstado mus;
static void musicaReinicia(void){
  memset(&mus,0,sizeof mus);
  mus.desdeKick=mus.desdeSnare=mus.desdeHat=999999;
  mus.ruido=22222222u;
}
static float musRuido(void){ /* rng proprio: nao mexe no rng da luta */
  mus.ruido^=mus.ruido<<13; mus.ruido^=mus.ruido>>17; mus.ruido^=mus.ruido<<5;
  return (float)(mus.ruido%2000u)/1000.0f-1.0f;
}
static float musFreq(int midi){
  return 440.0f*powf(2.0f,(midi-69)/12.0f); }
static float musSatura(float x){ /* distorcao macia barata (sem tanh) */
  return x*(27.0f+x*x)/(27.0f+9.0f*x*x); }
static void musDisparaPasso(int intensidade){
  int compasso=(mus.passo/16)%4, pos=mus.passo%16;
  int raiz=MUS_RAIZ[compasso], nota=MUS_RIFF[pos];
  if(compasso==3&&pos>=12) nota=(pos==12)?0:(pos==13)?3:(pos==14)?7:10;
  mus.freqG=musFreq(raiz+(nota<0?0:nota));
  mus.freqB=musFreq(raiz);
  mus.gateG=nota<0?500:1900;            /* abafado = bem curtinho */
  if(MUS_LEAD[compasso][pos]){
    mus.freqL=musFreq(MUS_LEAD[compasso][pos]); mus.gateL=5200; }
  if(pos==0||pos==8||((compasso%2)==1&&pos==10)||
     (intensidade>=2&&(pos==4||pos==12)))
    mus.desdeKick=0;
  if(intensidade>=1&&(pos==4||pos==12)) mus.desdeSnare=0;
  if((pos%2)==0) mus.desdeHat=0;
}
/* Gera n amostras da musica em float (-1..1). Pura e deterministica
   apos musicaReinicia(): e o que o teste headless confere. */
static void musicaGera(float*out,int n,int intensidade){
  const int amostrasPasso=22050*60/(MUSICA_BPM*4); /* semicolcheia */
  float vol=intensidade>=2?0.92f:(intensidade==1?0.82f:0.48f);
  int i;
  for(i=0;i<n;i++){
    float g=0,b=0,lead=0,drum=0,mix;
    if(mus.posPasso==0) musDisparaPasso(intensidade);
    if(++mus.posPasso>=amostrasPasso){
      mus.posPasso=0; mus.passo=(mus.passo+1)%64; }
    /* guitarra: serra + quadrada uma oitava acima, saturada e com
       filtro passa-baixas de um polo (palm mute escuro) */
    if(mus.gateG>0){ float env=(float)mus.gateG/1900.0f;
      double f; mus.gateG--;
      mus.faseG+=mus.freqG/22050.0; f=mus.faseG-(long)mus.faseG;
      g=(float)(2.0*f-1.0)*0.75f+((long)(mus.faseG*2)%2?0.35f:-0.35f);
      g=musSatura(g*2.6f)*env*env;
      mus.filtroG+=0.34f*(g-mus.filtroG); g=mus.filtroG;
    } else mus.filtroG*=0.92f;
    /* baixo: seno + triangulo na raiz, sempre presente */
    mus.faseB+=mus.freqB/22050.0;
    b=sinf(6.28318f*(float)mus.faseB)*0.55f;
    /* frase aguda: quadrada suave com vibrato, so de vez em quando */
    if(mus.gateL>0){ float env=(float)mus.gateL/5200.0f; mus.gateL--;
      mus.faseL+=mus.freqL*(1.0f+0.006f*
        sinf(6.28318f*(float)mus.amostra*5.5f/22050.0f))/22050.0;
      lead=((long)(mus.faseL*2)%2?0.16f:-0.16f)*env;
    }
    /* bateria sintetizada */
    if(mus.desdeKick<4200){ float t=mus.desdeKick/22050.0f;
      float f=118.0f*expf(-t*26.0f)+42.0f;
      drum+=sinf(6.28318f*f*t)*expf(-t*17.0f)*0.95f; mus.desdeKick++; }
    if(mus.desdeSnare<3600){ float t=mus.desdeSnare/22050.0f;
      drum+=(musRuido()*0.62f+sinf(6.28318f*186.0f*t)*0.30f)*
            expf(-t*34.0f); mus.desdeSnare++; }
    if(mus.desdeHat<1500){ float t=mus.desdeHat/22050.0f;
      float aberto=(mus.passo%16)==14?0.35f:1.0f;
      drum+=musRuido()*0.20f*expf(-t*90.0f*aberto); mus.desdeHat++; }
    mix=(g*0.62f+b*0.42f+lead+drum*0.72f)*vol;
    out[i]=musSatura(mix*1.15f)*0.9f;
    mus.amostra++;
  }
}
/* Vozes de efeito misturadas por cima da musica (sem atraso de fila) */
#define MAXVOZ 12
typedef struct { int ativo,pos,len,vol,ruido; float f0,f1;
                 double fase; unsigned seed; } Voz;
static Voz vozes[MAXVOZ];
static void limpaVozes(void){ memset(vozes,0,sizeof vozes); }
static void somTom(float f0,float f1,int ms,int vol,int ruido){
  int i,slot=-1;
  if(audioDev) SDL_LockAudioDevice(audioDev);
  for(i=0;i<MAXVOZ;i++) if(!vozes[i].ativo){ slot=i; break; }
  if(slot<0) slot=0; /* cheio: rouba a mais antiga (a primeira) */
  vozes[slot].pos=0; vozes[slot].len=22050*ms/1000;
  if(vozes[slot].len>13230) vozes[slot].len=13230;
  vozes[slot].f0=f0; vozes[slot].f1=f1; vozes[slot].vol=vol;
  vozes[slot].ruido=ruido; vozes[slot].fase=0;
  vozes[slot].seed=987654321u+(unsigned)vol*131u;
  vozes[slot].ativo=1; /* ativo por ultimo: o callback ve a voz pronta */
  if(audioDev) SDL_UnlockAudioDevice(audioDev);
}
static void misturaVozes(float*out,int n){
  int v,i;
  for(v=0;v<MAXVOZ;v++){ Voz*z=&vozes[v]; if(!z->ativo) continue;
    for(i=0;i<n&&z->pos<z->len;i++){
      float u=(float)z->pos/z->len, f=z->f0+(z->f1-z->f0)*u, s;
      z->fase+=f/22050.0;
      s=sinf(6.28318f*(float)z->fase)*(1.0f-u);
      if(z->ruido){ z->seed^=z->seed<<13; z->seed^=z->seed>>17;
        z->seed^=z->seed<<5;
        s=s*0.4f+((float)(z->seed%2000u)/1000.0f-1.0f)*(1.0f-u)*0.8f; }
      out[i]+=s*(z->vol/32768.0f);
      z->pos++;
    }
    if(z->pos>=z->len) z->ativo=0;
  }
}
/* Callback do SDL (thread de audio): so gera amostras, sem alocar,
   sem chamar SDL e sem tocar no estado da luta. */
static void audioCallback(void*userdata,Uint8*stream,int len){
  Sint16*out=(Sint16*)stream; int n=len/2,feito=0;
  (void)userdata;
  while(feito<n){ float buf[1024]; int i,m=n-feito;
    if(m>1024) m=1024;
    if(musicaLigada) musicaGera(buf,m,musicaIntensidade);
    else memset(buf,0,sizeof(float)*(size_t)m);
    misturaVozes(buf,m);
    for(i=0;i<m;i++){ float s=musSatura(buf[i]*1.05f);
      out[feito+i]=(Sint16)(clampf(s,-1.0f,1.0f)*30000.0f); }
    feito+=m;
  }
}
static void somMenu(void){ somTom(660,880,70,5000,0); }
static void somConfirma(void){ somTom(523,1046,140,6000,0); }
static void somSoco(void){ somTom(180,60,90,9000,1); }
static void somChute(void){ somTom(140,50,130,10000,1); }
static void somBloqueio(void){ somTom(900,700,60,4500,1); }
static void somEspecial(void){ somTom(300,1400,260,7000,0); }
static void somKO(void){ somTom(400,40,600,11000,1); }

/* ---------- texturas (cache, PNG via lodepng) ----------
   1.3.0: cache com TETO. Sao 900 sprites de ate 440px; guardar todos
   como textura passaria de 300MB e o R36S tem 1GB pra tudo. O cache
   guarda no maximo TEX_MAX texturas e descarta a menos usada
   recentemente (LRU) ao carregar uma nova - na luta sao 2 lutadores,
   entao nada que esta na tela sai do cache. */
#define TEX_MAX 128
static SDL_Texture* texCache[NCHAR][NSKIN][NPOSE];
static int texW[NCHAR][NSKIN][NPOSE], texH[NCHAR][NSKIN][NPOSE];
static int texUso[NCHAR][NSKIN][NPOSE]; /* ordem do ultimo uso */
static int texTotal, texRelogio;
/* Vitima do LRU: textura carregada com o uso mais antigo. */
static int escolheVitimaTex(int*vc,int*vs,int*vp){
  int c,s,p,melhor=-1;
  for(c=0;c<NCHAR;c++) for(s=0;s<NSKIN;s++) for(p=0;p<NPOSE;p++)
    if(texCache[c][s][p]&&(melhor<0||texUso[c][s][p]<melhor)){
      melhor=texUso[c][s][p]; *vc=c; *vs=s; *vp=p; }
  return melhor>=0;
}
static void texAbreEspaco(void){
  int vc,vs,vp;
  if(texTotal<TEX_MAX) return;
  if(!escolheVitimaTex(&vc,&vs,&vp)) return;
  SDL_DestroyTexture(texCache[vc][vs][vp]);
  texCache[vc][vs][vp]=NULL; texTotal--;
}
static SDL_Texture* texLogo; static int logoW,logoH;
static char baseDir[512] = ".";
static SDL_Texture* carregaPNG(const char*path,int*ow,int*oh){
  unsigned char*px=NULL; unsigned w=0,h=0; SDL_Texture*t;
  if(lodepng_decode32_file(&px,&w,&h,path)!=0||!px) return NULL;
  t=SDL_CreateTexture(ren,SDL_PIXELFORMAT_RGBA32,SDL_TEXTUREACCESS_STREAMING,
                      (int)w,(int)h);
  if(t){ SDL_UpdateTexture(t,NULL,px,(int)w*4);
         SDL_SetTextureBlendMode(t,SDL_BLENDMODE_BLEND); }
  free(px); if(ow)*ow=(int)w; if(oh)*oh=(int)h; return t;
}
static SDL_Texture* spriteTex(int ch,int skin,int pose,int*w,int*h){
  texUso[ch][skin][pose]=++texRelogio;
  if(!texCache[ch][skin][pose]){
    char path[768];
    texAbreEspaco();
    snprintf(path,sizeof path,"%s/sprites/%s/skin%d/%s.png",baseDir,
             CHAR_DIR[ch],skin+1,POSE_NAME[pose]);
    texCache[ch][skin][pose]=carregaPNG(path,&texW[ch][skin][pose],
                                        &texH[ch][skin][pose]);
    if(!texCache[ch][skin][pose]){ /* pose faltando: cai pro idle */
      snprintf(path,sizeof path,"%s/sprites/%s/skin%d/idle.png",baseDir,
               CHAR_DIR[ch],skin+1);
      texCache[ch][skin][pose]=carregaPNG(path,&texW[ch][skin][pose],
                                          &texH[ch][skin][pose]);
    }
    if(texCache[ch][skin][pose]) texTotal++;
  }
  if(w) *w=texW[ch][skin][pose];
  if(h) *h=texH[ch][skin][pose];
  return texCache[ch][skin][pose];
}

/* ---------- entrada ---------- */
typedef struct { int l,r,u,d,punch,kick,special,taunt,start,back,lb,rb;
                 int pl,pr,pu,pd,ppunch,pkick,pspecial,ptaunt,pstart,pback,
                     plb,prb; } Input;
static void calculaEdges(Input*in,const Input*prev){
  in->pl=in->l&&!prev->l; in->pr=in->r&&!prev->r;
  in->pu=in->u&&!prev->u; in->pd=in->d&&!prev->d;
  in->ppunch=in->punch&&!prev->punch; in->pkick=in->kick&&!prev->kick;
  in->pspecial=in->special&&!prev->special; in->ptaunt=in->taunt&&!prev->taunt;
  in->pstart=in->start&&!prev->start; in->pback=in->back&&!prev->back;
  in->plb=in->lb&&!prev->lb; in->prb=in->rb&&!prev->rb;
}
static SDL_GameController* pads[2];
static SDL_Joystick* joys[2];
static SDL_JoystickID padsId[2]={-1,-1}, joysId[2]={-1,-1};
/* SELECT+START sai do jogo de qualquer tela (convencao PortMaster).
   1.3.0: isto NAO existia de verdade - so o SELECT no menu saia. */
static int querSair(Input*a,Input*b){
  return (a->start&&a->back)||(b->start&&b->back); }
static int slotLivre(void){
  int p; for(p=0;p<2;p++) if(!pads[p]&&!joys[p]) return p;
  return -1;
}
static void abreUmControle(int i){
  int idx=slotLivre(); if(idx<0) return;
  if(SDL_IsGameController(i)){ pads[idx]=SDL_GameControllerOpen(i);
    if(pads[idx]){
      padsId[idx]=SDL_JoystickInstanceID(
        SDL_GameControllerGetJoystick(pads[idx]));
      return; } }
  joys[idx]=SDL_JoystickOpen(i);
  if(joys[idx]) joysId[idx]=SDL_JoystickInstanceID(joys[idx]);
}
static void abreControles(void){
  int i,n=SDL_NumJoysticks();
  for(i=0;i<n;i++) abreUmControle(i);
}
/* Controle plugado/desplugado com o jogo aberto (1.3.0): plugar um
   segundo controle no VS 2 jogadores agora funciona sem reiniciar. */
static void controleConectou(int deviceIndex){ abreUmControle(deviceIndex); }
static void controleSaiu(SDL_JoystickID id){
  int p; for(p=0;p<2;p++){
    if(pads[p]&&padsId[p]==id){ SDL_GameControllerClose(pads[p]);
      pads[p]=NULL; padsId[p]=-1; }
    if(joys[p]&&joysId[p]==id){ SDL_JoystickClose(joys[p]);
      joys[p]=NULL; joysId[p]=-1; }
  }
}
static void lePad(int p,Input*in){
  if(pads[p]){ SDL_GameController*c=pads[p];
    in->l|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_DPAD_LEFT)||
           SDL_GameControllerGetAxis(c,SDL_CONTROLLER_AXIS_LEFTX)<-12000;
    in->r|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_DPAD_RIGHT)||
           SDL_GameControllerGetAxis(c,SDL_CONTROLLER_AXIS_LEFTX)>12000;
    in->u|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_DPAD_UP)||
           SDL_GameControllerGetAxis(c,SDL_CONTROLLER_AXIS_LEFTY)<-12000;
    in->d|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_DPAD_DOWN)||
           SDL_GameControllerGetAxis(c,SDL_CONTROLLER_AXIS_LEFTY)>12000;
    in->punch|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_A);
    in->kick |=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_B);
    in->special|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_X);
    in->taunt|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_Y);
    in->start|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_START);
    in->back |=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_BACK);
    in->lb|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_LEFTSHOULDER);
    in->rb|=SDL_GameControllerGetButton(c,SDL_CONTROLLER_BUTTON_RIGHTSHOULDER);
  } else if(joys[p]){ SDL_Joystick*j=joys[p]; Uint8 hat=0;
    if(SDL_JoystickNumHats(j)>0) hat=SDL_JoystickGetHat(j,0);
    in->l|=(hat&SDL_HAT_LEFT)||SDL_JoystickGetAxis(j,0)<-12000;
    in->r|=(hat&SDL_HAT_RIGHT)||SDL_JoystickGetAxis(j,0)>12000;
    in->u|=(hat&SDL_HAT_UP)||SDL_JoystickGetAxis(j,1)<-12000;
    in->d|=(hat&SDL_HAT_DOWN)||SDL_JoystickGetAxis(j,1)>12000;
    /* fallback generico (mapeamento cru varia; documentado no README) */
    in->punch|=SDL_JoystickGetButton(j,0); in->kick|=SDL_JoystickGetButton(j,1);
    in->special|=SDL_JoystickGetButton(j,2); in->taunt|=SDL_JoystickGetButton(j,3);
    in->lb|=SDL_JoystickGetButton(j,4); in->rb|=SDL_JoystickGetButton(j,5);
    in->back|=SDL_JoystickGetButton(j,6); in->start|=SDL_JoystickGetButton(j,7);
  }
}
static void leTeclado(int p,Input*in){
  const Uint8*k=SDL_GetKeyboardState(NULL); if(!k) return;
  if(p==0){
    in->l|=k[SDL_SCANCODE_LEFT]; in->r|=k[SDL_SCANCODE_RIGHT];
    in->u|=k[SDL_SCANCODE_UP]; in->d|=k[SDL_SCANCODE_DOWN];
    in->punch|=k[SDL_SCANCODE_Z]; in->kick|=k[SDL_SCANCODE_X];
    in->special|=k[SDL_SCANCODE_C]; in->taunt|=k[SDL_SCANCODE_V];
    in->lb|=k[SDL_SCANCODE_Q]; in->rb|=k[SDL_SCANCODE_E];
    in->start|=k[SDL_SCANCODE_RETURN]; in->back|=k[SDL_SCANCODE_ESCAPE];
  } else {
    in->l|=k[SDL_SCANCODE_A]; in->r|=k[SDL_SCANCODE_D];
    in->u|=k[SDL_SCANCODE_W]; in->d|=k[SDL_SCANCODE_S];
    in->punch|=k[SDL_SCANCODE_F]; in->kick|=k[SDL_SCANCODE_G];
    in->special|=k[SDL_SCANCODE_H]; in->taunt|=k[SDL_SCANCODE_T];
    in->lb|=k[SDL_SCANCODE_R]; in->rb|=k[SDL_SCANCODE_Y];
    in->start|=k[SDL_SCANCODE_2]; in->back|=k[SDL_SCANCODE_1];
  }
}

/* ---------- lutador / luta ---------- */
enum { ACT_NONE,ACT_PUNCH,ACT_KICK,ACT_SPECIAL,ACT_TAUNT,ACT_HIT,ACT_BLOCK,
       ACT_DOWN,ACT_GETUP,ACT_DASHBACK };
typedef struct {
  int ch,skin,shadow; float x,y,vx,vy; int facing;
  int hp,maxhp,energy,wins,act,actT,hasHit,combo,comboT,aiT,aiPlan;
  int running,lastFwdTap,lastBackTap,crouch,crouchAtk,blocking,walkAnim;
  int movDir;        /* +1 andando pra frente, -1 pra tras, 0 parado */
  float animFase;    /* ciclos de passada ja dados (sincroniza o pe) */
  int animPasso;     /* ultimo passo do ciclo (poeira ao trocar) */
  float hpExibido;      /* barra fantasma: dano drenando devagar */
  int flashT,flashTipo; /* flash de 1 frame do impacto no corpo */
  int stunT;            /* duracao do hitstun/blockstun do golpe */
  int bufAct,bufT;      /* buffer de entrada: acao guardada por 8 frames */
  float dmgMul; Input aiIn,aiPrev;
} Fighter;
typedef struct { int ativo,dono; float x,y,vx; int t; } Projetil;
enum { MODO_ARCADE,MODO_VSCPU,MODO_VS2P,MODO_EQUIPE,MODO_TREINO };
enum { FASE_INTRO,FASE_LUTA,FASE_KO,FASE_FIM };
static Fighter F[2];
static Projetil proj[2];
static int modo, fase, faseT, timerF, hitstop, treinoHitbox;
static float camX;              /* camera: so frente/tras (0..CAM_MAX) */
static int shakeAmp, shakeT;    /* tremor de tela do impacto */
static int flashTela, flashTelaTipo; /* clarão de tela (golpe pesado/K.O.) */
static int speedT, speedDir;    /* linhas de velocidade */
static int plateiaAnim;         /* plateia pulando mais apos impacto */
static int koSlowT;             /* camera lenta do K.O. */
static int arcadeEtapa, arcadeOrdem[NCHAR], arcadeTotal;
/* Equipe 3v3 (1.3.0, formato KOF por eliminacao): voce escolhe 3,
   a CPU sorteia 3; quem cai sai e entra o proximo do time, quem
   venceu continua com a vida que sobrou + um respiro de recuperacao.
   Nao e tag simultaneo nem 2v2: e um de cada vez, igual ao KOF. */
static int equipeChar[2][3], equipeSkin[2][3], equipeIdx[2];
static int equipeJaEscolhido(int ch,int quantos){
  int i; for(i=0;i<quantos;i++) if(equipeChar[0][i]==ch) return 1;
  return 0;
}
static char anuncio[64]; static int anuncioT;
static int vencedor; /* -1 nenhum, 0/1 */
static void anuncia(const char*t,int frames){
  snprintf(anuncio,sizeof anuncio,"%s",t); anuncioT=frames; }

/* ---------- impacto arcade (nada de sol/alvo cartoon) ----------
   Tipos de golpe: 0 soco (amarelo), 1 chute (laranja),
   2 especial (roxo), 3 bloqueio (ciano).
   O efeito de contato e desenhado por codigo no estilo arcade:
   nucleo alongado na direcao do golpe (losango afilado, branco por
   dentro), lascas triangulares voando com gravidade, anel de choque
   fino expandindo e speedlines curtas no cone do golpe. Ele SO nasce
   no contato real hitbox x hurtbox, no centro da sobreposicao das
   caixas (ver aplicaDano/teste de whiff): golpe no vazio nao gera
   faisca nenhuma. Durante o hitstop tudo congela junto (lutadores,
   efeitos e plateia), como no arcade. */
#define MAXPART 220
enum { FX_LASCA,FX_NUCLEO,FX_ANEL,FX_SPEED,FX_POEIRA,FX_FAGULHA };
typedef struct { int ativo,t,vida,tam,tipo,cor,dir;
                 float x,y,vx,vy,grav,ang; } Particula;
static Particula part[MAXPART];
static void fxParticula(int tipo,float x,float y,float vx,float vy,
                        int vida,int tam,int cor,float grav,float ang,int dir){
  int i; for(i=0;i<MAXPART;i++) if(!part[i].ativo){
    part[i].ativo=1; part[i].t=0; part[i].vida=vida; part[i].tam=tam;
    part[i].tipo=tipo; part[i].cor=cor; part[i].dir=dir;
    part[i].x=x; part[i].y=y; part[i].vx=vx; part[i].vy=vy;
    part[i].grav=grav; part[i].ang=ang; return; }
}
static int contaParticulas(void){ int i,n=0;
  for(i=0;i<MAXPART;i++) if(part[i].ativo) n++;
  return n; }
static int contaFX(int tipo){ int i,n=0;
  for(i=0;i<MAXPART;i++) if(part[i].ativo&&part[i].tipo==tipo) n++;
  return n; }
static void treme(int amp,int frames){
  if(amp>shakeAmp||shakeT<=0) shakeAmp=amp;
  if(frames>shakeT) shakeT=frames; }
static void disparaSpeed(int dir,int frames){
  speedDir=dir; if(frames>speedT) speedT=frames; }
/* Impacto de contato: forca 0 leve (soco/bloqueio), 1 medio (chute),
   2 pesado (especial), 3 K.O. dir = direcao do golpe. */
static void fxImpacto(float x,float y,int dir,int cor,int forca){
  int i,n=9+forca*5;
  /* nucleo alongado na direcao do golpe */
  fxParticula(FX_NUCLEO,x,y,dir*(1.1f+forca*0.35f),0,6+forca,38+forca*13,
              cor,0,0,dir);
  /* anel de choque fino */
  fxParticula(FX_ANEL,x,y,0,0,11+forca*2,14+forca*5,cor,0,0,dir);
  /* lascas triangulares no cone do golpe, com gravidade */
  for(i=0;i<n;i++){
    float desvio=(rnd(121)-60)*3.14159f/180.0f;      /* cone de +-60 */
    float a=(dir>0?0:3.14159f)+desvio*(dir>0?1:-1);
    float v=2.4f+rnd(34)/10.0f+forca*0.9f;
    fxParticula(FX_LASCA,x,y,cosf(a)*v,sinf(a)*v-1.1f,
                13+rnd(10)+forca*2,7+rnd(7)+forca*2,cor,0.34f,a,dir);
  }
  /* algumas lascas de ricochete pra tras/cima */
  for(i=0;i<3+forca;i++){
    float a=(dir>0?3.14159f:0)+(rnd(81)-40)*3.14159f/180.0f;
    float v=1.4f+rnd(18)/10.0f;
    fxParticula(FX_LASCA,x,y,cosf(a)*v,sinf(a)*v-1.6f,
                11+rnd(8),5+rnd(5),cor,0.34f,a,dir);
  }
  /* speedlines curtas atravessando o ponto de contato */
  for(i=0;i<5+forca*2;i++){
    float oy=(rnd(45)-22)*(0.7f+forca*0.25f);
    fxParticula(FX_SPEED,x-dir*(14+rnd(16)),y+oy,
                dir*(7.5f+rnd(40)/10.0f),oy*0.012f,5+rnd(3),
                20+rnd(18)+forca*7,cor,0,0,dir);
  }
}
static void fxPoeira(float x,int dir,int n){
  int i; for(i=0;i<n;i++)
    fxParticula(FX_POEIRA,x-dir*(4+rnd(14)),(float)FLOOR_Y-2-rnd(6),
                -dir*(0.4f+rnd(10)/10.0f),-(0.3f+rnd(8)/10.0f),
                14+rnd(12),3+rnd(4),5,-0.015f,0,dir);
}
static void atualizaFX(void){
  int i,p;
  for(i=0;i<MAXPART;i++){ Particula*q=&part[i]; if(!q->ativo) continue;
    if(++q->t>=q->vida){ q->ativo=0; continue; }
    q->vy+=q->grav; q->x+=q->vx; q->y+=q->vy;
    q->vx*=q->tipo==FX_LASCA?0.965f:0.94f;
    if(q->tipo==FX_LASCA&&q->y>FLOOR_Y-2){ q->y=FLOOR_Y-2; q->vy*=-0.35f; }
  }
  if(shakeT>0&&--shakeT==0) shakeAmp=0;
  if(flashTela>0){ flashTela-=16; if(flashTela<0) flashTela=0; }
  if(speedT>0) speedT--;
  if(plateiaAnim>0) plateiaAnim--;
  for(p=0;p<2;p++) if(F[p].flashT>0) F[p].flashT--;
  /* barra fantasma: a vida exibida drena ate a real (congelada no
     hitstop junto com tudo, drena quando a luta volta a andar) */
  for(p=0;p<2;p++){
    if(F[p].hpExibido>F[p].hp){ F[p].hpExibido-=2.4f;
      if(F[p].hpExibido<F[p].hp) F[p].hpExibido=(float)F[p].hp; }
    else F[p].hpExibido=(float)F[p].hp; /* encheu (treino/round): cola */
  }
}
/* Camera segue o meio dos dois, so pra frente/tras, sem zoom nem
   sobe/desce; ninguem sai da tela (parede invisivel estilo KOF). */
static void atualizaCamera(void){
  float alvo=clampf((F[0].x+F[1].x)/2.0f-LW/2.0f,0,(float)CAM_MAX);
  camX+=(alvo-camX)*0.14f;
  if(fabsf(alvo-camX)<0.6f) camX=alvo;
  camX=clampf(camX,0,(float)CAM_MAX);
  { int p; for(p=0;p<2;p++)
      F[p].x=clampf(F[p].x,camX+42,camX+LW-42); }
}

static void iniciaLutador(Fighter*f,int ch,int skin,float x,int facing,
                          int shadow,float hpMul,float dmgMul){
  int wins=f->wins; memset(f,0,sizeof *f);
  f->ch=ch; f->skin=skin; f->x=x; f->facing=facing; f->shadow=shadow;
  f->maxhp=(int)(CHAR_HP[ch]*hpMul); f->hp=f->maxhp;
  f->hpExibido=(float)f->hp; f->energy=30;
  f->dmgMul=CHAR_DMG[ch]*dmgMul; f->wins=wins; f->lastFwdTap=-99;
  f->lastBackTap=-99;
}
static void iniciaRound(void){
  int c0=F[0].ch,s0=F[0].skin,sh0=F[0].shadow;
  int c1=F[1].ch,s1=F[1].skin,sh1=F[1].shadow;
  float hm1=sh1?1.35f:1.0f, dm1=sh1?1.25f:1.0f;
  int e0=F[0].energy,e1=F[1].energy;
  iniciaLutador(&F[0],c0,s0,WORLD_W/2-150,1,sh0,1.0f,1.0f);
  iniciaLutador(&F[1],c1,s1,WORLD_W/2+150,-1,sh1,hm1,dm1);
  F[0].energy=e0; F[1].energy=e1;
  memset(proj,0,sizeof proj);
  fase=FASE_INTRO; faseT=0; timerF=60*60; vencedor=-1; hitstop=0;
  camX=CAM_MAX/2.0f; memset(part,0,sizeof part);
  shakeAmp=shakeT=flashTela=speedT=plateiaAnim=koSlowT=0;
  anuncia(sh1?"O ASSOMBRADO APARECEU!":"LUTEM!",80);
}
static int ehCPU(int p){
  if(modo==MODO_VS2P) return 0;
  return p==1;
}
static float distancia(void){ return fabsf(F[1].x-F[0].x); }

/* IA: plano renovado a cada poucos frames conforme distancia/energia */
static void iaPensa(int p,int dificuldade){
  Fighter*f=&F[p],*o=&F[1-p]; Input*in=&f->aiIn;
  float dist=distancia(); int agress=28+dificuldade*9;
  memset(in,0,sizeof *in);
  if(modo==MODO_TREINO) return; /* boneco parado */
  /* reacao de bloqueio quando o oponente ataca perto */
  if((o->act==ACT_PUNCH||o->act==ACT_KICK||o->act==ACT_SPECIAL)&&dist<150&&
     rnd(100)<30+dificuldade*14){
    if(f->facing>0) in->l=1; else in->r=1;
    if(rnd(100)<35) in->d=1;
    f->aiT=14; return;
  }
  if(f->energy>=30&&dist>170&&dist<430&&rnd(100)<10+dificuldade*5){
    in->special=1; f->aiT=20; return;
  }
  if(dist>105){ /* aproxima: anda, corre ou pula pra cima */
    int r=rnd(100);
    if(f->facing>0) in->r=1; else in->l=1;
    if(r<12+dificuldade*3) in->u=1;
    else if(r<30){ /* dois toques = corrida (simula apertando de novo) */
      f->lastFwdTap=frameCount-2; }
    f->aiT=16+rnd(18);
  } else if(dist<52&&rnd(100)<25){ /* recua um pouco */
    if(f->facing>0) in->l=1; else in->r=1; f->aiT=10+rnd(10);
  } else { /* alcance de golpe */
    int r=rnd(100);
    if(r<agress){ if(rnd(100)<55) in->punch=1; else in->kick=1;
      if(rnd(100)<25) in->d=1; }
    else if(r<agress+18){ if(f->facing>0) in->l=1; else in->r=1; }
    else if(r<agress+26) in->d=1;
    else if(r<agress+31&&f->energy>=30) in->special=1;
    else { if(f->facing>0) in->r=1; else in->l=1; }
    f->aiT=12+rnd(16)-dificuldade*2; if(f->aiT<6)f->aiT=6;
  }
}

typedef struct { int startup,active,total,dmg,hitstun,blockstun;
                 float push; } Golpe;
static Golpe golpeDe(int act,int crouch){
  Golpe g;
  if(act==ACT_PUNCH){ g.startup=5; g.active=4; g.total=19; g.dmg=crouch?40:46;
    g.hitstun=13; g.blockstun=8; g.push=3.4f; }
  else if(act==ACT_KICK){ g.startup=9; g.active=5; g.total=30;
    g.dmg=crouch?62:72; g.hitstun=18; g.blockstun=12; g.push=5.2f; }
  else { g.startup=14; g.active=2; g.total=34; g.dmg=95;
    g.hitstun=21; g.blockstun=14; g.push=6.2f; }
  return g;
}
/* ---------- caixas de colisao (hitbox/hurtbox/pushbox) ----------
   Coordenadas do palco, y = topo da caixa (chao em FLOOR_Y).
   - hurtbox (azul no Treino): o corpo de verdade; agachado fica
     baixa, caido fica rente ao chao, no ar acompanha o corpo.
   - hitbox (vermelha): so existe nos frames ATIVOS do golpe e cobre
     o membro estendido do sprite (punho/pe), nem mais nem menos.
   - pushbox (verde): o tronco; e ela que impede um atravessar o
     outro (ver separaCorpos). */
typedef struct { float x,y,w,h; int ativa; } Caixa;
static Caixa caixa(float cx,float topo,float w,float h){
  Caixa c; c.x=cx-w/2; c.y=topo; c.w=w; c.h=h; c.ativa=1; return c; }
static Caixa hurtbox(Fighter*f){
  float base=FLOOR_Y+f->y;
  if(f->act==ACT_DOWN&&f->y==0) return caixa(f->x,base-38,112,38);
  if(f->crouch||(f->act!=ACT_NONE&&f->crouchAtk&&f->y==0&&
                 (f->act==ACT_PUNCH||f->act==ACT_KICK)))
    return caixa(f->x,base-124,56,124);
  if(f->act==ACT_GETUP) return caixa(f->x,base-122,56,122);
  return caixa(f->x,base-196,52,196); /* 1.2.0 Batuta = Mushi */
}
static Caixa pushbox(Fighter*f){
  float base=FLOOR_Y+f->y;
  if(f->act==ACT_DOWN&&f->y==0) return caixa(f->x,base-34,86,34);
  if(f->crouch) return caixa(f->x,base-110,46,110);
  return caixa(f->x,base-168,44,168);
}
/* Hitbox do golpe em andamento; inativa fora dos frames ativos.
   Alcances medidos no sprite exibido (216 de altura): punho do soco
   chega a ~+90 do centro do corpo, pe do chute a ~+98. */
static Caixa hitbox(Fighter*f){
  Caixa c; Golpe g; float x0,x1,topo,h;
  c.ativa=0; c.x=c.y=c.w=c.h=0;
  if(f->act!=ACT_PUNCH&&f->act!=ACT_KICK) return c;
  g=golpeDe(f->act,f->crouchAtk);
  if(f->actT<g.startup||f->actT>=g.startup+g.active) return c;
  if(f->act==ACT_PUNCH&&!f->crouchAtk){ x0=16; x1=90; topo=-162; h=46; }
  else if(f->act==ACT_PUNCH){ x0=16; x1=84; topo=-108; h=42; }
  else if(!f->crouchAtk){ x0=20; x1=102; topo=-188; h=64; }
  else { x0=18; x1=92; topo=-64; h=44; } /* rasteira: rente ao chao */
  c.w=x1-x0; c.h=h; c.y=FLOOR_Y+f->y+topo; c.ativa=1;
  c.x=f->facing>0? f->x+x0 : f->x-x1;
  return c;
}
static Caixa hitboxProjetil(Projetil*pr){
  return caixa(pr->x,FLOOR_Y-pr->y-18,76,36); }
static int caixasTocam(Caixa a,Caixa b,float*ocx,float*ocy){
  float x0=a.x>b.x?a.x:b.x, x1=a.x+a.w<b.x+b.w?a.x+a.w:b.x+b.w;
  float y0=a.y>b.y?a.y:b.y, y1=a.y+a.h<b.y+b.h?a.y+a.h:b.y+b.h;
  if(!a.ativa||!b.ativa||x1<=x0||y1<=y0) return 0;
  if(ocx) *ocx=(x0+x1)/2;
  if(ocy) *ocy=(y0+y1)/2;
  return 1;
}
/* Dano so entra por aqui, e so com contato real: contatoX/Y e o
   centro da sobreposicao hitbox x hurtbox. E ali que o impacto
   nasce; sem contato (whiff) nada disto acontece. */
static void aplicaDano(int atk,int def,int dmg,int hitstun,int blockstun,
                       float push,int derruba,int tipo,
                       float contatoX,float contatoY){
  Fighter*a=&F[atk],*d=&F[def];
  int forca=tipo==3?0:(dmg>=85?2:(dmg>=60?1:0));
  int podeBloquear = d->blocking && d->y==0 &&
                      d->act!=ACT_HIT && d->act!=ACT_DOWN &&
                      d->act!=ACT_GETUP;
  if(podeBloquear){
    int chip=dmg/10; if(chip<1)chip=1;
    d->hp-=chip; d->act=ACT_BLOCK; d->actT=0; d->stunT=blockstun;
    d->vx=a->facing*push*0.85f; a->vx=-a->facing*1.8f;
    d->energy=clampi(d->energy+4,0,100);
    somBloqueio(); hitstop=4; treme(2,6);
    d->flashT=2; d->flashTipo=3;              /* flash de 1 frame */
    fxImpacto(contatoX,contatoY,a->facing,3,0);
    if(plateiaAnim<18) plateiaAnim=18;
  } else {
    int noAr=d->y<0;
    d->hp-=dmg;
    a->combo = (d->act==ACT_HIT||d->act==ACT_DOWN)? a->combo+1 : 1;
    a->comboT=50;
    d->act = derruba? ACT_DOWN : ACT_HIT; d->actT=0; d->stunT=hitstun;
    d->vx=a->facing*push;
    /* No chao, pes no chao: golpe normal nao levanta ninguem.
       So a rasteira (pesado agachado) e o K.O. derrubam/lancam;
       no ar, so chute/especial relanca (juggle), soco derruba. */
    if(derruba&&d->y==0) d->vy=-6.8f;
    else if(noAr&&(tipo>=1)) d->vy=-7.2f;
    else if(noAr&&d->vy<0) d->vy=0;
    a->energy=clampi(a->energy+7,0,100);
    d->energy=clampi(d->energy+5,0,100);
    /* hitstop proporcional ao peso do golpe */
    hitstop = forca>=2?10:(forca==1?8:5);
    treme(forca>=2?7:(forca==1?6:4),forca>=1?12:8);
    d->flashT=2; d->flashTipo=tipo;           /* flash de 1 frame */
    fxImpacto(contatoX,contatoY,a->facing,tipo,forca);
    if(forca>=1) disparaSpeed(a->facing,8);
    if(forca>=2){ flashTela=80; flashTelaTipo=tipo; }
    if(plateiaAnim<45) plateiaAnim=45;
    if(dmg>60) somChute(); else somSoco();
  }
  if(modo==MODO_TREINO&&def==1&&d->hp<120) d->hp=d->maxhp;
  if(d->hp<0) d->hp=0;
}
/* Buffer de entrada (8 frames): apertou um pouquinho antes de poder
   agir (durante o hitstop, no fim da recuperacao, pousando), a acao
   fica guardada e sai assim que der. E o que faz o combo "entrar"
   sem precisar de precisao de robo. */
static void capturaBuffer(Fighter*f,Input*in){
  if(in->ppunch){ f->bufAct=ACT_PUNCH; f->bufT=8; }
  else if(in->pkick){ f->bufAct=ACT_KICK; f->bufT=8; }
  else if(in->pspecial){ f->bufAct=ACT_SPECIAL; f->bufT=8; }
  else if(in->ptaunt){ f->bufAct=ACT_TAUNT; f->bufT=8; }
}
static int comecaGolpe(Fighter*f,int act){
  if(act==ACT_SPECIAL){
    if(f->energy<30||f->y!=0) return 0;
    f->energy-=30;
  }
  if(act==ACT_TAUNT&&f->y!=0) return 0;
  f->act=act; f->actT=0; f->hasHit=0; f->crouchAtk=f->crouch;
  f->bufAct=ACT_NONE; f->bufT=0;
  return 1;
}
static void atualizaLutador(int p,Input*in){
  Fighter*f=&F[p],*o=&F[1-p];
  int fwd = f->facing>0? in->r : in->l;
  int back= f->facing>0? in->l : in->r;
  int pfwd= f->facing>0? in->pr: in->pl;
  int pback=f->facing>0? in->pl: in->pr;
  capturaBuffer(f,in);
  if(f->bufT>0) f->bufT--;
  f->crouch = in->d && f->y==0 && f->act==ACT_NONE;
  f->blocking = back && f->y==0 && f->act!=ACT_PUNCH &&
                f->act!=ACT_KICK && f->act!=ACT_SPECIAL;
  if(f->comboT>0){ if(--f->comboT==0) f->combo=0; }
  /* estados com tempo proprio: hitstun/blockstun vem do golpe que
     acertou (stunT), nao de um numero fixo igual pra tudo */
  if(f->act==ACT_HIT){ if(++f->actT>=(f->stunT>0?f->stunT:13)){
      f->act=ACT_NONE; f->actT=0; } }
  else if(f->act==ACT_BLOCK){ if(++f->actT>=(f->stunT>0?f->stunT:8)){
      f->act=ACT_NONE; f->actT=0; } }
  else if(f->act==ACT_DOWN){
    if(f->y==0&&++f->actT>=34){ f->act=ACT_GETUP; f->actT=0; } }
  else if(f->act==ACT_GETUP){ if(++f->actT>=14){ f->act=ACT_NONE; f->actT=0; } }
  else if(f->act==ACT_DASHBACK){
    f->vx=-f->facing*(f->actT<8?7.5f:3.5f);
    if(++f->actT>=13){ f->act=ACT_NONE; f->actT=0; } }
  else if(f->act==ACT_TAUNT){
    if(f->actT==20) f->energy=clampi(f->energy+12,0,100);
    if(++f->actT>=42){ f->act=ACT_NONE; f->actT=0; } }
  else if(f->act==ACT_PUNCH||f->act==ACT_KICK||f->act==ACT_SPECIAL){
    Golpe g=golpeDe(f->act,f->crouchAtk);
    f->actT++;
    if(f->act==ACT_SPECIAL&&f->actT==g.startup&&!f->hasHit){
      /* solta a magia: sem faisca de impacto aqui, impacto so no
         contato dela com o corpo (ver atualizaProjeteis) */
      f->hasHit=1; proj[p].ativo=1; proj[p].dono=p;
      proj[p].x=f->x+f->facing*52; proj[p].y=144; proj[p].vx=f->facing*6.4f;
      proj[p].t=0; somEspecial(); treme(1,4);
    }
    if(f->act!=ACT_SPECIAL&&!f->hasHit){
      float cx=0,cy=0;
      /* contato real: hitbox do membro x hurtbox do corpo */
      if(caixasTocam(hitbox(f),hurtbox(o),&cx,&cy)&&o->act!=ACT_DOWN){
        f->hasHit=1;
        aplicaDano(p,1-p,(int)(g.dmg*f->dmgMul),g.hitstun,g.blockstun,
                   g.push,f->act==ACT_KICK&&f->crouchAtk,
                   f->act==ACT_KICK?1:0,cx,cy);
      }
    }
    /* Cancel SO no acerto: conectou, o proximo golpe do buffer sai
       sem esperar a recuperacao (soco -> chute/especial,
       chute -> especial). No vazio (whiff) nao cancela: tem que
       esperar o golpe terminar, como no arcade. */
    if(f->hasHit&&f->act!=ACT_SPECIAL&&f->bufT>0&&
       f->actT>=g.startup+2&&
       ((f->act==ACT_PUNCH&&(f->bufAct==ACT_KICK||f->bufAct==ACT_SPECIAL))||
        (f->act==ACT_KICK&&f->bufAct==ACT_SPECIAL))){
      comecaGolpe(f,f->bufAct);
    }
    else if(f->actT>=g.total){ f->act=ACT_NONE; f->actT=0; }
  }
  /* acoes novas (livre): sai do buffer, entao vale apertar um pouco
     antes; pulo/dash continuam direto do comando */
  if(f->act==ACT_NONE&&fase==FASE_LUTA){
    if(f->bufT>0) comecaGolpe(f,f->bufAct);
    if(f->act==ACT_NONE&&pback&&f->y==0){
      if(frameCount-f->lastBackTap<=16){ f->act=ACT_DASHBACK; f->actT=0;
        fxPoeira(f->x,f->facing,7); disparaSpeed(-f->facing,7); }
      f->lastBackTap=frameCount;
    }
    if(pfwd){
      if(frameCount-f->lastFwdTap<=16) f->running=1;
      f->lastFwdTap=frameCount;
    }
    if(!fwd) f->running=0;
    if(in->pu&&f->y==0&&!f->crouch&&f->act==ACT_NONE){
      f->vy=-13.8f*CHAR_JMP[f->ch];
      f->vx=fwd?f->facing*(f->running?5.2f:3.4f)
              :back?-f->facing*2.6f:0.6f*f->facing;
      f->running=0;
    }
  }
  /* movimento horizontal com aceleracao: andar arranca rapido,
     corrida acelera progressivo, freio com atrito (sem deslize) */
  f->movDir=0;
  if(f->y==0&&f->act==ACT_NONE){
    float alvo=0,passo=0.5f;
    if(f->crouch) alvo=0;
    else if(fwd){ alvo=f->facing*CHAR_SPD[f->ch]*(f->running?2.05f:1.0f);
                  passo=f->running?0.34f:0.52f; f->movDir=1; }
    else if(back){ alvo=-f->facing*CHAR_SPD[f->ch]*0.82f; passo=0.52f;
                   f->movDir=-1; }
    if(f->vx<alvo){ f->vx+=passo; if(f->vx>alvo)f->vx=alvo; }
    else if(f->vx>alvo){ f->vx-=passo; if(f->vx<alvo)f->vx=alvo; }
    if(fwd||back) f->walkAnim++; else f->walkAnim=0;
  } else if(f->y==0&&f->act!=ACT_DASHBACK){
    /* pushback com atrito: desliza e para, nao voa longe */
    float atrito=(f->act==ACT_HIT||f->act==ACT_BLOCK)?0.42f:0.6f;
    if(f->vx>0){ f->vx-=atrito; if(f->vx<0)f->vx=0; }
    else if(f->vx<0){ f->vx+=atrito; if(f->vx>0)f->vx=0; }
  }
  /* Pulo estilo KOF: sobe rapido, cai mais rapido ainda.
     Curto: soltou cima cedo e a subida e cortada. Alto: segura. */
  if(f->y<0||f->vy<0){
    if(!in->u&&f->vy<-5.6f&&f->act!=ACT_DOWN) f->vy=-5.6f;
    f->vy+=f->vy<0?0.66f:0.98f;
    f->y+=f->vy;
    if(f->y>=0){ if(f->vy>8.0f) fxPoeira(f->x,f->facing,6); /* pouso */
      f->y=0; f->vy=0; if(f->act==ACT_NONE) f->vx*=0.35f; }
  }
  { float xAntes=f->x,dx;
    f->x=clampf(f->x+f->vx,42,WORLD_W-42);
    dx=f->x-xAntes;
    /* Ciclo andar/correr SEM deslize: a fase avanca pelo deslocamento
       real dividido pela passada. Se o corpo nao se mexeu (parede/
       camera), o pe tambem nao se mexe. Pra tras, roda ao contrario. */
    if(f->y==0&&f->act==ACT_NONE&&fabsf(dx)>0.01f){
      float passada=f->running?PASSADA_CORRER:PASSADA_ANDAR;
      float frac; int passo;
      f->animFase+=f->facing*dx/passada;
      if(f->animFase>1000.0f) f->animFase-=1000.0f;
      if(f->animFase<-1000.0f) f->animFase+=1000.0f;
      frac=f->animFase-(float)floor((double)f->animFase);
      passo=(int)(frac*4.0f)%4;
      if(passo!=f->animPasso){ f->animPasso=passo;
        if(f->running&&f->movDir>0) fxPoeira(f->x,f->facing,3);
        else if(f->movDir!=0&&(passo==0||passo==2))
          fxPoeira(f->x,f->facing,1);
      }
    }
  }
}
static void atualizaProjeteis(void){
  int i; for(i=0;i<2;i++){ Projetil*pr=&proj[i]; Fighter*d;
    float cx=0,cy=0;
    if(!pr->ativo) continue;
    pr->x+=pr->vx; pr->t++;
    d=&F[1-pr->dono];
    if(pr->x<10||pr->x>WORLD_W-10||pr->t>140){ pr->ativo=0; continue; }
    if(pr->t%2==0) /* fagulhas da magia escapando pra tras */
      fxParticula(FX_FAGULHA,pr->x-(pr->vx>0?30:-30),
                  (float)FLOOR_Y-pr->y+(rnd(21)-10),
                  -pr->vx*0.14f,(rnd(11)-5)/10.0f,9,3,2,0,0,
                  pr->vx>0?1:-1);
    /* contato real da magia com o corpo (agachado passa por baixo) */
    if(caixasTocam(hitboxProjetil(pr),hurtbox(d),&cx,&cy)&&
       d->act!=ACT_DOWN){
      Golpe g=golpeDe(ACT_SPECIAL,0);
      aplicaDano(pr->dono,1-pr->dono,(int)(g.dmg*F[pr->dono].dmgMul),
                 g.hitstun,g.blockstun,g.push,0,2,cx,cy);
      pr->ativo=0;
    }
  }
}
static void separaCorpos(void){
  /* pushbox x pushbox: ninguem atravessa ninguem. Se um esta preso
     na parede/camera, o outro e que recua o resto. */
  Caixa a=pushbox(&F[0]),b=pushbox(&F[1]);
  float sobreX=(a.x+a.w<b.x+b.w?a.x+a.w:b.x+b.w)-(a.x>b.x?a.x:b.x);
  float sobreY=(a.y+a.h<b.y+b.h?a.y+a.h:b.y+b.h)-(a.y>b.y?a.y:b.y);
  if(sobreX>0&&sobreY>10){
    float dir=F[1].x>=F[0].x?1:-1, metade=sobreX/2;
    float x0=clampf(F[0].x-dir*metade,42,WORLD_W-42);
    float x1=clampf(F[1].x+dir*metade,42,WORLD_W-42);
    float resto=sobreX-(fabsf(x0-F[0].x)+fabsf(x1-F[1].x));
    F[0].x=x0; F[1].x=x1;
    if(resto>0.01f){ /* um encostou na parede: o outro recua o resto */
      F[0].x=clampf(F[0].x-dir*resto,42,WORLD_W-42);
      if(fabsf(F[1].x-F[0].x)<(a.w+b.w)/2)
        F[1].x=clampf(F[1].x+dir*((a.w+b.w)/2-fabsf(F[1].x-F[0].x)),
                      42,WORLD_W-42);
    }
  }
  /* Facing com trava: so vira de lado quem esta livre e no chao.
     Atacando, apanhando, bloqueando ou no ar, o lado nao troca no
     meio da acao (nada de sprite espelhando no meio do golpe). */
  if(fase==FASE_LUTA||fase==FASE_INTRO){
    int p; for(p=0;p<2;p++){ Fighter*f=&F[p];
      if(f->act==ACT_NONE&&f->y==0)
        f->facing=F[1-p].x>=f->x?1:-1;
    }
  }
}
static int dificuldadeAtual(void){
  if(modo==MODO_ARCADE) return clampi(arcadeEtapa,0,6);
  if(modo==MODO_EQUIPE) return clampi(1+equipeIdx[1],1,4);
  return 1;
}
/* Fim do round: nos modos normais, melhor de 3. Na Equipe 3v3, quem
   caiu sai e entra o proximo do time; quem venceu fica com a vida
   que sobrou + 18% de respiro (teto: vida cheia). K.O. duplo/empate
   de tempo derruba os dois lados; se os dois times acabarem juntos,
   a partida empata de verdade. */
static void proximoRoundOuFim(void){
  char buf[64];
  if(modo!=MODO_EQUIPE){
    if(vencedor<0||F[vencedor].wins<2) iniciaRound();
    else { fase=FASE_FIM; faseT=0; }
    return;
  }
  if(vencedor<0){ /* os dois cairam */
    equipeIdx[0]++; equipeIdx[1]++;
    if(equipeIdx[0]>=3&&equipeIdx[1]>=3){ fase=FASE_FIM; faseT=0; return; }
    if(equipeIdx[0]>=3){ vencedor=1; fase=FASE_FIM; faseT=0; return; }
    if(equipeIdx[1]>=3){ vencedor=0; fase=FASE_FIM; faseT=0; return; }
    iniciaLutador(&F[0],equipeChar[0][equipeIdx[0]],
                  equipeSkin[0][equipeIdx[0]],WORLD_W/2-150,1,0,1,1);
    iniciaLutador(&F[1],equipeChar[1][equipeIdx[1]],
                  equipeSkin[1][equipeIdx[1]],WORLD_W/2+150,-1,0,1,1);
    iniciaRound(); anuncia("OS DOIS CAIRAM!",80); return;
  }
  { int v=vencedor, perdedor=1-v; /* iniciaRound zera vencedor: guarda */
    int hpGuardado=F[v].hp+F[v].maxhp*18/100;
    if(hpGuardado>F[v].maxhp) hpGuardado=F[v].maxhp;
    equipeIdx[perdedor]++;
    if(equipeIdx[perdedor]>=3){ fase=FASE_FIM; faseT=0; return; }
    iniciaLutador(&F[perdedor],equipeChar[perdedor][equipeIdx[perdedor]],
                  equipeSkin[perdedor][equipeIdx[perdedor]],
                  WORLD_W/2+(perdedor?150:-150),perdedor?-1:1,0,1,1);
    iniciaRound();
    F[v].hp=hpGuardado; F[v].hpExibido=(float)hpGuardado;
    snprintf(buf,sizeof buf,"PROXIMO: %s!",
             CHAR_NAME[equipeChar[perdedor][equipeIdx[perdedor]]]);
    anuncia(buf,80);
  }
}
static void atualizaLuta(Input in[2]){
  int p;
  /* Hitstop: congela TUDO junto por alguns frames - lutadores,
     efeitos, plateia, camera e relogio (cenaFrame nao anda). E essa
     congelada seca que da o peso do impacto no arcade. O que continua
     vivo e o buffer: apertar durante a congelada fica guardado. */
  if(hitstop>0){ hitstop--;
    for(p=0;p<2;p++) if(!ehCPU(p)) capturaBuffer(&F[p],&in[p]);
    return; }
  cenaFrame++;
  if(anuncioT>0) anuncioT--;
  faseT++;
  if(fase==FASE_INTRO){ if(faseT>80){ fase=FASE_LUTA; faseT=0;
      anuncia("LUTEM!",35); } separaCorpos(); atualizaFX();
    atualizaCamera(); return; }
  if(fase==FASE_KO){
    /* camera lenta do K.O.: a fisica anda 1 frame a cada 3 no comeco */
    if(koSlowT>0){ koSlowT--;
      if(koSlowT%3!=0){ atualizaFX(); atualizaCamera(); return; } }
    for(p=0;p<2;p++){ Fighter*f=&F[p];
      if(f->y<0||f->vy<0){ f->vy+=0.72f; f->y+=f->vy; if(f->y>0){f->y=0;f->vy=0;} }
      f->x=clampf(f->x+f->vx,42,WORLD_W-42); f->vx*=0.85f;
      if(p==vencedor&&f->y==0&&faseT>70) f->act=ACT_NONE;
    }
    atualizaFX(); atualizaCamera();
    if(faseT>150) proximoRoundOuFim();
    return;
  }
  if(fase==FASE_FIM){ atualizaFX(); atualizaCamera(); return; }
  /* FASE_LUTA */
  if(modo!=MODO_TREINO&&--timerF<=0){
    vencedor = F[0].hp==F[1].hp? -1 : (F[0].hp>F[1].hp?0:1);
    if(vencedor>=0) F[vencedor].wins++;
    anuncia("TEMPO ESGOTADO!",90); fase=FASE_KO; faseT=0; somKO();
    koSlowT=18; flashTela=120; flashTelaTipo=0; treme(5,12);
    plateiaAnim=90; atualizaCamera(); return;
  }
  for(p=0;p<2;p++){
    Input use=in[p];
    if(ehCPU(p)){
      if(--F[p].aiT<=0) iaPensa(p,dificuldadeAtual());
      use=F[p].aiIn; calculaEdges(&use,&F[p].aiPrev); F[p].aiPrev=F[p].aiIn;
    }
    atualizaLutador(p,&use);
  }
  atualizaProjeteis(); separaCorpos(); atualizaFX(); atualizaCamera();
  if(modo!=MODO_TREINO&&F[0].hp<=0&&F[1].hp<=0){
    /* 1.2.1 K.O. duplo = empate (igual 3DS/Mobile): os dois
       caem, ninguem soma vitoria */
    vencedor=-1;
    for(p=0;p<2;p++){ F[p].act=ACT_DOWN; F[p].actT=0;
      if(F[p].y==0) F[p].vy=-8.5f;
      F[p].vx=(p==0?-1:1)*6.5f; F[p].flashT=2; F[p].flashTipo=1; }
    anuncia("K.O. DUPLO!",130); fase=FASE_KO; faseT=0; somKO();
    hitstop=12; koSlowT=36; flashTela=175; flashTelaTipo=1;
    treme(9,18); plateiaAnim=140;
    return;
  }
  for(p=0;p<2;p++) if(F[p].hp<=0&&modo!=MODO_TREINO){
    vencedor=1-p; F[vencedor].wins++;
    F[p].act=ACT_DOWN; F[p].actT=0;
    anuncia("K.O.!",130); fase=FASE_KO; faseT=0; somKO();
    /* K.O. com tudo: congela, clarao, tremor forte, linhas de
       velocidade, faisca grande e camera lenta na queda */
    hitstop=12; koSlowT=36; flashTela=175; flashTelaTipo=1;
    treme(9,18); disparaSpeed(F[vencedor].facing,16); plateiaAnim=140;
    /* explosao do K.O. no corpo de quem caiu (o golpe que derrubou
       ja soltou o impacto dele no ponto de contato) */
    fxImpacto(F[p].x,(float)FLOOR_Y-110+F[p].y,F[vencedor].facing,1,3);
    F[p].flashT=2; F[p].flashTipo=1;
    if(F[p].y==0) F[p].vy=-8.5f; /* K.O. lanca pra tras */
    F[p].vx=F[vencedor].facing*6.5f;
  }
}

/* ---------- cenario: Usina do Metal viva (pixel art por codigo) ----------
   Parallax de verdade: cada camada anda numa fracao da camera
   (ceu 0.06, lua 0.12, predios 0.22, chamines 0.34, fabrica/neon 0.55,
   cabos 0.65, feixes 0.70, plateia 0.82, chao 1.00, frente 1.08).
   A camera so anda pra frente/tras: sem zoom, sem sobe/desce.
   Tudo em blocos de pixel, sem nenhum asset de fora. */
static int px(float wx,float cam,float fator){ return (int)(wx-cam*fator); }
/* Pulso da musica (140 BPM): 1 no tempo forte, caindo ate o proximo.
   Caixas de som, neon e plateia respiram junto com o riff. */
static float pulsoBatida(void){
  float u=cenaFrame*(float)MUSICA_BPM/3600.0f;
  u-= (float)(int)u;
  return u<0.16f?1.0f-u/0.16f:0.0f;
}
static int reflexoY(Fighter*f){ /* topo do reflexo no chao do palco */
  return FLOOR_Y+3-(int)f->y; }
static void desenhaFundo(int escuro,float cam){
  int i,k;
  /* ceu em faixas */
  for(i=0;i<30;i++){ int u=i*255/29;
    cor(8+u/10,3+u/24,24+u/7,255); ret(-24,i*16,LW+48,16); }
  /* estrelas piscando (camada mais longe) */
  for(i=0;i<70;i++){ unsigned h=hashInt((unsigned)i*31u+7u);
    int x=px((float)(h%1400),cam,0.06f), y=(int)((h>>8)%200);
    int brilho=90+(int)((h>>16)%120)+(((cenaFrame/14)+i)%3)*22;
    if(x<-4||x>LW+4) continue;
    cor(220,210,255,clampi(brilho,0,255)); ret(x,y,i%5==0?3:2,2); }
  /* lua roxa em degraus de pixel, com crateras e mordida de sombra.
     1.3.0: menor e mais alta/pra esquerda, sem cobrir nome/pips do
     HUD do jogador 2 (a conferencia visual dos renders pegou). */
  { int cx=px(523,cam,0.12f),cy=60,dy;
    cor(168,85,247,55);
    for(dy=-32;dy<=32;dy+=4){ int meia=(int)sqrtf(32.0f*32-dy*dy);
      ret(cx-meia,cy+dy,meia*2,4); }
    cor(216,180,254,255);
    for(dy=-26;dy<=26;dy+=4){ int meia=(int)sqrtf(26.0f*26-dy*dy);
      ret(cx-meia,cy+dy,meia*2,4); }
    cor(192,150,240,255);
    ret(cx-16,cy-10,9,6); ret(cx-4,cy+7,12,6); ret(cx+8,cy-17,6,5);
    cor(12,5,30,255);
    for(dy=-22;dy<=22;dy+=4){ int meia=(int)sqrtf(22.0f*22-dy*dy);
      ret(cx+15-meia,cy-3+dy,meia*2,4); } }
  /* predios distantes com janelinhas acesas */
  for(i=0;i<19;i++){ unsigned h=hashInt((unsigned)i*57u+3u);
    int wx=i*76-70, alt=90+(int)(h%110), x=px((float)wx,cam,0.22f);
    if(x<-90||x>LW+10) continue;
    cor(18,10,36,255); ret(x,330-alt,64,alt+64);
    cor(26,14,48,255); ret(x,330-alt,64,5);
    for(k=0;k<8;k++){ unsigned hj=hashInt(h+(unsigned)k*13u);
      if(hj%3) continue;
      cor(250,204,21,120+(int)(hj%100));
      ret(x+8+(int)(hj%44),338-alt+(int)((hj>>6)%(unsigned)(alt-16)),4,5); } }
  /* chamines com fumaca subindo e luz de aviso piscando */
  { static const int CHX[4]={90,215,845,965};
    static const int CHA[4]={196,232,214,178};
    for(i=0;i<4;i++){ int x=px((float)CHX[i],cam,0.34f),topo=352-CHA[i],seg;
      if(x<-70||x>LW+70) continue;
      for(seg=0;seg<6;seg++){ int larg=40-seg*3, yy=topo+seg*(CHA[i]/6);
        cor(22+seg*3,13+seg*2,38+seg*3,255);
        ret(x-larg/2,yy,larg,CHA[i]/6+1); }
      cor(249,115,22,200+((cenaFrame/7+i)%3)*18); ret(x-13,topo-7,26,8);
      cor(255,60,60,((cenaFrame/26)+i)%2?255:60); ret(x-3,topo-15,6,6);
      for(k=0;k<6;k++){ int ciclo=(cenaFrame/3+k*15+i*23)%92;
        int sx=x-8+ciclo/3+((k%3)-1)*5, sy=topo-18-ciclo;
        int tam=14+ciclo/3;
        cor(130,105,175,clampi(105-ciclo,0,105));
        ret(sx,sy,tam,tam*2/3); ret(sx+tam/3,sy-5,tam*2/3,tam/2); } } }
  /* guindaste da usina: viga, carrinho andando devagar, cabo e
     caixote balancando (silhueta, camada das chamines) */
  { int bx0=px(-80,cam,0.34f),bx1=px(1100,cam,0.34f);
    int torre=px(120,cam,0.34f);
    int carrinho=px(512.0f+sinf(cenaFrame*0.0045f)*300.0f,cam,0.34f);
    int balanco=(int)(sinf(cenaFrame*0.021f)*9.0f);
    cor(14,8,28,255);
    ret(bx0,58,bx1-bx0,6); ret(bx0,72,bx1-bx0,4);
    for(i=0;i<26;i++){ int x=bx0+i*48; if(x>LW+20)break;
      linha(x,72,x+24,58,3); linha(x+24,58,x+48,72,3); }
    ret(torre-5,58,10,236); linha(torre,58,carrinho,64,2);
    cor(20,12,38,255); ret(carrinho-13,74,26,14);
    cor(255,60,60,((cenaFrame/24)%2)?255:70); ret(carrinho-3,66,6,6);
    cor(10,6,20,255); linha(carrinho,88,carrinho+balanco,168,3);
    cor(26,16,44,255); ret(carrinho+balanco-19,168,38,30);
    cor(44,28,68,255); ret(carrinho+balanco-19,168,38,6);
    linha(carrinho+balanco-19,174,carrinho+balanco+19,198,3);
    linha(carrinho+balanco+19,174,carrinho+balanco-19,198,3); }
  /* fabrica: parede ondulada, janelas, fornalhas acesas, canos */
  { int x0=px(-120,cam,0.55f),x1=px(1240,cam,0.55f);
    cor(24,14,42,255); ret(x0,286,x1-x0,108);
    cor(34,20,58,255); ret(x0,286,x1-x0,7);
    for(i=0;i<70;i++){ int x=px((float)(-100+i*20),cam,0.55f);
      if(x<-8||x>LW+8) continue;
      cor(16,9,30,160); ret(x,293,3,101); }
    for(i=0;i<26;i++){ unsigned h=hashInt((unsigned)i*91u+11u);
      int x=px((float)(-60+i*52),cam,0.55f);
      int acesa=(h%4)!=0&&((cenaFrame/47+i)%9)!=0;
      if(x<-40||x>LW+10) continue;
      cor(12,7,24,255); ret(x,304,30,34);
      cor(acesa?249:40,acesa?170:26,acesa?60:60,acesa?215:255);
      ret(x+3,307,24,28);
      cor(12,7,24,255); ret(x+13,307,4,28); ret(x+3,319,24,4); }
    /* tres fornalhas com fogo tremulando atras da grade */
    for(i=0;i<3;i++){ int x=px((float)(150+i*360),cam,0.55f),f;
      if(x<-90||x>LW+10) continue;
      cor(10,6,20,255); ret(x,338,72,56);
      for(f=0;f<7;f++){ int alt=18+(int)(hashInt((unsigned)
          (cenaFrame/5+f*17+i*41))%26);
        cor(f%2?249:220,f%2?150:60,22,235);
        ret(x+6+f*9,394-alt,7,alt); }
      cor(255,230,150,255); ret(x+8,384,56,7);
      cor(8,5,16,255);
      for(f=0;f<5;f++) ret(x+8+f*14,338,4,56);
      ret(x,352,72,4); }
    /* canos com jatos de vapor de tempos em tempos */
    cor(52,36,78,255); ret(x0,262,x1-x0,9); ret(x0,276,x1-x0,6);
    cor(80,58,110,255); ret(x0,262,x1-x0,3);
    for(i=0;i<12;i++){ int x=px((float)(-40+i*112),cam,0.55f);
      if(x<-10||x>LW+10) continue;
      cor(36,24,56,255); ret(x,258,10,28); }
    for(i=0;i<2;i++){ int ciclo=(cenaFrame+i*83)%170;
      int x=px(i?760.0f:300.0f,cam,0.55f);
      if(ciclo<42){ int k2; for(k2=0;k2<5;k2++){
        cor(230,225,245,clampi(130-ciclo*2-k2*16,0,130));
        ret(x-6+k2*3,246-ciclo-k2*9,16+k2*5,10); } } } }
  /* grafite da galera na parede da fabrica, com fundo escuro pra ler */
  { int gx=px(330,cam,0.55f);
    cor(8,4,18,175); ret(gx-5,287,182,17);
    cor(196,141,255,230); texto(gx,290,2,"AQUELA GALERA");
    cor(250,204,21,230); texto(gx+158,290,2,"!"); }
  /* ventiladores de parede girando atras da grade */
  for(i=0;i<2;i++){ int cx=px(i?560.0f:300.0f,cam,0.55f),cy=326,k2;
    if(cx<-40||cx>LW+40) continue;
    cor(10,6,20,255); ret(cx-27,cy-27,54,54);
    cor(52,36,78,255); moldura(cx-27,cy-27,54,54,3);
    for(k2=0;k2<3;k2++){ float a=cenaFrame*0.14f+k2*2.094f;
      int x2=cx+(int)(cosf(a)*21),y2=cy+(int)(sinf(a)*21);
      cor(96,70,140,255); linha(cx,cy,x2,y2,9);
      ret(x2-5,y2-5,10,10); }
    cor(20,12,38,255); ret(cx-5,cy-5,10,10);
    cor(8,5,16,170);
    for(k2=-2;k2<=2;k2++) ret(cx+k2*11-1,cy-27,2,54); }
  /* caixas de som do show pulsando no tempo da musica, com
     equalizador aceso em cima (a usina virou palco de verdade) */
  for(i=0;i<2;i++){ int x=px(i?700.0f:150.0f,cam,0.62f),k2;
    float pulso=pulsoBatida();
    if(x<-70||x>LW+10) continue;
    cor(12,8,24,255); ret(x,286,58,108);
    cor(88,28,140,255); moldura(x,286,58,108,3);
    for(k2=0;k2<2;k2++){ int cy=312+k2*48;
      int raio=15+(int)(pulso*4.0f);
      cor(24,14,42,255); ret(x+29-raio-4,cy-raio-4,(raio+4)*2,(raio+4)*2);
      cor(58,38,88,255); ret(x+29-raio,cy-raio,raio*2,raio*2);
      cor(16,10,30,255);
      ret(x+29-raio/2,cy-raio/2,raio,raio);
      cor(216,180,254,120+(int)(pulso*135));
      ret(x+25,cy-4,8,8); }
    for(k2=0;k2<6;k2++){ unsigned h=hashInt((unsigned)
        (k2*29+i*7+(cenaFrame/4)*13));
      int alt=4+(int)(h%17)+(int)(pulso*6.0f);
      cor(k2<4?74:220,k2<4?222:38,k2<4?128:38,230);
      ret(x+5+k2*9,284-alt,6,alt); } }
  /* letreiro neon (pisca de vez em quando, como neon de verdade) */
  { int cx=px(425,cam,0.55f);
    int falha=((cenaFrame%211)<3)||((cenaFrame%97)==0);
    cor(18,6,32,238); ret(cx-136,80,272,50);
    cor(168,85,247,falha?90:255); moldura(cx-136,80,272,50,3);
    cor(216,180,254,falha?70:200); moldura(cx-130,86,260,38,1);
    textoCSombra(cx,92,3,"USINA DO METAL",
                 falha?150:250,falha?120:204,falha?60:21);
    /* simbolo de radiacao girando devagar, com brilho pulsando */
    { int cy=188,r=27,k2;
      cor(250,204,21,255); ret(cx-5,cy-5,10,10);
      for(k2=0;k2<3;k2++){ float a=(-90+k2*120)*3.14159f/180.0f
          +cenaFrame*0.008f;
        int x2=cx+(int)(cosf(a)*r),y2=cy+(int)(sinf(a)*r);
        linha(cx,cy,x2,y2,9);
        ret(x2-6,y2-6,12,12); } } }
  /* postes e cabos caidos entre eles */
  { static const int POLE[3]={30,512,994}; int seg;
    for(i=0;i<3;i++){ int x=px((float)POLE[i],cam,0.65f);
      cor(12,8,24,255); ret(x-3,206,6,188); ret(x-22,214,44,5);
      cor(255,60,60,((cenaFrame/30)+i)%2?230:70); ret(x-3,198,6,6); }
    cor(10,6,20,220);
    for(i=0;i<2;i++) for(seg=0;seg<16;seg++){
      float u0=seg/16.0f,u1=(seg+1)/16.0f;
      int xa=px(POLE[i]+(POLE[i+1]-POLE[i])*u0,cam,0.65f);
      int xb=px(POLE[i]+(POLE[i+1]-POLE[i])*u1,cam,0.65f);
      int ya=216+(int)(sinf(u0*3.14159f)*34);
      int yb=216+(int)(sinf(u1*3.14159f)*34);
      linha(xa,ya,xb,yb,2); } }
  /* correntes penduradas com gancho, balancando de leve */
  for(i=0;i<2;i++){ int x=px(i?730.0f:250.0f,cam,0.65f),seg;
    int bal=(int)(sinf(cenaFrame*0.03f+i*2.1f)*6.0f);
    cor(30,20,48,255);
    for(seg=0;seg<9;seg++){ int xx=x+bal*seg/9;
      ret(xx-3,seg*16,6,9); ret(xx-1,seg*16+9,2,7); }
    cor(52,36,78,255);
    linha(x+bal,144,x+bal,162,5);
    linha(x+bal,162,x+bal+12,172,5);
    linha(x+bal+12,172,x+bal+12,156,5); }
  /* faisca ocasional escapando do cabo (curta, sem clarão) */
  { int ciclo=cenaFrame%263;
    if(ciclo<7){ int x=px(300.0f+(cenaFrame/263%3)*210.0f,cam,0.65f);
      int y=244;
      cor(190,240,255,255-ciclo*30);
      linha(x,y,x-9,y+13,2); linha(x,y,x+11,y+9,2);
      linha(x,y,x+2,y+17,2); ret(x-2,y-2,4,4); } }
  /* feixes de palco varrendo a plateia */
  SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
  { int alvo=px(512.0f+sinf(cenaFrame*0.021f)*190,cam,0.70f);
    int alvo2=px(512.0f-sinf(cenaFrame*0.017f+2.0f)*190,cam,0.70f);
    int lx1=px(110,cam,0.70f),lx2=px(914,cam,0.70f);
    cor(168,85,247,40); linha(lx1,332,alvo,424,26);
    linha(lx2,332,alvo2,424,26);
    cor(220,38,38,32); linha(lx1+50,340,alvo2,424,16);
    linha(lx2-50,340,alvo,424,16);
    cor(16,10,28,255); ret(lx1-12,318,24,18); ret(lx2-12,318,24,18);
    cor(216,180,254,255); ret(lx1-6,323,12,8); ret(lx2-6,323,12,8); }
  /* faixa da galera atras da plateia */
  { int x=px(648,cam,0.78f),onda=((cenaFrame/10)%2)*3;
    cor(12,8,24,255); ret(x,306,5,62); ret(x+104,306,5,62);
    cor(88,28,140,240); ret(x+4,310+onda,102,30);
    cor(250,204,21,255); moldura(x+4,310+onda,102,30,2);
    textoCSombra(x+55,319+onda,2,"METAL!",255,255,255); }
  /* plateia viva: duas fileiras, tamanhos/cores variados, bracos pra
     cima fazendo chifrinho; pula bem mais depois de um impacto */
  { static const int CAMISA[6][3]={{40,22,66},{66,24,40},{24,40,66},
      {52,40,20},{30,56,44},{58,30,84}};
    int fileira;
    for(fileira=0;fileira<2;fileira++){
      int base=fileira?398:372, esc=fileira?15:11, passo=27;
      for(i=0;i<48;i++){ unsigned h=hashInt((unsigned)(i*37+fileira*101));
        int wx=-46+i*passo+(fileira?0:13);
        int x=px((float)wx,cam,0.82f);
        float amp=plateiaAnim>0?6.0f:2.2f+pulsoBatida()*1.6f;
        int pulo=(int)(fabsf(sinf(cenaFrame*(plateiaAnim>0?0.30f:0.16f)
                     +i*1.71f+fileira))*amp);
        int alt=esc+16+(int)(h%7), topo=base-alt-pulo;
        const int*c=CAMISA[h%6];
        if(x<-30||x>LW+10) continue;
        cor(c[0],c[1],c[2],255); ret(x,topo+esc,esc+5,alt-esc+8);
        cor(198,150,112,255); ret(x+2,topo,esc,esc);       /* cabeca */
        cor(14,9,24,255); ret(x+1,topo-3,esc+2,5);         /* cabelo */
        if(h%5==0) ret(x+esc/2-2,topo-10,5,8);              /* moicano */
        if(plateiaAnim>0||i%3==0){                          /* bracos */
          int sobe=pulo+((cenaFrame/8+i)%2)*3;
          cor(c[0],c[1],c[2],255);
          ret(x-4,topo+2-sobe,5,esc+4); ret(x+esc+4,topo+2-sobe,5,esc+4);
          cor(198,150,112,255);
          ret(x-5,topo-3-sobe,3,6); ret(x-1,topo-3-sobe,3,6);
          ret(x+esc+4,topo-3-sobe,3,6); ret(x+esc+8,topo-3-sobe,3,6);
        } } } }
  /* chao de placas de metal do palco (anda junto com a camera) */
  for(i=0;i<8;i++){ cor(26+i*5,12+i*3,44+i*6,255);
    ret(-24,FLOOR_Y-30+i*11,LW+48,11); }
  cor(168,85,247,255); ret(-24,FLOOR_Y-30,LW+48,3);
  cor(250,204,21,160); ret(-24,FLOOR_Y+34,LW+48,2);
  for(i=0;i<19;i++){ int x=px((float)(i*64-32),cam,1.0f);
    if(x<-6||x>LW+6) continue;
    cor(10,6,22,170); ret(x,FLOOR_Y-27,3,84);
    cor(120,90,170,200); ret(x+6,FLOOR_Y-18,4,4); ret(x+6,FLOOR_Y+44,4,4); }
  /* brasao em anel no meio do palco */
  { int cx=px(512,cam,1.0f),a2;
    for(a2=0;a2<36;a2++){ float a=a2*3.14159f/18.0f;
      int x=cx+(int)(cosf(a)*148),y=440+(int)(sinf(a)*24);
      cor(168,85,247,150); ret(x-4,y-2,8,4); }
    cor(250,204,21,120); ret(cx-26,436,52,5); }
  /* faixas de perigo nas pontas do palco */
  for(i=0;i<2;i++){ int x0=px(i?908.0f:36.0f,cam,1.0f),f;
    for(f=0;f<6;f++){ cor(f%2?16:250,f%2?12:204,f%2?24:21,220);
      ret(x0+f*14,464,14,10); } }
  /* pocas refletindo o neon, tremulando */
  for(i=0;i<4;i++){ int x=px((float)(170+i*230),cam,1.0f);
    int larg=52+((cenaFrame/12+i*3)%4)*7;
    cor(i%2?90:150,i%2?200:85,247,70);
    ret(x-larg/2,452+(i%2)*12,larg,4); ret(x-larg/3,457+(i%2)*12,larg*2/3,3); }
  /* brasas subindo da usina */
  for(i=0;i<34;i++){ unsigned h=hashInt((unsigned)i*71u+5u);
    int ciclo=(cenaFrame*(1+(int)(h%3))+(int)h)%190;
    int x=px((float)(h%1120),cam,0.90f)+(int)(sinf(ciclo*0.09f+i)*7);
    int y=398-ciclo*3/2;
    if(x<-4||x>LW+4||y<120) continue;
    cor(249,140+(int)(h%80),30,clampi(230-ciclo,0,230));
    ret(x,y,i%4==0?3:2,i%4==0?3:2); }
  /* caixas/barris na frente, so a pontinha nas bordas (profundidade) */
  { int xe=px(-52,cam,1.08f),xd=px(1032,cam,1.08f);
    cor(20,13,34,255); ret(xe,430,70,50); ret(xd,430,70,50);
    cor(40,26,62,255); ret(xe,430,70,7); ret(xd,430,70,7);
    linha(xe,437,xe+70,480,4); linha(xe+70,437,xe,480,4);
    linha(xd,437,xd+70,480,4); linha(xd+70,437,xd,480,4); }
  if(escuro){ cor(4,2,10,120); ret(-24,0,LW+48,LH); }
}
static int poseAtual(Fighter*f){
  int t=cenaFrame;
  switch(f->act){
    /* golpe agachado usa a pose agachada (corpo baixo, caixa baixa
       alinhada); nao ha sprite proprio de soco/rasteira agachado */
    case ACT_PUNCH: return f->crouchAtk?(f->actT<5?POSE_AGACH:POSE_AGACH2)
                                       :(f->actT<5?POSE_SOC02:POSE_SOCO);
    case ACT_KICK: return f->crouchAtk?(f->actT<9?POSE_AGACH:POSE_AGACH2)
                                      :(f->actT<9?POSE_CHUTE2:POSE_CHUTE);
    case ACT_SPECIAL: return f->actT<14?POSE_ESP2:POSE_ESP;
    case ACT_HIT: return (f->actT/5)%2?POSE_HIT:POSE_HIT2;
    case ACT_BLOCK: return (f->actT/6)%2?POSE_BLOQ2:POSE_BLOQ;
    case ACT_DOWN: return f->y<0?POSE_CAIR:POSE_CAIR2;
    case ACT_GETUP: return POSE_LEVANTAR;
    case ACT_TAUNT: return (f->actT/12)%2?POSE_TAUNT2:POSE_TAUNT;
    case ACT_DASHBACK: return POSE_CORRER2;
    default: break;
  }
  if(fase==FASE_FIM&&vencedor>=0&&f==&F[vencedor])
    return (t/16)%2?POSE_VITORIA2:POSE_VITORIA;
  if(f->y<0) return f->vy<0?POSE_PULAR:POSE_PULAR2;
  if(f->crouch) return (t/18)%2?POSE_AGACH2:POSE_AGACH;
  if(f->blocking&&distancia()<180) return POSE_BLOQ;
  if(f->running||f->walkAnim>0){
    /* 3 poses existentes em ciclo de 4 tempos (0-1-2-1): a pose do
       meio faz a transicao, sem salto. A fase vem do deslocamento
       real (ver atualizaLutador), entao o pe nao desliza; pra tras
       a fase diminui e o ciclo roda ao contrario sozinho. */
    static const int SEQ[4]={0,1,2,1};
    float frac=f->animFase-(float)floor((double)f->animFase);
    int passo=(int)(frac*4.0f)%4;
    return (f->running?POSE_CORRER:POSE_ANDAR)+SEQ[passo];
  }
  return POSE_IDLE+(t/22)%3;
}
/* Sombra suave em degrade (elipse em camadas): encolhe e clareia
   conforme o lutador sobe no pulo, rente e escura com pes no chao. */
static void desenhaSombra(Fighter*f){
  float alt=-f->y; int i;
  float esc=1.0f-alt/340.0f; if(esc<0.42f)esc=0.42f;
  int larg=(int)(76*esc); /* 1.2.0 Batuta = Mushi */
  int alfa=(int)(120*esc)+18;
  SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
  for(i=4;i>=0;i--){
    int w=larg*(55+i*13)/100, h=5+i*2;
    cor(2,0,8,alfa*(i==0?1:1)/(1+i));
    { int yy; for(yy=0;yy<h;yy+=2){ /* passo 2: metade dos retangulos */
        float u=h>1?(float)yy/(h-1):0.5f;
        int meia=(int)(w/2*sqrtf(1.0f-(2*u-1)*(2*u-1))+0.5f);
        ret((int)f->x-meia,FLOOR_Y+3+yy,meia*2,2); } }
  }
}
static void desenhaLutador(Fighter*f,int altura){
  int w=0,h=0,pose=poseAtual(f);
  SDL_Texture*t=spriteTex(f->ch,f->skin,pose,&w,&h);
  int dw,dh=alturaPose(f->ch,pose,altura),dx,dy,anc;
  if(!t||h<=0){ /* reserva: silhueta simples, nunca tela vazia */
    cor(f->shadow?10:120,20,160,255);
    ret((int)f->x-24,FLOOR_Y-170+(int)f->y,48,170); return;
  }
  dw=larguraPersonagem(f->ch,w*dh/h); /* Batuta menos musculoso */
  /* ancora no centro do corpo: o membro estendido nao desloca o tronco */
  anc=POSE_ANC[pose];
  dx=f->facing>0? (int)f->x-dw*anc/100 : (int)f->x-dw*(100-anc)/100;
  dy=FLOOR_Y-dh+(int)f->y;   /* pes no chao (pose caida rente ao chao) */
  if(f->y==0&&f->act==ACT_NONE&&(f->running||f->walkAnim>0)){
    float onda=sinf(f->animFase*12.566f); /* 2 quiques por ciclo */
    dy-=(int)(fabsf(onda)*(f->running?5.0f:2.0f));
    dx+=f->facing*f->movDir*(f->running?6:2);
  }
  /* reflexo no chao de metal (1.3.0): sprite espelhado, achatado e
     bem transparente; no pulo ele desce e some, como reflexo de
     verdade. Um blit a mais por lutador, custo baixo no R36S. */
  { int altR=dh/3; float escR=1.0f-(-f->y)/300.0f;
    SDL_Rect dst={dx+cenaDX,reflexoY(f)+cenaDY,dw,altR};
    if(escR<0.15f) escR=0.15f;
    SDL_SetTextureColorMod(t,150,120,210);
    SDL_SetTextureAlphaMod(t,(Uint8)(70*escR));
    SDL_RenderCopyEx(ren,t,NULL,&dst,0,NULL,
      (SDL_RendererFlip)((f->facing<0?SDL_FLIP_HORIZONTAL:SDL_FLIP_NONE)|
                         SDL_FLIP_VERTICAL));
    SDL_SetTextureAlphaMod(t,255);
    SDL_SetTextureColorMod(t,255,255,255);
  }
  desenhaSombra(f);
  if(f->act==ACT_DASHBACK||f->running){
    int g; for(g=2;g>=1;g--){
      SDL_Rect dst={dx-f->facing*g*(f->act==ACT_DASHBACK?22:15)+cenaDX,
                    dy+cenaDY,dw,dh};
      SDL_SetTextureColorMod(t,150,80,255);
      SDL_SetTextureAlphaMod(t,(Uint8)(f->act==ACT_DASHBACK?95-g*28:64-g*18));
      SDL_RenderCopyEx(ren,t,NULL,&dst,0,NULL,
                       f->facing<0?SDL_FLIP_HORIZONTAL:SDL_FLIP_NONE);
    }
    SDL_SetTextureAlphaMod(t,255);
  }
  if(f->shadow) SDL_SetTextureColorMod(t,36,30,58);
  else SDL_SetTextureColorMod(t,255,255,255);
  { SDL_Rect dst={dx+cenaDX,dy+cenaDY,dw,dh};
    SDL_RenderCopyEx(ren,t,NULL,&dst,0,NULL,
                     f->facing<0?SDL_FLIP_HORIZONTAL:SDL_FLIP_NONE); }
  if(f->flashT>0){
    /* flash de 1 frame no defensor, tingido pela cor do golpe */
    static const int FCOR[4][3]={{255,205,90},{255,140,60},
                                 {215,150,255},{110,225,255}};
    const int*c=FCOR[f->flashTipo&3];
    SDL_Rect dst={dx+cenaDX,dy+cenaDY,dw,dh};
    SDL_SetTextureBlendMode(t,SDL_BLENDMODE_ADD);
    SDL_SetTextureColorMod(t,(Uint8)c[0],(Uint8)c[1],(Uint8)c[2]);
    SDL_SetTextureAlphaMod(t,190);
    SDL_RenderCopyEx(ren,t,NULL,&dst,0,NULL,
                     f->facing<0?SDL_FLIP_HORIZONTAL:SDL_FLIP_NONE);
    SDL_SetTextureBlendMode(t,SDL_BLENDMODE_BLEND);
    SDL_SetTextureAlphaMod(t,255);
  }
  SDL_SetTextureColorMod(t,255,255,255);
  if(f->shadow){ /* olhos vermelhos do Assombrado */
    int ex=(int)f->x+f->facing*10, ey=dy+dh/9;
    cor(255,30,30,255); ret(ex-9,ey,6,4); ret(ex+4,ey,6,4);
    cor(255,120,120,255); ret(ex-7,ey+1,2,2); ret(ex+6,ey+1,2,2);
  }
}
/* Caixas do Treino, alinhadas ao sprite: azul = hurtbox (corpo),
   verde = pushbox (tronco, nao atravessa), vermelha = hitbox do
   membro, so nos frames ativos do golpe. */
static void desenhaUmaCaixa(Caixa c,int r,int g,int b){
  if(!c.ativa) return;
  SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
  cor(r,g,b,52); ret((int)c.x,(int)c.y,(int)c.w,(int)c.h);
  cor(r,g,b,255); moldura((int)c.x,(int)c.y,(int)c.w,(int)c.h,2);
}
static void desenhaCaixas(void){
  int p;
  if(!(treinoHitbox&&modo==MODO_TREINO)) return;
  for(p=0;p<2;p++){
    desenhaUmaCaixa(hurtbox(&F[p]),70,140,255);
    desenhaUmaCaixa(pushbox(&F[p]),60,255,90);
    desenhaUmaCaixa(hitbox(&F[p]),255,60,60);
    if(proj[p].ativo) desenhaUmaCaixa(hitboxProjetil(&proj[p]),255,60,60);
  }
}
static void desenhaProjeteis(void){
  int i; for(i=0;i<2;i++){ if(!proj[i].ativo) continue;
    int x=(int)proj[i].x,y=FLOOR_Y-(int)proj[i].y;
    int dir=proj[i].vx>0?1:-1,k;
    SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
    if(F[proj[i].dono].ch==0){
      /* Magia do Darkness: chama/garra de trevas ALONGADA, apontando
         pra frente, com tres linguas/garras e cauda bifurcada que
         tremula. Nada de bola roxa. */
      int trem=(proj[i].t/2)%3-1;              /* tremulacao -1..1 */
      static const int GARRA[3]={-15,0,15};    /* desvio de cada garra */
      /* aura escura alongada */
      for(k=0;k<3;k++){ cor(46,8,80,90-k*22);
        linha(x-dir*(46-k*8),y-16+k*13+trem,
              x+dir*(30-k*7),y-13+k*11,7-k); }
      /* tres garras afiladas nas duas pontas (camadas cada vez mais
         curtas e grossas): corpo quase preto, violeta e lilas dentro */
      for(k=0;k<3;k++){ int o=GARRA[k]+trem*(k-1), ponta=(k==1?42:31);
        cor(22,4,42,255);
        linha(x-dir*46,y+o-2,x+dir*ponta,y+o/3-2,4);
        linha(x-dir*38,y+o-4,x+dir*(ponta-9),y+o/3-4,8);
        linha(x-dir*27,y+o-5,x+dir*(ponta-19),y+o/3-5,11);
        cor(109,40,217,255);
        linha(x-dir*38,y+o-1,x+dir*(ponta-7),y+o/3-1,3);
        linha(x-dir*29,y+o-3,x+dir*(ponta-15),y+o/3-3,6);
        linha(x-dir*19,y+o-4,x+dir*(ponta-23),y+o/3-4,8);
        cor(196,141,255,255);
        linha(x-dir*25,y+o-1,x+dir*(ponta-17),y+o/3-1,2);
        linha(x-dir*16,y+o-2,x+dir*(ponta-25),y+o/3-2,4); }
      /* nucleo claro so como risco central, nao bola */
      cor(245,240,255,255);
      linha(x-dir*16,y+2,x+dir*30,y+2,3);
      /* fagulhas de trevas escapando pra tras */
      for(k=0;k<3;k++){ cor(150,90,230,170-k*45);
        linha(x-dir*(48+k*13),y-12+k*12+trem*2,
              x-dir*(64+k*17),y-14+k*13,3); }
    } else if(F[proj[i].dono].ch==1||F[proj[i].dono].ch==5){
      /* 1.2.1 Onda death metal do Batuta (Alex: onda do socao):
         arcos de som laranja/vermelho, nunca bloco/bola roxa */
      for(k=0;k<3;k++){ int raio=12+k*10,a2;
        cor(249,115-k*24,22,235-k*55);
        for(a2=-4;a2<4;a2++){
          float g1=a2*0.24f,g2=g1+0.24f;
          linha(x+(int)(dir*cosf(g1)*raio),y+(int)(sinf(g1)*raio),
                x+(int)(dir*cosf(g2)*raio),y+(int)(sinf(g2)*raio),3); } }
      cor(255,220,130,255); ret(x-10,y-5,20,10);
    } else if(F[proj[i].dono].ch==2){
      /* Janela de erro do Nuscas (verde, igual Mobile/3DS) */
      cor(8,32,20,255); ret(x-24,y-18,48,36);
      cor(74,222,128,255); moldura(x-24,y-18,48,36,2);
      cor(22,101,52,255); ret(x-24,y-18,48,9);
      cor(220,38,38,255); ret(x-19,y-15,5,5);
      cor(250,204,21,255); ret(x-11,y-15,5,5);
      cor(134,239,172,255);
      ret(x-18,y-4,26,3); ret(x-13,y+3,32,3); ret(x-18,y+10,20,3);
      cor(220,38,38,255); ret(x+2,y+6,20,12);
    } else if(F[proj[i].dono].ch==3){
      /* Nota do beat do Piu (amarela, haste e bandeira azuis) */
      cor(56,189,248,90); ret(x-24,y-24,48,48);
      cor(250,204,21,255); ret(x-13,y-4,22,15);
      cor(56,189,248,255);
      linha(x+dir*8,y+2,x+dir*8,y-24,3);
      linha(x+dir*8,y-24,x+dir*22,y-17,3);
      linha(x+dir*22,y-17,x+dir*8,y-11,3);
    } else {
      /* Raio cibernetico do Mushi (zigue-zague ciano/branco) */
      cor(34,211,238,80); ret(x-26,y-22,52,44);
      cor(37,99,235,255);
      linha(x-dir*26,y+9,x-dir*8,y-4,5);
      linha(x-dir*8,y-4,x+dir*2,y+6,5);
      linha(x+dir*2,y+6,x+dir*15,y-12,5);
      linha(x+dir*15,y-12,x+dir*28,y-1,5);
      cor(255,255,255,255);
      linha(x-dir*26,y+9,x-dir*8,y-4,2);
      linha(x-dir*8,y-4,x+dir*2,y+6,2);
      linha(x+dir*2,y+6,x+dir*15,y-12,2);
      linha(x+dir*15,y-12,x+dir*28,y-1,2);
    }
  }
}
/* Triangulo preenchido por varredura (lasca do impacto). */
static void triangulo(float x1,float y1,float x2,float y2,float x3,float y3){
  float miny=y1, maxy=y1; int y;
  if(y2<miny)miny=y2;
  if(y3<miny)miny=y3;
  if(y2>maxy)maxy=y2;
  if(y3>maxy)maxy=y3;
  for(y=(int)miny;y<=(int)maxy;y++){
    float xs[3]; int n=0,i;
    float vx[3]={x1,x2,x3}, vy[3]={y1,y2,y3};
    for(i=0;i<3;i++){ int j=(i+1)%3;
      if((vy[i]<=y&&vy[j]>y)||(vy[j]<=y&&vy[i]>y))
        xs[n++]=vx[i]+(y-vy[i])*(vx[j]-vx[i])/(vy[j]-vy[i]); }
    if(n>=2){ float a=xs[0],b=xs[1];
      if(a>b){ float t=a;a=b;b=t; }
      ret((int)a,y,(int)(b-a)+1,1); }
  }
}
static void desenhaParticulas(void){
  /* cor por tipo de golpe: soco, chute, especial, bloqueio, branco, poeira */
  static const int PCOR[6][3]={{255,214,80},{255,138,44},{205,130,255},
    {110,220,255},{255,255,255},{155,135,145}};
  int i; SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
  for(i=0;i<MAXPART;i++){ Particula*q=&part[i]; const int*c; int a;
    float u;
    if(!q->ativo) continue;
    c=PCOR[q->cor%6];
    u=q->vida>0?(float)q->t/q->vida:1;
    a=(int)(255*(1-u));
    if(q->tipo==FX_NUCLEO){
      /* losango alongado na direcao do golpe: nasce, estica e some.
         Camada colorida por fora, branca por dentro. Nada de circulo. */
      float comp=q->tam*(0.55f+0.75f*(u<0.35f?u/0.35f:1.0f))*(1-u*0.55f);
      float alt=comp*0.30f*(1-u*0.6f)+2;
      int d=q->dir;
      cor(c[0],c[1],c[2],a);
      triangulo(q->x-d*comp*0.35f,q->y, q->x+d*comp*0.18f,q->y-alt,
                q->x+d*comp,q->y);
      triangulo(q->x-d*comp*0.35f,q->y, q->x+d*comp*0.18f,q->y+alt,
                q->x+d*comp,q->y);
      cor(255,255,255,a);
      triangulo(q->x-d*comp*0.18f,q->y, q->x+d*comp*0.16f,q->y-alt*0.52f,
                q->x+d*comp*0.72f,q->y);
      triangulo(q->x-d*comp*0.18f,q->y, q->x+d*comp*0.16f,q->y+alt*0.52f,
                q->x+d*comp*0.72f,q->y);
    } else if(q->tipo==FX_ANEL){
      /* anel de choque fino expandindo e afinando */
      float r=q->tam+u*46.0f; int k,seg=28;
      cor(c[0],c[1],c[2],(int)(a*0.75f));
      for(k=0;k<seg;k++){
        float a1=k*6.28318f/seg, a2=(k+1)*6.28318f/seg;
        linha((int)(q->x+cosf(a1)*r),(int)(q->y+sinf(a1)*r*0.82f),
              (int)(q->x+cosf(a2)*r),(int)(q->y+sinf(a2)*r*0.82f),
              u<0.4f?3:2);
      }
    } else if(q->tipo==FX_LASCA){
      /* lasca triangular apontando pro rumo do voo, girando com ele */
      float vx=q->vx,vy=q->vy,vm=sqrtf(vx*vx+vy*vy);
      float ux=vm>0.01f?vx/vm:q->dir, uy=vm>0.01f?vy/vm:0;
      float comp=q->tam*(1.5f-u*0.7f), larg=q->tam*0.34f;
      cor(c[0],c[1],c[2],a);
      triangulo(q->x+ux*comp,q->y+uy*comp,
                q->x-uy*larg-ux*comp*0.4f,q->y+ux*larg-uy*comp*0.4f,
                q->x+uy*larg-ux*comp*0.4f,q->y-ux*larg-uy*comp*0.4f);
      if(q->tam>=9){ cor(255,255,255,(int)(a*0.8f));
        linha((int)q->x,(int)q->y,
              (int)(q->x+ux*comp*0.7f),(int)(q->y+uy*comp*0.7f),2); }
    } else if(q->tipo==FX_SPEED){
      /* speedline curta atravessando o contato */
      cor(255,255,255,(int)(a*0.85f));
      linha((int)q->x,(int)q->y,(int)(q->x-q->dir*q->tam),(int)q->y,2);
      cor(c[0],c[1],c[2],(int)(a*0.6f));
      linha((int)q->x,(int)q->y+3,(int)(q->x-q->dir*q->tam*0.7f),
            (int)q->y+3,2);
    } else if(q->tipo==FX_POEIRA){
      cor(c[0],c[1],c[2],a/2);
      ret((int)q->x-q->tam/2,(int)q->y-q->tam/2,q->tam,q->tam*2/3);
    } else { /* fagulha da magia */
      cor(c[0],c[1],c[2],a);
      linha((int)q->x,(int)q->y,(int)(q->x-q->vx*3.0f),
            (int)(q->y-q->vy*3.0f),2);
      ret((int)q->x-1,(int)q->y-1,3,3);
    }
  }
}
/* Linhas de velocidade curtas das bordas (dash, golpe pesado, K.O.):
   discretas, em coordenadas de tela, HUD firme por cima. */
static void desenhaSpeedlines(void){
  int i; if(speedT<=0) return;
  SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
  for(i=0;i<10;i++){ unsigned h=hashInt((unsigned)i*43u+
      (unsigned)(cenaFrame/2)*7u);
    int y=80+(int)(h%300), comp=30+(int)((h>>7)%46);
    int a=clampi(speedT*9,0,95);
    if(i%3==0) cor(216,180,254,a); else cor(255,255,255,a);
    if(speedDir>=0) linha(0,y,comp,y,2);
    else linha(LW-comp,y,LW,y,2);
  }
}
static void barra(int x,int y,int w,int h,float u,int r,int g,int b,int espelho){
  cor(10,6,20,255); ret(x-2,y-2,w+4,h+4);
  cor(60,20,30,255); ret(x,y,w,h);
  { int fw=(int)(w*clampf(u,0,1));
    cor(r,g,b,255); ret(espelho?x+w-fw:x,y,fw,h);
    cor(255,255,255,90); ret(espelho?x+w-fw:x,y,fw,3); }
  cor(250,204,21,255); moldura(x-2,y-2,w+4,h+4,2);
}
/* Barra de vida com fantasma: o trecho perdido fica claro e drena
   devagar (hpExibido), pra ler quanto o golpe tirou. Vida baixa
   pulsa vermelho; energia cheia brilha a moldura. */
static void barraVida(int x,int y,int w,int h,Fighter*f,int espelho){
  float u=clampf((float)f->hp/f->maxhp,0,1);
  float ug=clampf(f->hpExibido/f->maxhp,0,1);
  int r=u>0.5f?60:(u>0.25f?249:220), g=u>0.5f?220:(u>0.25f?180:38);
  int fw=(int)(w*u), gw=(int)(w*ug);
  cor(10,6,20,255); ret(x-2,y-2,w+4,h+4);
  cor(60,20,30,255); ret(x,y,w,h);
  if(gw>fw){ cor(255,240,200,255);
    ret(espelho?x+w-gw:x,y,gw,h); }
  cor(r,g,60,255); ret(espelho?x+w-fw:x,y,fw,h);
  cor(255,255,255,90); ret(espelho?x+w-fw:x,y,fw,3);
  if(u<=0.25f&&u>0&&(cenaFrame%28)<14){
    cor(255,60,60,110); ret(x,y,w,h); }
  cor(250,204,21,255); moldura(x-2,y-2,w+4,h+4,2);
}
static void desenhaHUD(void){
  int p;
  for(p=0;p<2;p++){ Fighter*f=&F[p]; int x=p?356:24;
    barraVida(x,20,260,18,f,p);
    textoSombra(p?x+260-textoLarg(f->shadow?"ASSOMBRADO":CHAR_NAME[f->ch],2):x,
                44,2,f->shadow?"ASSOMBRADO":CHAR_NAME[f->ch],255,255,255);
    barra(x,448,220,12,f->energy/100.0f,168,85,247,p);
    if(f->energy>=100&&(cenaFrame%20)<12){
      cor(255,255,255,200); moldura(x-3,445,226,18,2); }
    textoSombra(p?x+40:x,432,1,"ENERGIA",216,180,254);
    { int w; for(w=0;w<f->wins&&w<3;w++){ cor(250,204,21,255);
        ret(p?x+240-w*18:x+w*18,64,12,12); } }
    if(modo==MODO_EQUIPE){
      /* time: quadrado cheio = ainda luta, apagado = ja caiu;
         o da vez ganha moldura branca. E o proximo nomeado. */
      int t;
      for(t=0;t<3;t++){ int qx=p?x+252-t*20:x+t*20;
        int vivo=t>=equipeIdx[p];
        cor(vivo?168:40,vivo?85:30,vivo?247:60,255);
        ret(qx,82,14,14);
        if(t==equipeIdx[p]){ cor(255,255,255,255);
          moldura(qx-2,80,18,18,2); } }
      if(equipeIdx[p]<2){ char buf[48];
        snprintf(buf,sizeof buf,"PROX: %s",
                 CHAR_NAME[equipeChar[p][equipeIdx[p]+1]]);
        textoSombra(p?x+260-textoLarg(buf,1):x,102,1,buf,200,180,230); }
      else textoSombra(p?x+260-textoLarg("ULTIMO!",1):x,102,1,
                       "ULTIMO!",249,150,80);
    }
    if(f->combo>=2&&f->comboT>0){
      char buf[32]; snprintf(buf,sizeof buf,"%d HITS!",f->combo);
      /* estoura de tamanho no acerto e assenta */
      textoCSombra(p?500:140,148,f->comboT>42?4:3,buf,250,204,21);
    }
  }
  if(modo!=MODO_TREINO){
    char buf[16]; snprintf(buf,sizeof buf,"%d",(timerF+59)/60);
    cor(10,6,20,255); ret(296,14,48,40);
    cor(250,204,21,255); moldura(296,14,48,40,2);
    textoCSombra(320,20,4,buf,255,255,255);
  } else textoCSombra(320,20,2,"TREINO",216,180,254);
  if(modo==MODO_ARCADE){
    char buf[48]; snprintf(buf,sizeof buf,"ETAPA %d DE %d",
                           arcadeEtapa+1,arcadeTotal);
    textoCSombra(320,66,1,buf,200,180,230);
  }
}

/* ---------- telas / fluxo ---------- */
enum { TELA_MENU,TELA_SELECAO,TELA_LUTA,TELA_CREDITOS };
static int tela=TELA_MENU, menuSel, pausa, venceuArcade;
static int selChar[2]={0,5}, selSkin[2]={0,0}, selPasso;
static const char* MENU_ITENS[6]={"ARCADE","VS CPU","VS 2 JOGADORES",
                                  "EQUIPE 3V3","TREINO","CREDITOS"};
static void comecaPartida(void){
  F[0].wins=0; F[1].wins=0; F[0].energy=30; F[1].energy=30;
  iniciaRound(); tela=TELA_LUTA; pausa=0;
}
static void comecaArcade(void){
  int i,j=0;
  for(i=0;i<NCHAR;i++) if(i!=selChar[0]) arcadeOrdem[j++]=i;
  for(i=j-1;i>0;i--){ int k=rnd(i+1),tmp=arcadeOrdem[i];
    arcadeOrdem[i]=arcadeOrdem[k]; arcadeOrdem[k]=tmp; }
  arcadeEtapa=0; arcadeTotal=j+1; /* + chefao */
  iniciaLutador(&F[0],selChar[0],selSkin[0],WORLD_W/2-150,1,0,1,1);
  iniciaLutador(&F[1],arcadeOrdem[0],rnd(NSKIN),WORLD_W/2+150,-1,0,1,1);
  comecaPartida();
}
static void proximaEtapaArcade(void){
  arcadeEtapa++;
  if(arcadeEtapa>=arcadeTotal){ venceuArcade=1; tela=TELA_CREDITOS; return; }
  if(arcadeEtapa==arcadeTotal-1) /* chefao: sombra do proprio lutador */
    iniciaLutador(&F[1],selChar[0],selSkin[0],WORLD_W/2+150,-1,1,1.35f,1.25f);
  else
    iniciaLutador(&F[1],arcadeOrdem[arcadeEtapa],rnd(NSKIN),WORLD_W/2+150,-1,0,1,1);
  comecaPartida();
}
/* Equipe 3v3: monta os dois times e comeca. Com novosTimes=0 e a
   revanche com os mesmos times (A na tela de fim). */
static void comecaEquipe(int novosTimes){
  if(novosTimes){ int ordem[NCHAR],i;
    for(i=0;i<NCHAR;i++) ordem[i]=i;
    for(i=NCHAR-1;i>0;i--){ int k=rnd(i+1),tmp=ordem[i];
      ordem[i]=ordem[k]; ordem[k]=tmp; }
    for(i=0;i<3;i++){ equipeChar[1][i]=ordem[i];
      equipeSkin[1][i]=rnd(NSKIN); } }
  equipeIdx[0]=0; equipeIdx[1]=0;
  iniciaLutador(&F[0],equipeChar[0][0],equipeSkin[0][0],
                WORLD_W/2-150,1,0,1,1);
  iniciaLutador(&F[1],equipeChar[1][0],equipeSkin[1][0],
                WORLD_W/2+150,-1,0,1,1);
  comecaPartida();
  anuncia("EQUIPE 3V3!",80);
}
static void confirmaSelecao(void){
  if(modo==MODO_EQUIPE){
    if(equipeJaEscolhido(selChar[0],selPasso)){ somBloqueio(); return; }
    equipeChar[0][selPasso]=selChar[0];
    equipeSkin[0][selPasso]=selSkin[0];
    somConfirma();
    if(selPasso<2){ selPasso++;
      /* cursor ja pula pra quem ainda nao esta no time */
      while(equipeJaEscolhido(selChar[0],selPasso))
        selChar[0]=(selChar[0]+1)%NCHAR;
      selSkin[0]=0; return; }
    comecaEquipe(1); return;
  }
  if(selPasso==0&&modo!=MODO_ARCADE){ selPasso=1; somMenu(); return; }
  somConfirma();
  if(modo==MODO_ARCADE){ comecaArcade(); return; }
  iniciaLutador(&F[0],selChar[0],selSkin[0],WORLD_W/2-150,1,0,1,1);
  iniciaLutador(&F[1],selChar[1],selSkin[1],WORLD_W/2+150,-1,0,1,1);
  comecaPartida();
}
static void desenhaMenu(void){
  int i;
  desenhaFundo(0,CAM_MAX/2.0f);
  if(texLogo){ int w=430,h=logoH*w/(logoW?logoW:1);
    SDL_Rect d={320-w/2,18,w,h}; SDL_RenderCopy(ren,texLogo,NULL,&d); }
  else textoCSombra(320,40,5,"AQUELA GALERA",250,204,21);
  for(i=0;i<6;i++){ int y=222+i*37, sel=(i==menuSel);
    cor(sel?88:24,sel?28:12,sel?140:44,235); ret(190,y,260,31);
    cor(sel?250:120,sel?204:90,sel?21:180,255); moldura(190,y,260,31,sel?3:2);
    textoCSombra(320,y+7,2,MENU_ITENS[i],255,255,255);
    if(sel){ cor(250,204,21,255); ret(168,y+9,12,12); ret(460,y+9,12,12); }
  }
  cor(4,2,10,205); ret(84,452,472,21); /* faixa do rodape sobre o brasao */
  { char buf[96];
    snprintf(buf,sizeof buf,
      "A CONFIRMA  Y MUSICA %s  SELECT+START SAI  V" VERSAO,
      musicaLigada?"LIGADA":"DESLIGADA");
    textoCSombra(320,458,1,buf,200,180,230); }
}
static void desenhaSelecao(void){
  int i,p=modo==MODO_EQUIPE?0:selPasso;
  static const char* ORDINAL[3]={"1O","2O","3O"};
  desenhaFundo(1,CAM_MAX/2.0f);
  if(modo==MODO_EQUIPE){ char buf[64];
    snprintf(buf,sizeof buf,"EQUIPE: ESCOLHA O %s DE 3",ORDINAL[selPasso]);
    textoCSombra(320,22,3,buf,250,204,21);
  } else
    textoCSombra(320,22,3,modo==MODO_VS2P?(p?"JOGADOR 2: ESCOLHA":"JOGADOR 1: ESCOLHA"):
                 p?"ESCOLHA O OPONENTE":"ESCOLHA SEU LUTADOR",250,204,21);
  for(i=0;i<NCHAR;i++){ int x=28+i*102, sel=(i==selChar[p]);
    int jaNoTime=modo==MODO_EQUIPE&&equipeJaEscolhido(i,selPasso);
    cor(sel?70:22,sel?26:12,sel?110:40,240); ret(x,84,94,190);
    cor(sel?250:110,sel?204:80,sel?21:170,255); moldura(x,84,94,190,sel?4:2);
    { Fighter tmp; memset(&tmp,0,sizeof tmp);
      tmp.ch=i; tmp.skin=(i==selChar[p]?selSkin[p]:0);
      tmp.x=x+47; tmp.facing=1;
      /* desenha dentro da caixa reaproveitando o chao local */
      { int w=0,h=0; SDL_Texture*t=spriteTex(i,tmp.skin,POSE_IDLE,&w,&h);
        if(t&&h>0){ int dh=alturaPose(i,POSE_IDLE,168),dw=larguraPersonagem(i,w*dh/h);
          SDL_Rect d={x+47-dw*POSE_ANC[POSE_IDLE]/100,274-dh,dw,dh};
          SDL_RenderCopy(ren,t,NULL,&d); } }
    }
    textoCSombra(x+47,282,1,CHAR_NAME[i],255,255,255);
    if(jaNoTime){ /* ja entrou no time: escurece e marca a posicao */
      int pos; for(pos=0;pos<selPasso;pos++)
        if(equipeChar[0][pos]==i) break;
      cor(4,2,10,150); ret(x,84,94,190);
      cor(250,204,21,255); ret(x+8,92,20,20);
      { char buf[4]; snprintf(buf,sizeof buf,"%d",pos+1);
        textoCSombra(x+18,96,2,buf,20,12,30); }
      textoCSombra(x+47,250,1,"NO TIME",250,204,21);
    }
  }
  { char buf[64];
    snprintf(buf,sizeof buf,"%s - SKIN %d DE %d",CHAR_FULL[selChar[p]],
             selSkin[p]+1,NSKIN);
    textoCSombra(320,318,2,buf,216,180,254); }
  textoCSombra(320,352,2,"L / R TROCA A SKIN",255,255,255);
  textoCSombra(320,388,2,"A CONFIRMA   B VOLTA",200,180,230);
  if(modo==MODO_ARCADE)
    textoCSombra(320,424,1,"ESCADA: TODOS OS AMIGOS E O ASSOMBRADO NO FIM",
                 249,150,80);
  if(modo==MODO_EQUIPE){
    char buf[96]; int t;
    snprintf(buf,sizeof buf,"SEU TIME:");
    for(t=0;t<3;t++){
      char parte[32];
      snprintf(parte,sizeof parte," %s",t<selPasso?
               CHAR_NAME[equipeChar[0][t]]:"???");
      strcat(buf,parte);
      if(t<2) strcat(buf," +");
    }
    textoCSombra(320,424,1,buf,249,150,80);
  }
}
static void desenhaCreditos(void){
  desenhaFundo(1,CAM_MAX/2.0f);
  if(venceuArcade){
    textoCSombra(320,60,4,"VOCE VENCEU!",250,204,21);
    textoCSombra(320,120,2,"O ASSOMBRADO CAIU E A GALERA",255,255,255);
    textoCSombra(320,150,2,"VOLTOU A TOCAR NA USINA DO METAL.",255,255,255);
  } else textoCSombra(320,60,4,"CREDITOS",250,204,21);
  textoCSombra(320,210,2,"AQUELA GALERA THE FIGHTING GAME",216,180,254);
  textoCSombra(320,252,2,"BY DARKNESSMETAL7",250,204,21);
  textoCSombra(320,292,1,"LUTADORES: DARKNESS, BATUTA, NUSCAS,",255,255,255);
  textoCSombra(320,312,1,"PIU, MUSHI E ALEX - A TURMA DE VERDADE",255,255,255);
  textoCSombra(320,344,1,"PORT R36S/R36H - SDL2 - PORTMASTER",200,180,230);
  textoCSombra(320,368,1,"MUSICA METAL ORIGINAL SINTETIZADA NO CODIGO",
               200,180,230);
  textoCSombra(320,424,2,"A OU B VOLTA AO MENU",255,255,255);
}
static void desenhaLuta(void){
  /* tremor de verdade: a cena inteira (fundo, lutadores, faiscas)
     treme junto; HUD fica firme pra ler a vida */
  int amp=shakeT>0?shakeAmp*(shakeT>10?10:shakeT)/10:0;
  int sx=amp?(rnd(amp*2+1)-amp):0;
  int sy=amp?(rnd(amp+1)-amp/2):0;
  cenaDX=sx; cenaDY=sy;
  desenhaFundo(0,camX);
  cenaDX=sx-(int)camX; cenaDY=sy;
  desenhaLutador(&F[1],216);
  desenhaLutador(&F[0],216);
  desenhaProjeteis();
  desenhaParticulas();
  desenhaCaixas();
  cenaDX=0; cenaDY=0;
  desenhaSpeedlines();
  if(flashTela>0){ /* clarao do golpe pesado / K.O. */
    static const int FC[3][3]={{255,230,160},{255,190,130},{215,170,255}};
    const int*c=FC[flashTelaTipo%3];
    SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
    cor(c[0],c[1],c[2],clampi(flashTela,0,175)); ret(0,0,LW,LH);
  }
  desenhaHUD();
  if(anuncioT>0)
    textoCSombra(320+sx,190,anuncio[0]=='K'?6:4,anuncio,250,204,21);
  if(pausa){
    cor(4,2,10,170); ret(0,0,LW,LH);
    textoCSombra(320,180,4,"PAUSA",250,204,21);
    textoCSombra(320,240,2,"START CONTINUA",255,255,255);
    textoCSombra(320,272,2,"SELECT VOLTA AO MENU",255,255,255);
    textoCSombra(320,320,1,"A SOCO  B CHUTE  X ESPECIAL  Y PROVOCAR",216,180,254);
    textoCSombra(320,342,1,"SEGURE TRAS PARA BLOQUEAR",216,180,254);
    textoCSombra(320,364,1,"2X FRENTE CORRE  2X TRAS ESQUIVA",216,180,254);
    textoCSombra(320,392,1,"SELECT+START SAI DO JOGO",249,150,80);
  }
  if(fase==FASE_FIM){
    cor(4,2,10,150); ret(0,120,LW,190);
    if(vencedor<0) /* empate de equipe: os dois times cairam juntos */
      textoCSombra(320,150,3,"EMPATE! OS DOIS TIMES CAIRAM",250,204,21);
    else { char buf[80];
      if(modo==MODO_EQUIPE)
        snprintf(buf,sizeof buf,vencedor==0?
                 "SEU TIME VENCEU!":"O TIME DA CPU VENCEU!");
      else
        snprintf(buf,sizeof buf,"%s VENCEU!",
          F[vencedor].shadow?"ASSOMBRADO":CHAR_FULL[F[vencedor].ch]);
      textoCSombra(320,150,3,buf,250,204,21); }
    if(modo==MODO_ARCADE&&vencedor==0)
      textoCSombra(320,210,2,arcadeEtapa>=arcadeTotal-1?
                   "A APERTA: FINAL":"A APERTA: PROXIMA LUTA",255,255,255);
    else textoCSombra(320,210,2,"A APERTA: REVANCHE",255,255,255);
    textoCSombra(320,244,2,"B APERTA: MENU",200,180,230);
  }
}

/* Letterbox: maior retangulo 640x480 que cabe na tela, centrado,
   sem esticar (720x720 -> 720x540 com faixas de 90 em cima/embaixo).
   Quem aplica e o SDL_RenderSetLogicalSize; esta conta e o espelho
   testavel dela e vale pra qualquer tela/modelo. */
static void calculaLetterbox(int tw,int th,int*x,int*y,int*w,int*h){
  if(tw*LH<=th*LW){ *w=tw; *h=tw*LH/LW; }
  else { *h=th; *w=th*LW/LH; }
  *x=(tw-*w)/2; *y=(th-*h)/2;
}
static void achaBase(const char*argv0){
  const char*cands[4]; char buf[512]; int i;
  const char*env=getenv("AQUELA_GALERA_DATA");
  snprintf(buf,sizeof buf,"%s",argv0?argv0:".");
  { char*slash=strrchr(buf,'/'); if(slash)*slash=0; else snprintf(buf,sizeof buf,"."); }
  cands[0]=env; cands[1]="."; cands[2]="gamedata"; cands[3]=buf;
  for(i=0;i<4;i++){ char path[768]; FILE*f;
    if(!cands[i]||!cands[i][0]) continue;
    snprintf(path,sizeof path,"%s/sprites/guigo/skin1/idle.png",cands[i]);
    f=fopen(path,"rb");
    if(f){ fclose(f); snprintf(baseDir,sizeof baseDir,"%s",cands[i]); return; }
    snprintf(path,sizeof path,"%s/gamedata/sprites/guigo/skin1/idle.png",cands[i]);
    f=fopen(path,"rb");
    if(f){ fclose(f); snprintf(baseDir,sizeof baseDir,"%s/gamedata",cands[i]);
           return; }
  }
}
/* ---------- teste headless (simulacao, sem janela) ---------- */
static int testeHeadless(void){
  Input in[2]; int i,erros=0,hpAntes;
  rngState=42; modo=MODO_VSCPU;
  iniciaLutador(&F[0],0,0,300,1,0,1,1);
  iniciaLutador(&F[1],5,0,370,-1,0,1,1);
  F[0].wins=0;F[1].wins=0; iniciaRound();
  for(i=0;i<200&&fase==FASE_INTRO;i++){ memset(in,0,sizeof in);
    frameCount++; atualizaLuta(in); }
  if(fase!=FASE_LUTA){ printf("FALHA: nao entrou na luta\n"); erros++; }
  /* soco de perto tira vida (P2 manual parado) */
  modo=MODO_VS2P;
  F[0].x=300; F[1].x=368; hpAntes=F[1].hp;
  memset(in,0,sizeof in); in[0].punch=1; in[0].ppunch=1;
  for(i=0;i<30;i++){ frameCount++; atualizaLuta(in);
    memset(in,0,sizeof in); }
  printf("soco: vida do oponente %d -> %d\n",hpAntes,F[1].hp);
  if(F[1].hp>=hpAntes){ printf("FALHA: soco nao tirou vida\n"); erros++; }
  /* bloqueio segurando tras reduz o dano */
  { int hp1,hp2; F[0].act=ACT_NONE;F[1].act=ACT_NONE;
    F[0].x=300;F[1].x=368;F[1].hp=F[1].maxhp; hp1=F[1].hp;
    memset(in,0,sizeof in); in[0].punch=1;in[0].ppunch=1; in[1].r=1;
    for(i=0;i<30;i++){ frameCount++; atualizaLuta(in);
      memset(in,0,sizeof in); in[1].r=1; }
    hp2=F[1].hp; printf("bloqueio: dano sofrido %d (soco cheio ~46)\n",hp1-hp2);
    if(hp1-hp2>=30){ printf("FALHA: bloqueio nao reduziu\n"); erros++; }
    modo=MODO_VSCPU;
  }
  /* especial com energia solta projetil e acerta de longe */
  F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].x=200;F[1].x=430;
  F[0].energy=80;F[1].hp=F[1].maxhp; hpAntes=F[1].hp;
  memset(in,0,sizeof in); in[0].special=1;in[0].pspecial=1;
  for(i=0;i<90;i++){ frameCount++; atualizaLuta(in); memset(in,0,sizeof in); }
  printf("especial: vida %d -> %d, energia %d\n",hpAntes,F[1].hp,F[0].energy);
  if(F[1].hp>=hpAntes){ printf("FALHA: especial nao acertou\n"); erros++; }
  /* IA anda/ataca sozinha por 600 frames sem travar */
  { float x0=F[1].x; int hp0=F[0].hp;
    for(i=0;i<600;i++){ memset(in,0,sizeof in); frameCount++;
      atualizaLuta(in); if(fase!=FASE_LUTA) break; }
    printf("IA 600 frames: x %.0f->%.0f, vida P1 %d->%d, fase %d\n",
           x0,F[1].x,hp0,F[0].hp,fase);
  }
  /* camera so frente/tras: segue o meio dos dois e ninguem sai da tela */
  modo=MODO_VS2P; fase=FASE_LUTA; timerF=3600; hitstop=0;
  F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
  F[0].x=600;F[1].x=780;camX=CAM_MAX/2.0f;
  for(i=0;i<50;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
  printf("camera direita: camX %.0f (max %d), tela P1 %.0f P2 %.0f\n",
         camX,CAM_MAX,F[0].x-camX,F[1].x-camX);
  if(camX<300||camX>CAM_MAX||F[0].x-camX<42||F[1].x-camX>LW-42){
    printf("FALHA: camera nao seguiu pra direita\n"); erros++; }
  F[0].x=180;F[1].x=360;camX=CAM_MAX/2.0f;
  for(i=0;i<50;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
  printf("camera esquerda: camX %.0f, tela P1 %.0f P2 %.0f\n",
         camX,F[0].x-camX,F[1].x-camX);
  if(camX>80||F[0].x-camX<42||F[1].x-camX>LW-42){
    printf("FALHA: camera nao seguiu pra esquerda\n"); erros++; }
  /* andar sem deslize: fase do ciclo x passada = deslocamento real */
  { float x0,desloc,esperado; int poses[3]={0,0,0};
    F[0].x=300;F[1].x=900;F[0].vx=0;F[0].running=0;F[0].animFase=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;camX=CAM_MAX/2.0f;x0=F[0].x;
    for(i=0;i<60;i++){ memset(in,0,sizeof in); in[0].r=1; frameCount++;
      atualizaLuta(in);
      { int ps=poseAtual(&F[0]); if(ps>=POSE_ANDAR&&ps<=POSE_ANDAR3)
          poses[ps-POSE_ANDAR]=1; } }
    desloc=F[0].x-x0; esperado=F[0].animFase*PASSADA_ANDAR;
    printf("andar: deslocou %.1fpx, ciclo %.2f voltas (esperado %.1fpx), "
           "poses %d%d%d\n",desloc,F[0].animFase,esperado,
           poses[0],poses[1],poses[2]);
    if(fabsf(desloc-esperado)>1.5f||desloc<120||!poses[0]||!poses[1]||!poses[2]){
      printf("FALHA: ciclo de andar deslizando ou incompleto\n"); erros++; }
  }
  /* correr: passada maior, mais rapido, mesmo sincronismo */
  { float x0,desloc,esperado; int poses[3]={0,0,0};
    F[0].x=250;F[1].x=920;F[0].vx=0;F[0].running=1;F[0].animFase=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;camX=CAM_MAX/2.0f;x0=F[0].x;
    for(i=0;i<45;i++){ memset(in,0,sizeof in); in[0].r=1; frameCount++;
      atualizaLuta(in);
      { int ps=poseAtual(&F[0]); if(ps>=POSE_CORRER&&ps<=POSE_CORRER3)
          poses[ps-POSE_CORRER]=1; } }
    desloc=F[0].x-x0; esperado=F[0].animFase*PASSADA_CORRER;
    printf("correr: deslocou %.1fpx em 45f (vx %.1f), ciclo %.2f voltas "
           "(esperado %.1fpx), poses %d%d%d, poeira %d\n",desloc,F[0].vx,
           F[0].animFase,esperado,poses[0],poses[1],poses[2],
           contaParticulas());
    if(fabsf(desloc-esperado)>1.5f||F[0].vx<5.5f||
       !poses[0]||!poses[1]||!poses[2]){
      printf("FALHA: ciclo de correr deslizando ou incompleto\n"); erros++; }
    F[0].running=0;
  }
  /* andar pra tras: ciclo roda ao contrario, sem deslize */
  { float x0,desloc,esperado;
    F[0].x=600;F[1].x=860;F[0].vx=0;F[0].running=0;F[0].animFase=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;camX=CAM_MAX/2.0f;x0=F[0].x;
    for(i=0;i<40;i++){ memset(in,0,sizeof in); in[0].l=1; frameCount++;
      atualizaLuta(in); }
    desloc=F[0].x-x0; esperado=F[0].animFase*PASSADA_ANDAR;
    printf("tras: deslocou %.1fpx, ciclo %.2f voltas (esperado %.1fpx)\n",
           desloc,F[0].animFase,esperado);
    if(F[0].animFase>=-0.5f||fabsf(desloc-esperado)>1.5f){
      printf("FALHA: ciclo pra tras nao inverteu/deslizou\n"); erros++; }
  }
  /* impacto: faisca no contato, flash, tremor, plateia e hitstop
     congelando o corpo enquanto a faisca anima */
  { int hp0; float xCongelado;
    F[0].x=430;F[1].x=498;F[0].vx=F[1].vx=0;F[0].running=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[1].hp=F[1].maxhp;hp0=F[1].hp;
    camX=CAM_MAX/2.0f; memset(part,0,sizeof part);
    memset(in,0,sizeof in); in[0].punch=1; in[0].ppunch=1;
    for(i=0;i<30&&F[1].hp==hp0;i++){ frameCount++; atualizaLuta(in);
      memset(in,0,sizeof in); }
    printf("impacto: hitstop %d, faiscas %d, flash %d, tremor %d, "
           "plateia %d\n",hitstop,contaParticulas(),F[1].flashT,shakeT,
           plateiaAnim);
    if(F[1].hp==hp0||hitstop<=0||contaParticulas()<8||F[1].flashT<=0||
       shakeT<=0||plateiaAnim<=0){
      printf("FALHA: impacto sem faisca/flash/hitstop\n"); erros++; }
    xCongelado=F[1].x;
    for(i=0;i<2;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
    if(F[1].x!=xCongelado){
      printf("FALHA: corpo mexeu durante o hitstop\n"); erros++; }
    for(i=0;i<40;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
  }

  /* ===== caixas, impacto so no contato, buffer/cancel, fluidez ===== */
  modo=MODO_VS2P; fase=FASE_LUTA; timerF=3600; hitstop=0;
  /* whiff: soco no vazio NAO gera faisca nem dano */
  { int hp0,maxFx=0;
    F[0].x=300;F[1].x=560;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].bufT=F[1].bufT=0;
    F[1].hp=F[1].maxhp;hp0=F[1].hp;camX=CAM_MAX/2.0f;
    memset(part,0,sizeof part);
    memset(in,0,sizeof in); in[0].punch=1;in[0].ppunch=1;
    for(i=0;i<28;i++){ frameCount++; atualizaLuta(in);
      memset(in,0,sizeof in);
      if(contaFX(FX_NUCLEO)+contaFX(FX_LASCA)+contaFX(FX_ANEL)>maxFx)
        maxFx=contaFX(FX_NUCLEO)+contaFX(FX_LASCA)+contaFX(FX_ANEL); }
    printf("whiff: dano %d, particulas de impacto %d\n",hp0-F[1].hp,maxFx);
    if(F[1].hp!=hp0||maxFx!=0){
      printf("FALHA: whiff gerou impacto/dano\n"); erros++; }
  }
  /* hitbox so nos frames ativos e alinhada ao membro; hurtbox do corpo */
  { Caixa hb,hu,pu; Golpe g=golpeDe(ACT_PUNCH,0);
    F[0].x=400;F[0].y=0;F[0].facing=1;F[0].act=ACT_PUNCH;F[0].crouchAtk=0;
    F[0].actT=g.startup-1; hb=hitbox(&F[0]);
    if(hb.ativa){ printf("FALHA: hitbox ativa antes da hora\n"); erros++; }
    F[0].actT=g.startup; hb=hitbox(&F[0]); hu=hurtbox(&F[0]); pu=pushbox(&F[0]);
    printf("caixas soco: hitbox x %.0f..%.0f y %.0f..%.0f, hurtbox %.0fx%.0f,"
           " pushbox %.0fx%.0f\n",hb.x,hb.x+hb.w,hb.y,hb.y+hb.h,
           hu.w,hu.h,pu.w,pu.h);
    if(!hb.ativa||hb.x+hb.w<478||hb.x+hb.w>496||hb.y<FLOOR_Y-180||
       hb.y+hb.h>FLOOR_Y-100||pu.w>=hu.w){
      printf("FALHA: hitbox desalinhada do punho/corpo\n"); erros++; }
    F[0].actT=g.startup+g.active; hb=hitbox(&F[0]);
    if(hb.ativa){ printf("FALHA: hitbox ativa depois da hora\n"); erros++; }
    F[0].act=ACT_NONE; F[0].crouch=1; hu=hurtbox(&F[0]);
    printf("hurtbox agachado: topo %.0f (chao %d)\n",hu.y,FLOOR_Y);
    if(hu.y<FLOOR_Y-140){ printf("FALHA: hurtbox agachado alta\n"); erros++; }
    F[0].crouch=0;
  }
  /* contato: impacto nasce no centro da sobreposicao hitbox x hurtbox */
  { int hp0; float nx=-1,ny=-1; Caixa hu;
    F[0].x=430;F[1].x=500;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].bufT=F[1].bufT=0;
    F[0].facing=1;F[1].facing=-1;F[1].hp=F[1].maxhp;hp0=F[1].hp;
    camX=CAM_MAX/2.0f; memset(part,0,sizeof part); hitstop=0;
    memset(in,0,sizeof in); in[0].punch=1;in[0].ppunch=1;
    for(i=0;i<20&&F[1].hp==hp0;i++){ frameCount++; atualizaLuta(in);
      memset(in,0,sizeof in); }
    { int k; for(k=0;k<MAXPART;k++)
        if(part[k].ativo&&part[k].tipo==FX_NUCLEO){ nx=part[k].x;ny=part[k].y; } }
    hu=hurtbox(&F[1]);
    printf("contato: nucleo em (%.0f,%.0f), hurtbox x %.0f..%.0f y %.0f..%.0f,"
           " lascas %d anel %d speed %d\n",nx,ny,hu.x,hu.x+hu.w,hu.y,hu.y+hu.h,
           contaFX(FX_LASCA),contaFX(FX_ANEL),contaFX(FX_SPEED));
    if(F[1].hp==hp0||nx<hu.x||nx>hu.x+hu.w||ny<hu.y||ny>hu.y+hu.h||
       contaFX(FX_LASCA)<8||contaFX(FX_ANEL)!=1||contaFX(FX_SPEED)<4){
      printf("FALHA: impacto fora do contato ou incompleto\n"); erros++; }
    /* hitstop congela lutadores, efeitos e plateia (cenaFrame) */
    { float x0=F[0].x,x1=F[1].x,px=nx; int cf=cenaFrame,pl=plateiaAnim;
      for(i=0;i<3;i++){ memset(in,0,sizeof in); frameCount++;
        atualizaLuta(in); }
      { int k; for(k=0;k<MAXPART;k++)
          if(part[k].ativo&&part[k].tipo==FX_NUCLEO) nx=part[k].x; }
      printf("hitstop: cenaFrame %d->%d, x %.1f/%.1f, nucleo %.1f->%.1f,"
             " plateia %d->%d\n",cf,cenaFrame,F[0].x,F[1].x,px,nx,
             pl,plateiaAnim);
      if(cenaFrame!=cf||F[0].x!=x0||F[1].x!=x1||nx!=px||plateiaAnim!=pl){
        printf("FALHA: algo mexeu durante o hitstop\n"); erros++; }
    }
    for(i=0;i<50;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
    if(F[1].y!=0){ printf("FALHA: soco no chao levantou o defensor\n"); erros++; }
  }
  /* pushbox: andar contra o oponente nunca atravessa */
  { float minDist=9999; int cruzou=0;
    F[0].x=430;F[1].x=520;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].running=1;hitstop=0;
    camX=CAM_MAX/2.0f;
    for(i=0;i<90;i++){ memset(in,0,sizeof in); in[0].r=1; frameCount++;
      atualizaLuta(in);
      if(F[1].x-F[0].x<minDist)minDist=F[1].x-F[0].x;
      if(F[0].x>=F[1].x)cruzou=1; }
    printf("pushbox: distancia minima %.1f, cruzou %d\n",minDist,cruzou);
    if(cruzou||minDist<42){ printf("FALHA: atravessou o oponente\n"); erros++; }
    F[0].running=0;
  }
  /* cancel SO no acerto: soco que conecta + chute no buffer cancela */
  { int hp0,framesAteChute=-1;
    F[0].x=430;F[1].x=500;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].bufT=F[1].bufT=0;
    F[1].hp=F[1].maxhp;hp0=F[1].hp;hitstop=0;camX=CAM_MAX/2.0f;
    memset(in,0,sizeof in); in[0].punch=1;in[0].ppunch=1;
    for(i=0;i<20&&F[1].hp==hp0;i++){ frameCount++; atualizaLuta(in);
      memset(in,0,sizeof in); }
    /* aperta chute durante o hitstop: fica no buffer */
    memset(in,0,sizeof in); in[0].kick=1;in[0].pkick=1;
    frameCount++; atualizaLuta(in); memset(in,0,sizeof in);
    for(i=0;i<25;i++){ frameCount++; atualizaLuta(in);
      if(F[0].act==ACT_KICK){ framesAteChute=i; break; } }
    printf("cancel no acerto: chute saiu %d frames apos o buffer\n",
           framesAteChute);
    if(framesAteChute<0||framesAteChute>10){
      printf("FALHA: cancel no acerto nao funcionou\n"); erros++; }
    for(i=0;i<60;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
  }
  /* whiff nao cancela: chute apertado no meio do soco vazio nao sai */
  { int viuChute=0;
    F[0].x=300;F[1].x=600;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].bufT=F[1].bufT=0;hitstop=0;
    camX=CAM_MAX/2.0f;
    memset(in,0,sizeof in); in[0].punch=1;in[0].ppunch=1;
    frameCount++; atualizaLuta(in); memset(in,0,sizeof in);
    for(i=0;i<7;i++){ frameCount++; atualizaLuta(in); }
    memset(in,0,sizeof in); in[0].kick=1;in[0].pkick=1;
    frameCount++; atualizaLuta(in); memset(in,0,sizeof in);
    for(i=0;i<30;i++){ frameCount++; atualizaLuta(in);
      if(F[0].act==ACT_KICK) viuChute=1; }
    printf("whiff sem cancel: chute saiu? %d\n",viuChute);
    if(viuChute){ printf("FALHA: cancelou no vazio\n"); erros++; }
  }
  /* buffer: apertar no fim do hitstun guarda e executa ao liberar */
  { int saiu=-1;
    F[0].x=400;F[1].x=600;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_HIT;F[0].actT=9;F[0].stunT=13;F[1].act=ACT_NONE;
    F[0].bufT=0;hitstop=0;camX=CAM_MAX/2.0f;
    memset(in,0,sizeof in); in[0].punch=1;in[0].ppunch=1;
    frameCount++; atualizaLuta(in); memset(in,0,sizeof in);
    for(i=0;i<12;i++){ frameCount++; atualizaLuta(in);
      if(F[0].act==ACT_PUNCH){ saiu=i; break; } }
    printf("buffer no hitstun: soco saiu apos %d frames\n",saiu);
    if(saiu<0){ printf("FALHA: buffer nao executou\n"); erros++; }
    for(i=0;i<30;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
  }
  /* pulo curto x alto, e pouso com pes no chao */
  { float altoCurto=0,altoAlto=0; int modoPulo;
    for(modoPulo=0;modoPulo<2;modoPulo++){
      F[0].x=400;F[1].x=700;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;F[0].vy=0;
      F[0].act=ACT_NONE;F[1].act=ACT_NONE;hitstop=0;camX=CAM_MAX/2.0f;
      for(i=0;i<70;i++){ memset(in,0,sizeof in);
        in[0].u=(modoPulo==1||i<2); in[0].pu=(i==0);
        frameCount++; atualizaLuta(in);
        if(F[0].y<(modoPulo?altoAlto:altoCurto))
          *(modoPulo?&altoAlto:&altoCurto)=F[0].y; }
    }
    printf("pulo: curto %.0fpx, alto %.0fpx, pousou y=%.0f\n",
           -altoCurto,-altoAlto,F[0].y);
    if(-altoCurto<40||-altoAlto<-altoCurto+45||F[0].y!=0){
      printf("FALHA: pulo curto/alto errado\n"); erros++; }
  }
  /* rasteira derruba (pesado), soco comum nao levanta */
  { int hp0,derrubou=0;
    F[0].x=430;F[1].x=505;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].bufT=0;hitstop=0;
    F[1].hp=F[1].maxhp;hp0=F[1].hp;camX=CAM_MAX/2.0f;
    memset(in,0,sizeof in); in[0].d=1;in[0].kick=1;in[0].pkick=1;
    for(i=0;i<40;i++){ frameCount++; atualizaLuta(in);
      memset(in,0,sizeof in); in[0].d=1;
      if(F[1].act==ACT_DOWN) derrubou=1; }
    printf("rasteira: dano %d, derrubou %d\n",hp0-F[1].hp,derrubou);
    if(!derrubou){ printf("FALHA: rasteira nao derrubou\n"); erros++; }
    for(i=0;i<80;i++){ memset(in,0,sizeof in); frameCount++; atualizaLuta(in); }
  }
  /* magia passa por cima de quem agacha, acerta quem esta em pe */
  { int hp0;
    F[0].x=300;F[1].x=520;F[0].vx=F[1].vx=0;F[0].y=F[1].y=0;
    F[0].act=ACT_NONE;F[1].act=ACT_NONE;F[0].energy=80;hitstop=0;
    F[1].hp=F[1].maxhp;hp0=F[1].hp;camX=CAM_MAX/2.0f;
    memset(in,0,sizeof in); in[0].special=1;in[0].pspecial=1;in[1].d=1;
    for(i=0;i<80;i++){ frameCount++; atualizaLuta(in);
      memset(in,0,sizeof in); in[1].d=1; }
    printf("magia x agachado: dano %d\n",hp0-F[1].hp);
    if(F[1].hp!=hp0){ printf("FALHA: magia acertou agachado\n"); erros++; }
  }
  /* facing com trava: atacando nao espelha; livre vira */
  { F[0].x=400;F[1].x=300;F[0].facing=1;F[0].act=ACT_PUNCH;F[0].y=0;
    F[1].act=ACT_NONE;F[1].y=0; fase=FASE_LUTA; separaCorpos();
    if(F[0].facing!=1){ printf("FALHA: facing trocou atacando\n"); erros++; }
    F[0].act=ACT_NONE; separaCorpos();
    printf("facing: travado no golpe, livre virou pra %d\n",F[0].facing);
    if(F[0].facing!=-1){ printf("FALHA: facing livre nao virou\n"); erros++; }
  }
  /* escala por pose: agachado baixo, caido rente, Batuta = Mushi */
  printf("escala: idle %d agachar %d cair %d bloquear %d batuta %d mushi %d\n",
         alturaPose(0,POSE_IDLE,216),alturaPose(0,POSE_AGACH,216),
         alturaPose(0,POSE_CAIR,216),alturaPose(0,POSE_BLOQ,216),
         alturaPose(1,POSE_IDLE,216),alturaPose(4,POSE_IDLE,216));
  if(alturaPose(0,POSE_AGACH,216)>150||alturaPose(0,POSE_CAIR,216)>60||
     alturaPose(1,POSE_IDLE,216)!=alturaPose(4,POSE_IDLE,216)||
     larguraPersonagem(1,100)!=88||larguraPersonagem(4,100)!=100){
    printf("FALHA: escala por pose errada\n"); erros++; }
  /* letterbox em qualquer tela, sem esticar */
  { int x,y,w,h;
    calculaLetterbox(720,720,&x,&y,&w,&h);
    printf("letterbox 720x720: %dx%d em (%d,%d)\n",w,h,x,y);
    if(w!=720||h!=540||x!=0||y!=90){ printf("FALHA: letterbox 720\n"); erros++; }
    calculaLetterbox(640,480,&x,&y,&w,&h);
    if(w!=640||h!=480||x!=0||y!=0){ printf("FALHA: letterbox 640\n"); erros++; }
    calculaLetterbox(800,480,&x,&y,&w,&h);
    printf("letterbox 800x480: %dx%d em (%d,%d)\n",w,h,x,y);
    if(w!=640||h!=480||x!=80||y!=0){ printf("FALHA: letterbox 800\n"); erros++; }
    calculaLetterbox(480,800,&x,&y,&w,&h);
    if(w!=480||h!=360||x!=0||y!=220){ printf("FALHA: letterbox retrato\n"); erros++; }
  }
  /* K.O. encerra o round */
  modo=MODO_VS2P;
  F[1].hp=10; F[1].act=ACT_NONE; F[0].act=ACT_NONE;
  F[0].y=0; F[1].y=0; F[0].vx=0; F[1].vx=0; timerF=3600; hitstop=0;
  F[0].x=300;F[1].x=365;F[0].facing=1;F[1].facing=-1;
  F[0].bufT=F[1].bufT=0;F[0].crouch=F[1].crouch=0; fase=FASE_LUTA;
  memset(in,0,sizeof in); in[0].kick=1;in[0].pkick=1;
  for(i=0;i<200&&fase==FASE_LUTA;i++){ frameCount++; atualizaLuta(in);
    memset(in,0,sizeof in); }
  printf("KO: fase %d vencedor %d wins %d, camera lenta %d, clarao %d, "
         "linhas %d, hitstop %d\n",fase,vencedor,F[0].wins,koSlowT,
         flashTela,speedT,hitstop);
  if(vencedor!=0||F[0].wins<1){ printf("FALHA: KO nao registrou\n"); erros++; }
  if(koSlowT<=0||flashTela<=0||speedT<=0||hitstop<=0){
    printf("FALHA: KO sem camera lenta/clarao/linhas\n"); erros++; }
  /* K.O. duplo = empate, ninguem soma vitoria (1.2.1) */
  { int w0=F[0].wins,w1=F[1].wins;
    modo=MODO_VS2P; fase=FASE_LUTA; timerF=3600; hitstop=0;
    F[0].hp=0; F[1].hp=0; F[0].y=0; F[1].y=0;
    F[0].act=ACT_NONE; F[1].act=ACT_NONE;
    memset(in,0,sizeof in); atualizaLuta(in);
    printf("KO duplo: fase %d vencedor %d wins %d/%d\n",
           fase,vencedor,F[0].wins,F[1].wins);
    if(fase!=FASE_KO||vencedor!=-1||F[0].wins!=w0||F[1].wins!=w1){
      printf("FALHA: KO duplo nao empatou\n"); erros++; } }
  /* chefao sombra: mais vida e dano */
  iniciaLutador(&F[1],0,0,470,-1,1,1.35f,1.25f);
  printf("assombrado: vida %d (base %d) dano x%.2f\n",F[1].maxhp,CHAR_HP[0],
         F[1].dmgMul);
  if(F[1].maxhp<=CHAR_HP[0]){ printf("FALHA: chefao sem bonus\n"); erros++; }
  /* ===== 1.3.0: musica, equipe 3v3, saida, cache, HUD ===== */
  /* musica metal sintetizada: toca, nao clipa, e deterministica,
     o sequenciador anda e o menu e mais baixo que a luta */
  { static float buf[22050]; double soma=0,somaMenu=0; float pico=0;
    long somaInt=0,somaInt2=0; int passoDepois;
    musicaReinicia(); musicaGera(buf,22050,1); passoDepois=mus.passo;
    for(i=0;i<22050;i++){ soma+=(double)buf[i]*buf[i];
      if(fabsf(buf[i])>pico) pico=fabsf(buf[i]);
      somaInt+=(long)(buf[i]*10000.0f); }
    musicaReinicia(); musicaGera(buf,22050,1);
    for(i=0;i<22050;i++) somaInt2+=(long)(buf[i]*10000.0f);
    musicaReinicia(); musicaGera(buf,22050,0);
    for(i=0;i<22050;i++) somaMenu+=(double)buf[i]*buf[i];
    printf("musica luta: RMS %.3f pico %.3f passo %d, menu RMS %.3f\n",
           sqrt(soma/22050),pico,passoDepois,sqrt(somaMenu/22050));
    if(sqrt(soma/22050)<0.08||pico>1.0f||pico<0.3f||passoDepois<5||
       somaInt!=somaInt2||somaMenu>=soma){
      printf("FALHA: musica muda/clipando/nao deterministica\n"); erros++; }
    alternaMusica();
    if(musicaLigada){ printf("FALHA: Y nao desligou a musica\n"); erros++; }
    alternaMusica();
  }
  /* vozes de efeito misturam por cima e terminam */
  { static float buf[4096]; float pico=0;
    limpaVozes(); memset(buf,0,sizeof buf);
    somSoco(); misturaVozes(buf,2048);
    for(i=0;i<2048;i++) if(fabsf(buf[i])>pico) pico=fabsf(buf[i]);
    for(i=0;i<8;i++) misturaVozes(buf,4096);
    printf("voz de efeito: pico %.3f, ativa depois %d\n",pico,vozes[0].ativo);
    if(pico<0.02f||vozes[0].ativo){
      printf("FALHA: voz de efeito muda ou nao terminou\n"); erros++; }
    limpaVozes();
  }
  /* SELECT+START sai; so um dos dois, nao */
  { Input a,b; memset(&a,0,sizeof a); memset(&b,0,sizeof b);
    a.start=1; if(querSair(&a,&b)){ printf("FALHA: START sozinho saiu\n");
      erros++; }
    a.back=1; if(!querSair(&a,&b)){ printf("FALHA: SELECT+START nao sai\n");
      erros++; }
    memset(&a,0,sizeof a); b.start=1; b.back=1;
    printf("select+start: sai nos dois controles %d\n",querSair(&a,&b));
    if(!querSair(&a,&b)){ printf("FALHA: SELECT+START do P2 nao sai\n");
      erros++; }
  }
  /* selecao da equipe: nao repete lutador e monta os dois times */
  modo=MODO_EQUIPE; selPasso=0; selChar[0]=0; selSkin[0]=0;
  confirmaSelecao();
  if(selPasso!=1||equipeChar[0][0]!=0){
    printf("FALHA: 1o da equipe nao entrou\n"); erros++; }
  selChar[0]=0; confirmaSelecao(); /* repetir o Darkness: recusado */
  if(selPasso!=1){ printf("FALHA: equipe repetiu lutador\n"); erros++; }
  selChar[0]=1; selSkin[0]=2; confirmaSelecao();
  if(selPasso!=2||equipeChar[0][1]!=1||equipeSkin[0][1]!=2){
    printf("FALHA: 2o da equipe nao entrou\n"); erros++; }
  selChar[0]=4; selSkin[0]=0; confirmaSelecao();
  printf("equipe: time %d/%d/%d x CPU %d/%d/%d, tela %d\n",
         equipeChar[0][0],equipeChar[0][1],equipeChar[0][2],
         equipeChar[1][0],equipeChar[1][1],equipeChar[1][2],tela);
  if(tela!=TELA_LUTA||equipeIdx[0]!=0||equipeIdx[1]!=0||
     equipeChar[1][0]==equipeChar[1][1]||
     equipeChar[1][0]==equipeChar[1][2]||
     equipeChar[1][1]==equipeChar[1][2]||
     F[0].ch!=0||F[1].ch!=equipeChar[1][0]){
    printf("FALHA: equipe nao comecou direito\n"); erros++; }
  /* eliminacao: vencedor fica com vida + respiro, entra o proximo */
  equipeChar[0][0]=0;equipeChar[0][1]=1;equipeChar[0][2]=4;
  equipeChar[1][0]=5;equipeChar[1][1]=3;equipeChar[1][2]=2;
  equipeSkin[0][0]=equipeSkin[0][1]=equipeSkin[0][2]=0;
  equipeSkin[1][0]=equipeSkin[1][1]=equipeSkin[1][2]=0;
  equipeIdx[0]=0; equipeIdx[1]=0; modo=MODO_EQUIPE;
  iniciaLutador(&F[0],0,0,362,1,0,1,1);
  iniciaLutador(&F[1],5,0,662,-1,0,1,1);
  F[0].hp=400; vencedor=0; proximoRoundOuFim();
  printf("equipe troca: entra %s cheio %d, vencedor ficou %d de vida\n",
         CHAR_NAME[F[1].ch],F[1].hp,F[0].hp);
  if(equipeIdx[1]!=1||F[1].ch!=3||F[1].hp!=F[1].maxhp||
     F[0].hp!=400+F[0].maxhp*18/100||fase!=FASE_INTRO){
    printf("FALHA: troca da equipe errada\n"); erros++; }
  F[0].hp=990; vencedor=0; proximoRoundOuFim(); /* respiro com teto */
  if(F[0].hp!=F[0].maxhp||equipeIdx[1]!=2||F[1].ch!=2){
    printf("FALHA: respiro passou do teto ou troca errada\n"); erros++; }
  vencedor=0; proximoRoundOuFim(); /* caiu o ultimo da CPU */
  printf("equipe fim: fase %d vencedor %d\n",fase,vencedor);
  if(fase!=FASE_FIM||vencedor!=0){
    printf("FALHA: equipe nao terminou\n"); erros++; }
  /* K.O. duplo na equipe: os dois times andam; juntos no fim, empate */
  equipeIdx[0]=0; equipeIdx[1]=2; vencedor=-1; proximoRoundOuFim();
  if(fase!=FASE_FIM||vencedor!=0){
    printf("FALHA: KO duplo com time sobrando nao venceu\n"); erros++; }
  equipeIdx[0]=2; equipeIdx[1]=2; vencedor=-1; proximoRoundOuFim();
  printf("equipe empate: fase %d vencedor %d\n",fase,vencedor);
  if(fase!=FASE_FIM||vencedor!=-1){
    printf("FALHA: empate de equipe nao registrou\n"); erros++; }
  /* barra fantasma drena ate a vida real */
  F[0].hp=500; F[0].hpExibido=900;
  for(i=0;i<10;i++) atualizaFX();
  printf("fantasma: exibido %.0f (real %d)\n",F[0].hpExibido,F[0].hp);
  if(F[0].hpExibido<=500||F[0].hpExibido>=900){
    printf("FALHA: barra fantasma nao drenou\n"); erros++; }
  for(i=0;i<300;i++) atualizaFX();
  if(F[0].hpExibido!=500){
    printf("FALHA: barra fantasma nao assentou\n"); erros++; }
  /* cache de texturas: vitima e a menos usada recentemente */
  texCache[0][0][0]=(SDL_Texture*)1; texUso[0][0][0]=50;
  texCache[1][0][0]=(SDL_Texture*)2; texUso[1][0][0]=30;
  texCache[2][0][0]=(SDL_Texture*)3; texUso[2][0][0]=90;
  { int vc=-1,vs=-1,vp=-1; escolheVitimaTex(&vc,&vs,&vp);
    printf("cache LRU: vitima %d/%d/%d (teto %d)\n",vc,vs,vp,TEX_MAX);
    if(vc!=1||vs!=0||vp!=0){ printf("FALHA: LRU escolheu errado\n");
      erros++; } }
  texCache[0][0][0]=texCache[1][0][0]=texCache[2][0][0]=NULL;
  /* reflexo no chao e pulso da musica */
  F[0].y=0;
  if(reflexoY(&F[0])!=FLOOR_Y+3){ printf("FALHA: reflexo no chao\n");
    erros++; }
  F[0].y=-120;
  cenaFrame=0;
  printf("reflexo no pulo: topo %d, pulso no tempo %.2f\n",
         reflexoY(&F[0]),pulsoBatida());
  if(reflexoY(&F[0])!=FLOOR_Y+123||pulsoBatida()<0.99f){
    printf("FALHA: reflexo/pulso errado\n"); erros++; }
  F[0].y=0;
  printf(erros?"TESTE HEADLESS: %d FALHA(S)\n":"TESTE HEADLESS: OK\n",erros);
  return erros?1:0;
}
int main(int argc,char**argv){
  int janela=0,i;
  for(i=1;i<argc;i++){
    if(!strcmp(argv[i],"--teste-headless")) return testeHeadless();
    if(!strcmp(argv[i],"--janela")) janela=1;
  }
  achaBase(argv[0]);
  rngState=(unsigned)SDL_GetTicks()|1u;
  if(SDL_Init(SDL_INIT_VIDEO|SDL_INIT_AUDIO|SDL_INIT_GAMECONTROLLER|
              SDL_INIT_JOYSTICK)!=0){
    fprintf(stderr,"SDL_Init falhou: %s\n",SDL_GetError()); return 1; }
  win=SDL_CreateWindow("Aquela Galera The Fighting Game",
        SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,LW,LH,
        janela?SDL_WINDOW_SHOWN:SDL_WINDOW_FULLSCREEN_DESKTOP);
  if(!win){ fprintf(stderr,"janela falhou: %s\n",SDL_GetError()); return 1; }
  ren=SDL_CreateRenderer(win,-1,SDL_RENDERER_ACCELERATED|
                               SDL_RENDERER_PRESENTVSYNC);
  if(!ren) ren=SDL_CreateRenderer(win,-1,SDL_RENDERER_SOFTWARE);
  if(!ren){ fprintf(stderr,"renderer falhou: %s\n",SDL_GetError()); return 1; }
  SDL_RenderSetLogicalSize(ren,LW,LH); /* letterbox, sem esticar */
  SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
  musicaReinicia(); limpaVozes();
  { SDL_AudioSpec want; memset(&want,0,sizeof want);
    want.freq=22050; want.format=AUDIO_S16SYS; want.channels=1;
    want.samples=1024; want.callback=audioCallback;
    audioDev=SDL_OpenAudioDevice(NULL,0,&want,NULL,0);
    if(audioDev) SDL_PauseAudioDevice(audioDev,0); /* sem audio: segue mudo */
  }
  abreControles();
  { char path[768]; snprintf(path,sizeof path,"%s/logo.png",baseDir);
    texLogo=carregaPNG(path,&logoW,&logoH); }
  { Input prev[2]; int rodando=1; Uint32 ultimo=SDL_GetTicks();
    long accUs=0; /* acumulador do timestep fixo de 60Hz */
    memset(prev,0,sizeof prev);
    while(rodando){
      SDL_Event ev; Input in[2]; Uint32 agora; int passos;
      while(SDL_PollEvent(&ev)){
        if(ev.type==SDL_QUIT) rodando=0;
        if(ev.type==SDL_KEYDOWN&&ev.key.keysym.sym==SDLK_q&&tela==TELA_MENU)
          rodando=0;
        if(ev.type==SDL_CONTROLLERDEVICEADDED)
          controleConectou(ev.cdevice.which);
        else if(ev.type==SDL_CONTROLLERDEVICEREMOVED)
          controleSaiu(ev.cdevice.which);
        else if(ev.type==SDL_JOYDEVICEADDED&&
                !SDL_IsGameController(ev.jdevice.which))
          controleConectou(ev.jdevice.which);
        else if(ev.type==SDL_JOYDEVICEREMOVED)
          controleSaiu(ev.jdevice.which);
      }
      memset(in,0,sizeof in);
      leTeclado(0,&in[0]); lePad(0,&in[0]);
      leTeclado(1,&in[1]); lePad(1,&in[1]);
      calculaEdges(&in[0],&prev[0]); calculaEdges(&in[1],&prev[1]);
      prev[0]=in[0]; prev[1]=in[1];
      if(querSair(&in[0],&in[1])) rodando=0; /* SELECT+START: sai */
      /* intensidade da musica conforme a tela */
      musicaIntensidade = tela!=TELA_LUTA?0:
        (pausa?0:(F[1].shadow?2:1));
      agora=SDL_GetTicks();
      accUs+=(long)(agora-ultimo)*1000L; ultimo=agora;
      if(accUs>250000L) accUs=250000L; /* travou: nao acelera pra compensar */
      passos=0;
      /* simulacao sempre em passos fixos de 1/60s, em qualquer tela/
         refresh: a luta anda igual no R36S, no 720x720 e no desktop */
      while(accUs>=16667L&&passos<4){ accUs-=16667L; passos++; frameCount++;
        if(tela==TELA_MENU){
          if(in[0].pu){ menuSel=(menuSel+5)%6; somMenu(); }
          if(in[0].pd){ menuSel=(menuSel+1)%6; somMenu(); }
          if(in[0].ptaunt){ alternaMusica(); somMenu(); }
          if(in[0].pstart||in[0].ppunch){
            if(menuSel==5){ venceuArcade=0; tela=TELA_CREDITOS; }
            else { modo=menuSel; selPasso=0; tela=TELA_SELECAO; }
            somConfirma();
          }
          if(in[0].pback&&!in[0].start) rodando=0;
        } else if(tela==TELA_CREDITOS){
          if(in[0].pstart||in[0].pback||in[0].ppunch){
            tela=TELA_MENU; venceuArcade=0; }
        } else if(tela==TELA_SELECAO){
          Input*s=&in[modo==MODO_VS2P?selPasso:0];
          if(s->pl){ selChar[selPasso]=(selChar[selPasso]+NCHAR-1)%NCHAR;
                     somMenu(); }
          if(s->pr){ selChar[selPasso]=(selChar[selPasso]+1)%NCHAR; somMenu(); }
          if(s->plb){ selSkin[selPasso]=(selSkin[selPasso]+NSKIN-1)%NSKIN;
                      somMenu(); }
          if(s->prb){ selSkin[selPasso]=(selSkin[selPasso]+1)%NSKIN; somMenu(); }
          if(s->pstart||s->ppunch) confirmaSelecao();
          else if(s->pback){
            if(selPasso>0) selPasso--; else tela=TELA_MENU; }
        } else if(tela==TELA_LUTA){
          if(in[0].pstart&&fase==FASE_LUTA) pausa=!pausa;
          if(pausa){ if(in[0].pback){ pausa=0; tela=TELA_MENU; } }
          else if(fase==FASE_FIM){
            if(in[0].ppunch||in[0].pstart){
              if(modo==MODO_ARCADE&&vencedor==0) proximaEtapaArcade();
              else if(modo==MODO_EQUIPE) comecaEquipe(0); /* mesmos times */
              else comecaPartida(); /* revanche */
            } else if(in[0].pback||in[0].pkick) tela=TELA_MENU;
          } else {
            if(modo==MODO_TREINO&&in[0].ptaunt){ treinoHitbox=!treinoHitbox;
              in[0].ptaunt=0; in[0].taunt=0; }
            if(modo==MODO_TREINO&&in[0].pback) tela=TELA_MENU;
            atualizaLuta(in);
          }
        }
        /* edges (aperto) valem so no primeiro passo; o segurado
           continua valendo nos passos seguintes pros dois jogadores */
        in[0].pl=in[0].pr=in[0].pu=in[0].pd=in[0].ppunch=in[0].pkick=
        in[0].pspecial=in[0].ptaunt=in[0].pstart=in[0].pback=
        in[0].plb=in[0].prb=0;
        in[1].pl=in[1].pr=in[1].pu=in[1].pd=in[1].ppunch=in[1].pkick=
        in[1].pspecial=in[1].ptaunt=in[1].pstart=in[1].pback=
        in[1].plb=in[1].prb=0;
      }
      if(passos>=4) accUs=0;
      cor(4,2,10,255); SDL_RenderClear(ren);
      if(tela==TELA_MENU) desenhaMenu();
      else if(tela==TELA_SELECAO) desenhaSelecao();
      else if(tela==TELA_CREDITOS) desenhaCreditos();
      else desenhaLuta();
      SDL_RenderPresent(ren);
      SDL_Delay(5);
    }
  }
  if(audioDev) SDL_CloseAudioDevice(audioDev);
  SDL_DestroyRenderer(ren); SDL_DestroyWindow(win); SDL_Quit();
  return 0;
}
