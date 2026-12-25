#!/usr/bin/env python3
# Derivado declarado: variantes _c do Jhonatan Beat Box (R36S) a partir das poses
# provisorias dele (sem foto boa, sem aprovacao, selo VISUAL PROVISORIO) (base+_b, mesmo canvas). Deformacao nao-rigida leve
# (deslocamento senoidal, zero no topo/cabeca e na base/pes) + mistura
# de detalhe com o _b. Rosto nao inventados: regiao superior
# amostrada da base sem deslocamento. Silhueta muda poucos px nos
# membros = quadro intermediario distinto, nao desenho a mao.
import hashlib, os
import numpy as np
from PIL import Image

BASE="/home/hatch/workspace/r36s-ports/aquela-galera/gamedata/sprites/jonathan-coutinho/skin1"
# nome, amplitude x, amplitude y, fase
QUADROS=[("cair",2.2,1.2,0.0),("cair15",3.0,1.6,0.7),("cair25",2.6,1.4,1.3),
         ("correr",3.2,1.8,0.4),("dash4",2.8,1.5,1.0),
         ("esquiva",3.0,1.6,0.2),("esquiva2",2.6,1.4,0.9)]
for nome,ax,ay,fase in QUADROS:
    a=Image.open(f"{BASE}/{nome}.png").convert("RGBA")
    b=Image.open(f"{BASE}/{nome}_b.png").convert("RGBA")
    assert a.size==b.size,(nome,a.size,b.size)
    W,H=a.size
    arr=np.asarray(a).astype(np.float32)
    arrb=np.asarray(b).astype(np.float32)
    # mistura de detalhe 65% base / 35% _b (mesma silhueta)
    mix=arr*0.65+arrb*0.35
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    v=yy/max(1,H-1)              # 0 topo -> 1 base
    env=np.clip(np.sin(np.pi*np.clip(v,0,1)),0,None)**1.5   # zero topo e base
    # cabeca: primeiros 22% sem deslocamento (rosto intacto)
    env=np.where(v<0.22, env*np.clip((v-0.10)/0.12,0,1), env)
    dx=ax*env*np.sin(2*np.pi*(v*0.9)+fase)
    dy=ay*env*np.cos(2*np.pi*(xx/max(1,W-1)*0.7)+fase)
    sx=np.clip(xx+dx,0,W-1); sy=np.clip(yy+dy,0,H-1)
    x0=np.floor(sx).astype(int); y0=np.floor(sy).astype(int)
    x1=np.clip(x0+1,0,W-1); y1=np.clip(y0+1,0,H-1)
    fx=(sx-x0)[...,None]; fy=(sy-y0)[...,None]
    out=(mix[y0,x0]*(1-fx)*(1-fy)+mix[y0,x1]*fx*(1-fy)+
         mix[y1,x0]*(1-fx)*fy+mix[y1,x1]*fx*fy)
    # alfa: limiar suave pra nao criar fantasma translucido largo
    alfa=out[...,3]
    out[...,3]=np.where(alfa<24,0,np.clip(alfa*1.06,0,255))
    out=np.clip(out,0,255).astype(np.uint8)
    # topo (rosto) pixel-identico a base misturada? restaura base pura
    topo=int(H*0.16)
    out[:topo]=arr[:topo].astype(np.uint8)
    im=Image.fromarray(out,"RGBA")
    path=f"{BASE}/{nome}_c.png"
    assert not os.path.exists(path),path
    im.save(path)
    print(nome+"_c",im.size,hashlib.sha256(open(path,'rb').read()).hexdigest()[:12])
