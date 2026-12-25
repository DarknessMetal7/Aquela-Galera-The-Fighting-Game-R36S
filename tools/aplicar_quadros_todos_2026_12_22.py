#!/usr/bin/env python3
"""Aquela Galera - The Fighting Game / R36S v2.44.0 (2026-12-22).

Autorizacao do Guigo: Darkness escolhe o melhor que falta.
Paridade com Mobile 0.163.0: variantes *_b/_c/_d/_e que so o
Darkness tinha ganham arquivo em TODOS os lutadores (movimento
secundario da mesma pose aprovada, pele/rosto/maos identicos,
direcao aprovada de cada um; novos provisorios idem), 10 poses
novas pras bases sem variante, e TODOS os clips religados pra
zerar transicao na mesma pose. So o token da pose muda:
dy/escala/rot/ghost/dx, frame data, dano, caixas, save, PvP e
replay intactos. TEX_MAX 230->320 (par residente com variantes
nos dois lados; bytes medidos em medir_cache.py, aparelho prova).
Honestidade: intermediario derivado, nao desenho a mao do video.
"""
import os, re, sys, collections
sys.path.insert(0, os.path.expanduser('~/workspace/jogo-luta-3ds/tools'))
from editar_variante_movimento import variante

R36 = os.path.expanduser('~/workspace/r36s-ports/aquela-galera')
SRC = f'{R36}/src/main.c'
SPR = f'{R36}/gamedata/sprites'
PASTAS = ['guigo', 'rodolpho', 'nuscas', 'piu', 'mushi', 'alex',
          'joao-sequela', 'jonathan-coutinho', 'rafael-nazario',
          'gil-marvila', 'paulo-vitor-pv', 'sombra']
NOVAS_BASES = ['vitoria25', 'soco25', 'chute', 'correr25',
               'correr15', 'chute25', 'andar25', 'andar15',
               'chute3', 'hit']


def tabelas(src):
    """nome -> (inicio, fim, valores) das tabelas [NPOSE]."""
    out = {}
    for m in re.finditer(r'static const (?:char\*|int) (\w+)\[NPOSE\] = \{',
                         src):
        ini = m.end()
        fim = src.index('};', ini)
        corpo = src[ini:fim]
        corpo_limpo = re.sub(r'/\*.*?\*/', '', corpo, flags=re.S)
        if 'char*' in m.group(0):
            vals = re.findall(r'"([^"]+)"', corpo_limpo)
        else:
            vals = [v.strip() for v in corpo_limpo.split(',')
                    if v.strip()]
        out[m.group(1)] = (ini, fim, vals)
    return out


def _gerar_um(tarefa):
    origem, destino, seed, fase = tarefa
    if not os.path.exists(destino):
        variante(origem, seed=seed, fase=fase).save(
            destino, optimize=True)


