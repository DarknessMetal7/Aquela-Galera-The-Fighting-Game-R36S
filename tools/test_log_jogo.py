#!/usr/bin/env python3
"""Log persistente aquela-galera.log (2026-12-22).

Compila o modulo de verdade no host e exercita: abertura
com versao, troca de tela sem repetir, erro com quebra de
linha saneada, repetido cortado, encerramento limpo,
sessao anterior sem encerramento, crash por sinal (Linux)
e rotacao em 512 KiB. Aparelho real confirma o resto.
"""
import os
import pathlib
import signal
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
# R36S: src/ ; 3DS: source/
SRC = RAIZ / "src" if (RAIZ / "src" / "log_jogo.c").exists() \
    else RAIZ / "source"
MAIN = (SRC / "main.c").read_text(encoding="utf-8", errors="ignore")
falhas = []


def chk(nome, cond):
    print(("OK   " if cond else "FALHA"), nome)
    if not cond:
        falhas.append(nome)


chk("main inicia o log", "logJogoIniciar(" in MAIN)
chk("main registra telas", "logJogoTela(" in MAIN)
chk("main registra primeiro quadro", "primeiro_quadro" in MAIN)
chk("main encerra limpo", "logJogoEncerrar(" in MAIN)
chk("sem hostname no log", "nodename" not in MAIN)

HARNESS = r"""
#include "log_jogo.h"
#include <signal.h>
#include <stdio.h>
#include <string.h>
int main(int argc, char **argv) {
    const char *modo = argc > 1 ? argv[1] : "normal";
    const char *pasta = argc > 2 ? argv[2] : NULL;
    int i;
    logJogoIniciar(pasta, "9.9.9-teste");
    logJogoTela("SPLASH");
    logJogoTela("SPLASH"); /* repetida: nao grava */
    logJogoTela("MENU");
    logJogo("ERRO", "teste_erro", "linha1\nlinha2\rinjetada");
    for (i = 0; i < 10; i++)
        logJogo("ERRO", "repetido", "mesmo");
    if (!strcmp(modo, "crash")) raise(SIGSEGV);
    if (!strcmp(modo, "aberto")) return 0; /* sem encerrar */
    logJogoEncerrar("teste");
    return 0;
}
"""

with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    (td / "harness.c").write_text(HARNESS)
    exe = td / "harness"
    comp = subprocess.run(
        ["cc", "-std=c99", "-Wall", "-Wextra", "-Werror",
         "-fsanitize=address,undefined", "-fno-sanitize-recover=all",
         "-I", str(SRC), str(td / "harness.c"),
         str(SRC / "log_jogo.c"), "-o", str(exe)],
        capture_output=True, text=True)
    chk("modulo compila limpo (ASan/UBSan)", comp.returncode == 0)
    if comp.returncode:
        print(comp.stderr[-3000:])
        sys.exit(1)

    log = td / "aquela-galera.log"
    env = dict(os.environ, AQUELA_GALERA_LOG=str(log))

    def roda(modo="normal", pasta=None):
        args = [str(exe), modo] + ([str(pasta)] if pasta else [])
        return subprocess.run(args, env=env, capture_output=True,
                              text=True)

    r = roda()
    txt = log.read_text() if log.exists() else ""
    chk("abertura gravada com versao",
        r.returncode == 0 and "| app_iniciou |" in txt
        and "versao=9.9.9-teste" in txt)
    chk("tela gravada sem repetir",
        txt.count("SPLASH -> MENU") == 1
        and "- -> SPLASH" in txt)
    chk("erro saneado numa linha so",
        "linha1 linha2 injetada" in txt)
    chk("repetido cortado em 3", txt.count("| repetido |") == 3)
    chk("encerramento limpo", "| encerramento_limpo |" in txt)
    chk("formato legivel com data/sessao/tela",
        " | INFO | app_iniciou |" in txt and "| tela=" in txt)

    roda()
    txt = log.read_text()
    chk("sessao limpa nao vira aviso",
        "sessao_anterior_sem_encerramento" not in txt)

    roda("aberto")
    roda()
    txt = log.read_text()
    chk("sessao sem encerrar vira aviso",
        "sessao_anterior_sem_encerramento" in txt
        and "ultima_linha=[" in txt)

    if sys.platform.startswith("linux"):
        r = roda("crash")
        txt = log.read_text()
        chk("crash por sinal gravado",
            r.returncode == -signal.SIGSEGV
            and "| crash_sinal |" in txt
            and "sinal=11" in txt)
        antes = txt.count("sessao_anterior_sem_encerramento")
        roda()
        txt = log.read_text()
        chk("crash explicado nao vira aviso duplicado",
            txt.count("sessao_anterior_sem_encerramento") == antes)

    # rotacao: arquivo acima do teto vira .1 na abertura
    with log.open("a") as f:
        f.write("x" * (600 * 1024) + "\n")
        f.write("2026-01-01 00:00:00 | s | INFO | app_iniciou | v | tela=-\n")
        f.write("2026-01-01 00:00:01 | s | INFO | encerramento_limpo | m | tela=-\n")
    roda()
    velho = pathlib.Path(str(log) + ".1")
    chk("rotacao 512KiB pra .log.1",
        velho.exists() and velho.stat().st_size > 512 * 1024
        and log.stat().st_size < 64 * 1024
        and "| app_iniciou |" in log.read_text())

    # pasta (gamedata no R36S): sem env, grava nela
    pasta = td / "gamedata"
    pasta.mkdir()
    env2 = {k: v for k, v in os.environ.items()
            if k != "AQUELA_GALERA_LOG"}
    r = subprocess.run([str(exe), "normal", str(pasta)], env=env2,
                       capture_output=True, text=True)
    chk("grava na pasta passada",
        r.returncode == 0
        and (pasta / "aquela-galera.log").exists())

print(f"\n{'FALHAS: ' + str(falhas) if falhas else 'LOG: OK'}")
sys.exit(1 if falhas else 0)
