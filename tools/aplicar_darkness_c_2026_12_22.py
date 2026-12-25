#!/usr/bin/env python3
"""R36S v2.44.0: variantes _C p/ fechar o Darkness (2026-12-22).
17 poses novas no fim do enum (indices 169-185), NPOSE 186,
TEX_MAX 360 (186+156=342 residentes). Tabelas estendidas com o
valor da pose-base; SOMBRAD zerado (copiado desenha)."""
import os, re, sys
sys.path.insert(0, os.path.expanduser('~/workspace/jogo-luta-3ds/tools'))
from editar_variante_movimento import variante

# (arquivo, enum sem POSE_)
BASES = [('agachar2', 'AGACH2'), ('agachar15', 'AGACH15'),
         ('agachar25', 'AGACH25'), ('soco25', 'SOCO25'),
         ('idle3', 'IDLE3'), ('idle25', 'IDLE25'),
         ('taunt', 'TAUNT'), ('taunt15', 'TAUNT15'),
         ('taunt25', 'TAUNT25'), ('bloquear25', 'BLOQ25'),
         ('bloquear2', 'BLOQ2'), ('soco', 'SOCO'),
         ('chute15', 'CHUTE15'), ('chute2', 'CHUTE2'),
         ('esquiva3', 'ESQUIVA3'), ('dash2', 'DASH2'),
         ('bloquear15', 'BLOQ15')]
R36 = os.path.expanduser('~/workspace/r36s-ports/aquela-galera')
SRC = f'{R36}/src/main.c'


