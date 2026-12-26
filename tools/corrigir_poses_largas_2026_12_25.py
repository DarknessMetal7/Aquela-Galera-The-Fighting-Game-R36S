#!/usr/bin/env python3
"""Poses largas encolhidas pelo teto de largura do canvas antigo.

Causa: encaixar() do gerador de paridade cabia a pose nova no
canvas antigo; pose mais larga que o slot encolhia proporcional
(largfrac=1,0, altura do conteudo bem abaixo da mesma pose dos
outros -- ex. Sombra chute15 com 60% da altura). Correcao na
causa, sem deformar: o canvas do slot ALARGA na mesma proporcao
em que o conteudo volta a altura-alvo (mediana da fracao dos 6
principais na mesma pose, teto 0,99), pes na mesma base, conteudo
centrado como antes. No 3DS a largura exibida ja e proporcional
ao canvas (spriteT), entao alargar o canvas basta. No R36S a
largura exibida vem de tabela fixa (larguraPose), entao este
script emite a tabela LARG_POSE_LARGA (permille por lutador/pose)
pra colar no main.c: dw multiplica pelo mesmo fator do canvas,
aspecto preservado, ancora (fracao da largura) intacta.
Hitbox/dano/ticks/save/log nao mudam. Jhonatan fora/intocado.
Derivado continua derivado: nao e desenho a mao nem igual ao
video. Uso: corrigir_poses_largas_2026_12_25.py r36s|3ds [--dry]
"""
import os, re, statistics, sys, collections, zipfile, hashlib
from pathlib import Path
from PIL import Image

RAIZ = Path.home() / "workspace"
DRY = "--dry" in sys.argv

def medir(path):
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").point(
        lambda v: 255 if v > 10 else 0).getbbox()
    return im, bb, (bb[3]-bb[1])/im.height, (bb[2]-bb[0])/im.width

def alargar(path, alvo_frac):
    """Escala o conteudo pra altura-alvo e alarga o canvas na
    mesma proporcao. Devolve (canvas_antes, canvas_depois, k)."""
    im, bb, frac, _ = medir(path)
    k = alvo_frac / frac
    conteudo = im.crop(bb)
    novo_h = max(4, round(conteudo.height * k))
    novo_w = max(4, round(conteudo.width * k))
    conteudo = conteudo.resize((novo_w, novo_h), Image.LANCZOS)
    canvas_w = max(im.width, round(im.width * k))
    tela = Image.new("RGBA", (canvas_w, im.height), (0, 0, 0, 0))
    # pes na mesma base (gap de baixo preservado), centrado
    tela.alpha_composite(conteudo, ((canvas_w - novo_w)//2,
                                    bb[3] - novo_h))
    if not DRY:
        tela.save(path, optimize=True)
    return im.size, tela.size, canvas_w / im.width

# ---------------- R36S ----------------
CH = {"guigo":0, "rodolpho":1, "nuscas":2, "piu":3, "mushi":4,
      "alex":5, "joao-sequela":6, "rafael-nazario":8,
      "gil-marvila":9, "paulo-vitor-pv":10, "sombra":11}
PRINCIPAIS_R = ["guigo","rodolpho","nuscas","alex","piu","mushi"]

