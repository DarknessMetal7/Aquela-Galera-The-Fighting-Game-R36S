#!/usr/bin/env python3
# Auditoria de proporcao 2.50.0: largura exibida do idle
# (luta dh=274, selecao dh=216) de cada personagem contra
# o Darkness (125/98), antes (tabela bruta) e depois do
# fator uniforme. Le as tabelas do src/main.c.
import re
from pathlib import Path
s = (Path(__file__).resolve().parent.parent / 'src/main.c').read_text()

def tab(name):
    m = re.search(name + r'\[NPOSE\] = \{(.*?)\};', s, re.S)
    body = re.sub(r'/\*.*?\*/', '', m.group(1), flags=re.S)
    return [int(x) for x in re.findall(r'-?\d+', body)]

DW, DH = tab('DARK_W'), tab('DARK_H')
DD, BAT, NUS, PIU, MUS, ALE, SOM = (tab(n) for n in
    ['DARKD_W','BATD_W','NUSD_W','PIUC_W','MUSHIE_W','ALEXD_W','SOMBRAD_W'])
FATOR = [1000,882,1010,926,889,922,961,767,1202,882,985,971]
NOMES = ['Darkness','Batuta','Nuscas','Piu','Mushi','Alex',
         'Joao Sequela','Jonathan','Rafael','Gil Marvila','PV','Sombra']

def bruta(ch, pose, dh):
    if ch == 6 and ALE[pose]: return ALE[pose]*96*dh//(100*DH[pose])
    if ch == 7 and MUS[pose]: return MUS[pose]*116*dh//(100*DH[pose])
    if ch == 8 and NUS[pose]: return NUS[pose]*84*dh//(100*DH[pose])
    if ch == 9 and BAT[pose]: return BAT[pose]*dh//DH[pose]
    if ch == 10 and PIU[pose]: return PIU[pose]*94*dh//(100*DH[pose])
    for c, t in [(0,DD),(1,BAT),(2,NUS),(3,PIU),(4,MUS),(5,ALE)]:
        if ch == c and t[pose]: return t[pose]*dh//DH[pose]
    if ch == 11 and SOM[pose]: return SOM[pose]*dh//DH[pose]
    return DW[pose]*dh//DH[pose]

print(f"{'personagem':14s} {'fator':>6s} {'idle274 antes':>13s} "
      f"{'depois':>7s} {'idle216 antes':>13s} {'depois':>7s}")
for ch in range(12):
    a274, a216 = bruta(ch, 0, 274), bruta(ch, 0, 216)
    d274 = (a274*FATOR[ch]+500)//1000
    d216 = (a216*FATOR[ch]+500)//1000
    print(f"{NOMES[ch]:14s} {FATOR[ch]/1000:6.3f} {a274:13d} "
          f"{d274:7d} {a216:13d} {d216:7d}")
print('Darkness referencia: idle luta 274x125, selecao 216x98; '
      'altura identica pra todos (alturaPersonagem)')
