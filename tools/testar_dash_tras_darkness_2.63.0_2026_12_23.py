#!/usr/bin/env python3
"""Teste interno 2.63.0 - dash tras + pares do Darkness (R36S).

Auditoria dos pares bloqueados prev<2 com ocorrencia boa e
nenhuma ma fora das whitelists: so IDLE2->DASH4 nos 6
principais/formas do Sombra (SOC02->SOCO e snap ativo, fora)
e o Darkness puro sem PuraPousa (11 pares bons). Parse atual
x backup: nenhum clip tocado (331 clips/7526 slots identicos);
whitelists 12->13 (Piu 12->13, forma-Darkness 10->11,
Darkness puro 0->11); simulacao do gate: cada um dos 5
elegivel +1/bloqueada 38->37, Darkness 250->262/47->35;
cache 80/16 MiB simulado LRU+bytes em todas as combinacoes
puro/sombra x oponente: pior bytes Sombra forma-Rafael x
Darkness 16182880 (15,43 MiB, 72 entradas), maximo 74
entradas, 0 expulsos, pre-aquecimento residente. Versao
consistente, nao-regressoes. Nao prova aparelho/CI/video.
"""
import json, re, sys
from collections import Counter, OrderedDict
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
ATUAL = (BASE/"src/main.c").read_text()
BACKUP = (BASE/"tools/main-antes-v263-dash-tras-darkness-2026-12-23.c.bak").read_text()
falhas=[]
def confere(c,m):
 print(("ok  " if c else "FALHA ")+m)
 if not c: falhas.append(m)
m=re.search(r"enum \{ POSE_IDLE,(.*?)\};",ATUAL,re.S)
corpo=re.sub(r"/\*.*?\*/","","POSE_IDLE,"+m.group(1),flags=re.S)
POSES=[p.strip() for p in corpo.split(",") if p.strip().startswith("POSE_")]
NOMES=re.findall(r'"([^"]+)"',re.search(r"POSE_NAME\[NPOSE\] = \{(.*?)\n\};",ATUAL,re.S).group(1))
BASE_B=[int(x) for x in re.findall(r"\d+",re.search(r"BASE_B\[115\]=\{([^}]+)\}",ATUAL).group(1))]
IDX={p:i for i,p in enumerate(POSES)}
def base_de(p):
 i=IDX[p]; return BASE_B[i-71] if 71<=i<186 else i
def clips(s,trecho):
 out={}
 for mm in re.finditer(r"static const QuadroClip (CLIP_[A-Z0-9_]*"+trecho+r"[A-Z0-9_]*)\[[^\]]+\]=\{(.*?)\};",s,re.S):
  out[mm.group(1)]=re.findall(r"\{\s*(POSE_[A-Z0-9_]+)\s*,([^}]+)\}",mm.group(2))
 return out
