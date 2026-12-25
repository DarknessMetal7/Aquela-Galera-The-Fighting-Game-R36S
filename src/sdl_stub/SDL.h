/* SDL2 minimo SO para compilar/testar no host sem headers SDL2.
   O build real (R36S/CI/desktop) usa o SDL2 de verdade do sistema.
   Cobre apenas a superficie de API usada por src/main.c.
   2026-12-22: constantes/scancodes/layout de SDL_Event corrigidos
   para a ABI real do SDL2, para este header tambem servir de
   declaracao ao linkar contra o libSDL2 real do host no caminho
   de captura real (make captura-real) quando nao ha libsdl2-dev.
   A implementacao continua sendo o SDL2 de verdade nesse caso;
   src/sdl_stub/sdl_stub.c e tools/sdl_raster.c seguem sendo
   apenas teste/espelho e recusam a captura real. */
#ifndef SDL_STUB_H
#define SDL_STUB_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef uint8_t Uint8; typedef uint16_t Uint16; typedef uint32_t Uint32;
typedef uint64_t Uint64;
typedef int32_t Sint32; typedef int16_t Sint16;
typedef struct SDL_Window SDL_Window;
typedef struct SDL_Renderer SDL_Renderer;
typedef struct SDL_Texture SDL_Texture;
typedef struct SDL_GameController SDL_GameController;
typedef struct SDL_Joystick SDL_Joystick;
typedef struct { int x, y, w, h; } SDL_Rect;
typedef struct { int x, y; } SDL_Point;
typedef enum { SDL_FALSE = 0, SDL_TRUE = 1 } SDL_bool;
#define SDL_INIT_VIDEO 0x20u
#define SDL_INIT_AUDIO 0x10u
#define SDL_INIT_GAMECONTROLLER 0x2000u
#define SDL_INIT_JOYSTICK 0x200u
#define SDL_WINDOW_FULLSCREEN_DESKTOP 0x1001u
#define SDL_WINDOW_SHOWN 0x4u
#define SDL_WINDOW_HIDDEN 0x8u
#define SDL_WINDOWPOS_CENTERED 0x2FFF0000
#define SDL_RENDERER_ACCELERATED 0x2u
#define SDL_RENDERER_PRESENTVSYNC 0x4u
#define SDL_RENDERER_SOFTWARE 0x1u
#define SDL_PIXELFORMAT_RGBA32 0x16762004u
#define SDL_TEXTUREACCESS_STATIC 0
#define SDL_TEXTUREACCESS_STREAMING 1
#define SDL_BLENDMODE_NONE 0
#define SDL_BLENDMODE_BLEND 1
#define SDL_BLENDMODE_ADD 2
#define SDL_FLIP_NONE 0
#define SDL_FLIP_HORIZONTAL 1
#define SDL_FLIP_VERTICAL 2
typedef int SDL_RendererFlip;
#define SDL_QUIT 0x100u
#define SDL_MOUSEBUTTONDOWN 0x401u /* valor real SDL2 */
#define SDL_FINGERDOWN 0x700u /* valor real SDL2 */
#define SDL_KEYDOWN 0x300u
#define SDL_KEYUP 0x301u
#define SDL_CONTROLLERBUTTONDOWN 0x651u
#define SDL_CONTROLLERBUTTONUP 0x652u
#define SDL_CONTROLLERDEVICEADDED 0x653u
#define SDL_CONTROLLERDEVICEREMOVED 0x654u
#define SDL_JOYBUTTONDOWN 0x603u
#define SDL_JOYBUTTONUP 0x604u
#define SDL_JOYHATMOTION 0x602u
#define SDL_JOYDEVICEADDED 0x605u
#define SDL_JOYDEVICEREMOVED 0x606u
#define SDLK_ESCAPE 27
#define SDLK_RETURN 13
#define SDLK_q 'q'
#define SDL_HAT_CENTERED 0
#define SDL_HAT_UP 1
#define SDL_HAT_RIGHT 2
#define SDL_HAT_DOWN 4
#define SDL_HAT_LEFT 8
/* valores reais do SDL2 (USB HID), nao compactados */
enum { SDL_SCANCODE_UNKNOWN=0,
  SDL_SCANCODE_A=4, SDL_SCANCODE_B=5, SDL_SCANCODE_C=6, SDL_SCANCODE_D=7,
  SDL_SCANCODE_E=8, SDL_SCANCODE_F=9, SDL_SCANCODE_G=10, SDL_SCANCODE_H=11,
  SDL_SCANCODE_N=17, SDL_SCANCODE_Q=20, SDL_SCANCODE_R=21, SDL_SCANCODE_S=22,
  SDL_SCANCODE_T=23, SDL_SCANCODE_V=25,
  SDL_SCANCODE_W=26, SDL_SCANCODE_X=27, SDL_SCANCODE_Y=28, SDL_SCANCODE_Z=29,
  SDL_SCANCODE_1=30, SDL_SCANCODE_2=31,
  SDL_SCANCODE_RETURN=40, SDL_SCANCODE_ESCAPE=41, SDL_SCANCODE_SPACE=44,
  SDL_SCANCODE_RIGHT=79, SDL_SCANCODE_LEFT=80,
  SDL_SCANCODE_DOWN=81, SDL_SCANCODE_UP=82,
  SDL_NUM_SCANCODES=512 };