def main():
    src = open(SRC, encoding='utf-8').read()
    tabs = tabelas(src)
    nomes = tabs['POSE_NAME'][2]
    assert len(nomes) == 159, len(nomes)
    for n, (_, _, v) in tabs.items():
        assert len(v) == 159, (n, len(v))
    enum_m = re.search(r'enum \{ POSE_IDLE,(.*?)\};', src, re.S)
    enums = ['POSE_IDLE'] + re.findall(r'(POSE_[A-Z0-9_]+)',
                                       enum_m.group(1))
    assert len(enums) == 159
    nome_de = dict(zip(enums, nomes))
    enum_de = dict(zip(nomes, enums))

    # 10 poses novas <base>_b no fim (indices antigos intactos)
    novas = [f'{b}_b' for b in NOVAS_BASES]
    assert not any(n in nomes for n in novas)
    # enum
    ancora = 'POSE_TONTO_C,POSE_TONTO2_C,POSE_TONTO3_C };'
    assert src.count(ancora) == 1
    novos_enum = [f'POSE_{n.upper()}' for n in novas]
    src = src.replace(ancora,
                      'POSE_TONTO_C,POSE_TONTO2_C,POSE_TONTO3_C,\n'
                      '  /* 2026-12-22 variantes p/ todos (159-168) */\n'
                      '  ' + ','.join(novos_enum) + ' };', 1)
    # tabelas: valor da pose-base
    tabs = tabelas(src)
    for nome_tab in sorted(tabs, key=lambda n: -tabs[n][0]):
        ini, fim, vals = tabs[nome_tab]
        if nome_tab == 'POSE_NAME':
            extra = ','.join(f'"{n}"' for n in novas)
        else:
            extra = ','.join(vals[nomes.index(b)] for b in NOVAS_BASES)
        corpo = src[ini:fim]
        src = src[:ini] + corpo.rstrip() + ',\n  /* 2026-12-22 */ ' \
            + extra + src[fim:]
    nomes2 = nomes + novas
    enums2 = enums + novos_enum
    nome_de = dict(zip(enums2, nomes2))
    enum_de = dict(zip(nomes2, enums2))
    src = src.replace('#define NPOSE 159', '#define NPOSE 169', 1)
    src = src.replace('#define TEX_MAX 230', '#define TEX_MAX 320', 1)
    src = src.replace('#define VERSAO "2.43.0"',
                      '#define VERSAO "2.44.0"', 1)

    # familia de variantes por base
    def familia(nome):
        raiz = re.sub(r'_[bcde]$', '', nome)
        return [x for x in nomes2
                if re.sub(r'_[bcde]$', '', x) == raiz and x != nome]

    # religar clips
    clips = list(re.finditer(
        r'static const Quadro(?:Clip|Esquiva) (CLIP_[A-Z0-9_]+)'
        r'\[[^\]]+\]=\{(.*?)\};', src, re.S))
    repet_antes = repet_depois = trocas = 0
    usadas = set()
    for m in reversed(clips):
        corpo = m.group(2)
        quadros = list(re.finditer(r'\{(POSE_[A-Z0-9_]+),', corpo))
        poses = [nome_de[q.group(1)] for q in quadros]
        repet_antes += sum(1 for a, b in zip(poses, poses[1:])
                           if a == b)
        novas_poses = list(poses)
        for i in range(1, len(novas_poses)):
            if novas_poses[i] == novas_poses[i - 1]:
                cands = [c for c in familia(poses[i])
                         if c != novas_poses[i - 1]]
                # prefere nao colidir com o proximo; se colidir,
                # a proxima iteracao troca o proximo
                assert cands, (m.group(1), poses[i])
                livres = [c for c in cands
                           if i + 1 >= len(novas_poses)
                           or c != novas_poses[i + 1]]
                novas_poses[i] = (livres or cands)[0]
                trocas += 1
        repet_depois += sum(1 for a, b in zip(novas_poses,
                                              novas_poses[1:])
                             if a == b)
        usadas |= set(novas_poses)
        for q, nova in zip(reversed(quadros), reversed(novas_poses)):
            if nome_de[q.group(1)] != nova:
                corpo = (corpo[:q.start()] + '{' + enum_de[nova] + ','
                         + corpo[q.end():])
        src = src[:m.start(2)] + corpo + src[m.end(2):]
    print('clips', len(clips), 'repeats', repet_antes, '->',
          repet_depois, 'trocas', trocas)
    assert repet_depois == 0
    open(SRC, 'w', encoding='utf-8').write(src)

    # arquivos: toda pose usada precisa existir em toda pasta
    # (base da variante = raiz; sombra sem algumas bases: gera da
    # base se existir, senao do idle dela -- registrado)
    gerados = collections.Counter()
    tarefas = []
    for pasta in PASTAS:
        dirp = f'{SPR}/{pasta}/skin1'
        existentes = {f[:-4] for f in os.listdir(dirp)
                      if f.endswith('.png')}
        for nome in sorted(usadas):
            if nome in existentes:
                continue
            raiz = re.sub(r'_[bcde]$', '', nome)
            base = raiz if raiz in existentes else 'idle'
            fase = 'bcde'.index(nome[-1]) if nome[-1] in 'bcde' \
                and nome[-2] == '_' else 0
            tarefas.append((f'{dirp}/{base}.png',
                            f'{dirp}/{nome}.png',
                            900 + len(nome) * 7 + fase, fase % 2))
            gerados[pasta] += 1
    from multiprocessing import Pool
    with Pool(4) as pool:
        pool.map(_gerar_um, tarefas)
    print('PNGs gerados', dict(gerados), 'total', sum(gerados.values()))
    for pasta in PASTAS:
        print(pasta, len(os.listdir(f'{SPR}/{pasta}/skin1')))


if __name__ == '__main__':
    main()