def main():
    src = open(SRC, encoding='utf-8').read()
    m = re.search(r'POSE_NAME\[NPOSE\] = \{(.*?)\};', src, re.S)
    nomes = re.findall(r'"([^"]+)"', m.group(1))
    assert len(nomes) == 169
    idx = [nomes.index(b) for b, _ in BASES]
    # enum
    ancora = 'POSE_CHUTE3_B,POSE_HIT_B };'
    assert src.count(ancora) == 1
    novos = ','.join('POSE_' + e + '_C' for _, e in BASES)
    src = src.replace(ancora,
                      'POSE_CHUTE3_B,POSE_HIT_B,\n  /* 2026-12-22 '
                      'variantes _C Darkness */ ' + novos + ' };', 1)
    src = src.replace('#define NPOSE 169', '#define NPOSE 186', 1)
    src = src.replace('#define TEX_MAX 340', '#define TEX_MAX 360', 1)
    # tabelas [NPOSE]
    for tab in ['POSE_NAME', 'POSE_ALT', 'POSE_ANC', 'DARK_W',
                'DARK_H', 'DARKD_W', 'DARKD_ANC', 'BATD_W',
                'BATD_ANC', 'NUSD_W', 'NUSD_ANC', 'ALEXD_W',
                'ALEXD_ANC', 'PIUC_W', 'PIUC_ANC', 'MUSHIE_W',
                'MUSHIE_ANC', 'SOMBRAD_W', 'SOMBRAD_ANC']:
        ini = src.index(f'{tab}[NPOSE]')
        fim = src.index('};', ini)
        corpo = src[ini:fim]
        if tab == 'POSE_NAME':
            vals = re.findall(r'"([^"]+)"', corpo)
            add = ','.join(f'"{b}_c"' for b, _ in BASES)
        else:
            limpo = re.sub(r'/\*.*?\*/', '', corpo, flags=re.S)
            vals = re.findall(r'-?[\d.]+f?', limpo.split('{', 1)[1])
            assert len(vals) == 169, (tab, len(vals))
            if tab.startswith('SOMBRAD'):
                add = ','.join(['0'] * len(BASES))
            else:
                add = ','.join(vals[i] for i in idx)
        corpo2 = corpo.rstrip()
        assert corpo2.endswith('}') or corpo2[-1].isdigit() \
            or corpo2.endswith('"') or corpo2.endswith('f'), tab
        src = src[:ini] + corpo2 + ',/*2026-12-22 _C*/' + add \
            + '\n' + src[fim:]
    # BASE_B
    src = src.replace('static const int BASE_B[98]=',
                      'static const int BASE_B[115]=', 1)
    src = src.replace('pose>=71&&pose<169', 'pose>=71&&pose<186', 1)
    ini = src.index('static const int BASE_B[115]=')
    fim = src.index('};', ini)
    corpo = src[ini:fim].rstrip()
    src = src[:ini] + corpo + ',' + ','.join(str(i) for i in idx) \
        + '\n' + src[fim:]
    # familia das novas = familia da base
    ancora = 'static int familiaPose(int pose){'
    assert src.count(ancora) == 1
    src = src.replace(ancora, ancora + '''
  if(pose>=169) return familiaPose(poseBaseB(pose));''', 1)
    # pinos
    src = src.replace('NPOSE!=169', 'NPOSE!=186')
    src = src.replace('TEX_MAX!=340', 'TEX_MAX!=360')
    src = src.replace('NPOSE+171!=TEX_MAX', 'NPOSE+174!=TEX_MAX')
    src = src.replace('NPOSE+171!=340', 'NPOSE+174!=360')
    src = src.replace('NCHAR*NPOSE!=1859', 'NCHAR*NPOSE!=2046')
    src = src.replace('proprias+golpes+98!=NPOSE',
                      'proprias+golpes+115!=NPOSE')
    open(SRC, 'w', encoding='utf-8').write(src)
    # arquivos em todas as pastas
    base_dir = f'{R36}/gamedata/sprites'
    for pasta in sorted(os.listdir(base_dir)):
        for b, _ in BASES:
            destino = f'{base_dir}/{pasta}/skin1/{b}_c.png'
            if not os.path.exists(destino):
                variante(f'{base_dir}/{pasta}/skin1/{b}.png',
                         seed=2200 + len(pasta) * 7 + len(b),
                         fase=1).save(destino, optimize=True)
        print(pasta, len(os.listdir(f'{base_dir}/{pasta}/skin1')))
    # religar repeats restantes
    src = open(SRC, encoding='utf-8').read()
    enum = re.search(r'enum \{ POSE_IDLE,(.*?)\};', src, re.S)
    poses = {'POSE_IDLE'} | set(re.findall(r'(POSE_[A-Z0-9_]+)',
                                           enum.group(1)))

    def variantes(pose):
        base = pose
        for suf in ['_B', '_C', '_D', '_E']:
            if pose.endswith(suf):
                base = pose[:-2]
        return [base + s for s in ['', '_B', '_C', '_D', '_E']
                if base + s in poses]

    clips = list(re.finditer(
        r'static const (?:QuadroClip|QuadroEsquiva) '
        r'(CLIP_[A-Z0-9_]+)\[[^\]]+\]=\s*\{(.*?)\};', src, re.S))
    antes = depois = trocas = 0
    for mm in reversed(clips):
        corpo = mm.group(2)
        quadros = list(re.finditer(r'\{(POSE_[A-Z0-9_]+)(\s*),',
                                   corpo))
        frames = [q.group(1) for q in quadros]
        antes += sum(1 for a, b in zip(frames, frames[1:])
                     if a == b)
        novos_f = list(frames)
        for i in range(1, len(novos_f)):
            if novos_f[i] == novos_f[i - 1]:
                for cand in variantes(frames[i]):
                    if cand != novos_f[i - 1] and (
                            i + 1 >= len(novos_f)
                            or cand != novos_f[i + 1]):
                        novos_f[i] = cand
                        trocas += 1
                        break
        depois += sum(1 for a, b in zip(novos_f, novos_f[1:])
                      if a == b)
        for q, novo in zip(reversed(quadros), reversed(novos_f)):
            if q.group(1) != novo:
                corpo = corpo[:q.start()] + '{' + novo \
                    + q.group(2) + ',' + corpo[q.end():]
        src = src[:mm.start(2)] + corpo + src[mm.end(2):]
    print('repeats', antes, '->', depois, 'trocas', trocas)
    open(SRC, 'w', encoding='utf-8').write(src)


if __name__ == '__main__':
    main()
