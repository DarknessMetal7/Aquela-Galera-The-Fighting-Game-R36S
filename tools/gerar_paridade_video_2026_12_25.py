#!/usr/bin/env python3
"""Paridade visual Mobile 0.234.0 (poses padrao video) -> 3DS/R36S.

Fonte: as 24 poses novas por lutador (prefixos w_/v_/u_/a_/p_/m2_/
s2_/r2_/g2_/j2_/pv2_, idle canvas 440) + os blends *_b_*33/67 do
Mobile, nos 11 jogaveis (Jhonatan fora, nao mexido). Cada arquivo
existente do 3DS (gfx/<quem>_fNN/_varNN, meio_<quem>_NN, retrato) e
do R36S (gamedata/sprites/<quem>/skin1/*.png, 186 cada) e
regenerado da pose nova semanticamente equivalente ao seu slot
(frame logico FR_*/familia POSE_*), no mesmo canvas (alargando so a pose larga que
encolheria pelo teto de largura), mesma altura
de conteudo e mesma base do arquivo anterior: atlas .t3s, clips,
ticks, frame data, caixas, dano e save intactos (remap e so de
imagem no slot, nenhum token muda). Variante sem pose/blend proprio
na folha nova usa outra pose da mesma familia ou derivado declarado
por squash/shear leve -- nunca a mesma imagem repetida, nunca
desenho a mao novo, nao declara pronto nem igual ao video.
Uso: gerar_paridade_video.py 3ds|r36s
"""
import hashlib
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image

RAIZ = Path.home() / "workspace"
MOBILE = RAIZ / "jogo-luta-3ds/mobile/app/src/main/assets/sprites"
# mobile, prefixo, nome 3ds, nome r36s, poses dedicadas
LUTADORES = [
    ("guigo", "w_", "darkness", "guigo", ["garra", "garra_prep"]),
    ("rodolpho", "v_", "batuta", "rodolpho", ["ombrada"]),
    ("nuscas", "u_", "nuscas", "nuscas", ["giro"]),
    ("alex", "a_", "alex", "alex",
     ["corte", "corte_costas", "aponta", "sumico"]),
    ("piu", "p_", "piu", "piu", ["aponta", "rastro"]),
    ("mushi", "m2_", "mushi", "mushi", ["agarrao_prep"]),
    ("sombra", "s2_", "sombra", "sombra", ["garra", "garra_prep"]),
    ("rafael", "r2_", "rafael", "rafael-nazario", ["palma"]),
    ("gil", "g2_", "gil", "gil-marvila", ["palma"]),
    ("joao", "j2_", "joao", "joao-sequela", ["palma"]),
    ("pv", "pv2_", "pv", "paulo-vitor-pv", ["palma"]),
]

