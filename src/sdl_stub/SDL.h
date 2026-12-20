/* SDL2 minimo (stub) SO para compilar/testar no host sem headers SDL2.
   O build real (R36S/CI/desktop) usa o SDL2 de verdade do sistema.
   Cobre apenas a superficie de API usada por src/main.c. */
#ifndef SDL_STUB_H
#define SDL_STUB_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
typedef uint8_t Uint8; typedef uint16_t Uint16; typedef uint32_t Uint32;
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
#define SDL_WINDOWPOS_CENTERED 0x2FFF0000
#define SDL_RENDERER_ACCELERATED 0x2u
#define SDL_RENDERER_PRESENTVSYNC 0x4u
#define SDL_RENDERER_SOFTWARE 0x1u
#define SDL_PIXELFORMAT_RGBA32 0x16762004u
#define SDL_TEXTUREACCESS_STREAMING 1
#define SDL_BLENDMODE_NONE 0
#define SDL_BLENDMODE_BLEND 1
#define SDL_BLENDMODE_ADD 2
#define SDL_FLIP_NONE 0
#define SDL_FLIP_HORIZONTAL 1
#define SDL_FLIP_VERTICAL 2
typedef int SDL_RendererFlip;
#define SDL_QUIT 0x100u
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
enum { SDL_SCANCODE_UNKNOWN=0, SDL_SCANCODE_A, SDL_SCANCODE_B, SDL_SCANCODE_C,
  SDL_SCANCODE_D, SDL_SCANCODE_E, SDL_SCANCODE_F, SDL_SCANCODE_G, SDL_SCANCODE_H, SDL_SCANCODE_N,
  SDL_SCANCODE_Q, SDL_SCANCODE_R, SDL_SCANCODE_S, SDL_SCANCODE_T, SDL_SCANCODE_V,
  SDL_SCANCODE_W, SDL_SCANCODE_X, SDL_SCANCODE_Y, SDL_SCANCODE_Z,
  SDL_SCANCODE_RETURN, SDL_SCANCODE_ESCAPE, SDL_SCANCODE_SPACE,
  SDL_SCANCODE_RIGHT, SDL_SCANCODE_LEFT, SDL_SCANCODE_DOWN, SDL_SCANCODE_UP,
  SDL_SCANCODE_1, SDL_SCANCODE_2, SDL_NUM_SCANCODES };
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
typedef struct {
  Uint32 type;
  struct { Uint32 type; struct { Sint32 sym; int scancode; } keysym; } key;
  struct { Uint32 type; Uint8 which; Uint8 button; Uint8 state; } cbutton;
  struct { Uint32 type; Sint32 which; Uint8 button; Uint8 state; } jbutton;
  struct { Uint32 type; Sint32 which; Uint8 hat; Uint8 value; } jhat;
  struct { Uint32 type; Sint32 which; } cdevice;
  struct { Uint32 type; Sint32 which; } jdevice;
} SDL_Event;
typedef Sint32 SDL_JoystickID;
typedef struct SDL_AudioSpec {
  int freq; Uint16 format; Uint8 channels; Uint8 silence;
  Uint16 samples; Uint16 padding; Uint32 size;
  void (*callback)(void*, Uint8*, int); void* userdata;
} SDL_AudioSpec;
#define AUDIO_S16SYS 0x8010u
typedef Uint32 SDL_AudioDeviceID;
int SDL_Init(Uint32); int SDL_InitSubSystem(Uint32); Uint32 SDL_WasInit(Uint32);
void SDL_Quit(void);
const char* SDL_GetError(void);
SDL_Window* SDL_CreateWindow(const char*, int, int, int, int, Uint32);
void SDL_DestroyWindow(SDL_Window*);
SDL_Renderer* SDL_CreateRenderer(SDL_Window*, int, Uint32);
void SDL_DestroyRenderer(SDL_Renderer*);
int SDL_RenderSetLogicalSize(SDL_Renderer*, int, int);
int SDL_SetRenderDrawColor(SDL_Renderer*, Uint8, Uint8, Uint8, Uint8);
int SDL_SetRenderDrawBlendMode(SDL_Renderer*, int);
int SDL_RenderClear(SDL_Renderer*);
int SDL_RenderFillRect(SDL_Renderer*, const SDL_Rect*);
int SDL_RenderDrawRect(SDL_Renderer*, const SDL_Rect*);
int SDL_RenderDrawLine(SDL_Renderer*, int, int, int, int);
int SDL_RenderCopy(SDL_Renderer*, SDL_Texture*, const SDL_Rect*, const SDL_Rect*);
int SDL_RenderCopyEx(SDL_Renderer*, SDL_Texture*, const SDL_Rect*, const SDL_Rect*,
                     double, const SDL_Point*, SDL_RendererFlip);
void SDL_RenderPresent(SDL_Renderer*);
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
