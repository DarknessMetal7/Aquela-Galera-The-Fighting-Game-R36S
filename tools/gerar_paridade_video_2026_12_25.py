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
Uso: gerar_paridade_video.py 3ds|r36s|triplo-3ds|triplo-r36s
(triplo-*: so o overlay das 264 poses t_* do Mobile
0.250.0 nos slots variante/meio, sem regenerar o resto)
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


# ---------------- TRIPLO 2026-12-25 (Mobile 0.250.0) ----------------
# As 24 poses intermediarias t_* por lutador (264 nos 11, Jhonatan
# fora) que o Mobile integrou na 0.250.0 e o 3DS/R36S nao tinham
# (0/24 presentes/mapeadas em cada um na auditoria). Paridade pelo
# mesmo caminho da paridade video: a pose t_* entra na IMAGEM de um
# slot variante/meio existente da mesma familia semantica (slot
# derivado/blend, como o Mobile trocou um slot blend do clip),
# sem token/clip/tick/caixa/dano/save novo. Escala pela fracao de
# conteudo do canvas (altura da pose relativa ao idle 440 do
# Mobile), pes na base do slot; pose larga alarga o canvas ate
# 2,2x (R36S: permille LARG_POSE_LARGA multiplicado pelo mesmo
# fator, emitido no manifesto pra tabela do main.c) e o resto
# encolhe proporcional, sem deformar. Derivado declarado: folha
# gerada da referencia aprovada, nao desenho a mao nem igual ao
# video. Manifesto com hash antes/depois em
# tools/triplo-paridade-2026-12-25.json de cada repo; reaplicar
# sem regenerar nao mexe (hash confere com o manifesto).
TRIPLO_POSES = {
    "guigo": "idle_virada andar_passagem correr_impulso dash_frente "
             "backdash pular_topo cair_descida aterrissar "
             "garra_horizontal garra_cruzada garra_baixa "
             "garra_subindo chute_joelho chute_alto varrida "
             "chute_aereo especial_carga especial_disparo "
             "super_carga super_explosao apanhar_leve "
             "apanhar_pesado levantar_ajoelhado vitoria_garra",
    "rodolpho": "idle_baixo andar_passagem andar_calcanhar "
                "correr_aereo dash_frente backdash "
                "pular_antecipacao pular_topo aterrissar "
                "andar_agachado defender_impacto rolamento_meio "
                "soco_prep soco_extensao soco_recupera ombrada_prep "
                "ombrada_meio varrida chute_aereo sismico_impacto "
                "uppercut_meio apanhar_leve apanhar_pesado "
                "levantar_ajoelhado",
    "nuscas": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
              "dash_frente backdash pular_antecipacao pular_topo "
              "aterrissar andar_agachado defender_impacto "
              "rolamento_meio soco_prep soco_extensao soco_recupera "
              "giro_inicio giro_meio varrida chute_aereo "
              "especial_meio super_subindo apanhar_leve "
              "apanhar_pesado levantar_ajoelhado",
    "alex": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
            "dash_frente backdash pular_antecipacao pular_topo "
            "aterrissar andar_agachado defender_impacto "
            "rolamento_meio soco_prep soco_meio soco_recupera "
            "corte_prep corte_subindo soco_aereo chute_joelho "
            "varrida chute_aereo apanhar_leve apanhar_pesado "
            "levantar_ajoelhado",
    "piu": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
           "dash_frente backdash pular_antecipacao pular_topo "
           "aterrissar andar_agachado defender_impacto "
           "rolamento_meio soco_prep soco_meio soco_recupera "
           "especial_carga uppercut_musical soco_aereo chute_joelho "
           "varrida chute_aereo apanhar_leve apanhar_pesado "
           "levantar_ajoelhado",
    "mushi": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
             "dash_frente backdash pular_antecipacao pular_topo "
             "aterrissar andar_agachado defender_impacto "
             "rolamento_meio palma_estendendo palma_recupera "
             "agarrao_fechando projecao_meio palma_dupla_prep "
             "palma_aerea chute_joelho varrida chute_aereo "
             "apanhar_leve apanhar_pesado levantar_ajoelhado",
    "sombra": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
              "dash_frente backdash pular_antecipacao pular_topo "
              "aterrissar andar_agachado defender_impacto "
              "rolamento_meio garra_prep garra_meio garra_recupera "
              "garra_baixa garra_subindo garra_aerea chute_joelho "
              "varrida chute_aereo apanhar_leve apanhar_pesado "
              "levantar_ajoelhado",
    "rafael": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
              "dash_frente backdash pular_antecipacao pular_topo "
              "aterrissar andar_agachado defender_impacto "
              "rolamento_meio palma_prep palma_meio palma_recupera "
              "palma_baixa palma_subindo palma_aerea chute_joelho "
              "varrida chute_aereo apanhar_leve apanhar_pesado "
              "levantar_ajoelhado",
    "gil": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
           "dash_frente backdash pular_antecipacao pular_topo "
           "aterrissar andar_agachado defender_impacto "
           "rolamento_meio soco_prep soco_meio soco_recupera "
           "palma_baixa uppercut_subindo soco_aereo chute_joelho "
           "varrida chute_aereo apanhar_leve apanhar_pesado "
           "levantar_ajoelhado",
    "joao": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
            "dash_frente backdash pular_antecipacao pular_topo "
            "aterrissar andar_agachado defender_impacto "
            "rolamento_meio soco_prep soco_meio soco_recupera "
            "palma_baixa uppercut_subindo soco_aereo chute_joelho "
            "varrida chute_aereo apanhar_leve apanhar_pesado "
            "levantar_ajoelhado",
    "pv": "idle_baixo andar_passagem andar_calcanhar correr_aereo "
          "dash_frente backdash pular_antecipacao pular_topo "
          "aterrissar andar_agachado defender_impacto rolamento_meio "
          "soco_prep soco_meio soco_recupera palma_baixa "
          "uppercut_subindo soco_aereo chute_joelho varrida "
          "chute_aereo apanhar_leve apanhar_pesado "
          "levantar_ajoelhado",
}
# pose t_* -> slot variante do R36S (dash2=voo frente, dash3=voo tras
# nos clips CLIP_DASH_*; pouso le agachar2_b, rolamento esquiva2_c)
TRIPLO_SLOT_R36S = {
    "idle_baixo": "idle15_b", "idle_virada": "idle15_b",
    "andar_passagem": "andar15_b", "andar_calcanhar": "andar25_b",
    "correr_aereo": "correr15_b", "correr_impulso": "correr_b",
    "dash_frente": "dash2_b", "backdash": "dash3_b",
    "pular_antecipacao": "pular15_b", "pular_topo": "pular25_b",
    "aterrissar": "agachar2_b", "andar_agachado": "agachar15_c",
    "defender_impacto": "bloquear15_b", "rolamento_meio": "esquiva2_c",
    "soco_prep": "soco15_b", "palma_prep": "soco15_b",
    "garra_prep": "soco15_b", "palma_dupla_prep": "soco15_b",
    "soco_meio": "soco25_b", "soco_extensao": "soco25_b",
    "palma_meio": "soco25_b", "garra_meio": "soco25_b",
    "palma_estendendo": "soco25_b", "garra_horizontal": "soco25_b",
    "soco_recupera": "soco_b", "palma_recupera": "soco_b",
    "garra_recupera": "soco_b", "garra_cruzada": "soco_b",
    "soco_aereo": "soco_c", "palma_aerea": "soco_c",
    "garra_aerea": "soco_c", "uppercut_meio": "soco_c",
    "palma_baixa": "agachar_b", "garra_baixa": "agachar_b",
    "palma_subindo": "soco2_b", "garra_subindo": "soco2_b",
    "corte_subindo": "soco2_b", "uppercut_subindo": "soco2_b",
    "uppercut_musical": "especial25_b",
    "ombrada_prep": "especial15_b", "giro_inicio": "especial15_b",
    "corte_prep": "especial15_b", "especial_carga": "especial15_b",
    "agarrao_fechando": "especial15_b",
    "ombrada_meio": "especial25_b", "giro_meio": "especial25_b",
    "especial_disparo": "especial25_b", "projecao_meio": "especial25_b",
    "sismico_impacto": "especial_b", "especial_meio": "especial_b",
    "super_carga": "especial_b", "super_explosao": "especial2_b",
    "super_subindo": "especial2_b",
    "chute_joelho": "chute_b", "chute_alto": "chute3_b",
    "varrida": "chute15_b", "chute_aereo": "chute25_b",
    "apanhar_leve": "hit15_b", "apanhar_pesado": "hit25_b",
    "levantar_ajoelhado": "levantar15_b", "cair_descida": "cair15_b",
    "vitoria_garra": "vitoria15_b",
}
# pose t_* -> slot var/meio do 3DS; nomes soco_*/esp_*/etc resolvem
# pra var44+ (demais) ou var50+ (Darkness) pelo imgLut
TRIPLO_SLOT_3DS = {
    "idle_baixo": ("var", 43), "idle_virada": ("var", 43),
    "andar_passagem": ("meio", 7), "andar_calcanhar": ("meio", 8),
    "correr_aereo": ("var", 35), "correr_impulso": ("var", 35),
    "dash_frente": ("meio", 2), "backdash": ("meio", 19),
    "pular_antecipacao": ("var", 4), "pular_topo": ("var", 36),
    "aterrissar": ("var", 1), "andar_agachado": ("var", 13),
    "defender_impacto": ("var", 31), "rolamento_meio": ("meio", 3),
    "soco_prep": ("soco_ant",), "palma_prep": ("soco_ant",),
    "garra_prep": ("soco_ant",), "palma_dupla_prep": ("soco_ant",),
    "soco_meio": ("soco_meio",), "soco_extensao": ("soco_meio",),
    "palma_meio": ("soco_meio",), "garra_meio": ("soco_meio",),
    "palma_estendendo": ("soco_meio",),
    "garra_horizontal": ("soco_meio",),
    "soco_recupera": ("soco",), "palma_recupera": ("soco",),
    "garra_recupera": ("soco",), "garra_cruzada": ("soco",),
    "soco_aereo": ("soco2",), "palma_aerea": ("soco2",),
    "garra_aerea": ("soco2",), "uppercut_meio": ("soco2",),
    "palma_baixa": ("var", 12), "garra_baixa": ("var", 12),
    "palma_subindo": ("var", 40), "garra_subindo": ("var", 40),
    "corte_subindo": ("var", 40), "uppercut_subindo": ("var", 40),
    "uppercut_musical": ("var", 40),
    "ombrada_prep": ("var", 17), "giro_inicio": ("var", 17),
    "corte_prep": ("var", 17), "ombrada_meio": ("var", 18),
    "giro_meio": ("var", 18), "agarrao_fechando": ("var", 18),
    "projecao_meio": ("var", 39),
    "especial_carga": ("esp_ant",), "especial_disparo": ("esp_meio",),
    "sismico_impacto": ("esp_meio",), "especial_meio": ("esp_meio",),
    "super_carga": ("var", 19), "super_explosao": ("var", 41),
    "super_subindo": ("var", 41),
    "chute_joelho": ("var", 29), "chute_alto": ("chute2",),
    "varrida": ("var", 14), "chute_aereo": ("var", 23),
    "apanhar_leve": ("var", 15), "apanhar_pesado": ("var", 30),
    "levantar_ajoelhado": ("levantar_meio",),
    "cair_descida": ("var", 3), "vitoria_garra": ("vitoria2",),
}
TRIPLO_CH_R36S = {"guigo": 0, "rodolpho": 1, "nuscas": 2, "piu": 3,
                  "mushi": 4, "alex": 5, "joao-sequela": 6,
                  "rafael-nazario": 8, "gil-marvila": 9,
                  "paulo-vitor-pv": 10, "sombra": 11}


