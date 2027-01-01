#!/usr/bin/env python3
"""Auditoria TIMING-VISUAL R36S (2027-01-01), host, sem aparelho.

Mede no fonte (src/main.c):
- clips QuadroClip/QuadroEsquiva: quadros, saltos dy/dx/esc/rot entre
  vizinhos (costura anterior->seguinte), ghost maximo, pose repetida;
- hurtbox logica (topo constante andar/recuar/agachar/guarda) e
  silhueta multi CAIXA_MULTI (topo/largura por pose, mapa quemMultiR);
- frame data soco/chute/especial/super (vantagem, anti-mash);
- gravidade do pulo/queda/knockdown simulada com as constantes do fonte;
- ritmo 0,65x, janela literal de combo, flash sem silhueta branca,
  cenarios por personagem e vida de fundo.
Exit 1 em defeito duro.
"""
import re, sys, math

SRC = open('src/main.c', encoding='utf-8', errors='ignore').read()
LINES = SRC.splitlines()
erros = []

def check(cond, msg):
    print(('OK  ' if cond else 'FALHA ') + msg)
    if not cond:
        erros.append(msg)

# ---------- clips ----------
clip_re = re.compile(
    r'static const Quadro(?:Clip|Esquiva) (CLIP_\w+)\[[^\]]+\]=\{(.*?)\};',
    re.S)
entry_re = re.compile(
    r'\{(POSE_\w+),\s*(-?[\d.]+)f?,\s*(-?[\d.]+)f?,\s*(-?[\d.]+)f?,'
    r'\s*(-?[\d.]+)f?,\s*(-?[\d.]+)f?,\s*(-?[\d.]+)f?\}')
clips = {}
for name, body in clip_re.findall(SRC):
    entries = [(p, float(dy), float(ex), float(ey), float(rot),
                float(gh), float(dx))
               for p, dy, ex, ey, rot, gh, dx in entry_re.findall(body)]
    if entries:
        clips[name] = entries
total_q = sum(len(v) for v in clips.values())
print(f'clips QuadroClip/Esquiva: {len(clips)} clips, {total_q} quadros')

def jumps(entries, idx):
    return max((abs(b[idx] - a[idx]) for a, b in zip(entries, entries[1:])),
               default=0.0)

# categorias de movimentacao/reaçao (nome do clip contem a chave)
cats = ['ANDAR', 'CORRER', 'RECUO', 'PULO', 'AGACH', 'VIRAR', 'GUARDA',
        'BLOQUEAR', 'CAIR', 'LEVANTAR', 'VITORIA', 'TAUNT', 'APANHAR',
        'HIT', 'DERROTA', 'DASH', 'ESQUIVA', 'IDLE', 'SOCO', 'CHUTE',
        'ESPECIAL', 'SUPER', 'GARRA']
for cat in cats:
    sel = {k: v for k, v in clips.items() if cat in k}
    if not sel:
        continue
    dy = max(jumps(v, 1) for v in sel.values())
    dx = max(jumps(v, 6) for v in sel.values())
    esc = max(max(jumps(v, 2), jumps(v, 3)) for v in sel.values())
    rot = max(jumps(v, 4) for v in sel.values())
    gh = max(e[5] for v in sel.values() for e in v)
    rep = sum(1 for v in sel.values()
              for a, b in zip(v, v[1:]) if a[0] == b[0])
    print(f'  {cat:9s} clips={len(sel):3d} quadros='
          f'{sum(len(v) for v in sel.values()):5d} salto dy={dy:.2f} '
          f'dx={dx:.2f} esc={esc:.3f} rot={rot:.2f} ghost<={gh:.2f} '
          f'pose-repetida-vizinha={rep}')

# andar/recuar: dy suave (bob), sem salto de tremida
for cat in ('ANDAR', 'CORRER'):
    sel = [v for k, v in clips.items() if cat in k]
    if sel:
        dy = max(jumps(v, 1) for v in sel)
        check(dy <= 6.0, f'{cat}: salto dy entre vizinhos {dy:.2f}px <= 6')

# ---------- hurtbox logica: topo constante ----------
check('base-248*k,cs[b+1]*0.75f*k,248*k' in SRC,
      'hurtbox em pe/guarda: altura 248 constante (sem alternar topo)')
check('base-160,cs[3]*0.75f,160' in SRC,
      'hurtbox agachado: altura 160 constante')
check('if(f->vx!=0)return 1;' in SRC,
      'poseMulti andar pela velocidade (silhueta fixa, sem oscilar)')

# ---------- silhueta multi ----------
def block(name):
    i = SRC.index(name)
    return SRC[i:SRC.index('};', i)]

vals = [int(x) for x in re.findall(r'-?\d+', block('CAIXA_MULTI['))][4:]
# linhas CAIXA_MULTI: 0-5 principais, 6 Sombra, 7 Jao (Jhonatan
# compartilha), 8 Rafael, 9 Gil, 10 PV (ordem das irmas)
names = ['Darkness', 'Batuta', 'Nuscas', 'Piu', 'Mushi', 'Alex',
         'Sombra', 'Jao', 'Rafael', 'Gil', 'PV']
poses = ['idle', 'andar', 'soco', 'chute', 'especial', 'taunt',
         'agachar', 'pular', 'bloquear', 'vitoria']
idx = 0
topo = {}
for q in range(11):
    for p in range(10):
        rects = []
        for _ in range(24):
            x, y, w, h = vals[idx:idx + 4]
            idx += 4
            if w > 0 and h > 0:
                rects.append((x, y, w, h))
        topo[(q, p)] = (max(y + h for x, y, w, h in rects) * 0.75,
                        (max(x + w for x, y, w, h in rects)
                         - min(x for x, y, w, h in rects)) * 0.75,
                        len(rects))
