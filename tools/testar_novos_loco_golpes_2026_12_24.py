#!/usr/bin/env python3
# Teste v2.88.0: locomoção/golpes dedicados dos 5 novos (R36S)
# + paridade da tabela de estilo com o 3DS 0.190.0.
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIN = (ROOT / 'src/main.c').read_text(encoding='utf-8')
README = (ROOT / 'README.md').read_text(encoding='utf-8')
DS = (ROOT / '../../jogo-luta-3ds/3ds/source/main.c').read_text(encoding='utf-8')
falhas = []
def ok(cond, nome):
    print(('ok  ' if cond else 'FALHA ') + nome)
    if not cond:
        falhas.append(nome)

def tabela(s):
    m = re.search(r'ESTILO_LOCO_GOLPE_NOVOS\[5\]\[12\]\[3\]=\{(.*?)\};', s, re.S)
    if not m:
        return None
    nums = [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', m.group(1))]
    return [nums[i:i+3] for i in range(0, len(nums), 3)] if len(nums) == 180 else None

tr, t3 = tabela(MAIN), tabela(DS)
ok(tr is not None and len(tr) == 60, 'tabela 5x12x3 no R36S')
ok(tr == t3, 'paridade: tabela identica R36S x 3DS')
if tr:
    por = [tr[i*12:(i+1)*12] for i in range(5)]  # Jao,Jhonatan,Rafael,Gil,PV
    amp = [max(abs(v[2]) for v in p) for p in por]
    ok(amp[0] == min(amp) and amp[0] <= 1, 'Jao seco: menor inclinacao')
    ok(amp[2] == max(amp) and amp[2] >= 4, 'Rafael bebado: maior cambaleio')
    ok(all(v[1] >= 1 for v in por[2]), 'Rafael corpo baixo (dy>=1)')
    ok(min(v[1] for v in por[4]) == -3, 'PV Joe: quique dy=-3')
    ok(sum(1 for v in por[1] if v[1] == -2) >= 3, 'Jhonatan: pulso de beat')
    ok(all(por[3][k][0] * por[3][k][2] <= 0 for k in range(12)),
       'Gil: inclinacao em contra-tempo')
    for i in range(5):
        for j in range(i+1, 5):
            dist = sum(abs(a-b) for pa, pb in zip(por[i], por[j])
                       for a, b in zip(pa, pb))
            ok(dist > 10, f'estilos {i} x {j} distintos (dist {dist:.1f})')
    ok(all(abs(v[0]) <= 3 and -3 <= v[1] <= 2 and abs(v[2]) <= 4
           for p in por for v in p), 'amplitudes contidas (caixa legivel)')
mv=re.search(r'#define VERSAO "(\d+)\.(\d+)\.(\d+)"',MAIN)
ok(mv and tuple(map(int,mv.groups()))>=(2,88,0), 'versao >= 2.88.0')
ok('v2.88.0 LOCAL (5 NOVOS: LOCOMOÇÃO E GOLPES DEDICADOS' in README,
   'README v2.88.0')
ok(MAIN.count('estiloNovosQuadro(f,q,&estiloNovo)') == 2,
   'overlay: desenho principal + fantasma')
ok('if(!q||f->ch<6||f->ch>10) return q;' in MAIN, 'so os 5 novos (ch 6-10)')
for act in ['ACT_PUNCH', 'ACT_KICK', 'ACT_SPECIAL', 'ACT_GARRA',
            'ACT_SUPER', 'ACT_DASHBACK']:
    ok(f'f->act=={act}' in MAIN, f'categoria {act}')
ok('ox=0; oy=0; oi*=0.5f;' in MAIN, 'quadro ativo seco')
ok('ox=0; /* pe de apoio pregado */' in MAIN, 'pe de apoio pregado')
ok('novos loco/golpes v2.88.0' in MAIN, 'bloco no make teste')
# caixas nao leem o overlay
for fn in ['hurtbox', 'pushbox', 'hitbox']:
    m = re.search(r'static Caixa ' + fn + r'\(Fighter\*f\)\{(.*?)\n\}',
                  MAIN, re.S)
    ok(m is not None and 'estiloNovos' not in m.group(1),
       f'{fn} intacta (sem overlay)')
print('FALHAS', len(falhas))
sys.exit(1 if falhas else 0)