# semantica do slot -> poses novas candidatas (sem prefixo)
def candidatos(sem, dedicadas):
    ded = dedicadas
    mapa = {
        "idle": ["idle"], "idle2": ["idle2"],
        "idle3": ["b_idle_idle267", "idle2"],
        "idle15": ["b_idle_idle233", "idle"],
        "idle25": ["b_idle_idle267", "idle2"],
        "andar": ["andar"], "andar2": ["andar2"],
        "andar3": ["b_andar_andar267", "andar2"],
        "andar15": ["b_andar_andar233", "andar"],
        "andar25": ["b_andar_andar267", "andar2"],
        "correr": ["correr"],
        "correr2": ["b_andar_correr67", "correr"],
        "correr3": ["b_correr_pular33", "correr"],
        "correr15": ["b_andar_correr33", "andar2"],
        "correr25": ["b_andar_correr67", "correr"],
        "pular": ["pular"], "pular2": ["pular2"],
        "pular15": ["b_pular_pular233", "b_correr_pular67", "pular"],
        "pular25": ["b_pular_pular267", "pular2"],
        "soco": ["soco"],
        "soco2": ["soco_prep"] + ded[::-1],
        "soco15": ["b_soco_prep_soco33", "b_idle_soco33", "soco"],
        "soco25": ["b_soco_prep_soco67", "b_idle_soco67", "soco"],
        "chute": ["chute"], "chute2": ["chute_prep"],
        "chute3": ded + ["chute"],
        "chute15": ["b_chute_prep_chute33", "chute_prep"],
        "chute25": ["b_chute_prep_chute67", "chute"],
        "especial": ["especial"], "especial2": ["especial_prep"],
        "especial15": ["b_especial_prep_especial33", "especial_prep"],
        "especial25": ["b_especial_prep_especial67", "especial"],
        "super": ["super"], "super_prep": ["super_prep"],
        "super15": ["b_super_prep_super33", "super_prep"],
        "super25": ["b_super_prep_super67", "super"],
        "hit": ["apanhar"],
        "hit2": ["b_apanhar_idle33", "apanhar"],
        "hit15": ["b_apanhar_idle33", "apanhar"],
        "hit25": ["b_apanhar_idle67", "idle"],
        "bloquear": ["defender"],
        "bloquear2": ["b_idle_defender67", "defender"],
        "bloquear15": ["b_idle_defender33", "idle2"],
        "bloquear25": ["b_agachar_defender67", "defender"],
        "agachar": ["agachar"],
        "agachar2": ["b_idle2_agachar67", "agachar"],
        "agachar15": ["b_idle2_agachar33", "idle2"],
        "agachar25": ["b_agachar_defender33", "agachar"],
        "cair": ["cair"],
        "cair2": ["b_cair_levantar33", "cair"],
        "cair15": ["b_cair_levantar33", "cair"],
        "cair25": ["b_cair_levantar67", "levantar"],
        "levantar": ["levantar"],
        "levantar15": ["b_levantar_idle33", "levantar"],
        "levantar25": ["b_levantar_idle67", "idle"],
        "taunt": (["aponta"] if "aponta" in ded else []) + ["taunt"],
        "taunt2": ["b_taunt_idle33", "taunt"],
        "taunt15": ["b_taunt_idle33", "taunt"],
        "taunt25": ["b_taunt_idle67", "idle"],
        "vitoria": ["vitoria"],
        "vitoria2": ["b_vitoria_idle33", "vitoria"],
        "vitoria15": ["b_vitoria_idle33", "vitoria"],
        "vitoria25": ["b_vitoria_idle67", "idle"],
        "entrada": ["entrada"],
        "entrada15": ["b_entrada_idle33", "entrada"],
        "virar": ["andar2"], "virar2": ["andar"],
        "dash": ["correr"],
        "dash2": ["b_andar_correr67", "correr"],
        "dash3": ["correr"],
        "dash4": ["b_correr_pular33", "pular"],
        "esquiva": ["defender"], "esquiva2": ["agachar"],
        "esquiva3": ["b_agachar_defender67", "defender"],
        "tonto": ["apanhar"], "tonto2": ["idle2"],
        "tonto3": ["b_apanhar_idle67", "apanhar"],
        "dedicada": ded + ["especial"],
        "dedicada_prep": ded[::-1] + ["especial_prep"],
    }
    base = re.sub(r"(_[bcde])+$", "", sem)
    out = list(mapa.get(base, mapa.get(re.sub(r"\d+$", "", base),
                                       ["idle"])))
    if sem != base:  # variante _b/_c/_d/_e: pool da familia
        fam = re.sub(r"\d+$", "", base)
        out += [c for k, v in mapa.items()
                if re.sub(r"\d+$", "", k) == fam for c in v]
    vistos, res = set(), []
    for c in out:
        if c not in vistos:
            vistos.add(c)
            res.append(c)
    return res


def limpar_fragmentos(im):
    import numpy as np
    from scipy import ndimage
    a = np.array(im.getchannel("A"))
    rot, n = ndimage.label(a > 16)
    if n <= 1:
        return im
    tamanhos = ndimage.sum_labels(np.ones_like(rot), rot,
                                  index=np.arange(1, n + 1))
    manter = np.isin(rot, np.where(tamanhos >= 0.02 * tamanhos.max())[0] + 1)
    a = np.where(manter, a, 0).astype("uint8")
    im.putalpha(Image.fromarray(a))
    return im