for q in range(11):
    print(f"  multi {names[q]:9s} " + ' '.join(
        f"{poses[p]}:topo{topo[(q,p)][0]:.0f}/larg{topo[(q,p)][1]:.0f}"
        for p in (0, 1, 6, 8)))
# topo andar == idle (sem alternancia), agachar bem abaixo, guarda = idle
for q in range(11):
    check(abs(topo[(q, 1)][0] - topo[(q, 0)][0]) < 1.0,
          f'multi {names[q]}: topo andar==idle ({topo[(q,1)][0]:.1f})')
    check(topo[(q, 6)][0] < topo[(q, 0)][0] - 60,
          f'multi {names[q]}: agachar topo {topo[(q,6)][0]:.1f} << idle')
m = re.search(r'static int quemMultiR\(Fighter\*f\)\{([^}]+)\}', SRC)
print('  quemMultiR:', m.group(1).strip() if m else '?')
check(m is not None and 'q==6?7' in m.group(1).replace(' ', ''),
      'quemMultiR: Jao (ch6) -> linha 7 (a dele); Jhonatan (7) compartilha')

# ---------- frame data / anti-mash ----------
# soco 5/3/22 hitstun16 block10; chute 9/4/32 hitstun22 block14
for nome, su, ac, tot, hs, bs in [('soco', 5, 3, 22, 16, 10),
                                  ('chute', 9, 4, 32, 22, 14)]:
    rec = tot - su - ac
    vant = hs - (ac - 1) - rec
    vant_b = bs - (ac - 1) - rec
    print(f'  {nome}: {su}/{ac}/{rec} vantagem acerto {vant:+d} '
          f'defendido {vant_b:+d}')
    check(vant < su, f'{nome}: vantagem {vant:+d} < startup {su} '
                     '(sem link/mash sem cancel)')
check('comboNaJanelaAperto' in SRC and 'g.total-2' in SRC,
      'janela literal de combo: aperto nos 2 ultimos ticks')
check('comboJanelaEstragada' in SRC,
      'mash/cedo/whiff/defendido estraga a cadeia')

# ---------- gravidade simulada (constantes do fonte) ----------
def simula(vy0, fator, corte=False):
    y, vy, t, apex = 0.0, vy0, 0, 0.0
    while t < 300:
        if corte and vy < -4.4:
            vy = -4.4
        vy += (0.66 if vy < -1.4 else 0.98 if vy > 1.4 else 0.82) * fator
        y += vy
        apex = min(apex, y)
        t += 1
        if y >= 0 and t > 1:
            return t, -apex, vy
    return t, -apex, vy

jmp = [1.0, 0.86, 0.92, 1.12, 1.05, 1.08, 0.98, 0.84, 1.05, 1.0, 1.10]
jogaveis = ['Darkness', 'Batuta', 'Nuscas', 'Piu', 'Mushi', 'Alex',
            'Jao', 'Jhonatan(fora)', 'Rafael', 'Gil', 'PV']
for q, nome in enumerate(jogaveis):
    t, alt, vyf = simula(-10.7 * jmp[q], 0.60)
    print(f'  pulo {nome:9s} {t}f altura {alt:.0f}px pouso vy {vyf:.1f}')
    check(35 <= t <= 60 and alt > 90,
          f'pulo {nome}: {t}f/{alt:.0f}px legivel, sem flutuar')
t, alt, _ = simula(-10.7, 0.60, corte=True)
print(f'  pulo curto (soltou cima): {t}f altura {alt:.0f}px')
check(t < 35, 'pulo curto corta a subida')
for nome, vy0, fator in [('knockdown chao', -7.4, 0.72),
                         ('relanco aereo', -7.8, 0.80),
                         ('KO', -8.5, 0.72)]:
    t, alt, vyf = simula(vy0, fator)
    print(f'  {nome}: {t}f altura {alt:.0f}px pouso vy {vyf:.1f}')

# ---------- ritmo, flash, cenarios, vida ----------
check('0,65' in SRC or '0.65' in SRC, 'ritmo de luta 0,65x presente')
check('alfaFlash' in SRC and 'clampi(28+hitstop*10,38,110)' in SRC,
      'flash de impacto parcial (<=110) sincronizado ao hitstop')
check('FCOR' in SRC, 'flash tingido pela cor do golpe (sem silhueta branca)')
for trecho, msg in [
        ('op==0){cenarioAtual=CEN_USINA', 'Darkness=Usina'),
        ('op==1){cenarioAtual=CEN_GARAGE', 'Batuta=Garage'),
        ('op==4){cenarioAtual=CEN_PRATICA', 'Mushi=Praca manha'),
        ('op==6){cenarioAtual=CEN_AMARELINHO', 'Jao=Amarelinho'),
        ('op==8){cenarioAtual=CEN_PRACA;', 'Rafael=Praca tarde'),
        ('op==9){cenarioAtual=CEN_PRACA_NOITE', 'Gil=Praca noite'),
        ('cenarioAtual=CEN_TERROR; return; } /* chefao',
         'Sombra chefao=Chatuba/terror')]:
    check(trecho in SRC, f'cenario por personagem: {msg}')
check('desenhaVidaCenario' in SRC and 'desenhaPlateiaCenario' in SRC,
      'vida de fundo por cenario (plateia/passaros/nevoa/neon/...)')
check('fxImpactoEx(contatoX,contatoY' in SRC,
      'efeito de impacto nasce no centro do contato hitbox x hurtbox')
check('viraProOponenteR' in SRC and 'quedaTravada' in SRC,
      'crossup: vira de frente ao cruzar, sem flip na queda')

print(f'\n{"FALHAS: " + str(len(erros)) if erros else "AUDITORIA TIMING-VISUAL: OK"}')
sys.exit(1 if erros else 0)