def fazer_r36s():
    base = RAIZ / "r36s-ports/aquela-galera"
    sprites = base / "gamedata/sprites"
    todos = list(CH) + ["jonathan-coutinho"]  # mediana da auditoria
    fracs = {}
    for nome in todos:
        for p in (sprites/nome/"skin1").glob("*.png"):
            fracs.setdefault(p.name, {})[nome] = medir(p)[2]
    # outlier: criterio da auditoria 07:04 (mediana de todos)
    # alvo: mediana dos 6 principais (criterio do piso de altura)
    alvos = []
    for arq, por_quem in sorted(fracs.items()):
        med_todos = statistics.median(por_quem.values())
        med_princ = min(0.99, statistics.median(
            por_quem[q] for q in PRINCIPAIS_R))
        for quem, frac in por_quem.items():
            if quem in CH and frac < 0.75 * med_todos:
                alvos.append((quem, arq, frac, med_princ))
    print(f"r36s: {len(alvos)} poses largas a corrigir "
          f"{dict(collections.Counter(q for q,*_ in alvos))}")
    # indice da pose pelo POSE_NAME do main.c
    main_c = (base/"src/main.c").read_text()
    bloco = re.search(r'POSE_NAME\[NPOSE\] = \{(.*?)\};',
                      main_c, re.S).group(1)
    nomes_pose = re.findall(r'"([a-z0-9_]+)"', bloco)
    assert len(nomes_pose) == 186, len(nomes_pose)
    entradas = []
    for quem, arq, frac, alvo in alvos:
        p = sprites/quem/"skin1"/arq
        antes, depois, k = alargar(p, alvo)
        pose = nomes_pose.index(arq[:-4])
        entradas.append((CH[quem], pose, round(1000*k)))
        print(f"  {quem}/{arq} frac={frac:.3f} alvo={alvo:.3f} "
              f"canvas {antes[0]}x{antes[1]}->{depois[0]}x{depois[1]} "
              f"k={k:.3f} ch={CH[quem]} pose={pose}")
    entradas.sort()
    print("/* LARG_POSE_LARGA gerada por "
          "tools/corrigir_poses_largas_2026_12_25.py */")
    print("static const short LARG_POSE_LARGA[][3] = {")
    for i in range(0, len(entradas), 6):
        print("  " + " ".join("{%d,%d,%d}," % e
                              for e in entradas[i:i+6]))
    print("};")
    if DRY:
        return
    # reempacota os zips-parte dos lutadores mexidos
    for nome in sorted({q for q, *_ in alvos}):
        destino = sprites/nome/"skin1"
        partes = sorted((base/"tools").glob(
            f"sprites-{nome}-parte*.zip"))
        arquivos = sorted(destino.glob("*.png"))
        n = len(partes)
        grupos, atual, tam = [], [], 0
        limite = sum(p.stat().st_size for p in arquivos)/n*1.15
        for p in arquivos:
            atual.append(p); tam += p.stat().st_size
            if tam >= limite and len(grupos) < n-1:
                grupos.append(atual); atual, tam = [], 0
        grupos.append(atual)
        for parte, grupo in zip(partes, grupos):
            with zipfile.ZipFile(parte, "w",
                                 zipfile.ZIP_DEFLATED) as z:
                for p in grupo:
                    z.write(p, f"gamedata/sprites/{nome}/skin1/{p.name}")
            print(f"  {parte.name}: {len(grupo)} png, "
                  f"{parte.stat().st_size} bytes")

# ---------------- 3DS ----------------
NOMES3 = ["darkness","batuta","nuscas","alex","piu","mushi",
          "sombra","rafael","gil","joao","pv"]
PRINCIPAIS_3 = NOMES3[:6]

def chave3(fn):
    m = re.match(r"meio_.+_(\d+)\.png$", fn)
    if m:
        return "meio_" + m.group(1)
    return fn.split("_", 1)[1][:-4]

def fazer_3ds():
    base = RAIZ / "jogo-luta-3ds/3ds"
    gfx = base / "gfx"
    slots = {}
    for nome in NOMES3:
        for f in os.listdir(gfx):
            if re.match(rf"({nome}_f\d+|{nome}_var\d+|"
                        rf"meio_{nome}_\d+)\.png$", f):
                slots.setdefault(chave3(f), {})[nome] = gfx/f
    alvos = []
    for chave, por_quem in sorted(slots.items()):
        princ = [medir(por_quem[q])[2] for q in PRINCIPAIS_3
                 if q in por_quem]
        if len(princ) < 4:
            continue
        med = statistics.median(princ)
        alvo = min(0.99, med)
        for quem, p in por_quem.items():
            frac = medir(p)[2]
            if frac < 0.75 * med:
                alvos.append((quem, p, frac, alvo))
    print(f"3ds: {len(alvos)} poses largas a corrigir "
          f"{dict(collections.Counter(q for q,*_ in alvos))}")
    for quem, p, frac, alvo in alvos:
        antes, depois, k = alargar(p, alvo)
        print(f"  {p.name} frac={frac:.3f} alvo={alvo:.3f} "
              f"canvas {antes[0]}x{antes[1]}->{depois[0]}x{depois[1]} "
              f"k={k:.3f}")
    if DRY:
        return
    entradas = sorted(p for p in gfx.iterdir() if p.is_file())
    with zipfile.ZipFile(base/"gfx.zip", "w",
                         zipfile.ZIP_DEFLATED) as z:
        for p in entradas:
            z.write(p, f"gfx/{p.name}")
    dados = (base/"gfx.zip").read_bytes()
    metade = len(dados)//2
    (base/"tools/gfx.zip.parte1").write_bytes(dados[:metade])
    (base/"tools/gfx.zip.parte2").write_bytes(dados[metade:])
    print(f"gfx.zip: {len(entradas)} entradas, {len(dados)} bytes, "
          f"sha256 {hashlib.sha256(dados).hexdigest()}")

if __name__ == "__main__":
    if sys.argv[1:2] == ["r36s"]:
        fazer_r36s()
    elif sys.argv[1:2] == ["3ds"]:
        fazer_3ds()
    else:
        sys.exit("uso: corrigir_poses_largas_2026_12_25.py r36s|3ds [--dry]")
