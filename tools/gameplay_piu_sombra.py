#!/usr/bin/env python3
"""Gameplay-espelho Piu (jogador) x Sombra (CPU): sprites reais do
projeto, geometria/HUD espelhando o motor. NAO e captura de aparelho
(sem SDL2/aparelho aqui); rotular como espelho ao mostrar."""
import pathlib, math
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = pathlib.Path(__file__).resolve().parent.parent
SPR = BASE / 'gamedata/sprites'
OUT = pathlib.Path('/tmp/piu_sombra_frames'); OUT.mkdir(exist_ok=True)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W,H,CHAO = 640,480,424
cache={}
def sprite(pers,pose,esp=False):
    k=(pers,pose,esp)
    if k not in cache:
        sp=Image.open(SPR/pers/'skin1'/f'{pose}.png').convert('RGBA')
        alt=216; w=max(1,round(sp.width*alt/sp.height*0.72))
        sp=sp.resize((w,alt),Image.LANCZOS)
        if esp: sp=ImageOps.mirror(sp)
        cache[k]=sp
    return cache[k]
def fundo(t):
    im=Image.new('RGBA',(W,H),(14,10,34,255)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; d.line([(0,y),(W,y)],fill=(int(14+20*k),int(10+8*k),int(34+30*k),255))
    d.ellipse([520,28,578,86],fill=(240,238,210,255))  # lua
    for x in range(0,W,64):  # predios/praca
        d.rectangle([x,250-(x*37)%70,x+52,CHAO],fill=(24,18,48,255))
        for wy in range(268,CHAO-18,26):
            d.rectangle([x+10,wy,x+20,wy+12],fill=(250,204,21,160))
    d.rectangle([0,CHAO,W,H],fill=(30,20,52,255))
    d.line([(0,CHAO),(W,CHAO)],fill=(168,85,247),width=3)
    d.text((14,H-26),'PRACA DA ROLDAO',font=ImageFont.truetype(F,15),fill=(250,204,21))
    return im,d
def poe(im,pers,pose,cx,dy=0,esp=False):
    sp=sprite(pers,pose,esp)
    im.alpha_composite(sp,(int(cx-sp.width//2),CHAO-216+int(dy)))
def hud(d,hp1,hp2,tempo,combo,aviso):
    for x,hp,nome,inv in [(24,hp1,'PIU',False),(376,hp2,'SOMBRA (CPU)',True)]:
        d.rectangle([x,16,x+240,34],fill=(40,16,60),outline=(250,204,21),width=2)
        bw=int(236*hp/100)
        bx=x+2+(236-bw if inv else 0)
        d.rectangle([bx,18,bx+bw,32],fill=(74,222,128) if hp>30 else (239,68,68))
        d.text((x,38),nome,font=ImageFont.truetype(F,14),fill=(245,240,255))
    d.text((306,14),str(tempo),font=ImageFont.truetype(F,22),fill=(250,204,21))
    if combo>=2:
        d.text((24,64),f'{combo} ACERTOS!',font=ImageFont.truetype(F,24),fill=(250,204,21))
    if aviso:
        tw=d.textlength(aviso,font=ImageFont.truetype(F,26))
        d.text(((W-tw)/2,92),aviso,font=ImageFont.truetype(F,26),fill=(255,255,255),
               stroke_width=2,stroke_fill=(120,40,200))

# roteiro: (dur_frames, pose_piu, x_piu, dy_piu, pose_sombra, x_sombra, dy_sombra, hp1,hp2,combo,aviso)
C=[('idle','idle'),('idle2','idle2'),('idle3','idle3'),('idle2','idle2')]
seq=[]
def add(n,pp,xp,dyp,ps,xs,dys,hp1,hp2,combo=0,aviso=''):
    for i in range(n): seq.append((pp,xp,dyp,ps,xs,dys,hp1,hp2,combo,aviso))
add(18,'taunt',170,0,'idle',470,0,100,100,0,'LUTEM!')
for i in range(24):  # Piu corre, Sombra anda (CPU aproxima)
    seq.append((['correr','correr15','correr2','correr25'][i%4],170+i*6,0,
                ['andar','andar15','andar2','andar25'][i%4],470-i*2,0,100,100,0,''))
# combo de 5 golpes do Piu
golpes=[('soco',96),('soco2',92),('chute',86),('chute2',80),('especial',70)]
for gi,(g,hp2) in enumerate(golpes):
    add(5,g,330+gi*8,0,'hit',430+gi*10,0,100,hp2,gi+1,
        'COMBINACAO DE 5 GOLPES!' if gi==4 else '')
    add(4,'idle2',335+gi*8,0,'hit2',435+gi*10,0,100,hp2,gi+1,'')
add(12,'idle',360,0,'cair2',500,40,100,70,0,'')
add(10,'idle2',360,0,'levantar',500,0,100,70,0,'')
# CPU reage: Sombra avanca e acerta, Piu bloqueia depois
for i in range(16):
    seq.append((['bloquear','bloquear2'][i%2],350,0,
                ['correr','correr2'][i%2],500-i*7,0,100,70,0,''))
add(8,'hit',330,0,'taunt2',400,0,88,70,0,'CONTRA-ATAQUE!')
add(14,'pular2',340,-70,'idle',410,0,88,70,0,'')
add(8,'chute2',395,-30,'hit',445,0,88,60,1,'')
add(16,'vitoria',330,0,'cair',480,46,88,60,0,'PIU VENCE O ROUND!')
for i,(pp,xp,dyp,ps,xs,dys,hp1,hp2,combo,aviso) in enumerate(seq):
    im,d=fundo(i)
    poe(im,'sombra',ps,xs,dys,esp=True)
    poe(im,'piu',pp,xp,dyp)
    hud(d,hp1,hp2,99-i//24,combo,aviso)
    im.convert('RGB').save(OUT/f'{i:04d}.png')
print(len(seq),'quadros em',OUT)
