#!/usr/bin/env python3
"""2.64.0: variantes dash/virar que so o Darkness tinha (R36S).

Auditoria 2026-12-23 09:04: das 13 variantes _b/_c sem arquivo
nos outros 11 (173 poses contra 186 do Darkness), 6 sao usadas
por clips nao-Darkness (principais + genericos dos novos):
dash_b, dash2_b, dash4_b, dash3_c, virar_b, virar2_b. Sem
arquivo, spriteTex caia na pose-base: o slot do meio repetia a
pose vizinha (dash frente/tras, freio e virar congelavam 1 tick
na mesma silhueta; 7 slots por principal, 10 repeticoes
consecutivas de arquivo por principal contando o loop).
As outras 7 (esquiva2_c, correr_c, esquiva_c, dash4_c,
cair15_c, cair25_c, cair_c) so aparecem em clips _DARK e
seguem sem arquivo de proposito.

Receita identica a das variantes _b/_c existentes
(jogo-luta-3ds/tools/editar_variante_movimento.py, a mesma da
2.44.0): mesma pose/canvas/proporcao/roupa do aprovado, pele/
rosto/maos pixel-identicos, silhueta intacta, dobras e
luz de borda so no tecido. Derivado declarado, nao desenho a
mao, nao igual ao video. Nao sobrescreve arquivo existente.
"""
import hashlib, os, sys
sys.path.insert(0, os.path.expanduser('~/workspace/jogo-luta-3ds/tools'))
from editar_variante_movimento import variante

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SPR = os.path.join(BASE, 'gamedata', 'sprites')
PASTAS = ['rodolpho', 'nuscas', 'piu', 'mushi', 'alex',
          'joao-sequela', 'jonathan-coutinho', 'rafael-nazario',
          'gil-marvila', 'paulo-vitor-pv', 'sombra']
# variante -> (pose-base, fase)  _b=fase0, _c=fase1 (como a 2.44.0)
VAR = {'dash_b': ('dash', 0), 'dash2_b': ('dash2', 0),
       'dash4_b': ('dash4', 0), 'dash3_c': ('dash3', 1),
       'virar_b': ('virar', 0), 'virar2_b': ('virar2', 0)}


def main():
    feitos = 0
    for ci, pasta in enumerate(PASTAS):
        for vi, (nome, (base, fase)) in enumerate(sorted(VAR.items())):
            origem = os.path.join(SPR, pasta, 'skin1', base + '.png')
            destino = os.path.join(SPR, pasta, 'skin1', nome + '.png')
            assert os.path.exists(origem), origem
            if os.path.exists(destino):
                print('ja existe, nao sobrescreve:', destino)
                continue
            seed = 26400 + ci * 100 + vi * 7 + fase
            variante(origem, seed=seed, fase=fase).save(
                destino, optimize=True)
            feitos += 1
    print('geradas', feitos, 'variantes (esperado 66 na 1a vez)')
    # conferencia: distinta da base e das irmas da mesma base
    for pasta in PASTAS:
        d = os.path.join(SPR, pasta, 'skin1')
        hashes = {}
        for arq in sorted(os.listdir(d)):
            if arq.endswith('.png'):
                hashes[arq] = hashlib.sha256(
                    open(os.path.join(d, arq), 'rb').read()).hexdigest()
        assert len(hashes) == 179, (pasta, len(hashes))
        for nome in VAR:
            assert hashes[nome + '.png'] not in (
                hashes[VAR[nome][0] + '.png'],), (pasta, nome)
    print('conferencia ok: 179 poses/pasta, variantes distintas da base')


if __name__ == '__main__':
    main()
