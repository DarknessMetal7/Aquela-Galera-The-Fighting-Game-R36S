/* Aquela Galera - The Fighting Game: log persistente
 * legivel (2026-12-22, pedido do Guigo), igual ao do
 * Mobile (aquela-galera.log): abertura, versao, aparelho,
 * tela, erros e crash ficam gravados pra Darkness saber
 * o que consertar. Sem dado pessoal: nada de nome de
 * usuario/aparelho de rede, IP, texto digitado ou save;
 * so eventos do jogo, modelo generico, tela e memoria.
 * Log quebrado NUNCA fecha o jogo: toda falha aqui e
 * engolida e o jogo segue. Rotacao bloqueada (.1 travado)
 * recomeca o arquivo: o teto de 512 KiB nunca estoura. */
#ifndef AQUELA_GALERA_LOG_JOGO_H
#define AQUELA_GALERA_LOG_JOGO_H

/* pasta=NULL: 3DS grava em sdmc:/aquela-galera.log
 * (raiz do SD, facil de achar e mandar); R36S passa a
 * gamedata. AQUELA_GALERA_LOG no ambiente sobrescreve o
 * caminho inteiro (teste no host). Chamar uma vez, o
 * mais cedo possivel na abertura. */
void logJogoIniciar(const char *pasta, const char *versao);

/* Uma linha: data | sessao | nivel | evento | detalhe |
 * tela=atual. Nivel: INFO, AVISO ou ERRO. Detalhe com
 * quebra de linha vira espaco e tem teto de tamanho.
 * Evento+detalhe repetidos em sequencia sao cortados
 * depois de 3 (erro em loop nao enche o cartao). */
void logJogo(const char *nivel, const char *evento,
             const char *fmt, ...);

/* Troca de tela (migalha pra saber onde estava se
 * fechar/crashar). Repetida e ignorada. */
void logJogoTela(const char *nome);

/* Encerramento limpo: na proxima abertura, a ausencia
 * desta linha vira sessao_anterior_sem_encerramento. */
void logJogoEncerrar(const char *motivo);

/* Caminho do arquivo (pra tela de erro mostrar). */
const char *logJogoCaminho(void);

/* R36S/Linux: SIGTERM/SIGINT pedem saida limpa (o loop
 * consulta e encerra gravando o log). No 3DS, sempre 0. */
int logJogoPediuSair(void);

#endif
