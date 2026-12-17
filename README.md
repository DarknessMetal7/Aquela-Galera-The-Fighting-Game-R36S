# Aquela Galera The Fighting Game — port R36S / R36H (v1.3.0)

Jogo de luta **estilo KOF** (1v1 e **Equipe 3v3** por eliminação; chão,
frente/trás, corrida, pulo curto/alto,
combo e barra de energia — nada de Smash) com a turma de verdade:
**Darkness, Batuta, Nuscas, Piu, Mushi e Alex**, cada um com **5 skins**
(900 sprites grandes e fiéis do projeto — idle de 440px de altura,
restaurados do `sprites-antigos-v22.zip`, sem redução pixelizada) e a
logo opção 1. **v1.3.0:** **música metal original sintetizada** (riff
próprio em Mi menor a 140 BPM — guitarra palm-mute distorcida, baixo,
bumbo, caixa e chimbal gerados por código, sem arquivo; menu mais
baixa, luta cheia, chefão com bumbo dobrado, **Y no menu liga/desliga**),
**modo EQUIPE 3V3** estilo KOF (você escolhe 3 sem repetir, a CPU sorteia
3; quem cai sai e entra o próximo, quem venceu fica com a vida que
sobrou + 18% de respiro; K.O. duplo derruba os dois lados e, se os dois
times acabarem juntos, empata), **SELECT+START sai do jogo de qualquer
tela** (convenção PortMaster — na auditoria descobrimos que isso não
existia de verdade, só o SELECT no menu saía), controle plugado com o
jogo aberto passa a funcionar (hotplug, inclusive o 2º controle),
Usina mais viva (guindaste com caixote balançando, caixas de som
pulsando no tempo da música com equalizador, ventiladores de parede,
correntes com gancho, grafite "AQUELA GALERA!", faísca nos cabos,
reflexo dos lutadores no chão de metal e lua reposicionada pra não
cobrir o HUD), barra de vida **fantasma** (o dano drena devagar),
vida baixa pulsando, energia cheia brilhando, contador de combo que
estoura no acerto e **cache de sprites com teto** (128 texturas LRU —
guardar os 900 passaria de 300MB no R36S de 1GB). **v1.2.1 (auditoria):** projéteis por personagem — onda death metal do Batuta/Alex, janela de erro do Nuscas, nota do Piu e raio do Mushi (antes todo mundo sem desenho próprio soltava um bloco roxo genérico); **K.O. duplo = empate** (antes os dois somavam vitória), com teste headless novo. O Batuta está **no tamanho do Mushi e menos musculoso** (v1.2.0, pedido do Guigo: sem o +7% de altura de antes e sprite 12% mais estreito, hurtbox igual à dos outros, pés no chão) e a
magia do Darkness é uma chama/garra de trevas alongada, não uma bola roxa.
Motor novo em **C + SDL2**, feito para **ArkOS/PortMaster (Linux aarch64)**.

By DarknessMetal7.

## Telas e modelos

- Resolução lógica **640×480** com **letterbox** (`SDL_RenderSetLogicalSize`):
  não estica em nenhuma tela.
- **R36S / R36H 640×480**: preenche a tela.
- **720×720** (e qualquer outra): faixas pretas em cima/embaixo, imagem certa.
- Desktop Linux: tela cheia; `--janela` abre em janela.

## Como instalar no R36S/R36H (ArkOS + PortMaster)

1. Baixe `aquela-galera-portmaster.zip` do build (GitHub Actions, artefato
   `aquela-galera-portmaster`) — o binário aarch64 é compilado no CI.
2. Extraia o zip na pasta **`ports`** do cartão. Tem que ficar assim:
   - `ports/Aquela Galera.sh`
   - `ports/aquela-galera/gamedata/aquela-galera` (binário)
   - `ports/aquela-galera/gamedata/sprites/...` (900 sprites)
   - `ports/aquela-galera/gamedata/logo.png`
3. No aparelho, abra **Ports → Aquela Galera**.

Se der tela preta, veja `aquela-galera/gamedata/log.txt`. No launcher
(`Aquela Galera.sh`) há linhas comentadas de `SDL_VIDEODRIVER`
(`kmsdrm`/`fbcon`) para firmwares específicos — descomente uma se precisar.

## Modos

- **ARCADE** — escada contra os outros 5 amigos (ordem sorteada) e, no fim,
  o chefão **Assombrado**: silhueta escura de olhos vermelhos que copia o seu
  lutador, com mais vida e dano. Vencendo, tela de final + créditos.
- **VS CPU** — você escolhe os dois lutadores e skins; luta contra a IA
  (anda, corre, pula, bloqueia, ataca e solta especial).
- **VS 2 JOGADORES** — 2 jogadores no mesmo aparelho (segundo controle ou
  teclado, ver abaixo; plugar o 2º controle com o jogo aberto funciona).