def derivado(im, variante):
    sy, shear = [(0.985, 0.02), (1.015, -0.02), (0.975, -0.03),
                 (1.025, 0.03), (0.99, 0.04), (1.01, -0.04),
                 (0.98, -0.015), (1.02, 0.015)][variante % 8]
    w, h = im.size
    im = im.resize((w, max(8, round(h * sy))), Image.LANCZOS)
    im = im.transform((w + round(abs(shear) * h), im.height),
                      Image.AFFINE,
                      (1, shear, -shear * h if shear > 0 else 0, 0, 1, 0),
                      Image.BICUBIC)
    return im.crop(im.getchannel("A").getbbox())


def frac_conteudo(path):
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").point(
        lambda v: 255 if v > 10 else 0).getbbox()
    return (bb[3] - bb[1]) / im.height if bb else 0.0


def referencias(caminhos_por_chave):
    """Mediana da fracao de altura do conteudo dos 6 principais
    por slot. Piso contra o encolhimento herdado: slot que ja
    estava encolhido (conteudo pequeno no canvas) nao perpetua
    o tamanho errado -- a pose nova nasce na altura da mesma
    pose dos principais (proporcao igual a do Darkness)."""
    import statistics
    return {k: min(0.99, statistics.median(v))
            for k, v in caminhos_por_chave.items() if v}


def encaixar(fonte_im, antigo, ref_frac=None):
    """Mesmo canvas, mesma altura/base de conteudo; largura capa
    (pose larga encolhe proporcional, sem deformar). Se o slot
    antigo estava encolhido (fracao bem abaixo da mediana dos
    principais na mesma pose), a altura alvo sobe pra mediana,
    com os pes na base do canvas."""
    bb = antigo.getchannel("A").getbbox() or (0, 0, *antigo.size)
    alt, base_y = bb[3] - bb[1], bb[3]
    if ref_frac and ref_frac > alt / antigo.height + 0.03:
        alt = min(antigo.height, round(ref_frac * antigo.height))
        base_y = antigo.height
    im = fonte_im
    escala = alt / im.height
    largura_canvas = antigo.width
    if im.width * escala > antigo.width:
        if im.height * (antigo.width / im.width) < 0.75 * alt:
            # pose larga (2026-12-25): encolher pelo teto de
            # largura deixava o conteudo bem menor que a mesma
            # pose dos outros; o canvas alarga na proporcao e a
            # altura-alvo se mantem, sem deformar. No R36S a
            # largura exibida acompanha via LARG_POSE_LARGA no
            # main.c; no 3DS ela ja e proporcional ao canvas.
            largura_canvas = round(im.width * escala)
        else:
            escala = antigo.width / im.width
    im = im.resize((max(4, round(im.width * escala)),
                    max(4, round(im.height * escala))), Image.LANCZOS)
    tela = Image.new("RGBA", (largura_canvas, antigo.height),
                     (0, 0, 0, 0))
    tela.alpha_composite(im, ((largura_canvas - im.width) // 2,
                              base_y - im.height))
    return tela


class Folha:
    def __init__(self, mob, prefixo, dedicadas):
        self.dir = MOBILE / mob / "skin1"
        self.prefixo = prefixo
        self.dedicadas = dedicadas
        self.disponiveis = {p.stem[len(prefixo):]
                            for p in self.dir.glob(prefixo + "*.png")}
        self.usados = {}
        self.derivados = 0
        self._cache = {}

    def imagem(self, sem):
        cands = [c for c in candidatos(sem, self.dedicadas)
                 if c in self.disponiveis]
        fonte = next((c for c in cands if c not in self.usados), None)
        if fonte is None:
            fonte = cands[0]
        variante = self.usados.get(fonte, 0)
        if variante:
            self.derivados += 1
        self.usados[fonte] = variante + 1
        if fonte not in self._cache:
            im = Image.open(self.dir / f"{self.prefixo}{fonte}.png")
            im = limpar_fragmentos(im.convert("RGBA"))
            self._cache[fonte] = im.crop(im.getchannel("A").getbbox())
        im = self._cache[fonte]
        return derivado(im.copy(), variante) if variante else im.copy()


