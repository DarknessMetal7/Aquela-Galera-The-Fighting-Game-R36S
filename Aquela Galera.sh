#!/bin/bash
# Aquela Galera - The Fighting Game - launcher PortMaster (R36S/R36H, ArkOS)
# Estrutura esperada na pasta ports:
#   Aquela Galera.sh
#   aquela-galera/gamedata/aquela-galera   (binario aarch64)
#   aquela-galera/gamedata/sprites/...     (2089 sprites, skin1: Darkness 186 + 173 x 11)
#   aquela-galera/gamedata/logo.png
#   (config.txt, placar.txt, replay.bin, treino_gravacoes.bin,
#    replays/, log.txt e aquela-galera.log sao criados na
#    gamedata ao jogar; aquela-galera.log e o log persistente
#    de abertura/erros/crash, com rotacao pra .log.1)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# PortMaster (se presente) define $directory e utilidades do sistema
if [ -f "/opt/system/Tools/PortMaster/control.txt" ]; then
  source "/opt/system/Tools/PortMaster/control.txt"
elif [ -f "$HOME/roms/ports/PortMaster/control.txt" ]; then
  source "$HOME/roms/ports/PortMaster/control.txt"
fi

GAMEDIR=""
for cand in \
  "$SCRIPT_DIR/aquela-galera/gamedata" \
  "$SCRIPT_DIR/gamedata" \
  "${directory:-}/ports/aquela-galera/gamedata" \
  "$HOME/roms/ports/aquela-galera/gamedata" \
  "/roms/ports/aquela-galera/gamedata" \
  "/roms2/ports/aquela-galera/gamedata"; do
  if [ -n "$cand" ] && [ -f "$cand/aquela-galera" ]; then
    GAMEDIR="$cand"
    break
  fi
done

if [ -z "$GAMEDIR" ]; then
  echo "Aquela Galera: binario nao encontrado (aquela-galera/gamedata/aquela-galera)" >&2
  exit 1
fi

cd "$GAMEDIR" || exit 1
chmod +x ./aquela-galera 2>/dev/null
export AQUELA_GALERA_DATA="$GAMEDIR"
# Deixa o SDL2 do ArkOS escolher video/audio (kmsdrm/fbdev/alsa/pulse).
# Se a tela ficar preta num firmware especifico, descomente uma linha:
# export SDL_VIDEODRIVER=kmsdrm
# export SDL_VIDEODRIVER=fbcon
./aquela-galera > log.txt 2>&1