def wl(fn,texto=ATUAL):
 mm=re.search(r"static int "+fn+r".*?\n\}\n",texto,re.S)
 return set(re.findall(r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)",mm.group(0))) if mm else set()
todos_a,todos_b=clips(ATUAL,""),clips(BACKUP,"")
confere(todos_a==todos_b and len(todos_a)==331 and sum(len(v) for v in todos_a.values())==7526,
 "331 clips/7526 slots identicos ao backup (nenhum clip tocado)")
DASH4=("POSE_IDLE2","POSE_DASH4")
dark=wl("morphDarknessPuraPousa")
confere(len(dark)==11 and DASH4 in dark and ("POSE_ESP2","POSE_SOCO") not in dark
 and ("POSE_IDLE3","POSE_SOC015") not in dark and wl("morphDarknessPuraPousa",BACKUP)==set(),
 f"Darkness puro 0->11 pares (snap garra/SOC015 fora): {sorted(dark)}")
for fn in ["morphBatutaPuraPousa","morphNuscasPuraPousa","morphAlexPuraPousa","morphPiuPuraPousa","morphMushiPuraPousa"]:
 antes,depois=wl(fn,BACKUP),wl(fn)
 confere(len(antes)==12 and depois==antes|{DASH4} and ("POSE_SOC02","POSE_SOCO") not in depois,
  f"{fn} 12->13 (+DASH4, snap SOC02->SOCO fora)")
ms=re.search(r"morphSombraPuraPousa.*?\n\}\n",ATUAL,re.S).group(0)
ramos={}
for rot,pad in [("dark",r"if\(base==0\) return(.*?);"),("piu",r"if\(base==3\) return(.*?);"),("comum",r"\n  return\n(.*?);\n\}")]:
 ramos[rot]=set(re.findall(r"a==(POSE_[A-Z0-9_]+)&&pose==(POSE_[A-Z0-9_]+)",re.search(pad,ms,re.S).group(1)))
confere({k:len(v) for k,v in ramos.items()}=={"dark":11,"piu":13,"comum":13}
 and all(DASH4 in v for v in ramos.values()) and ramos["dark"]==dark,
 f"Sombra ramos {{k:len}} dark11/piu13/comum13, DASH4 em todos, forma-Darkness=Darkness puro")
confere("!morphDarknessPuraPousa(f,pose)" in ATUAL,"morphPode liga morphDarknessPuraPousa")
def simula(cl,w):
 c=Counter()
 for nome,entr in cl.items():
  toks=[t for t,_ in entr];n=len(toks);bases=[base_de(t) for t in toks]
  def run(i,p):
   r=1
   while r<n and bases[(i+p*r)%n]==bases[i]:r+=1
   return r
  for i in range(n):
   j=(i+1)%n;c["trans"]+=1
   if bases[i]==bases[j]:c["mesma_base"]+=1
   elif "VIRAR" in nome:c["virar"]+=1
   elif run(i,-1)<2 and (toks[i],toks[j]) not in w:c["bloq"]+=1
   else:
    c["eleg"]+=1
    if run(j,1)<2:c["pura_nunca"]+=1
 return c
for trecho,fn in [("BATUTA","morphBatutaPuraPousa"),("NUSCAS","morphNuscasPuraPousa"),("PIU","morphPiuPuraPousa"),("MUSHI","morphMushiPuraPousa"),("ALEX","morphAlexPuraPousa")]:
 cl=clips(ATUAL,trecho);a=simula(cl,wl(fn,BACKUP));d=simula(cl,wl(fn))
 confere(d["eleg"]==a["eleg"]+1 and a["bloq"]==38 and d["bloq"]==37,
  f"{trecho}: elegivel {a['eleg']}->{d['eleg']}, bloqueada 38->37")
cl=clips(ATUAL,"DARK");a=simula(cl,set());d=simula(cl,dark)
confere((a["eleg"],a["bloq"],d["eleg"],d["bloq"])==(250,47,262,35),
 f"DARKNESS: elegivel 250->262, bloqueada 47->35 ({dict(a)} -> {dict(d)})")
# ocorrencia boa/sem ma do DASH4 em cada conjunto
for trecho in ["DARK","BATUTA","NUSCAS","PIU","MUSHI","ALEX"]:
 boa=ma=0
 for nome,entr in clips(ATUAL,trecho).items():
  toks=[t for t,_ in entr];n=len(toks);bases=[base_de(t) for t in toks]
  for i in range(n-1):
   if (toks[i],toks[i+1])!=DASH4: continue
   prev=1
   while prev<=i and bases[i-prev]==bases[i]:prev+=1
   nxt=1
   while i+1+nxt<n and bases[i+1+nxt]==bases[i+1]:nxt+=1
   if prev<2 and nxt>=2:boa+=1
   if prev<2 and nxt<2:ma+=1
 confere(boa==1 and ma==0,f"{trecho} DASH4: boa={boa} ma={ma} (CLIP_DASH_TRAS)")
# cache: dimensoes reais (mesma conta do morphGera/teste 2.62)
def arr(nome):
 mm=re.search(nome+r"\[[^\]]*\]\s*=\s*\{(.*?)\};",ATUAL,re.S)
 return [int(x) for x in re.findall(r"-?\d+",re.sub(r"/\*.*?\*/","",mm.group(1),flags=re.S))]
POSE_ALT,DARK_W,DARK_H=arr("POSE_ALT"),arr("DARK_W"),arr("DARK_H")
POSE_ANC,FATOR=arr("POSE_ANC"),arr("FATOR_PROPORCAO")
W_TAB={0:arr("DARKD_W"),1:arr("BATD_W"),2:arr("NUSD_W"),3:arr("PIUC_W"),4:arr("MUSHIE_W"),5:arr("ALEXD_W")}
ANC_TAB={0:arr("DARKD_ANC"),1:arr("BATD_ANC"),2:arr("NUSD_ANC"),3:arr("PIUC_ANC"),4:arr("MUSHIE_ANC"),5:arr("ALEXD_ANC")}
def largura_bruta(ch,pose,dh):
 if ch==6 and W_TAB[5][pose]:return W_TAB[5][pose]*96*dh//(100*DARK_H[pose])
 if ch==7 and W_TAB[4][pose]:return W_TAB[4][pose]*116*dh//(100*DARK_H[pose])
 if ch==8 and W_TAB[2][pose]:return W_TAB[2][pose]*84*dh//(100*DARK_H[pose])
 if ch==9 and W_TAB[1][pose]:return W_TAB[1][pose]*dh//DARK_H[pose]
 if ch==10 and W_TAB[3][pose]:return W_TAB[3][pose]*94*dh//(100*DARK_H[pose])
 if ch in W_TAB and W_TAB[ch][pose]:return W_TAB[ch][pose]*dh//DARK_H[pose]
 return DARK_W[pose]*dh//DARK_H[pose]
def largura(ch,pose,dh):return (largura_bruta(ch,pose,dh)*FATOR[ch]+500)//1000
def ancora(ch,pose):
 cc={6:5,7:4,8:2,9:1,10:3}.get(ch,ch)
 if cc in ANC_TAB and ANC_TAB[cc][pose]:return ANC_TAB[cc][pose]
 if ch==3 and POSES[pose] in ("POSE_CHUTE2","POSE_CHUTE15","POSE_CHUTE25"):return 24
 return POSE_ANC[pose]
def dim_bytes(ch,a,b):
 dh=lambda p:POSE_ALT[p]*274//216;dw=lambda p:largura(ch,p,dh(p))
 ea=-((dw(a)*ancora(ch,a))//100);eb=-((dw(b)*ancora(ch,b))//100)
 return (max(ea+dw(a),eb+dw(b))+6-(min(ea,eb)-6))*(max(dh(a),dh(b))+12)*4
pre=[(IDX[a],IDX[b]) for a,b in re.findall(r"\{(POSE_[A-Z0-9_]+),(POSE_[A-Z0-9_]+)\}",
 re.search(r"MORPH_PRE\[\]\[2\]=\{(.*?)\};",ATUAL,re.S).group(1))]
class LRU:
 def __init__(self):self.d=OrderedDict();self.bytes=0;self.expulsos=0
 def insere(self,ch,a,b):
  k=(ch,a,b)
  if k in self.d:self.d.move_to_end(k);return
  nb=dim_bytes(ch,a,b)
  while self.d and (len(self.d)>=80 or self.bytes+nb>16*1024*1024):
   _,v=self.d.popitem(last=False);self.bytes-=v;self.expulsos+=1
  self.d[k]=nb;self.bytes+=nb
comum,piu=wl("morphBatutaPuraPousa"),wl("morphPiuPuraPousa")
WL_PURO={0:dark,1:comum,2:comum,3:piu,4:comum,5:comum}
BASE_CLIP=[0,1,2,3,4,5,5,4,2,1,3]
WL_SOMBRA={0:dark,1:comum,2:comum,3:piu,4:comum,5:comum}
res=[]
for a in range(11):
 for b in range(11):
  for tipo,wla in [("puro",WL_PURO.get(a,set())),("sombra",WL_SOMBRA[BASE_CLIP[a]])]:
   l=LRU()
   for i in range(48):l.insere(a if i%2 else b,*pre[i//2])
   pre_ok=len(l.d)==(24 if a==b else 48) and l.expulsos==0
   for x,y in sorted((IDX[p],IDX[q]) for p,q in WL_PURO.get(b,set())):l.insere(b,x,y)
   for x,y in sorted((IDX[p],IDX[q]) for p,q in wla):l.insere(a,x,y)
   res.append((l.bytes,len(l.d),l.expulsos,tipo,a,b,pre_ok))
res.sort(reverse=True);print("piores:",res[:3])
confere(res[0]==(16182880,72,0,"sombra",8,0,True),
 "pior bytes: Sombra forma-Rafael x Darkness 72 entradas/16182880 (15,43 MiB), 0 expulsos")
confere(max(r[1] for r in res)==74 and all(r[2]==0 and r[6] for r in res),
 "maximo 74 entradas, 0 expulsos e pre residente em qualquer puro/sombra x oponente")
confere('#define VERSAO "2.63.0"' in ATUAL,"VERSAO 2.63.0")
confere("(v2.63.0)" in (BASE/"README.md").read_text().splitlines()[0],"README topo v2.63.0")
confere(json.loads((BASE/"port.json").read_text())["attr"]["desc"].startswith("v2.63.0"),"port.json v2.63.0")
confere("USINA DO METAL" in ATUAL and '"SOCO"' in ATUAL and "COMBINAÇÃO DE 5 GOLPES" in ATUAL,
 "Usina/SOCO/narrador presentes")
confere("aquela-galera.log" in (BASE/"Aquela Galera.sh").read_text(),"log no launcher")
confere([l for l in BACKUP.splitlines() if "COPIA" in l]==[l for l in ATUAL.splitlines() if "COPIA" in l],
 "nenhum texto novo/alterado do que o Sombra copiou")
print("\nRESULTADO:","FALHOU "+str(falhas) if falhas else "OK")
sys.exit(1 if falhas else 0)