def _slot_3ds(slot, darkness):
    base = 50 if darkness else 44
    mapa = {"soco_ant": base, "soco": base + 1, "soco2": base + 2,
            "chute2": base + 3, "vitoria2": base + 5,
            "soco_meio": base + 6, "esp_meio": base + 7,
            "levantar_meio": base + 8, "esp_ant": base + 9}
    if slot[0] in mapa:
        return ("var", mapa[slot[0]])
    return slot


def _encaixar_triplo(fonte, antigo, frac_ref):
    """Pose t_* no slot: altura de conteudo = fracao do canvas
    igual a altura da pose relativa ao idle 440 do Mobile
    (frac_ref = fracao de conteudo do idle do lutador no slot),
    pes na base antiga; largura alarga o canvas ate 2,2x e o
    excedente encolhe proporcional. Devolve (imagem, fator)."""
    bb = antigo.getchannel("A").getbbox() or (0, 0, *antigo.size)
    base_y = bb[3]
    alt = antigo.height * frac_ref * fonte.height / 440.0
    escala = alt / fonte.height
    if fonte.height * escala > base_y:
        escala = base_y / fonte.height
    largura = fonte.width * escala
    fator = 1.0
    if largura > antigo.width:
        fator = min(2.2, largura / antigo.width)
        if largura > antigo.width * fator:
            escala *= antigo.width * fator / largura
            largura = antigo.width * fator
    im = fonte.resize((max(4, round(fonte.width * escala)),
                       max(4, round(fonte.height * escala))),
                      Image.LANCZOS)
    tela = Image.new("RGBA", (round(antigo.width * fator),
                              antigo.height), (0, 0, 0, 0))
    tela.alpha_composite(im, ((tela.width - im.width) // 2,
                              base_y - im.height))
    return tela, fator