enum { SDL_CONTROLLER_BUTTON_A=0, SDL_CONTROLLER_BUTTON_B, SDL_CONTROLLER_BUTTON_X,
  SDL_CONTROLLER_BUTTON_Y, SDL_CONTROLLER_BUTTON_BACK, SDL_CONTROLLER_BUTTON_GUIDE,
  SDL_CONTROLLER_BUTTON_START, SDL_CONTROLLER_BUTTON_LEFTSTICK,
  SDL_CONTROLLER_BUTTON_RIGHTSTICK, SDL_CONTROLLER_BUTTON_LEFTSHOULDER,
  SDL_CONTROLLER_BUTTON_RIGHTSHOULDER, SDL_CONTROLLER_BUTTON_DPAD_UP,
  SDL_CONTROLLER_BUTTON_DPAD_DOWN, SDL_CONTROLLER_BUTTON_DPAD_LEFT,
  SDL_CONTROLLER_BUTTON_DPAD_RIGHT, SDL_CONTROLLER_BUTTON_MAX };
enum { SDL_CONTROLLER_AXIS_LEFTX=0, SDL_CONTROLLER_AXIS_LEFTY,
  SDL_CONTROLLER_AXIS_RIGHTX, SDL_CONTROLLER_AXIS_RIGHTY,
  SDL_CONTROLLER_AXIS_TRIGGERLEFT, SDL_CONTROLLER_AXIS_TRIGGERRIGHT,
  SDL_CONTROLLER_AXIS_MAX };
/* layout real do SDL_Event (union de 56 bytes) */
typedef union {
  Uint32 type;
  struct { Uint32 type; Uint32 timestamp; Uint32 windowID;
    Uint8 state; Uint8 repeat; Uint8 padding2; Uint8 padding3;
    struct { int scancode; Sint32 sym; Uint16 mod; Uint32 unused; }
      keysym; } key;
  struct { Uint32 type; Uint32 timestamp; Sint32 which;
    Uint8 button; Uint8 state; Uint8 padding1; Uint8 padding2; } cbutton;
  struct { Uint32 type; Uint32 timestamp; Sint32 which;
    Uint8 button; Uint8 state; Uint8 padding1; Uint8 padding2; } jbutton;
  struct { Uint32 type; Uint32 timestamp; Sint32 which;
    Uint8 hat; Uint8 value; Uint8 padding1; Uint8 padding2; } jhat;
  struct { Uint32 type; Uint32 timestamp; Sint32 which; } cdevice;
  struct { Uint32 type; Uint32 timestamp; Sint32 which; } jdevice;
  Uint8 padding[56];
} SDL_Event;
typedef Sint32 SDL_JoystickID;
typedef struct SDL_AudioSpec {
  int freq; Uint16 format; Uint8 channels; Uint8 silence;
  Uint16 samples; Uint16 padding; Uint32 size;
  void (*callback)(void*, Uint8*, int); void* userdata;
} SDL_AudioSpec;
#define AUDIO_S16SYS 0x8010u
typedef Uint32 SDL_AudioDeviceID;
int SDL_Init(Uint32);
int SDL_InitSubSystem(Uint32);
Uint32 SDL_WasInit(Uint32);
void SDL_Quit(void);
const char* SDL_GetError(void);
SDL_Window* SDL_CreateWindow(const char*, int, int, int, int, Uint32);
void SDL_DestroyWindow(SDL_Window*);
SDL_Renderer* SDL_CreateRenderer(SDL_Window*, int, Uint32);
void SDL_DestroyRenderer(SDL_Renderer*);
int SDL_RenderSetLogicalSize(SDL_Renderer*, int, int);
int SDL_RenderSetClipRect(SDL_Renderer*, const SDL_Rect*);
int SDL_SetRenderDrawColor(SDL_Renderer*, Uint8, Uint8, Uint8, Uint8);
int SDL_SetRenderDrawBlendMode(SDL_Renderer*, int);
int SDL_RenderClear(SDL_Renderer*);
int SDL_RenderFillRect(SDL_Renderer*, const SDL_Rect*);
int SDL_RenderFillRects(SDL_Renderer*, const SDL_Rect*, int);
typedef struct { const char* name; Uint32 flags; Uint32 num_texture_formats;
  Uint32 texture_formats[16]; int max_texture_width;
  int max_texture_height; } SDL_RendererInfo;
