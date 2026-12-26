# Paridade Mobile 0.234.0 → R36S v2.120.0 (2026-12-25, local, sem subir)

Registro de conferência/auditoria. Não declara pronto nem igual ao
vídeo; sem CI aarch64 e sem aparelho real — ainda não é a vez do
Guigo testar.

## Estado encontrado (frente paralela já tinha aplicado)

Ao conferir `workspace/r36s-ports/aquela-galera`, a paridade já
estava aplicada localmente como **v2.120.0** (README no topo,
`#define VERSAO "2.120.0"` em `src/main.c` com o marcador
`PARIDADE_VIDEO_R36S_2026_12_25`, gerador
`tools/gerar_paridade_video_2026_12_25.py`, sprites e zips-parte
remontados em 2026-12-25 ~06:51–06:57 -03). Nada foi revertido nem
regerado por cima; esta rodada só auditou, corrigiu um teste
defasado e registrou.

Fonte conferida: Mobile `versionName = "0.234.0"` /
`versionCode = 297` em
`jogo-luta-3ds/mobile/app/build.gradle.kts`, com as folhas novas
padrão vídeo dos 11 jogáveis (24 poses por lutador; blends
`*_b_*33/67`: Darkness 9, Batuta 44, demais 48).

## Auditoria (somente leitura, além do item abaixo)

- **11 lutadores, Jhonatan fora:** folha ativa
  `ATIVOS={0,1,2,3,4,5,6,8,9,10}` + Sombra nos cards
  (`CARD_ORDEM` com 11, sem o ID 7); `CH_JHONATAN 7` e dados
  preservados pra ele voltar com foto melhor. Os 186 sprites do
  Jhonatan seguem no disco intocados (mtime máximo
  2026-12-24), fora da lista do gerador.
- **Sprites dos 11:** 186 PNG por lutador em
  `gamedata/sprites/<lutador>/skin1/` (2046 no total), **186
  imagens únicas por lutador, 0 vazias, 0 duplicatas exatas entre
  lutadores**. Zips-parte conferem byte a byte com o disco
  (186 por lutador; 31 partes/2232 PNG no inventário total,
  incluindo os 186 preservados do Jhonatan).
- **Remap só de imagem:** mesmo canvas/altura/base de cada slot;
  clips, ticks, frame data, caixas, dano e save intactos (é o
  desenho do gerador e o autoteste seguiu verde, abaixo).

## Correção aplicada nesta rodada

`tools/testar_jhonatan_fora_2026_12_25.py` ainda esperava a
versão 2.119.0 e falharia na 2.120.0. Atualizado pra conferir
`VERSAO "2.120.0"` e o README da paridade Mobile 0.234.0 +
Jhonatan fora, mantendo todas as demais conferências. Resultado:
`OK: folha ativa 11 sem Jhonatan (selecao/CPU/arcade/Sombra/cards),
ID 7 e save preservados`.

## Teste

- `make teste` no host: **verde, `TESTE HEADLESS: OK`** (exit 0,
  375 linhas de log, 167 blocos `ok 1`, nenhum `ok 0`/erro;
  warnings `-Wmisleading-indentation` pré-existentes).
  `gamedata/config.txt` e `config.txt` com sha256 idêntico antes
  e depois do teste.
- Sem `make aarch64`/CI e sem aparelho nesta rodada.

## Pendências honestas

- A folha nova tem 24 poses + blends contra 186 slots: a maioria
  das variantes é **derivado declarado** por squash/shear leve da
  pose nova certa (Darkness 157, demais 129–136 de 186) — não é
  desenho à mão quadro a quadro nem igual ao vídeo.
- Pose mais larga que o canvas antigo encolhe proporcional pra
  caber, então algumas poses podem exibir menores que no Mobile.
- `port.json` segue com a descrição antiga (v2.69.0), como já
  estava antes desta paridade; não foi mexido aqui.
- Jhonatan segue fora até foto melhor. Nada subido.
