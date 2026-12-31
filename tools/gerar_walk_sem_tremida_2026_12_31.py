#!/usr/bin/env python3
"""Walk/run sem tremida Aquela Galera R36S (2026-12-31).

Diagnostico do ciclo anterior (gerar_walk_run_kof): poses reais,
mas (1) ancora variando por slot (48 nos _b, 55-69 nos demais;
Rafael/Gil com tabela divergente da ancoraPose do jogo) -- o
tronco saltava na troca de fase; (2) fases de fontes muito
diferentes (entrada/pouso/sair_guarda) com salto de silhueta e
cabeca grande entre fases vizinhas; (3) so 10 poses distintas
seguradas 3-4 subquadros com rotacao procedural oscilando.

Correcao: ancora UNICA 50% (centro do tronco em x=300 do canvas
600x440, ancoraPose devolve 50 nos slots andar/correr), baseline
dos pes fixa, altura de bbox constante por escala UNIFORME, e a
sequencia de fases escolhida por otimizacao (programacao
dinamica em ciclo) sobre as poses reais existentes de cada
lutador (extra_* andar/correr prep/volta + base original),
minimizando salto de silhueta/cabeca entre fases vizinhas com
alvo de abertura de passada larga->juntas->larga (2 passos).
Correr ganha os intermediarios reais correr_c/d/e (13 fases
distintas). Sem espelho de metade, sem espremer, sem
crossfade/fantasma/morph, sem desenho inventado.

Uso: gerar_walk_sem_tremida_2026_12_31.py [--dry]
Sem --dry grava os slots e backup em
tools/backup-walk-sem-tremida-2026-12-31/.
"""
import os, json, shutil, sys, math
from PIL import Image
import numpy as np

ROOT = os.path.expanduser("~/workspace/r36s-ports/aquela-galera")
SPRITES = os.path.join(ROOT, "gamedata/sprites")
BACKUP_ORIG = os.path.join(ROOT, "tools/backup-walk-cycle-2026-12-31")
CHARS = ["guigo", "rodolpho", "nuscas", "piu", "mushi", "alex",
         "joao-sequela", "jonathan-coutinho", "rafael-nazario",
         "gil-marvila", "paulo-vitor-pv", "sombra"]
SLOTS = {
 "andar": ["andar", "andar_b", "andar15", "andar15_b", "andar2",
           "andar2_b", "andar25", "andar25_b", "andar3",
           "andar3_b"],
 "correr": ["correr", "correr_b", "correr15", "correr15_b",
            "correr2", "correr2_b", "correr_c", "correr25",
            "correr25_b", "correr3", "correr3_b", "correr_d",
            "correr_e"],
}
ALVO_H = {"andar": 378, "correr": 358}
CANVAS_W, CANVAS_H, BASE_Y, ANCORA_X = 600, 440, 438, 300
# abertura alvo da passada (largura faixa inferior / altura)
ALVO_ABERTURA = {
 "andar": [0.62, 0.55, 0.38, 0.48, 0.58,
           0.62, 0.55, 0.38, 0.48, 0.58],
 "correr": [0.78, 0.68, 0.55, 0.45, 0.60, 0.80, 0.70,
            0.55, 0.45, 0.60, 0.78, 0.50, 0.68],
}
INCLUI = {
 "andar": ["andar", "pouso_andar", "andar_fim",
           "sair_guarda_passo"],
 "correr": ["correr", "corrida", "virar_corrida",
            "pouso_corrida"],
}
EXCLUI = ["agachado", "entrada", "sair_guarda_prep",
          "sair_guarda_volta", "sair_guarda_meio",
          "sair_guarda_relaxa", "tras_guarda"]


def centro_tronco(im, hip):
    a = np.asarray(im.getchannel("A"), dtype=np.float64)
    bb = im.getchannel("A").getbbox()
    reg = a[bb[1]:hip, bb[0]:bb[2]]
    xs = np.arange(bb[0], bb[2])
    w = (reg > 40).sum(axis=0)
    return float((xs * w).sum() / max(1, w.sum()))


def normaliza(im, target_h):
    """Escala uniforme, bbox altura alvo, pes na base,
    centro do tronco na ancora unica x=300 (50%)."""
    bb = im.getchannel("A").getbbox()
    esc = target_h / (bb[3] - bb[1])
    hip = int(bb[1] + (bb[3] - bb[1]) * 0.54)
    cx = centro_tronco(im, hip)
    s = im.resize((max(1, int(round(im.width * esc))),
                   max(1, int(round(im.height * esc)))),
                  Image.LANCZOS)
    sb = s.getchannel("A").getbbox()
    out = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    x0 = int(round(ANCORA_X - cx * esc))
    x0 = max(2 - sb[0], min(x0, CANVAS_W - 2 - sb[2]))
    y0 = BASE_Y - sb[3]
    out.paste(s, (x0, y0), s)
    return out, esc


def metricas(im):
    a = np.asarray(im)[:, :, 3] > 40
    ys, xs = np.where(a)
    bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    h = bb[3] - bb[1]
    faixa = a[bb[3] - int(h * 0.22):bb[3]]
    fx = np.where(faixa.any(axis=0))[0]
    abertura = (fx.max() - fx.min() + 1) / h if len(fx) else 0
    topo = a[bb[1]:bb[1] + int(h * 0.25)]
    hx = float((np.arange(a.shape[1])[None, :] * topo).sum()
               / max(1, topo.sum()))
    mascara = np.asarray(
        Image.fromarray((a * 255).astype(np.uint8)).resize(
            (150, 110), Image.BOX), dtype=np.float64) / 255.0
    return {"bbox": [int(v) for v in bb], "h": int(h),
            "base": int(bb[3]), "abertura": round(float(abertura), 3),
            "cabeca_x": round(hx, 1), "mascara": mascara}