def _triplo_um(mob, alvos, frac_ref, registros, anteriores):
    """alvos: [(pose, Path destino, rotulo slot)]."""
    feitos = 0
    for pose, destino, rotulo in alvos:
        chave = f"{mob}/{rotulo}"
        atual = hashlib.md5(destino.read_bytes()).hexdigest()
        antes_reg = anteriores.get(chave)
        if antes_reg and antes_reg.get("depois") == atual:
            registros[chave] = antes_reg
            continue
        fonte = Image.open(MOBILE / mob / "skin1"
                           / f"t_{pose}.png").convert("RGBA")
        fonte = limpar_fragmentos(fonte)
        fonte = fonte.crop(fonte.getchannel("A").getbbox())
        antigo = Image.open(destino).convert("RGBA")
        tela, fator = _encaixar_triplo(fonte, antigo, frac_ref)
        tela.save(destino, optimize=True)
        reg = {"pose": f"t_{pose}", "slot": rotulo,
               "arquivo": destino.name,
               "canvas_antes": list(antigo.size),
               "canvas_depois": list(tela.size),
               "fator_largura": round(fator, 4),
               "antes": (antes_reg or {}).get("antes", atual),
               "depois": hashlib.md5(
                   destino.read_bytes()).hexdigest()}
        if antes_reg and "permille_base" in antes_reg:
            reg["permille_base"] = antes_reg["permille_base"]
        registros[chave] = reg
        feitos += 1
    return feitos


