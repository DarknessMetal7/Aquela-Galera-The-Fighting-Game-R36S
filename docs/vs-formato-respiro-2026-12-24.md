# VS com formato + respiro +15% — R36S v2.110.0 (2026-12-24, local, sem subir)

Rodada interna silenciosa 2026-12-24 16:04 -03. Não declara pronto nem igual ao vídeo; sem CI/aparelho.

## O que mudou (só `src/main.c` + README)

1. **Respiro alinhado às irmãs: +15%** (era +18% só no R36S).
   Conferido no código: Mobile `MainActivity.kt` usa
   `vida + vidaMaxAtual() * 0.15f` (teto no máximo) e o 3DS
   `timeHp[i]=lut[i].hp+mx*15/100`. No R36S, `proximoRoundOuFim`
   agora soma `maxhp*15/100` com teto na vida cheia, e o teste
   antigo da troca de equipe espera +15%.
2. **VS com formato, espelhando o Mobile.** A tela FORMATO do VS
   escolhe 1 VS 1 SOLO / 2 VS 2 DUPLA / 3 VS 3 TEAM e, com
   esquerda/direita, contra quem (CPU ou JOGADOR local); formato
   e contra quem ficam lembrados, igual ao formato do Arcade.
   - Contra a CPU: formato → dificuldade → monta o seu time e
     depois o time da CPU (igual ao `escolhendoCpu()` do Mobile).
   - Contra jogador: sem dificuldade; jogador 1 monta o time
     dele e o jogador 2 monta o dele, com a entrada do P2 só no
     passo dele (antes `fis[selPasso]` estouraria o array em time).
   - Eliminação sequencial reaproveita o motor da Equipe/Arcade
     em time: `MODO_EQUIPE` = VS em time contra a CPU (2v2/3v3),
     `MODO_VS2P` em time = contra jogador. Sem repetir dentro do
     mesmo time; espelho entre os times vale (Mobile). Revanche
     com os mesmos times, HUD com quadrados do time, tela VS e
     tela de fim nomeando o formato/time vencedor.
   - Replay guarda o formato do VS em `sobrevivencia[0]` do
     snapshot (campo sem uso fora da Sobrevivência), sem mudar o
     tamanho: replay antigo de Equipe segue 3v3 e VS 2P antigo
     segue 1v1. Attract/replay restauram formato/contra quem.
   - FOCO_VIDEO contra a CPU em time segue 3v3 com Sombra no fim,
     como antes; 1v1 CPU/jogador intacto.
3. **Versão 2.109.0 → 2.110.0** no `#define VERSAO`, no cabeçalho
   do `main.c`, nos 152 `strcmp(VERSAO,...)` do autoteste e no
   título/nota do README. Comentários históricos da 2.109.0 ficam.
4. Travessias antigas do autoteste que usavam a semântica velha
   do `formatoSel` do VS (0=CPU, 1=jogador, 2=Equipe) foram
   atualizadas pra nova (formato + contra quem) e pra montar o
   time da CPU, mantendo as afirmações.

Intactos: desbloqueio da Sombra/autosave sem relock, narrador
3/5/7+, log persistente, sprites/frame data/caixas/dano, Arcade
em time da 2.109.0.

## Testes

- Baseline 2.109.0: `make teste` verde, `TESTE HEADLESS: OK`
  (357 linhas de log na pasta da rodada).
- Teste focado novo no autoteste headless: respiro +15% com teto,
  VS CPU 2v2 (seta troca contra quem, dificuldade, dois times,
  espelho vale, repetir não entra, eliminação, revanche, replay)
  e VS jogador 3v3 (sem dificuldade, dois times, eliminação,
  revanche), 1v1 intacto dos dois jeitos, narrador 3/5/7+ e VS
  sem liberar Sombra. Resultado real: `make teste` verde,
  `TESTE HEADLESS: OK`, bloco novo `ok 1` (362 linhas de log).
  No caminho houve 1 falha no bloco 1.27.0 (travessia antiga do
  aleatório na Equipe/VS2P sem o novo formato), corrigida na
  travessia e re-rodada verde; nenhuma falha pré-existente.

## O que falta / só o aparelho confirma

- Abrir no R36S/R36H de verdade: tela FORMATO do VS com o painel
  CONTRA, seleção dos dois times com os dois controles, HUD do
  time e revanche no aparelho. Se fechar/bugar, foto da tela ou
  `aquela-galera/gamedata/aquela-galera.log`.
- Sem CI e sem subir nada nesta rodada.
