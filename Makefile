# Aquela Galera - port R36S/R36H (SDL2)
# Host (desktop Linux com libsdl2-dev):   make
# Teste headless (sem SDL2 instalado):    make teste
# Captura REAL do framebuffer (SDL2 de verdade, dummy+software):
#                                          make captura-real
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
SRC = src/main.c src/lodepng.c src/log_jogo.c

all: aquela-galera-host

# Intro aprovada + Piu reais via base64 em tools/: decodifica pra gamedata/
# Walk/run continuo (2027-01-01, trajetoria dos pes; antes sem
# tremida + melhorado 2026-12-31): overlay de 276 PNGs
# andar/correr (12 lutadores x 23 slots, ancora unica 50%, correr com
# 2 contatos/ciclo, spacing monotonico, contra-balanco) em zip b64;
# extrai por cima dos sprites dos zips partidos (make teste/aarch64
# rodam isto DEPOIS da extracao no CI, entao o overlay vence).
decodificar-assets:
	mkdir -p gamedata/narrador
	base64 -d tools/riff-intro-metal.wav.b64 > gamedata/riff-intro-metal.wav
	base64 -d tools/piu-pato.wav.b64 > gamedata/piu-pato.wav
	base64 -d tools/vozes.adpcm.b64 > gamedata/narrador/vozes.adpcm
	cat tools/walk-sem-tremida-sprites.zip.b64.part00 \
		tools/walk-sem-tremida-sprites.zip.b64.part01 \
		tools/walk-sem-tremida-sprites.zip.b64.part02 \
		tools/walk-sem-tremida-sprites.zip.b64.part03 \
		tools/walk-sem-tremida-sprites.zip.b64.part04 \
		tools/walk-sem-tremida-sprites.zip.b64.part05 \
		tools/walk-sem-tremida-sprites.zip.b64.part06 \
		tools/walk-sem-tremida-sprites.zip.b64.part07 \
		tools/walk-sem-tremida-sprites.zip.b64.part08 \
		tools/walk-sem-tremida-sprites.zip.b64.part09 \
		| base64 -d > tools/walk-sem-tremida-sprites.zip
	unzip -o -q tools/walk-sem-tremida-sprites.zip -d .
	# Bandana Alex extra_a12_soco_* (2026-12-31): parte2.zip e binario
	# e nao sobe pelo push-files UTF-8; overlay b64 pequeno extraido
	# DEPOIS dos zips partidos do CI, entao vence o parte2 antigo.
	base64 -d tools/alex-bandana-soco-2026-12-31.zip.b64 > tools/alex-bandana-soco-2026-12-31.zip
	unzip -o -q tools/alex-bandana-soco-2026-12-31.zip -d .
	ls -lh gamedata/riff-intro-metal.wav gamedata/piu-pato.wav gamedata/narrador/vozes.adpcm tools/walk-sem-tremida-sprites.zip

aquela-galera-host: $(SRC) src/lodepng.h src/log_jogo.h
	$(CC) $(CFLAGS) $(shell $(SDL2_CONFIG) --cflags) -o $@ $(SRC) \
		$(shell $(SDL2_CONFIG) --libs) -lm

# Compila com o stub SDL2 vendored e roda a simulacao de luta
teste: decodificar-assets
	$(CC) $(CFLAGS) -Isrc/sdl_stub -o /tmp/aquela-galera-teste $(SRC) \
		src/sdl_stub/sdl_stub.c -lm
	/tmp/aquela-galera-teste --teste-headless

# 1.29.0 simulacao completa de balanceamento/performance
SEEDS ?= 20
simula:
	$(CC) $(CFLAGS) -Isrc/sdl_stub -o /tmp/aquela-galera-sim $(SRC) \
		src/sdl_stub/sdl_stub.c -lm
	/tmp/aquela-galera-sim --simula-balanceamento $(SEEDS)

# Captura real (2026-12-22): motor com o SDL2 DE VERDADE (driver
# dummy + renderer software + SDL_RenderReadPixels), nunca o
# stub/raster-espelho. Com libsdl2-dev usa sdl2-config; sem ele,
# declara pela ABI em src/sdl_stub/SDL.h e linka o runtime real
# do sistema. Saida datada em capturas-reais/ (FRAME=33 padrao,
# quadro 32 do roteiro deterministico Darkness x Batuta:
# garra conectando com os corpos separados, momento legivel
# conferido em 2026-12-22; o quadro 155 do super sobrepunha
# os lutadores).
FRAME ?= 33
CAPTURA_DATA ?= $(shell date +%F)
CAPTURA_SAIDA ?= capturas-reais/$(CAPTURA_DATA)-captura-real-r36s-darkness-batuta-frame$(shell echo $$(($(FRAME)-1))).png
ifeq ($(shell command -v $(SDL2_CONFIG) 2>/dev/null),)
CAPTURA_CFLAGS = -Isrc/sdl_stub
CAPTURA_LIBS = /usr/lib/x86_64-linux-gnu/libSDL2-2.0.so.0
else
CAPTURA_CFLAGS = $(shell $(SDL2_CONFIG) --cflags)
CAPTURA_LIBS = $(shell $(SDL2_CONFIG) --libs)
endif
captura-real:
	mkdir -p capturas-reais
	$(CC) $(CFLAGS) $(CAPTURA_CFLAGS) -o /tmp/aquela-galera-captura-real \
		$(SRC) $(CAPTURA_LIBS) -lm
	SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
		/tmp/aquela-galera-captura-real --captura-real \
		"$(CAPTURA_SAIDA)" $(FRAME)
	ls -lh "$(CAPTURA_SAIDA)"

teste-asan:
	$(CC) $(CFLAGS) -O1 -g -fsanitize=address,undefined \
		-fno-sanitize-recover=all -Isrc/sdl_stub \
		-o /tmp/aquela-galera-teste-asan $(SRC) src/sdl_stub/sdl_stub.c -lm
	/tmp/aquela-galera-teste-asan --teste-headless

aarch64: decodificar-assets gamedata/aquela-galera

gamedata/aquela-galera: $(SRC) src/lodepng.h src/log_jogo.h
	$(CROSS_COMPILE)gcc $(CFLAGS) $(shell $(SDL2_CONFIG) --cflags) \
		-o $@ $(SRC) $(shell $(SDL2_CONFIG) --libs) -lm
	file $@ || true

# Monta o zip no formato PortMaster (launcher + pasta do port)
zip: aarch64
	rm -rf dist && mkdir -p dist/aquela-galera
	cp "Aquela Galera.sh" port.json dist/
	cp -r gamedata README.md dist/aquela-galera/
	rm -f dist/aquela-galera/gamedata/log.txt dist/aquela-galera/gamedata/aquela-galera.log dist/aquela-galera/gamedata/aquela-galera.log.1 dist/aquela-galera/gamedata/config.txt \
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

.PHONY: all teste simula teste-asan captura-real aarch64 zip clean
