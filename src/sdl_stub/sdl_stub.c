/* Implementacao vazia do stub SDL2 (host/teste headless). */
#include "SDL.h"
#include <stdlib.h>
#include <string.h>
static Uint8 keys[SDL_NUM_SCANCODES];
static Uint32 ticks;
static Uint32 inited; int SDL_Init(Uint32 f){inited|=f;return 0;} int SDL_InitSubSystem(Uint32 f){inited|=f;return 0;} Uint32 SDL_WasInit(Uint32 f){return f?(inited&f):inited;}
void SDL_Quit(void){}
const char* SDL_GetError(void){return "stub";}
SDL_Window* SDL_CreateWindow(const char*t,int x,int y,int w,int h,Uint32 f){
  (void)t;(void)x;(void)y;(void)w;(void)h;(void)f;return (SDL_Window*)calloc(1,8);}
void SDL_DestroyWindow(SDL_Window*w){free(w);}
SDL_Renderer* SDL_CreateRenderer(SDL_Window*w,int i,Uint32 f){
  (void)w;(void)i;(void)f;return (SDL_Renderer*)calloc(1,8);}
void SDL_DestroyRenderer(SDL_Renderer*r){free(r);}
int SDL_RenderSetLogicalSize(SDL_Renderer*r,int w,int h){(void)r;(void)w;(void)h;return 0;}
int SDL_SetRenderDrawColor(SDL_Renderer*r,Uint8 a,Uint8 b,Uint8 c,Uint8 d){
  (void)r;(void)a;(void)b;(void)c;(void)d;return 0;}
int SDL_SetRenderDrawBlendMode(SDL_Renderer*r,int m){(void)r;(void)m;return 0;}
int SDL_RenderClear(SDL_Renderer*r){(void)r;return 0;}
int SDL_RenderFillRect(SDL_Renderer*r,const SDL_Rect*q){(void)r;(void)q;return 0;}
int SDL_RenderDrawRect(SDL_Renderer*r,const SDL_Rect*q){(void)r;(void)q;return 0;}
int SDL_RenderDrawLine(SDL_Renderer*r,int a,int b,int c,int d){
  (void)r;(void)a;(void)b;(void)c;(void)d;return 0;}
int SDL_RenderCopy(SDL_Renderer*r,SDL_Texture*t,const SDL_Rect*a,const SDL_Rect*b){
  (void)r;(void)t;(void)a;(void)b;return 0;}
int SDL_RenderCopyEx(SDL_Renderer*r,SDL_Texture*t,const SDL_Rect*a,const SDL_Rect*b,
                     double ang,const SDL_Point*p,SDL_RendererFlip f){
  (void)r;(void)t;(void)a;(void)b;(void)ang;(void)p;(void)f;return 0;}
void SDL_RenderPresent(SDL_Renderer*r){(void)r;}
SDL_Texture* SDL_CreateTexture(SDL_Renderer*r,Uint32 f,int a,int w,int h){
  (void)r;(void)f;(void)a;(void)w;(void)h;return (SDL_Texture*)calloc(1,8);}
int SDL_UpdateTexture(SDL_Texture*t,const SDL_Rect*r,const void*p,int pitch){
  (void)t;(void)r;(void)p;(void)pitch;return 0;}
int SDL_SetTextureBlendMode(SDL_Texture*t,int m){(void)t;(void)m;return 0;}
int SDL_SetTextureColorMod(SDL_Texture*t,Uint8 a,Uint8 b,Uint8 c){
  (void)t;(void)a;(void)b;(void)c;return 0;}
int SDL_SetTextureAlphaMod(SDL_Texture*t,Uint8 a){(void)t;(void)a;return 0;}
void SDL_DestroyTexture(SDL_Texture*t){free(t);}
int SDL_PollEvent(SDL_Event*e){(void)e;return 0;}
const Uint8* SDL_GetKeyboardState(int*n){if(n)*n=SDL_NUM_SCANCODES;return keys;}
Uint32 SDL_GetTicks(void){return ticks+=16;}
void SDL_Delay(Uint32 ms){ticks+=ms;}
int SDL_NumJoysticks(void){return 0;}
SDL_bool SDL_IsGameController(int i){(void)i;return SDL_FALSE;}
SDL_GameController* SDL_GameControllerOpen(int i){(void)i;return NULL;}
void SDL_GameControllerClose(SDL_GameController*c){(void)c;}
Uint8 SDL_GameControllerGetButton(SDL_GameController*c,int b){(void)c;(void)b;return 0;}
Sint16 SDL_GameControllerGetAxis(SDL_GameController*c,int a){(void)c;(void)a;return 0;}
SDL_Joystick* SDL_JoystickOpen(int i){(void)i;return NULL;}
void SDL_JoystickClose(SDL_Joystick*j){(void)j;}
Uint8 SDL_JoystickGetButton(SDL_Joystick*j,int b){(void)j;(void)b;return 0;}
Sint16 SDL_JoystickGetAxis(SDL_Joystick*j,int a){(void)j;(void)a;return 0;}
Uint8 SDL_JoystickGetHat(SDL_Joystick*j,int h){(void)j;(void)h;return 0;}
int SDL_JoystickNumHats(SDL_Joystick*j){(void)j;return 0;}
SDL_AudioDeviceID SDL_OpenAudioDevice(const char*n,int c,const SDL_AudioSpec*w,
                                      SDL_AudioSpec*h,int ch){
  (void)n;(void)c;(void)w;(void)h;(void)ch;return 0;}
int SDL_QueueAudio(SDL_AudioDeviceID d,const void*p,Uint32 n){
  (void)d;(void)p;(void)n;return 0;}
void SDL_PauseAudioDevice(SDL_AudioDeviceID d,int p){(void)d;(void)p;}
void SDL_CloseAudioDevice(SDL_AudioDeviceID d){(void)d;}
void SDL_LockAudioDevice(SDL_AudioDeviceID d){(void)d;}
void SDL_UnlockAudioDevice(SDL_AudioDeviceID d){(void)d;}
SDL_Joystick* SDL_GameControllerGetJoystick(SDL_GameController*c){
  (void)c;return NULL;}
SDL_JoystickID SDL_JoystickInstanceID(SDL_Joystick*j){(void)j;return -1;}
