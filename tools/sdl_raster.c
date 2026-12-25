/* Rasterizador SDL2 por software SO para render-espelho headless do
   motor de verdade (tools/gerar_render_471_motor.py). NAO e captura
   de aparelho: implementa a superficie SDL usada por src/main.c num
   framebuffer 640x480 e despeja PPM a cada SDL_RenderPresent no
   diretorio da variavel ESPELHO_DIR. O jogo no R36S usa o SDL2 real. */
#define _POSIX_C_SOURCE 199309L
#include "SDL.h"
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <math.h>
#include <time.h>

#define FBW 640
#define FBH 480
static unsigned char fb[FBW*FBH*4];
static Uint8 drawR,drawG,drawB,drawA=255;
static int drawBlend=1;
static int frameN;
static Uint8 keys[SDL_NUM_SCANCODES];
static Uint32 ticks;

struct SDL_Texture{ int w,h,blend; Uint8 r,g,b,a; unsigned char*px; };
struct SDL_Window{ int dummy; };
struct SDL_Renderer{ int dummy; };

static void blendPx(int x,int y,int r,int g,int b,int a,int modo){
  unsigned char*p;
  if(x<0||y<0||x>=FBW||y>=FBH||a<=0) return;
  p=&fb[(y*FBW+x)*4];
  if(modo==2){ /* ADD */
    int nr=p[0]+r*a/255, ng=p[1]+g*a/255, nb=p[2]+b*a/255;
    p[0]=(unsigned char)(nr>255?255:nr);
    p[1]=(unsigned char)(ng>255?255:ng);
    p[2]=(unsigned char)(nb>255?255:nb);
  } else if(modo==1&&a<255){
    p[0]=(unsigned char)((r*a+p[0]*(255-a))/255);
    p[1]=(unsigned char)((g*a+p[1]*(255-a))/255);
    p[2]=(unsigned char)((b*a+p[2]*(255-a))/255);
  } else { p[0]=(unsigned char)r; p[1]=(unsigned char)g;
           p[2]=(unsigned char)b; }
  p[3]=255;
}

int SDL_Init(Uint32 f){(void)f;return 0;}
int SDL_InitSubSystem(Uint32 f){(void)f;return 0;}
Uint32 SDL_WasInit(Uint32 f){return f;}
void SDL_Quit(void){}
const char* SDL_GetError(void){return "raster";}
SDL_Window* SDL_CreateWindow(const char*t,int x,int y,int w,int h,Uint32 f){
  (void)t;(void)x;(void)y;(void)w;(void)h;(void)f;
  return (SDL_Window*)calloc(1,sizeof(SDL_Window));}
void SDL_DestroyWindow(SDL_Window*w){free(w);}
SDL_Renderer* SDL_CreateRenderer(SDL_Window*w,int i,Uint32 f){
  (void)w;(void)i;(void)f;
  return (SDL_Renderer*)calloc(1,sizeof(SDL_Renderer));}
void SDL_DestroyRenderer(SDL_Renderer*r){free(r);}
int SDL_RenderSetLogicalSize(SDL_Renderer*r,int w,int h){
  (void)r;(void)w;(void)h;return 0;}
int SDL_RenderSetClipRect(SDL_Renderer*r,const SDL_Rect*q){
  (void)r;(void)q;return 0;}
int SDL_SetRenderDrawColor(SDL_Renderer*r,Uint8 a,Uint8 b,Uint8 c,Uint8 d){
  (void)r;drawR=a;drawG=b;drawB=c;drawA=d;return 0;}
int SDL_SetRenderDrawBlendMode(SDL_Renderer*r,int m){
  (void)r;drawBlend=m;return 0;}
int SDL_RenderClear(SDL_Renderer*r){ int i;(void)r;
  for(i=0;i<FBW*FBH;i++) blendPx(i%FBW,i/FBW,drawR,drawG,drawB,255,0);
  return 0;}
int SDL_RenderFillRect(SDL_Renderer*r,const SDL_Rect*q){
  int x,y;(void)r; if(!q) return 0;
  for(y=q->y;y<q->y+q->h;y++) for(x=q->x;x<q->x+q->w;x++)
    blendPx(x,y,drawR,drawG,drawB,drawA,drawBlend);
  return 0;}
int SDL_RenderFillRects(SDL_Renderer*r,const SDL_Rect*q,int n){
  int i; for(i=0;i<n;i++) SDL_RenderFillRect(r,&q[i]); return 0;}
int SDL_RenderDrawRect(SDL_Renderer*r,const SDL_Rect*q){
  SDL_Rect t;(void)r; if(!q) return 0;
  t=*q;t.h=1;SDL_RenderFillRect(r,&t);
  t.y=q->y+q->h-1;SDL_RenderFillRect(r,&t);
  t=*q;t.w=1;SDL_RenderFillRect(r,&t);
  t.x=q->x+q->w-1;SDL_RenderFillRect(r,&t); return 0;}
