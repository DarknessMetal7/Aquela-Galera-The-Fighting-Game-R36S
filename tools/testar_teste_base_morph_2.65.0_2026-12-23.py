#!/usr/bin/env python3
"""2.65.0: --teste-headless acha a base + morph vazio recusa.

Falha pre-existente "2.51.0 morph/fichas": o harness nao chamava
achaBase, baseDir ficava "." e, da raiz do port, o morph nao achava
sprite (gamedata/sprites) -> canvas vazio -> salto 0.000.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
main = (ROOT / "src/main.c").read_text()
ok = []
def chk(nome, cond):
    ok.append(cond); print(("OK  " if cond else "FALHA ") + nome)

chk("versao 2.65.0", '#define VERSAO "2.65.0"' in main)
chk("teste-headless chama achaBase",
    re.search(r'"--teste-headless"\)\)\{\s*achaBase\(argv\[0\]\)', main) is not None)
chk("morph vazio recusa (sem textura em branco)",
    "canvas vazio (PNG ausente) nao vira textura" in main
    and "if(!alfa){ morphFalhas++; return NULL; }" in main)
chk("bloco interno 2.65.0", "teste base/morph vazio 2.65.0" in main)
chk("nenhum pino 2.64.0 restante",
    'strcmp(VERSAO,"2.64.0")' not in main)
readme = (ROOT / "README.md").read_text()
chk("README 2.65.0", "(v2.65.0)" in readme and "v2.65.0 LOCAL" in readme)
port = json.loads((ROOT / "port.json").read_text())
chk("port.json 2.65.0", port["attr"]["desc"].startswith("v2.65.0 LOCAL"))
# nao-regressoes das correcoes dele
for nome, trecho in [
    ("botao soco", "SOCO"), ("Usina do Metal", "USINA DO METAL"),
    ("narrador 5 golpes", "COMBINAÇÃO DE 5 GOLPES!"),
]:
    chk("nao-regressao " + nome, trecho in main)
print("RESULTADO:", "OK" if all(ok) else "FALHA", f"{sum(ok)}/{len(ok)}")
sys.exit(0 if all(ok) else 1)
