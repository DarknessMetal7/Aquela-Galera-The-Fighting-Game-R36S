#!/usr/bin/env python3
import pathlib, re, sys
RAIZ=pathlib.Path.home()/"workspace"
s=(RAIZ/"r36s-ports/aquela-galera/src/main.c").read_text()
bak=(RAIZ/"r36s-ports/aquela-galera/tools/main-antes-2.77.0-tres-trocas-2026-12-23.c").read_text()
falhas=[]
def ok(cond,msg):
    print(("OK  " if cond else "FALHA ")+msg)
    if not cond: falhas.append(msg)
def poses(t,nome):
    m=re.search(rf"static const Quadro\w+ {nome}\b",t);i=m.start();j=t.index("};",i)
    return re.findall(r"\{(POSE_\w+)\s*,",t[i:j])
for nome,antes,depois in [("CLIP_ESQUIVA",8,9),("CLIP_COSTAS_ALEX",18,19),("CLIP_BEAT_ACESO_PIU",17,18)]:
    ok(len(set(poses(bak,nome)))==antes and len(set(poses(s,nome)))==depois,f"{nome} {antes}->{depois}")
    ok(len(poses(s,nome))==len(poses(bak,nome)),f"{nome} slots iguais")
ok('VERSAO "2.77.0"' in s,"versao 2.77.0")
ok("aquela-galera.log" in s or "logJogoIniciar" in s,"log presente")
# variantes no disco pros 12
dirs=sorted((RAIZ/"r36s-ports/aquela-galera/gamedata/sprites").iterdir())
for arq in ["esquiva3_c.png","soco25_c.png"]:
    ok(all((d/"skin1"/arq).exists() for d in dirs),f"{arq} pros {len(dirs)}")
print("FALHAS:",len(falhas)); sys.exit(1 if falhas else 0)