int SDL_RenderDrawLine(SDL_Renderer*r,int x1,int y1,int x2,int y2){
  int dx=x2-x1,dy=y2-y1,passos=abs(dx)>abs(dy)?abs(dx):abs(dy),i;
  (void)r;
  if(passos==0){ blendPx(x1,y1,drawR,drawG,drawB,drawA,drawBlend);
    return 0; }
  for(i=0;i<=passos;i++)
    blendPx(x1+dx*i/passos,y1+dy*i/passos,
            drawR,drawG,drawB,drawA,drawBlend);
  return 0;}
int SDL_GetRendererInfo(SDL_Renderer*r,SDL_RendererInfo*info){
  (void)r;memset(info,0,sizeof*info);info->name="raster";
  info->flags=SDL_RENDERER_SOFTWARE;return 0;}
Uint64 SDL_GetPerformanceCounter(void){
  struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);
  return (Uint64)ts.tv_sec*1000000ULL+(Uint64)ts.tv_nsec/1000ULL;}
Uint64 SDL_GetPerformanceFrequency(void){return 1000000ULL;}
SDL_bool SDL_SetHint(const char*n,const char*v){
  (void)n;(void)v;return SDL_TRUE;}

SDL_Texture* SDL_CreateTexture(SDL_Renderer*r,Uint32 f,int acc,int w,int h){
  SDL_Texture*t;(void)r;(void)f;(void)acc;
  t=(SDL_Texture*)calloc(1,sizeof(SDL_Texture));
  if(!t) return NULL;
  t->w=w;t->h=h;t->blend=1;t->r=t->g=t->b=t->a=255;
  t->px=(unsigned char*)calloc((size_t)w*h,4);
  if(!t->px){free(t);return NULL;}
  return t;}
int SDL_UpdateTexture(SDL_Texture*t,const SDL_Rect*rect,const void*p,
                      int pitch){
  int y; if(!t||!p) return -1;
  if(!rect){ for(y=0;y<t->h;y++)
      memcpy(&t->px[y*t->w*4],(const unsigned char*)p+y*pitch,
             (size_t)t->w*4);
  } else { for(y=0;y<rect->h;y++)
      memcpy(&t->px[((rect->y+y)*t->w+rect->x)*4],
             (const unsigned char*)p+y*pitch,(size_t)rect->w*4); }
  return 0;}
int SDL_SetTextureBlendMode(SDL_Texture*t,int m){
  if(t) t->blend=m;
  return 0;}
int SDL_SetTextureColorMod(SDL_Texture*t,Uint8 r,Uint8 g,Uint8 b){
  if(t){t->r=r;t->g=g;t->b=b;}return 0;}
int SDL_SetTextureAlphaMod(SDL_Texture*t,Uint8 a){
  if(t) t->a=a;
  return 0;}
void SDL_DestroyTexture(SDL_Texture*t){
  if(t){free(t->px);free(t);}}

static void amostra(SDL_Texture*t,float u,float v,int*out){
  /* bilinear com clamp, imitando SDL_HINT_RENDER_SCALE_QUALITY=1 */
  float fx=u*(t->w-1),fy=v*(t->h-1);
  int x0=(int)floorf(fx),y0=(int)floorf(fy),c;
  float tx=fx-x0,ty=fy-y0;
  int x1=x0+1,y1=y0+1;
  if(x0<0){x0=0;tx=0;} if(y0<0){y0=0;ty=0;}
  if(x1>t->w-1) x1=t->w-1;
  if(y1>t->h-1) y1=t->h-1;
  if(x0>t->w-1) x0=t->w-1;
  if(y0>t->h-1) y0=t->h-1;
  for(c=0;c<4;c++){
    float a=t->px[(y0*t->w+x0)*4+c],b=t->px[(y0*t->w+x1)*4+c];
    float d=t->px[(y1*t->w+x0)*4+c],e=t->px[(y1*t->w+x1)*4+c];
    out[c]=(int)((a*(1-tx)+b*tx)*(1-ty)+(d*(1-tx)+e*tx)*ty+0.5f); }
}
int SDL_RenderCopyEx(SDL_Renderer*r,SDL_Texture*t,const SDL_Rect*src,
                     const SDL_Rect*dst,double ang,const SDL_Point*centro,
                     SDL_RendererFlip flip){
  SDL_Rect s,d; int x,y; double rad,cs,sn; int cx,cy;
  (void)r; if(!t||!dst) return -1;
  s=src?*src:(SDL_Rect){0,0,t->w,t->h}; d=*dst;
  if(d.w<=0||d.h<=0) return 0;
  rad=ang*3.141592653589793/180.0; cs=cos(rad); sn=sin(rad);
  cx=centro?d.x+centro->x:d.x+d.w/2;
  cy=centro?d.y+centro->y:d.y+d.h/2;
  /* caixa envolvente da rotacao */
  { int ex=(int)(fabs(d.w*cs)+fabs(d.h*sn))+2;
    int ey=(int)(fabs(d.w*sn)+fabs(d.h*cs))+2;
    for(y=cy-ey/2;y<cy+ey/2;y++) for(x=cx-ex/2;x<cx+ex/2;x++){
      double lx=(x-cx)*cs+(y-cy)*sn, ly=-(x-cx)*sn+(y-cy)*cs;
      float u=(float)((lx+d.w/2.0)/d.w), v=(float)((ly+d.h/2.0)/d.h);
      int px[4]; float su,sv;
      if(u<0||u>1||v<0||v>1) continue;
      if(flip&SDL_FLIP_HORIZONTAL) u=1-u;
      if(flip&SDL_FLIP_VERTICAL) v=1-v;
      su=(s.x+u*s.w)/(float)t->w; sv=(s.y+v*s.h)/(float)t->h;
      amostra(t,su,sv,px);
      blendPx(x,y,px[0]*t->r/255,px[1]*t->g/255,px[2]*t->b/255,
              px[3]*t->a/255,t->blend);
    } }
  return 0;}