def candidatas(ch, kind):
    """Poses reais existentes: extra_* do lutador + base
    original (backup pre-walk-cycle). Jhonatan: so base."""
    out = []
    d = os.path.join(SPRITES, ch, "skin1")
    if ch != "jonathan-coutinho":
        for f in sorted(os.listdir(d)):
            if not f.startswith("extra_") or not f.endswith(".png"):
                continue
            nome = f[:-4]
            if any(x in nome for x in EXCLUI):
                continue
            if not any(k in nome for k in INCLUI[kind]):
                continue
            if kind == "andar" and ("correr" in nome
                                    or "corrida" in nome):
                continue
            out.append((nome, os.path.join(d, f)))
    orig = os.path.join(BACKUP_ORIG, ch, "skin1")
    if os.path.isdir(orig):
        for f in sorted(os.listdir(orig)):
            if f.startswith(kind) and f.endswith(".png"):
                out.append(("orig:" + f[:-4],
                            os.path.join(orig, f)))
    if ch == "jonathan-coutinho":
        for extra in ("esquiva3", "pular2"):
            p = os.path.join(d, extra + ".png")
            if os.path.exists(p):
                out.append(("base:" + extra, p))
    return out


def sequencia(ch, kind):
    """DP em ciclo: minimiza salto de silhueta + cabeca entre
    fases vizinhas, com alvo de abertura por fase. Poses
    distintas (penalidade alta pra repetir)."""
    cands = []
    for nome, path in candidatas(ch, kind):
        im = Image.open(path).convert("RGBA")
        if not im.getchannel("A").getbbox():
            continue
        norm, esc = normaliza(im, ALVO_H[kind])
        m = metricas(norm)
        if m["bbox"][0] <= 0 or m["bbox"][2] >= CANVAS_W:
            continue
        cands.append({"nome": nome, "path": path, "im": norm,
                      "esc": esc, **m})
    n = len(SLOTS[kind])
    alvo = ALVO_ABERTURA[kind]

    def custo_fase(i, c):
        return 2.2 * abs(c["abertura"] - alvo[i])

    def custo_par(a, b):
        dif = float(np.abs(a["mascara"] - b["mascara"]).mean())
        return dif * 3.0 + abs(a["cabeca_x"] - b["cabeca_x"]) / 220.0

    melhor = None
    for ini in range(len(cands)):
        # dp[fase][cand] = (custo, anterior, usados frozenset-ish)
        dp = {ini: (custo_fase(0, cands[ini]), -1, (ini,))}
        for i in range(1, n):
            ndp = {}
            for j, c in enumerate(cands):
                best = None
                for k, (custo, _, usados) in dp.items():
                    rep = 0.9 if j in usados else 0.0
                    v = (custo + custo_par(cands[k], c)
                         + custo_fase(i, c) + rep)
                    if best is None or v < best[0]:
                        best = (v, k, usados + (j,))
                ndp[j] = best
            # poda: mantem os 14 melhores estados por fase
            dp = dict(sorted(ndp.items(),
                             key=lambda kv: kv[1][0])[:14])
        for j, (custo, _, usados) in dp.items():
            total = custo + custo_par(cands[j], cands[ini])
            if melhor is None or total < melhor[0]:
                melhor = (total, usados)
    total, usados = melhor
    return [cands[i] for i in usados], total, len(cands)


def salto_medio(seq):
    vals = []
    for i in range(len(seq)):
        a, b = seq[i], seq[(i + 1) % len(seq)]
        vals.append(float(np.abs(a["mascara"] - b["mascara"]).mean()))
    return round(float(np.mean(vals)), 4), round(float(np.max(vals)), 4)


def atual(ch, kind):
    seq = []
    for slot in SLOTS[kind][:10]:
        p = os.path.join(SPRITES, ch, "skin1", slot + ".png")
        im = Image.open(p).convert("RGBA")
        # ancora antiga variava: mede como esta no canvas
        seq.append(metricas(im))
    return salto_medio(seq)


def main():
    dry = "--dry" in sys.argv
    backup = os.path.join(
        ROOT, "tools/backup-walk-sem-tremida-2026-12-31")
    rel = {}
    for ch in CHARS:
        rel[ch] = {}
        for kind, slots in SLOTS.items():
            seq, custo, ncand = sequencia(ch, kind)
            antes = atual(ch, kind)
            depois = salto_medio(seq)
            rel[ch][kind] = {
                "candidatas": ncand, "custo": round(custo, 3),
                "salto_silhueta_antes": antes,
                "salto_silhueta_depois": depois,
                "fases": [{"slot": s, "pose": c["nome"],
                           "abertura": c["abertura"],
                           "cabeca_x": c["cabeca_x"],
                           "h": c["h"], "base": c["base"],
                           "escala": round(c["esc"], 3)}
                          for s, c in zip(slots, seq)]}
            print(ch, kind, "cand", ncand, "salto", antes, "->",
                  depois, [c["nome"] for c in seq])
            if not dry:
                d = os.path.join(SPRITES, ch, "skin1")
                b = os.path.join(backup, ch, "skin1")
                os.makedirs(b, exist_ok=True)
                for slot, c in zip(slots, seq):
                    orig = os.path.join(d, slot + ".png")
                    if os.path.exists(orig) and not os.path.exists(
                            os.path.join(b, slot + ".png")):
                        shutil.copy2(orig,
                                     os.path.join(b, slot + ".png"))
                    c["im"].save(orig, optimize=True)
    out = os.path.join(
        ROOT, "tools/walk-sem-tremida-2026-12-31.json")
    if not dry:
        json.dump(rel, open(out, "w"), indent=1, ensure_ascii=False)
        print("gravado", out)


if __name__ == "__main__":
    main()