def _manifesto_triplo(caminho):
    import json
    if caminho.exists():
        return json.loads(caminho.read_text()).get("slots", {})
    return {}


def _gravar_manifesto_triplo(caminho, plataforma, registros):
    import json
    dados = {"data": "2026-12-25", "plataforma": plataforma,
             "fonte": "Mobile 0.250.0 t_* (24 por lutador, 264)",
             "lutadores": 11, "poses_por_lutador": 24,
             "total": len(registros), "slots": registros}
    caminho.write_text(json.dumps(dados, ensure_ascii=False,
                                  indent=1, sort_keys=True) + "\n")


def aplicar_triplo_r36s(reempacotar=True):
    base = RAIZ / "r36s-ports/aquela-galera"
    manifesto = base / "tools/triplo-paridade-2026-12-25.json"
    anteriores = _manifesto_triplo(manifesto)
    registros = {}
    # permille base da tabela atual (1a aplicacao) ou do manifesto
    main_c = (base / "src/main.c").read_text()
    bloco = re.search(r"LARG_POSE_LARGA\[\]\[3\] = \{(.*?)\};",
                      main_c, re.S).group(1)
    larg = {(int(a), int(b)): int(c) for a, b, c in
            re.findall(r"\{(\d+),(\d+),(\d+)\}", bloco)}
    nomes_pose = re.findall(
        r'"([a-z0-9_]+)"',
        re.search(r"POSE_NAME\[NPOSE\] = \{(.*?)\};",
                  main_c, re.S).group(1))
    for mob, _pref, _n3, nome, _ded in LUTADORES:
        destino_dir = base / "gamedata/sprites" / nome / "skin1"
        idle = Image.open(destino_dir / "idle.png").convert("RGBA")
        bb = idle.getchannel("A").getbbox()
        frac_ref = (bb[3] - bb[1]) / idle.height
        alvos = [(pose, destino_dir
                  / f"{TRIPLO_SLOT_R36S[pose]}.png",
                  TRIPLO_SLOT_R36S[pose])
                 for pose in TRIPLO_POSES[mob].split()]
        assert len({a[2] for a in alvos}) == 24, mob
        feitos = _triplo_um(mob, alvos, frac_ref, registros,
                            anteriores)
        for pose, _dst, rotulo in alvos:
            reg = registros[f"{mob}/{rotulo}"]
            ch = TRIPLO_CH_R36S[nome]
            pose_idx = nomes_pose.index(rotulo)
            base_perm = reg.get("permille_base",
                                larg.get((ch, pose_idx), 1000))
            reg["permille_base"] = base_perm
            reg["ch"] = ch
            reg["pose_idx"] = pose_idx
            reg["permille"] = round(base_perm
                                    * reg["fator_largura"])
        print(f"triplo r36s {nome}: 24 poses mapeadas, "
              f"{feitos} slots regravados")
        if reempacotar and feitos:
            partes = sorted((base / "tools").glob(
                f"sprites-{nome}-parte*.zip"))
            arquivos = sorted(destino_dir.glob("*.png"))
            n = len(partes)
            grupos, atual, tam = [], [], 0
            limite = sum(p.stat().st_size
                         for p in arquivos) / n * 1.15
            for p in arquivos:
                atual.append(p)
                tam += p.stat().st_size
                if tam >= limite and len(grupos) < n - 1:
                    grupos.append(atual)
                    atual, tam = [], 0
            grupos.append(atual)
            for parte, grupo in zip(partes, grupos):
                with zipfile.ZipFile(parte, "w",
                                     zipfile.ZIP_DEFLATED) as z:
                    for p in grupo:
                        z.write(p, f"gamedata/sprites/{nome}"
                                   f"/skin1/{p.name}")
                print(f"  {parte.name}: {len(grupo)} png, "
                      f"{parte.stat().st_size} bytes")
    _gravar_manifesto_triplo(manifesto, "r36s", registros)
    # tabela LARG_POSE_LARGA mesclada pra colar no main.c
    mesclada = dict(larg)
    for reg in registros.values():
        if reg["permille"] > 1000:
            mesclada[(reg["ch"], reg["pose_idx"])] = reg["permille"]
    entradas = sorted((a, b, c) for (a, b), c in mesclada.items())
    print(f"LARG_POSE_LARGA mesclada: {len(entradas)} entradas "
          f"(sombra {sum(1 for a, _b, _c in entradas if a == 11)})")
    for i in range(0, len(entradas), 6):
        print("  " + " ".join("{%d,%d,%d}," % e
                              for e in entradas[i:i + 6]))
    return registros