int SDL_RenderCopy(SDL_Renderer*r,SDL_Texture*t,const SDL_Rect*a,
                   const SDL_Rect*b){
  return SDL_RenderCopyEx(r,t,a,b,0,NULL,SDL_FLIP_NONE);}
void SDL_RenderPresent(SDL_Renderer*r){
  const char*dir=getenv("ESPELHO_DIR"); char path[1024]; FILE*f; int i;
  (void)r;
  if(!dir) return;
  snprintf(path,sizeof path,"%s/frame_%04d.ppm",dir,frameN++);
  f=fopen(path,"wb"); if(!f) return;
  fprintf(f,"P6\n%d %d\n255\n",FBW,FBH);
  for(i=0;i<FBW*FBH;i++) fwrite(&fb[i*4],1,3,f);
  fclose(f);}

/* raster-espelho NAO captura: captura real exige o libSDL2 real */
int SDL_RenderReadPixels(SDL_Renderer*r,const SDL_Rect*q,Uint32 f,
                         void*p,int pitch){
  (void)r;(void)q;(void)f;(void)p;(void)pitch;return -1;}
const char* SDL_GetCurrentVideoDriver(void){return NULL;}
void SDL_GetVersion(SDL_version*v){
  if(v){v->major=0;v->minor=0;v->patch=0;}}
int SDL_PollEvent(SDL_Event*e){(void)e;return 0;}
const Uint8* SDL_GetKeyboardState(int*n){
  if(n) *n=SDL_NUM_SCANCODES;
  return keys;}
Uint32 SDL_GetTicks(void){return ticks+=16;}
void SDL_Delay(Uint32 ms){ticks+=ms;}
int SDL_NumJoysticks(void){return 0;}
SDL_bool SDL_IsGameController(int i){(void)i;return SDL_FALSE;}
SDL_GameController* SDL_GameControllerOpen(int i){(void)i;return NULL;}
void SDL_GameControllerClose(SDL_GameController*c){(void)c;}
Uint8 SDL_GameControllerGetButton(SDL_GameController*c,int b){
  (void)c;(void)b;return 0;}
Sint16 SDL_GameControllerGetAxis(SDL_GameController*c,int a){
  (void)c;(void)a;return 0;}
SDL_Joystick* SDL_JoystickOpen(int i){(void)i;return NULL;}
void SDL_JoystickClose(SDL_Joystick*j){(void)j;}
Uint8 SDL_JoystickGetButton(SDL_Joystick*j,int b){(void)j;(void)b;return 0;}
Sint16 SDL_JoystickGetAxis(SDL_Joystick*j,int a){(void)j;(void)a;return 0;}
Uint8 SDL_JoystickGetHat(SDL_Joystick*j,int h){(void)j;(void)h;return 0;}
int SDL_JoystickNumHats(SDL_Joystick*j){(void)j;return 0;}
SDL_Joystick* SDL_GameControllerGetJoystick(SDL_GameController*c){
  (void)c;return NULL;}
SDL_JoystickID SDL_JoystickInstanceID(SDL_Joystick*j){(void)j;return -1;}
SDL_AudioDeviceID SDL_OpenAudioDevice(const char*n,int c,
    const SDL_AudioSpec*w,SDL_AudioSpec*h,int ch){
  (void)n;(void)c;(void)w;(void)h;(void)ch;return 0;}
int SDL_QueueAudio(SDL_AudioDeviceID d,const void*p,Uint32 n){
  (void)d;(void)p;(void)n;return 0;}
void SDL_PauseAudioDevice(SDL_AudioDeviceID d,int p){(void)d;(void)p;}
void SDL_CloseAudioDevice(SDL_AudioDeviceID d){(void)d;}
void SDL_LockAudioDevice(SDL_AudioDeviceID d){(void)d;}
void SDL_UnlockAudioDevice(SDL_AudioDeviceID d){(void)d;}