- **EQUIPE 3V3** — formato KOF por eliminação: escolha seus 3 lutadores
  (sem repetir, cada um com sua skin; quem já entrou fica marcado
  "NO TIME") contra 3 sorteados da CPU, um de cada vez. Quem cai sai e
  entra o próximo do time (anúncio "PROXIMO: ...!"); quem venceu continua
  com a vida que sobrou + 18% de respiro. O HUD mostra os quadrados do
  time e quem é o próximo. Revanche (A) repete os mesmos times.
- **TREINO** — CPU parada, vida que enche de novo, sem tempo; **Y** liga/desliga
  as caixas de colisão alinhadas ao sprite (**azul** = corpo/hurtbox,
  **verde** = tronco/pushbox, **vermelha** = golpe/hitbox, só nos frames
  ativos), **Select** sai.
- **CRÉDITOS**.

Partidas 1v1 são **melhor de 3 rounds** (quem fizer 2); na Equipe 3v3
vale a eliminação do time inteiro. Tempo de 60s por round,
com **K.O.**, tela de vitória e **revanche** (A) ou menu (B). No Arcade,
A avança para a próxima luta.

## Cenário, câmera e impacto

- **Usina do Metal viva**, desenhada por código em pixel art (sem asset de
  fora): lua roxa, estrelas, prédios distantes, chaminés com fumaça subindo
  e luz de aviso piscando, **guindaste com caixote balançando**, fábrica com
  janelas e fornalhas acesas, **grafite "AQUELA GALERA!"**, **ventiladores
  de parede girando**, **caixas de som pulsando no tempo da música com
  equalizador aceso**, canos com jatos de vapor, letreiro neon que pisca de
  vez em quando, símbolo de radiação girando, cabos com **faísca ocasional**,
  **correntes com gancho balançando**, feixes de palco varrendo, faixa
  "METAL!", brasas subindo e chão de placas com brasão em anel, poças
  refletindo o neon e **reflexo dos lutadores** no metal.
- **Plateia em duas fileiras** pulando com os braços pra cima (chifrinho);
  depois de um impacto ela pula bem mais por um tempo.
- **Parallax de verdade**: cada camada anda numa fração da câmera (céu,
  lua, prédios, chaminés, fábrica/neon, cabos, feixes, plateia, chão e
  caixas na frente). O palco é mais largo que a tela (1024px) e a **câmera
  só anda pra frente/trás** seguindo o meio dos dois lutadores — sem zoom,
  sem subir/descer; ninguém sai da tela (parede invisível estilo KOF).
- **Caixas de verdade**: hurtbox no corpo (agachado fica baixa, caído
  rente ao chão), hitbox só nos frames ativos cobrindo o membro
  estendido (punho/pé do sprite) e pushbox no tronco — ninguém
  atravessa ninguém. Dano só entra com **contato real hitbox ×
  hurtbox**; golpe no vazio (whiff) não gera efeito nenhum.
- **Impacto arcade profissional** (nada de faísca "sol/alvo" cartoon):
  nasce **no centro da sobreposição das caixas** com **núcleo alongado
  na direção do golpe**, **lascas triangulares** voando com gravidade,
  **anel de choque fino**, **speedlines curtas** e **flash de 1 frame**
  em quem apanhou (amarelo soco, laranja chute, roxo especial, ciano
  bloqueio). *Hitstop* proporcional ao peso do golpe congelando
  **lutadores, efeitos e plateia juntos**, tremor de tela (HUD firme),
  clarão no golpe pesado e **K.O. em câmera lenta** com lançamento.
- **Fluidez**: simulação em **passos fixos de 60Hz** (acumulador) em
  qualquer tela/refresh, **buffer de entrada de 8 frames** (apertar um
  pouquinho antes funciona, inclusive durante o hitstop), **cancel só
  no acerto** (soco→chute/especial, chute→especial; no vazio não
  cancela), hitstun/blockstun próprios de cada golpe, pushback com
  atrito, corrida com aceleração, pulo curto (soltar cedo, ~47px) e
  alto (segurar, ~137px) com gravidade de arcade, lado (facing) travado
  durante golpe/acerto/ar, golpe no chão não levanta ninguém (só a
  rasteira e o K.O. derrubam/lançam) e **sombras suaves em degradê**
  que encolhem no pulo.