def regenerar(alvos, folha, refs=None, chave=None):
    """alvos: [(Path, semantica)] bases primeiro (sem _b/_c)."""
    def ordem(item):
        resto = item[1]
        return (2 if re.search(r"_[bcde]$", resto) else
                1 if re.search(r"(15|25)$", resto) else 0, str(item[0]))
    for alvo, sem in sorted(alvos, key=ordem):
        antigo = Image.open(alvo).convert("RGBA")
        ref = refs.get(chave(alvo)) if refs and chave else None
        encaixar(folha.imagem(sem), antigo, ref).save(alvo)
    vistos, repetidos = {}, 0
    for alvo, _ in alvos:
        h = hashlib.md5(alvo.read_bytes()).hexdigest()
        if h in vistos:
            repetidos += 1
            folha.derivados += 1
            im = Image.open(alvo).convert("RGBA")
            bb = im.getchannel("A").getbbox()
            encaixar(derivado(im.crop(bb), repetidos), im).save(
                alvo, optimize=True)
            h = hashlib.md5(alvo.read_bytes()).hexdigest()
        vistos[h] = alvo.name
    return len(vistos)


# ---------------- R36S ----------------
def fazer_r36s():
    base = RAIZ / "r36s-ports/aquela-galera"
    principais = ["guigo", "rodolpho", "nuscas", "alex", "piu",
                  "mushi"]
    por_pose = {}
    for nome in principais:
        for p in (base / "gamedata/sprites" / nome
                  / "skin1").glob("*.png"):
            por_pose.setdefault(p.name, []).append(
                frac_conteudo(p))
    refs = referencias(por_pose)
    for mob, pref, _n3, nome, ded in LUTADORES:
        folha = Folha(mob, pref, ded)
        destino = base / "gamedata/sprites" / nome / "skin1"
        alvos = [(p, p.stem) for p in destino.glob("*.png")]
        unicas = regenerar(alvos, folha, refs, lambda p: p.name)
        print(f"r36s {nome}: {len(alvos)} regenerados, "
              f"{folha.derivados} derivados declarados, "
              f"{len(folha.usados)} poses novas usadas, "
              f"{unicas} imagens unicas")
        # reempacota os zips-parte que o CI extrai (<=~12MB cada)
        partes = sorted((base / "tools").glob(
            f"sprites-{nome}-parte*.zip"))
        arquivos = sorted(destino.glob("*.png"))
        # mesmo numero de partes; reparte por tamanho acumulado
        n = len(partes)
        grupos, atual, tam = [], [], 0
        limite = sum(p.stat().st_size for p in arquivos) / n * 1.15
        for p in arquivos:
            atual.append(p)
            tam += p.stat().st_size
            if tam >= limite and len(grupos) < n - 1:
                grupos.append(atual)
                atual, tam = [], 0
        grupos.append(atual)
        for parte, grupo in zip(partes, grupos):
            with zipfile.ZipFile(parte, "w", zipfile.ZIP_DEFLATED) as z:
                for p in grupo:
                    z.write(p, f"gamedata/sprites/{nome}/skin1/{p.name}")
            print(f"  {parte.name}: {len(grupo)} png, "
                  f"{parte.stat().st_size} bytes")


# ---------------- 3DS ----------------
# f00-f59 genericos (semantica por FR_*; Alex f56-f59 e assinatura)
GENERICO = ["idle", "idle2", "idle3", "andar", "andar2", "andar3",
            "idle15", "correr", "correr2", "andar3", "correr3",
            "pular", "pular2", "pular25", "soco15", "soco",
            "chute15", "chute", "especial2", "especial", "hit",
            "hit2", "bloquear", "agachar", "cair2", "cair",
            "levantar", "taunt", "vitoria", "idle", "idle2_b",
            "idle3_b", "andar_b", "andar2_b", "correr_b", "correr2_b",
            "pular_b", "soco2", "chute2", "especial_b", "hit_b",
            "bloquear2", "agachar2", "cair_b", "taunt2", "vitoria2",
            "idle25", "andar25", "soco25", "chute25", "especial25",
            "pular25", "hit25", "bloquear25", "cair25", "levantar25",
            "agachar25", "taunt25", "vitoria25", "tonto"]
