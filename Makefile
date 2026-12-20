# Aquela Galera - port R36S/R36H (SDL2)
# Host (desktop Linux com libsdl2-dev):   make
# Teste headless (sem SDL2 instalado):    make teste
# Balanceamento CPU x CPU + performance:  make simula (SEEDS=20)
# Idem com ASan/UBSan:                    make teste-asan
# aarch64 (R36S):                         make aarch64
#   precisa de gcc-aarch64-linux-gnu + SDL2 aarch64 (sdl2-config no PATH
#   ou SDL2_CONFIG=/caminho/sdl2-config). O CI faz isso sozinho.
CC ?= cc
CROSS_COMPILE ?=
SDL2_CONFIG ?= sdl2-config
CFLAGS ?= -O2
CFLAGS += -std=c99 -Wall -Wextra -Isrc
SRC = src/main.c src/lodepng.c

all: aquela-galera-host

aquela-galera-host: $(SRC) src/lodepng.h
	$(CC) $(CFLAGS) $(shell $(SDL2_CONFIG) --cflags) -o $@ $(SRC) \
		$(shell $(SDL2_CONFIG) --libs) -lm

# Compila com o stub SDL2 vendored e roda a simulacao de luta
teste:
	$(CC) $(CFLAGS) -Isrc/sdl_stub -o /tmp/aquela-galera-teste $(SRC) \
		src/sdl_stub/sdl_stub.c -lm
	/tmp/aquela-galera-teste --teste-headless

# 1.29.0 simulacao completa de balanceamento/performance
SEEDS ?= 20
simula:
	$(CC) $(CFLAGS) -Isrc/sdl_stub -o /tmp/aquela-galera-sim $(SRC) \
		src/sdl_stub/sdl_stub.c -lm
	/tmp/aquela-galera-sim --simula-balanceamento $(SEEDS)

teste-asan:
	$(CC) $(CFLAGS) -O1 -g -fsanitize=address,undefined \
		-fno-sanitize-recover=all -Isrc/sdl_stub \
		-o /tmp/aquela-galera-teste-asan $(SRC) src/sdl_stub/sdl_stub.c -lm
	/tmp/aquela-galera-teste-asan --teste-headless

aarch64: gamedata/aquela-galera

gamedata/aquela-galera: $(SRC) src/lodepng.h
	$(CROSS_COMPILE)gcc $(CFLAGS) $(shell $(SDL2_CONFIG) --cflags) \
		-o $@ $(SRC) $(shell $(SDL2_CONFIG) --libs) -lm
	file $@ || true

# Monta o zip no formato PortMaster (launcher + pasta do port)
zip: aarch64
	rm -rf dist && mkdir -p dist/aquela-galera
	cp "Aquela Galera.sh" port.json dist/
	cp -r gamedata README.md dist/aquela-galera/
	rm -f dist/aquela-galera/gamedata/log.txt dist/aquela-galera/gamedata/config.txt \
		dist/aquela-galera/gamedata/config.txt.tmp \
		dist/aquela-galera/gamedata/placar.txt dist/aquela-galera/gamedata/placar.txt.tmp \
		dist/aquela-galera/gamedata/replay.bin dist/aquela-galera/gamedata/replay.bin.tmp \
		dist/aquela-galera/gamedata/treino_gravacoes.bin \
		dist/aquela-galera/gamedata/treino_gravacoes.bin.tmp
	rm -rf dist/aquela-galera/gamedata/replays
	cd dist && zip -r ../aquela-galera-portmaster.zip \
		"Aquela Galera.sh" port.json aquela-galera
	ls -lh aquela-galera-portmaster.zip

clean:
	rm -f aquela-galera-host gamedata/aquela-galera
	rm -rf dist aquela-galera-portmaster.zip

.PHONY: all teste simula teste-asan aarch64 zip clean
