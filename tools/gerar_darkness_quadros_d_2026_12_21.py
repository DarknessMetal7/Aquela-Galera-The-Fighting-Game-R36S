#!/usr/bin/env python3
# Aquela Galera - The Fighting Game (R36S/R36H), Darkness, 2026-12-21.
# Direcao D escolhida pelo Guigo (21:06 -03): sombreado aprovado com
# MAIS contraste de movimento -- cabelo e dobras mais marcados, leitura
# mais arcade, so nos quadros novos (aprovados nao mudam).
# 1) Gera 4 quadros *_b novos de ESPECIAL (prioridade): especial25,
#    soco, soco2, soco15, com o mesmo desenho de cachos/dobras dos 24
#    existentes (gerar_darkness_quadros_b_2026_12_21.gera).
# 2) Passe D nos 28 *_b: amplifica o desenho novo (diferenca vs base)
#    x1,9 e reforca o roxo onde o traco novo caiu. Alfa identico ao
#    aprovado, pele (rosto/maos em garra) pixel-identica, silhueta e
#    ancora intactas, magrinho, uma skin, sem punho fechado/projetil.
# Backup dos 24 anteriores: tools/backup-darkness-d-2026-12-21/.
import hashlib, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_darkness_quadros_b_2026_12_21 import gera, QUADROS, BASE

NOVOS = {
    "especial25": ((.38, .17, .17, .15), (.30, .68, .20, .21), 157),
    "soco":       ((.38, .25, .14, .16), (.30, .58, .22, .22), 163),
    "soco2":      ((.38, .17, .17, .15), (.30, .68, .20, .21), 167),
    "soco15":     ((.38, .17, .17, .15), (.30, .68, .20, .21), 173),
}

def passe_d(nome):
    base = np.array(Image.open(os.path.join(BASE, nome + ".png"))
                    .convert("RGBA")).astype(int)
    novo = np.array(Image.open(os.path.join(BASE, nome + "_b.png"))
                    .convert("RGBA")).astype(int)
    dif = novo[:, :, :3] - base[:, :, :3]
    tocado = np.abs(dif).max(2) > 4
    saida = base.copy()
    # contraste de movimento: o traco novo fica ~2x mais marcado
    saida[:, :, :3] = np.clip(base[:, :, :3] + dif * 1.9, 0, 255)
    # roxo do cabelao mais vivo onde o desenho novo caiu
    roxo = tocado & (base[:, :, 2] > base[:, :, 1] + 4)
    s = saida[:, :, :3].astype(float)
    s[roxo, 2] = np.clip(s[roxo, 2] * 1.22 + 6, 0, 255)
    s[roxo, 0] = np.clip(s[roxo, 0] * 1.10, 0, 255)
    saida[:, :, :3] = s.astype(int)
    saida[~tocado] = base[~tocado]          # fora do traco: aprovado
    saida[:, :, 3] = base[:, :, 3]          # silhueta identica
    pele = (base[:, :, 3] > 160) & (base[:, :, 0] > 105) & \
        (base[:, :, 0] > base[:, :, 1] + 22) & \
        (base[:, :, 1] > base[:, :, 2] + 8)
    assert (saida[pele] == base[pele]).all(), nome + ": pele mudou"
    destino = os.path.join(BASE, nome + "_b.png")
    Image.fromarray(saida.astype("uint8")).save(destino)
    editados = int((np.abs(saida[:, :, :3] - base[:, :, :3])
                    .max(2) > 12).sum())
    h = hashlib.sha256(open(destino, "rb").read()).hexdigest()[:10]
    print(f"{nome}_b D pixels_editados={editados} hash={h}")
    return h

if __name__ == "__main__":
    for n, v in NOVOS.items():
        gera(n, *v)
    hashes = [passe_d(n) for n in list(QUADROS) + list(NOVOS)]
    assert len(set(hashes)) == len(hashes) == 28
    print("OK 28 quadros *_b na direcao D (24 + 4 novos de especial)")