def aplicar_triplo_3ds(reempacotar=True):
    base = RAIZ / "jogo-luta-3ds/3ds"
    gfx = base / "gfx"
    manifesto = base / "tools/triplo-paridade-2026-12-25.json"
    anteriores = _manifesto_triplo(manifesto)
    registros = {}
    total_feitos = 0
    for mob, _pref, nome, _nr, _ded in LUTADORES:
        idle = Image.open(gfx / f"{nome}_var43.png").convert("RGBA")
        bb = idle.getchannel("A").getbbox()
        frac_ref = (bb[3] - bb[1]) / idle.height
        alvos = []
        for pose in TRIPLO_POSES[mob].split():
            tipo, idx = _slot_3ds(TRIPLO_SLOT_3DS[pose],
                                  nome == "darkness")
            arquivo = (f"{nome}_var{idx:02d}.png" if tipo == "var"
                       else f"meio_{nome}_{idx:02d}.png")
            alvos.append((pose, gfx / arquivo, arquivo[:-4]))
        assert len({a[2] for a in alvos}) == 24, mob
        feitos = _triplo_um(mob, alvos, frac_ref, registros,
                            anteriores)
        total_feitos += feitos
        print(f"triplo 3ds {nome}: 24 poses mapeadas, "
              f"{feitos} slots regravados")
    _gravar_manifesto_triplo(manifesto, "3ds", registros)
    if reempacotar and total_feitos:
        entradas = sorted(p for p in gfx.iterdir() if p.is_file())
        with zipfile.ZipFile(base / "gfx.zip", "w",
                             zipfile.ZIP_DEFLATED) as z:
            for p in entradas:
                z.write(p, f"gfx/{p.name}")
        dados = (base / "gfx.zip").read_bytes()
        metade = len(dados) // 2
        (base / "tools/gfx.zip.parte1").write_bytes(dados[:metade])
        (base / "tools/gfx.zip.parte2").write_bytes(dados[metade:])
        print(f"gfx.zip: {len(entradas)} entradas, {len(dados)} "
              f"bytes, sha256 {hashlib.sha256(dados).hexdigest()}")
    return registros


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
    aplicar_triplo_r36s()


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
    aplicar_triplo_3ds(reempacotar=False)
    # gfx.zip + partes byte a byte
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
    elif sys.argv[1:] == ["triplo-r36s"]:
        aplicar_triplo_r36s()
    elif sys.argv[1:] == ["triplo-3ds"]:
        aplicar_triplo_3ds()
    else:
        sys.exit("uso: gerar_paridade_video.py "
                 "3ds|r36s|triplo-3ds|triplo-r36s")