- **Escala/âncora por pose**: cada pose tem altura de exibição própria
  e âncora no centro do corpo — agachado fica baixo, caído rente ao
  chão e o membro estendido não empurra o tronco (era o "personagem
  bugado" pulando de tamanho entre poses).
- **Andar e correr distintos, sem deslize**: os ciclos usam as 3 poses
  existentes de cada um em 4 tempos (0-1-2-1) e a fase do ciclo avança pelo
  **deslocamento real dividido pela passada** (andar: passada curta de 48px,
  corpo ereto e quique curtinho; correr: passada de 84px, corpo inclinado
  pra frente, quique maior, poeira nos pés e fantasmas roxos atrás). Andar
  pra trás roda o ciclo ao contrário. Se o corpo não se mexeu (parede ou
  borda da câmera), o pé também não se mexe.

## Controles

### Controle (R36S/R36H e qualquer gamepad SDL)

| Botão | Ação |
|---|---|
| Direcional / analógico | andar, agachar (baixo), pular (cima) |
| Segurar **trás** | **bloquear** (dano vira só um arranhão) |
| 2× frente | **correr** |
| 2× trás | esquiva para trás (dash) |
| **A** | soco (agachado = soco baixo; no ar também vale) |
| **B** | chute (agachado derruba) |
| **X** | especial (gasta 30 de energia, projétil) |
| **Y** | provocar (enche energia) / hitbox no Treino |
| **L / R** | trocar skin na seleção |
| **Start** | confirmar / pausa |
| **Select** | voltar / sair do Treino |
| **Select + Start** | **sair do jogo** (de qualquer tela) |
| **Y** no menu | ligar/desligar a música |

Pulo curto: aperte cima e solte rápido. Pulo alto: segure cima.
Combo: acerte em sequência que o contador de HITS aparece.

### Teclado (desktop / 2 jogadores)

- **Jogador 1**: setas, `Z` soco, `X` chute, `C` especial, `V` provocar,
  `Q`/`E` skin, `Enter` confirmar/pausa, `Esc` voltar.
- **Jogador 2**: `WASD`, `F` soco, `G` chute, `H` especial, `T` provocar,
  `R`/`Y` skin.

Gamepad usa `SDL_GameController` e, se o controle não tiver mapeamento,
cai para joystick cru (botões 0–7 na ordem soco/chute/especial/provocar/
L/R/Select/Start — pode variar conforme o controle).

## Escopo desta versão (honesto)

- Tem **1v1** e **Equipe 3v3 por eliminação** (um de cada vez, estilo
  KOF). **Não** tem 2v2 simultâneo/tag nem **PvP online/Bluetooth** das
  versões mobile/3DS neste port R36S.
- Cenário único: **Usina do Metal** viva desenhada por código, com parallax,
  plateia animada e câmera só frente/trás (ver acima). **Música metal
  original sintetizada** (riff próprio, sem arquivo) + sons de impacto
  misturados por cima sem atraso; sem áudio no aparelho, o jogo segue mudo
  sem travar.
- **Sem teste em aparelho real ainda**: o binário aarch64 só é compilado no CI
  (GitHub Actions). No host, o que foi testado é a simulação de luta headless
  (ver abaixo) e os renders-espelho em `renders/` (não são captura do R36S).

## Compilar

```sh
make            # desktop Linux (precisa libsdl2-dev)
make teste      # sem SDL2: stub vendored + simulação de luta headless
make aarch64    # R36S: gcc-aarch64-linux-gnu + SDL2 aarch64
make zip        # monta aquela-galera-portmaster.zip (formato PortMaster)
```

O `make teste` roda a simulação headless completa: soco/bloqueio/
especial, IA, câmera, andar/correr/trás medidos sem deslize, whiff sem
faísca, impacto no centro do contato, hitbox alinhada, pushbox sem
atravessar, hitstop congelando tudo, buffer/cancel, pulo curto/alto,
rasteira, magia por cima do agachado, facing travado, escala por pose,
letterbox (720×720/640×480/800×480/retrato), K.O. e K.O. duplo — e, da
v1.3.0, música (toca, não clipa, determinística, menu mais baixa que a
luta), vozes de efeito, SELECT+START, seleção/troca/fim/empate da
Equipe 3v3, barra fantasma, vítima do cache LRU e reflexo/pulso.
O CI (`.github/workflows/build.yml`) roda o teste headless e compila o
aarch64 com SDL2 arm64, entregando o zip do PortMaster como artefato.
PNG é decodificado com o **lodepng** vendored em `src/` (mesmo dos outros
projetos), sprites são carregados sob demanda com cache de texturas e
espelhados conforme o lado — os lutadores sempre se encaram.

## Estrutura

```
Aquela Galera.sh        launcher PortMaster
port.json               metadados do PortMaster
Makefile                host / teste / aarch64 / zip
src/main.c              motor SDL2 (menu, seleção, luta, IA, HUD, áudio)
src/lodepng.*           decodificador PNG vendored
src/sdl_stub/           SDL2 mínimo só para o teste no host
gamedata/sprites/       900 sprites (6 lutadores × 5 skins × 30 poses)
gamedata/logo.png       logo opção 1
renders/                renders-espelho (01-07 antigos; 08-12 da v1.3.0:
                        menu Equipe, luta 3v3, Usina viva, seleção do
                        time e K.O. com próximo no HUD)
tools/gerar_renders.py  gera os renders-espelho com PIL (sem argumento
                        gera só os novos 08-12, sem sobrescrever os
                        antigos; "antigos" regenera os 01-06)
.github/workflows/      CI: teste + build aarch64 + zip PortMaster
```

Sem asset SNK/MUGEN copiado: sprites e logo são do próprio projeto.