ASSINATURA = ["taunt", "dedicada_prep", "dedicada", "especial",
              "idle2", "idle", "taunt_b", "dedicada_prep_b",
              "dedicada_b", "especial_b", "idle2_b", "idle_b"]
TRANSICAO = {159: "correr_b", 160: "agachar15", 161: "agachar25",
             162: "bloquear15", 163: "bloquear25", 164: "pular15",
             165: "agachar_b", 166: "hit_b", 167: "cair_b",
             168: "levantar_b"}
DARKNESS_EXTRA = {179: "correr_b", 180: "correr2_b", 181: "dedicada_b",
                  182: "agachar_b", 183: "idle2_b", 184: "idle_b",
                  185: "cair_b", 186: "cair2_b", 187: "idle_b",
                  188: "andar_b", 189: "agachar2_b",
                  190: "bloquear_b", 191: "pular_b", 192: "tonto_b",
                  193: "cair_b", 194: "levantar_b"}
SOMBRA = {132: "idle", 133: "idle2", 134: "taunt", 135: "taunt_b",
          136: "andar", 137: "andar2", 138: "andar3", 139: "correr",
          140: "correr2", 141: "correr3", 142: "pular",
          143: "pular2", 144: "pular25", 145: "hit", 146: "hit2",
          147: "cair2", 148: "cair_b", 149: "cair", 150: "cair_b",
          151: "levantar", 152: "levantar25", 153: "agachar",
          154: "bloquear", 155: "virar", 156: "tonto",
          157: "dedicada", 158: "idle2_b", 169: "andar15",
          170: "correr15", 171: "pular15", 172: "agachar_b",
          173: "agachar15", 174: "agachar25", 175: "bloquear15",
          176: "bloquear25", 177: "virar_b", 178: "hit_b"}
VAR = ["cair_b", "agachar2_b", "cair2_b", "cair15", "pular15",
       "pular2_b", "hit_b", "cair_c", "pular_b", "levantar_b",
       "idle2_b", "idle15", "agachar_b", "agachar15", "chute15",
       "hit15", "taunt_c", "dedicada_prep_c", "dedicada_c",
       "especial_c", "idle2_c", "idle_c", "pular_c", "chute2_b",
       "idle3_b", "andar2_b", "tonto_b", "andar_b", "hit2_b",
       "chute_b", "hit_c", "bloquear_b", "andar_c", "andar3_b",
       "andar2_c", "correr_b", "pular25", "idle2_c", "taunt_b",
       "dedicada_prep_b", "dedicada_b", "especial_b", "idle2_b",
       "idle_b", "idle_c", "cair_d", "correr_c", "idle2_d",
       "correr_d", "cair_e", "soco15", "soco_b", "soco2_b",
       "chute2_c", "bloquear2_b", "vitoria2_b", "soco25",
       "especial15", "levantar15", "especial2_b", "dedicada_c"]
MEIO_G = ["cair_b", "cair15", "dash2", "tonto2", "hit_b", "taunt_b",
          "vitoria_b", "andar_b", "andar2_b", "andar3_b", "idle_b",
          "taunt_c", "agachar_b", "cair25"]
MEIO_T = ["cair_c", "correr_b", "hit_c", "taunt_d", "vitoria_c",
          "andar_c", "andar2_c", "idle_c", "idle2_c", "agachar_c",
          "bloquear_c", "levantar_c"]
MEIO_EXTRA = ["correr15", "correr25", "andar15", "andar25",
              "correr_b", "andar_b", "correr_c", "andar_c"]


def chave_3ds(p):
    m = re.match(r"meio_.+_(\d+)$", p.stem)
    if m:
        return "meio_" + m.group(1)
    return p.stem.split("_", 1)[1] if "_" in p.stem else p.stem