int SDL_GetRendererInfo(SDL_Renderer*, SDL_RendererInfo*);
Uint64 SDL_GetPerformanceCounter(void);
Uint64 SDL_GetPerformanceFrequency(void);
SDL_bool SDL_SetHint(const char*, const char*);
#define SDL_HINT_RENDER_SCALE_QUALITY "SDL_RENDER_SCALE_QUALITY"
#define SDL_HINT_RENDER_BATCHING "SDL_RENDER_BATCHING"
int SDL_RenderDrawRect(SDL_Renderer*, const SDL_Rect*);
int SDL_RenderDrawLine(SDL_Renderer*, int, int, int, int);
int SDL_RenderCopy(SDL_Renderer*, SDL_Texture*, const SDL_Rect*, const SDL_Rect*);
int SDL_RenderCopyEx(SDL_Renderer*, SDL_Texture*, const SDL_Rect*, const SDL_Rect*,
                     double, const SDL_Point*, SDL_RendererFlip);
void SDL_RenderPresent(SDL_Renderer*);
/* captura real do framebuffer (so o SDL2 de verdade cumpre) */
int SDL_RenderReadPixels(SDL_Renderer*, const SDL_Rect*, Uint32,
                         void*, int);
const char* SDL_GetCurrentVideoDriver(void);
/* 2026-12-22 log persistente: aparelho/tela + tela de erro */
typedef struct { Uint32 format; int w; int h;
  int refresh_rate; void* driverdata; } SDL_DisplayMode;
int SDL_GetCurrentDisplayMode(int, SDL_DisplayMode*);
void SDL_GetWindowSize(SDL_Window*, int*, int*);
const char* SDL_GetCurrentAudioDriver(void);
const char* SDL_GetPlatform(void);
int SDL_GetSystemRAM(void);
int SDL_GetCPUCount(void);
#define SDL_MESSAGEBOX_ERROR 0x10u
int SDL_ShowSimpleMessageBox(Uint32, const char*,
                             const char*, SDL_Window*);
typedef struct { Uint8 major; Uint8 minor; Uint8 patch; } SDL_version;
void SDL_GetVersion(SDL_version*);
SDL_Texture* SDL_CreateTexture(SDL_Renderer*, Uint32, int, int, int);
int SDL_UpdateTexture(SDL_Texture*, const SDL_Rect*, const void*, int);
int SDL_SetTextureBlendMode(SDL_Texture*, int);
int SDL_SetTextureColorMod(SDL_Texture*, Uint8, Uint8, Uint8);
int SDL_SetTextureAlphaMod(SDL_Texture*, Uint8);
void SDL_DestroyTexture(SDL_Texture*);
int SDL_PollEvent(SDL_Event*);
const Uint8* SDL_GetKeyboardState(int*);
Uint32 SDL_GetTicks(void);
void SDL_Delay(Uint32);
int SDL_NumJoysticks(void);
SDL_bool SDL_IsGameController(int);
SDL_GameController* SDL_GameControllerOpen(int);
void SDL_GameControllerClose(SDL_GameController*);
Uint8 SDL_GameControllerGetButton(SDL_GameController*, int);
Sint16 SDL_GameControllerGetAxis(SDL_GameController*, int);
SDL_Joystick* SDL_JoystickOpen(int);
void SDL_JoystickClose(SDL_Joystick*);
Uint8 SDL_JoystickGetButton(SDL_Joystick*, int);
Sint16 SDL_JoystickGetAxis(SDL_Joystick*, int);
Uint8 SDL_JoystickGetHat(SDL_Joystick*, int);
int SDL_JoystickNumHats(SDL_Joystick*);
SDL_Joystick* SDL_GameControllerGetJoystick(SDL_GameController*);
SDL_JoystickID SDL_JoystickInstanceID(SDL_Joystick*);
SDL_AudioDeviceID SDL_OpenAudioDevice(const char*, int, const SDL_AudioSpec*,
                                      SDL_AudioSpec*, int);
int SDL_QueueAudio(SDL_AudioDeviceID, const void*, Uint32);
void SDL_PauseAudioDevice(SDL_AudioDeviceID, int);
void SDL_CloseAudioDevice(SDL_AudioDeviceID);
void SDL_LockAudioDevice(SDL_AudioDeviceID);
void SDL_UnlockAudioDevice(SDL_AudioDeviceID);
#ifdef __cplusplus
}
#endif
#endif