def fazer_3ds():
    base = RAIZ / "jogo-luta-3ds/3ds"
    gfx = base / "gfx"
    principais = ["darkness", "batuta", "nuscas", "alex", "piu",
                  "mushi"]
    por_slot = {}
    for nome in principais:
        for padrao in (f"{nome}_f*.png", f"{nome}_var*.png",
                       f"meio_{nome}_*.png"):
            for p in gfx.glob(padrao):
                por_slot.setdefault(chave_3ds(p), []).append(
                    frac_conteudo(p))
    refs = referencias(por_slot)
    for mob, pref, nome, _nr, ded in LUTADORES:
        folha = Folha(mob, pref, ded)
        alvos = []
        for p in sorted(gfx.glob(f"{nome}_f*.png")):
            n = int(re.search(r"_f(\d+)", p.stem).group(1))
            if nome == "sombra":
                sem = SOMBRA[n]
            elif nome == "alex" and 56 <= n <= 67:
                sem = ASSINATURA[n - 56]
            elif n < 60:
                sem = GENERICO[n]
            elif n <= 71:
                sem = ASSINATURA[n - 60]
            elif n in TRANSICAO:
                sem = TRANSICAO[n]
            else:
                sem = DARKNESS_EXTRA[n]
            alvos.append((p, sem))
        for p in sorted(gfx.glob(f"{nome}_var*.png")):
            n = int(re.search(r"_var(\d+)", p.stem).group(1))
            alvos.append((p, VAR[n % len(VAR)]))
        meios = sorted(gfx.glob(f"meio_{nome}_*.png"))
        for i, p in enumerate(meios):
            if nome == "sombra":
                sem = (MEIO_G[i] if i < 14 else MEIO_EXTRA[i - 14])
            elif i < 14:
                sem = MEIO_G[i]
            elif i < 26:
                sem = MEIO_T[i - 14]
            else:
                sem = MEIO_EXTRA[i - 26]
            alvos.append((p, sem))
        unicas = regenerar(alvos, folha, refs, chave_3ds)
        # retrato: recorte quadrado centrado na cabeca do idle
        # novo, mesmo canvas/fundo do retrato anterior
        import numpy as np
        alvo = gfx / f"retrato_{nome}.png"
        antigo = Image.open(alvo).convert("RGBA")
        fundo = antigo.getpixel((2, 2))
        im = folha.imagem("idle")
        a = np.array(im.getchannel("A")) > 16
        topo = int(np.argmax(a.any(axis=1)))
        faixa = a[topo:topo + round(im.height * 0.22)]
        cx = int(np.where(faixa)[1].mean())
        lado = round(im.height * 0.42)
        x0 = max(0, min(im.width - lado, cx - lado // 2))
        y0 = max(0, topo - round(lado * 0.08))
        busto = im.crop((x0, y0, x0 + lado, y0 + lado))
        busto = busto.resize(antigo.size, Image.LANCZOS)
        tela = Image.new("RGBA", antigo.size, fundo)
        tela.alpha_composite(busto, (0, 0))
        tela.save(alvo)
        print(f"3ds {nome}: {len(alvos)} frames + retrato, "
              f"{folha.derivados} derivados declarados, "
              f"{len(folha.usados)} poses novas usadas, "
              f"{unicas} imagens unicas")
    # gfx.zip (1616 entradas gfx/) + partes byte a byte
    entradas = sorted(p for p in gfx.iterdir() if p.is_file())
    with zipfile.ZipFile(base / "gfx.zip", "w",
                         zipfile.ZIP_DEFLATED) as z:
        for p in entradas:
            z.write(p, f"gfx/{p.name}")
    dados = (base / "gfx.zip").read_bytes()
    metade = len(dados) // 2
    (base / "tools/gfx.zip.parte1").write_bytes(dados[:metade])
    (base / "tools/gfx.zip.parte2").write_bytes(dados[metade:])
    print(f"gfx.zip: {len(entradas)} entradas, {len(dados)} bytes, "
          f"sha256 {hashlib.sha256(dados).hexdigest()}")


if __name__ == "__main__":
    if sys.argv[1:] == ["r36s"]:
        fazer_r36s()
    elif sys.argv[1:] == ["3ds"]:
        fazer_3ds()
    else:
        sys.exit("uso: gerar_paridade_video.py 3ds|r36s")
