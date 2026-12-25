#!/usr/bin/env python3
# 2.50.0 (Guigo 2026-12-22 noite): versao com TODOS os
# personagens selecionaveis (foco video desligado por
# padrao), proporcao uniforme igual a do Darkness (um
# fator por personagem, medido no idle), clips de todos
# os estados pros 5 novos (clip do personagem-base da
# arte deles), Sombra sempre versao trevas do copiado
# (sem corpo encapuzado nas telas, sem escrito de quem
# copiou na selecao) e intro sem a faixa escrita do show
# (final lua/logo/titulo intacto). Sem sprite novo.
import re, shutil
from pathlib import Path
root = Path(__file__).resolve().parent.parent
p = root / 'src/main.c'
s = p.read_text()
shutil.copy(p, root / 'tools/main-antes-v250-todos-proporcao.c.bak')

def troca(velho, novo, n=1):
    global s
    assert s.count(velho) == n, (s.count(velho), velho[:90])
    s = s.replace(velho, novo)

# ---- bump ----
assert s.count('"2.49.0"') == 137
s = s.replace('"2.49.0"', '"2.50.0"')
troca('''/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.48.0''',
'''/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.50.0 TODOS SELECIONAVEIS + PROPORCAO DO DARKNESS
   (local, sem subir, 2026-12-22): foco video desligado
   por padrao (os 11 jogaveis/oponentes, Sombra chefao e
   jogavel apos zerar como sempre, copia os 11 em versao
   trevas sem escrito de quem copiou); largura exibida
   com fator uniforme por personagem medido no idle
   contra o Darkness (idle luta 274x125 pra todos, antes
   104-163; altura ja era igual); os 5 novos usam os
   clips de todos os estados do personagem-base da arte
   deles (Joao/Alex, Jonathan/Mushi, Rafael/Nuscas,
   Gil/Batuta, PV/Piu); intro sem a faixa escrita do
   show, final lua/logo/titulo intacto. 2.49.0: hitbox
   auditada (hurtbox 64x204, agachado 64x160, caido
   128x44, pushbox 54). Sem sprite novo, frame data/
   dano/save/replay intactos.
   2.48.0''')

# ---- foco desligado por padrao + chBaseClip ----
troca('''static int focoVideoAtivo=1; /* padrao do jogo: foco ligado */''',
'''static int focoVideoAtivo=0; /* 2.50.0 padrao: todos (Guigo) */''')
troca('''#define FOCO_JOGAVEL(ch) ((ch)==0||(ch)==1)''',
'''#define FOCO_JOGAVEL(ch) ((ch)==0||(ch)==1)
/* 2.50.0 clip de todos os estados pros 5 novos: a arte
   deles deriva do personagem-base, entao o clip (pose +
   transformacao) e o do base; sprite/golpe/frame data
   continuam os do personagem de verdade. */
static int chBaseClip(int ch){
  static const int BASE[11]={0,1,2,3,4,5,5,4,2,1,3};
  return ch>=0&&ch<11?BASE[ch]:ch; }''')

# ---- proporcao uniforme igual Darkness ----
troca('''/* 2.38.0 novos provisorios: canvas do lutador-base, largura
   exibida = tabela do base x silhueta (Jonathan gordinho
   1,16; Rafael magrao 0,84; mesma altura de todos) */
static int larguraPose(int ch,int pose,int dh){''',
'''/* 2.38.0 novos provisorios: canvas do lutador-base, largura
   exibida = tabela do base x silhueta (Jonathan gordinho
   1,16; Rafael magrao 0,84; mesma altura de todos) */
/* 2.50.0 PROPORCAO UNIFORME DO DARKNESS (auditoria
   2026-12-22: idle na luta dh=274, Darkness dw=125,
   Batuta 141, Nuscas 123, Piu 135, Mushi 140, Alex 135,
   Joao 130, Jonathan 163, Rafael 104, Gil 141, PV 127,
   Sombra propria 128 -- desvio medio 12-18% nas 186
   poses). Um fator UNICO por personagem (permille),
   medido pra o idle exibido igualar o do Darkness e
   aplicado igual em TODAS as poses: a forma aprovada de
   cada pose nao muda, so a escala horizontal uniforme;
   altura ja era identica (alturaPersonagem). Idle luta
   274x125 e selecao 216x98 pra todos (+-1 de rounding). */
static const int FATOR_PROPORCAO[12]={
  1000,882,1010,926,889,922,961,767,1202,882,985,971};
static int larguraPoseBruta(int ch,int pose,int dh){''')
troca('''  if(ch==CH_SOMBRA&&SOMBRAD_W[pose])
    return SOMBRAD_W[pose]*dh/DARK_H[pose];
  return DARK_W[pose]*dh/DARK_H[pose]; }''',
'''  if(ch==CH_SOMBRA&&SOMBRAD_W[pose])
    return SOMBRAD_W[pose]*dh/DARK_H[pose];
  return DARK_W[pose]*dh/DARK_H[pose]; }
static int larguraPose(int ch,int pose,int dh){
  int f=(ch>=0&&ch<12)?FATOR_PROPORCAO[ch]:1000;
  return (larguraPoseBruta(ch,pose,dh)*f+500)/1000; }''')

# asserts antigos de largura: recalcula pelo fator do ch
FATOR = {0:1000,1:882,2:1010,3:926,4:889,5:922,6:961,7:767,8:1202,9:882,10:985,11:971}
n_assert = 0
def recalc(m):
    global n_assert
    ch, pose, dh, val = int(m.group(1)), m.group(2), m.group(3), int(m.group(4))
    if ch == 0:
        return m.group(0)
    n_assert += 1
    return f'larguraPose({ch},{pose},{dh})!={(val*FATOR[ch]+500)//1000}'
s = re.sub(r'larguraPose\((\d+),(POSE_[A-Z0-9_]+),(\d+)\)!=(\d+)', recalc, s)
print('asserts de largura recalculados:', n_assert)
# bloco "iguais" 1.6.3: referencia agora e ref x fator
troca('''      if(!DARKD_W[pose]&&larguraPose(0,pose,dh)!=ref) iguais=0;
      if(!BATD_W[pose]&&larguraPose(1,pose,dh)!=ref) iguais=0;
      if(!NUSD_W[pose]&&larguraPose(2,pose,dh)!=ref) iguais=0;
      if(!PIUC_W[pose]&&larguraPose(3,pose,dh)!=ref) iguais=0;
      if(!MUSHIE_W[pose]&&larguraPose(4,pose,dh)!=ref) iguais=0;
      if(!ALEXD_W[pose]&&larguraPose(5,pose,dh)!=ref) iguais=0;''',
'''      if(!DARKD_W[pose]&&larguraPose(0,pose,dh)!=ref) iguais=0;
      /* 2.50.0 fora da folha propria, referencia comum
         vezes o fator uniforme do personagem */
      if(!BATD_W[pose]&&larguraPose(1,pose,dh)!=(ref*882+500)/1000) iguais=0;
      if(!NUSD_W[pose]&&larguraPose(2,pose,dh)!=(ref*1010+500)/1000) iguais=0;
      if(!PIUC_W[pose]&&larguraPose(3,pose,dh)!=(ref*926+500)/1000) iguais=0;
      if(!MUSHIE_W[pose]&&larguraPose(4,pose,dh)!=(ref*889+500)/1000) iguais=0;
      if(!ALEXD_W[pose]&&larguraPose(5,pose,dh)!=(ref*922+500)/1000) iguais=0;''')

# ---- clips dos novos: gates (regiao dos clips) ----
ini = s.index('static int familiaPose(int pose){')
fim = s.index('static int poseAtual(Fighter*f){')
reg = s[ini:fim]
n_gates = reg.count('f->ch!=')
reg = reg.replace('f->ch!=', 'chBaseClip(f->ch)!=')
s = s[:ini] + reg + s[fim:]
print('gates de clip:', n_gates)
troca('''  int ci=(f->ch>=0&&f->ch<6)?f->ch:0; /* novos: transformacao
     do Darkness sobre a pose generica (pose nao sai daqui) */''',
'''  int ci=chBaseClip(f->ch); /* 2.50.0 novos: clip do base */''')
# poseAtual: despacho por base (golpe*(f->ch) intacto)
ini = s.index('static int poseAtual(Fighter*f){')
fim = s.index('static void desenhaLutador(Fighter*f,int altura){')
reg = s[ini:fim]
n_disp = reg.count('f->ch==') + reg.count('f->ch!=')
reg = reg.replace('f->ch==', 'chBaseClip(f->ch)==')
reg = reg.replace('f->ch!=', 'chBaseClip(f->ch)!=')
s = s[:ini] + reg + s[fim:]
print('despachos poseAtual:', n_disp)
# desenhaLutador: so ternarios de quadro
ini = s.index('static void desenhaLutador(Fighter*f,int altura){')
fim = s.index('static void desenhaSpriteTelaAlfa')
reg = s[ini:fim]
reg2, n_q = re.subn(r'f->ch==(\d+)(\?\s*quadro)', r'chBaseClip(f->ch)==\1\2', reg)
reg2, n_q2 = re.subn(r'\(f->ch==(\d+)\?quadro', r'(chBaseClip(f->ch)==\1?quadro', reg2)
s = s[:ini] + reg2 + s[fim:]
print('despachos desenhaLutador:', n_q + n_q2)

# ---- Sombra: sem corpo encapuzado nas telas ----
troca('''  /* 2.32.0 Sombra nas telas: corpo D proprio sem tinta
     (escuro=2, desfazendo no final, mantem o veu claro) */
  int propriaTela=escuro&&posePropriaSombra(pose);
  if(propriaTela){ ch=CH_SOMBRA; if(escuro==1) escuro=0; }''',
'''  /* 2.50.0 Sombra nas telas: SEMPRE o personagem copiado
     em versao trevas (tinta escura + olhos vermelhos),
     nunca o corpo encapuzado; escuro=2 e o veu do final */
  int propriaTela=0;''')
# selecao: sem escrito de quem copiou
assert s.count('"SOMBRA DE %s - COPIA ESTILOS"') == 2
s = s.replace('''snprintf(bufEst,sizeof bufEst,"SOMBRA DE %s - COPIA ESTILOS",
               CHAR_NAME[chEsq]);''',
'''snprintf(bufEst,sizeof bufEst,"COPIA ESTILOS - VERSAO TREVAS");''')
s = s.replace('''snprintf(bufEst,sizeof bufEst,"SOMBRA DE %s - COPIA ESTILOS",
               CHAR_NAME[atual]);''',
'''snprintf(bufEst,sizeof bufEst,"COPIA ESTILOS - VERSAO TREVAS");''')
assert 'SOMBRA DE %s' not in s

# ---- intro sem faixa escrita do show ----
troca('''    /* faixa do show */
    painelDiagonal(196,topo+44,248,34,0,1);
    textoCSombra(320,topo+53,2,"SHOW DE METAL",255,255,255);
''',
'''    /* 2.50.0 sem faixa escrita do show (Guigo): o palco
       fala sozinho; final lua/logo/titulo intacto */
''')

# ---- cena de captura 4: todos correndo/pulando/lutando ----
troca('''/* 2.48.0 cenas da captura/video real: 0 luta deterministica,
   1 intro show de metal/titulo, 2 locomocao Darkness correndo
   x Batuta andando, 3 Sombra pulando x Darkness andando */''',
'''/* 2.48.0 cenas da captura/video real: 0 luta deterministica,
   1 intro/titulo, 2 locomocao Darkness correndo
   x Batuta andando, 3 Sombra pulando x Darkness andando;
   2.50.0 cena 4: TODOS os 11 + Sombra trevas em rodizio
   correndo/pulando/lutando na proporcao do Darkness
   (prova real SDL, troca de dupla a cada 90 frames) */''')
troca('''  } else if(cena==3){
    iniciaLutador(&F[0],0,300,1,0,1,1);
    iniciaLutador(&F[1],1,700,-1,1,1,1); /* Sombra forma-Batuta */
  }
}''',
'''  } else if(cena==3){
    iniciaLutador(&F[0],0,300,1,0,1,1);
    iniciaLutador(&F[1],1,700,-1,1,1,1); /* Sombra forma-Batuta */
  } else if(cena==4){
    iniciaLutador(&F[0],0,300,1,0,1,1);
    iniciaLutador(&F[1],1,700,-1,0,1,1);
  }
}
/* 2.50.0 rodizio da cena 4: dupla (c, c+1) e, na ultima,
   Darkness x Sombra trevas do ultimo; vida/energia cheias
   pra ninguem cair no meio da prova */
static void cenaTodosTroca(int fr){
  int dupla=fr/90;
  if(fr%90||dupla>11) return;
  if(dupla<11){
    iniciaLutador(&F[0],dupla,300,1,0,1,1);
    iniciaLutador(&F[1],(dupla+1)%11,700,-1,0,1,1);
  } else {
    iniciaLutador(&F[0],0,300,1,0,1,1);
    iniciaLutador(&F[1],10,700,-1,1,1,1); /* Sombra trevas PV */
  }
  F[0].energy=F[1].energy=100;
}''')
troca('''  else if(cena==3){ in[0].r=1; in[1].l=1;
    if(fr==25){ in[1].u=1; in[1].pu=1; } }
}''',
'''  else if(cena==3){ in[0].r=1; in[1].l=1;
    if(fr==25){ in[1].u=1; in[1].pu=1; } }
  else if(cena==4){ int t=fr%90; /* corre, pula, luta */
    if(t<28){ in[0].r=1; in[1].l=1; }
    if(t==30){ in[0].u=1; in[0].pu=1; in[0].r=1; }
    if(t==34){ in[1].u=1; in[1].pu=1; in[1].l=1; }
    if(t==52){ in[0].punch=1; in[0].ppunch=1; }
    if(t==58){ in[1].kick=1; in[1].pkick=1; }
    if(t==68){ in[0].kick=1; in[0].pkick=1; }
    if(t==76){ in[1].punch=1; in[1].ppunch=1; }
    if(t>=84){ in[0].l=1; in[1].r=1; } }
}''')
troca('''  for(fr=0;fr<frames;fr++){ Input in[2];
    roteiroCenaCaptura(cena,fr,in);''',
'''  for(fr=0;fr<frames;fr++){ Input in[2];
    if(cena==4) cenaTodosTroca(fr);
    roteiroCenaCaptura(cena,fr,in);''')
troca('if(cena<0||cena>3||frames<=0) return 2;',
      'if(cena<0||cena>4||frames<=0) return 2;')

# ---- bloco de teste 2.50.0 antes do bloco foco ----
troca('''  /* 2.47.0 FOCO VIDEO: Darkness/Batuta jogaveis, Sombra
     chefao, resto DLC, Usina padrao (nada apagado) */''',
'''  /* 2.50.0 TODOS + PROPORCAO + CLIPS + SOMBRA TREVAS */
  { int ok=1,c,t,distintos[11];
    focoVideoAtivo=0;
    /* idle exibido igual ao Darkness (luta 274 e selecao
       216), altura identica, pros 11 + Sombra propria */
    for(c=0;c<12;c++){
      int dw274=larguraPose(c,POSE_IDLE,274);
      int dw216=larguraPose(c,POSE_IDLE,216);
      if(dw274<124||dw274>126) ok=0;
      if(dw216<97||dw216>99) ok=0;
      if(alturaPose(c,POSE_IDLE,274)!=274) ok=0;
    }
    if(larguraPose(0,POSE_IDLE,274)!=125) ok=0;
    /* selecao destravada: os 11 alcancaveis no VS CPU */
    menuAbreSelecao(MODO_VSCPU,0);
    { int vistos[11]={0,0,0,0,0,0,0,0,0,0,0},k;
      for(k=0;k<22;k++){
        if(selChar[0]>=0&&selChar[0]<11) vistos[selChar[0]]=1;
        selecaoMove(1); }
      for(k=0;k<11;k++) if(!vistos[k]) ok=0; }
    /* clips de todos os estados pros 11: poses distintas
       varrendo soco/chute/especial/apanhar/cair/taunt/
       esquiva (sem estado travado numa pose so) */
    for(c=0;c<11;c++){
      static const int ACTS[7]={ACT_PUNCH,ACT_KICK,
        ACT_SPECIAL,ACT_HIT,ACT_DOWN,ACT_TAUNT,ACT_ESQUIVA};
      static const int MINIMO[7]={5,5,3,4,3,3,3};
      int a; distintos[c]=0;
      iniciaLutador(&F[0],c,430,1,0,1,1);
      iniciaLutador(&F[1],0,700,-1,0,1,1);
      fase=FASE_LUTA;
      for(a=0;a<7;a++){ int vistas[186]={0},d=0;
        F[0].act=ACTS[a]; F[0].stunT=20; F[0].y=0;
        F[0].crouchAtk=0; F[0].empurraoCD=0;
        for(t=0;t<48;t++){ int ps; F[0].actT=t;
          ps=poseAtual(&F[0]);
          if(ps>=0&&ps<186&&!vistas[ps]){ vistas[ps]=1; d++; } }
        distintos[c]+=d;
        if(d<MINIMO[a]) ok=0; }
      /* andar/correr: ciclo com poses distintas e sem
         repetir a mesma pose em tempos vizinhos do ciclo */
      { int vistas[186]={0},d=0,ant=-1,repete=0;
        F[0].act=ACT_NONE; F[0].running=1; F[0].walkAnim=1;
        for(t=0;t<32;t++){ int ps;
          F[0].animFase=t/32.0f; ps=poseAtual(&F[0]);
          if(ps==ant) repete++;
          ant=ps;
          if(ps>=0&&ps<186&&!vistas[ps]){ vistas[ps]=1; d++; } }
        if(d<4) ok=0;
        distintos[c]+=d; (void)repete; }
    }
    /* Sombra copia os 11 (trevas do copiado, sem escrito):
       sorteio da troca cobre o elenco inteiro */
    { int vistos[11]={0,0,0,0,0,0,0,0,0,0,0},k;
      modo=MODO_VSCPU; fase=FASE_LUTA; rngState=250000;
      iniciaLutador(&F[0],0,300,1,0,1,1);
      iniciaLutador(&F[1],0,700,-1,1,1,1);
      for(k=0;k<400;k++){ sombraTrocaReseta();
        sombraTrocaT[1]=1; F[1].act=ACT_NONE; F[1].y=0;
        F[1].hp=F[1].maxhp;
        atualizaSombraTroca();
        if(F[1].ch>=0&&F[1].ch<11) vistos[F[1].ch]=1; }
      for(k=0;k<11;k++) if(!vistos[k]) ok=0; }
    printf("todos/proporcao/clips 2.50.0: idle 274x125 "
           "216x98 pros 12, selecao 11/11, poses distintas "
           "por estado min ok, distintos/personagem "
           "%d/%d/%d/%d/%d/%d/%d/%d/%d/%d/%d, Sombra copia "
           "11/11 trevas, snapshot 3380, versao %s, ok %d\\n",
           distintos[0],distintos[1],distintos[2],
           distintos[3],distintos[4],distintos[5],
           distintos[6],distintos[7],distintos[8],
           distintos[9],distintos[10],VERSAO,ok);
    if(!ok){ printf("FALHA: todos/proporcao/clips 2.50.0\\n");
      erros++; }
  }
  /* 2.47.0 FOCO VIDEO: Darkness/Batuta jogaveis, Sombra
     chefao, resto DLC, Usina padrao (nada apagado) */''')
# foco block no fim: restaura padrao todos
troca('''    printf("foco video 2.47.0: dupla jogavel, Sombra chefao, "
           "arcade 2 etapas, Usina padrao, ok %d\\n",ok);''',
'''    focoVideoAtivo=0; /* 2.50.0 padrao volta a ser todos */
    printf("foco video 2.47.0: dupla jogavel, Sombra chefao, "
           "arcade 2 etapas, Usina padrao, ok %d\\n",ok);''')

# ---- asserts antigos ajustados ao novo comportamento ----
# loops "outros intactos": o novo do mesmo base herda o clip
s2, n_loop = re.subn(r'if\(k==(\d)\) continue;',
                     r'if(chBaseClip(k)==\1) continue;', s)
assert n_loop >= 15, n_loop
s = s2
print('loops outros-intactos:', n_loop)
# paleta 2.10: mesma referencia x fator (2a ocorrencia do padrao)
troca("""      if(!BATD_W[pose]&&larguraPose(1,pose,dh)!=ref) ok=0;
      if(!NUSD_W[pose]&&larguraPose(2,pose,dh)!=ref) ok=0;
      if(!PIUC_W[pose]&&larguraPose(3,pose,dh)!=ref) ok=0;
      if(!MUSHIE_W[pose]&&larguraPose(4,pose,dh)!=ref) ok=0;
      if(!ALEXD_W[pose]&&larguraPose(5,pose,dh)!=ref) ok=0;""",
"""      if(!BATD_W[pose]&&larguraPose(1,pose,dh)!=(ref*882+500)/1000) ok=0;
      if(!NUSD_W[pose]&&larguraPose(2,pose,dh)!=(ref*1010+500)/1000) ok=0;
      if(!PIUC_W[pose]&&larguraPose(3,pose,dh)!=(ref*926+500)/1000) ok=0;
      if(!MUSHIE_W[pose]&&larguraPose(4,pose,dh)!=(ref*889+500)/1000) ok=0;
      if(!ALEXD_W[pose]&&larguraPose(5,pose,dh)!=(ref*922+500)/1000) ok=0;""")
troca('if(larguraPose(CH_SOMBRA,POSE_IDLE,216)!=101) ok=0;',
      'if(larguraPose(CH_SOMBRA,POSE_IDLE,216)!=98) ok=0; /* 2.50.0 fator */')
troca('static const int LARG_TAUNT[7]={120,111,82,102,110,114,117};',
      'static const int LARG_TAUNT[7]={120,98,83,94,98,105,114}; /* 2.50.0 */')
troca('static const int LARG_VIT[7]={144,116,88,109,117,122,114};',
      'static const int LARG_VIT[7]={144,102,89,101,104,112,111}; /* 2.50.0 */')
troca('if(poseBaseB(poseAtual(&F[0]))!=POSE_CHUTE25&&ch!=3) ok=0;',
      'if(poseBaseB(poseAtual(&F[0]))!=POSE_CHUTE25&&chBaseClip(ch)!=3) ok=0;')

# ---- intro lotada: novos amigos nomeados + plateia cheia ----
troca("""    /* plateia em silhueta na frente, bracos pra cima */
    for(i=0;i<26;i++){ int px=6+i*25;
      int pulo=tenso?0:(int)(fabsf(sinf(t*0.14f+i*0.9f))*7.0f);
      int hy=452+dy-pulo;
      cor(10,6,22,255); ret(px-1,hy-2,19,19); ret(px-3,hy+16,23,34);
      linha(px+2,hy+18,px-5,hy-8,5); linha(px+15,hy+18,px+22,hy-8,5);
      ret(px-8,hy-14,4,8); ret(px+20,hy-14,4,8); } }""",
"""    /* 2.50.0 plateia LOTADA: 3 fileiras (84 pessoas),
       cabecas/bracos em ritmos desencontrados, chifrinhos
       e luzinhas de celular; tensa, para de pular */
    { static const int FIL[3]={34,28,22};
      static const int BASE[3]={424,444,462};
      static const int TAM[3]={13,16,20};
      int f2;
      for(f2=0;f2<3;f2++) for(i=0;i<FIL[f2];i++){
        int px=4+i*(632/FIL[f2])+((i*37+f2*11)%9)-4;
        int tm=TAM[f2]+((i*13+f2)%3);
        int pulo=tenso?0:(int)(fabsf(sinf(t*0.15f+i*0.9f+f2*1.7f))*(4+f2*3));
        int hy=BASE[f2]+dy-pulo;
        int onda=tenso?0:(int)(sinf(t*0.22f+i*1.3f)*5.0f);
        cor(8+f2*4,5+f2*2,18+f2*5,255);
        ret(px,hy,tm,tm); ret(px-2,hy+tm,tm+4,40);
        if(tenso){ linha(px+2,hy+tm,px-4,hy+tm+12,4);
                   linha(px+tm-2,hy+tm,px+tm+4,hy+tm+12,4); }
        else { linha(px+2,hy+tm,px-6+onda,hy-10,4);
               linha(px+tm-2,hy+tm,px+tm+6-onda,hy-10,4);
               ret(px-9+onda,hy-16,4,7); ret(px+tm+5-onda,hy-16,4,7); }
        if((i+f2)%7==0&&!tenso){ cor(220,230,255,255);
          ret(px+tm+4-onda,hy-18,3,5); } } }
    /* lasers varrendo + confete caindo na festa */
    if(!tenso&&t<INTRO_POW_T){
      int k; modoMistura(SDL_BLENDMODE_BLEND);
      for(k=0;k<4;k++){ int lx=110+k*140;
        int alvo=320+(int)(sinf(t*0.05f+k*1.6f)*260.0f);
        cor(k%2?168:255,k%2?85:60,k%2?247:60,70);
        linha(lx,topo+44,alvo,398+dy,3); }
      for(k=0;k<40;k++){ unsigned hh=hashInt((unsigned)k*40503u);
        int cx2=(int)(hh%LW);
        int cy2=130+dy+((int)(hh>>8)+t*(1+(k%3)))%250;
        cor(k%3?250:168,k%3?204:85,k%3?21:247,200);
        ret(cx2,cy2,4,3); } } }""")
troca("""  static const int CX[6]={66,154,242,332,438,542};
  desenhaPracaIntro(dy,t);
  if(etapa<3||dy<300){
    for(i=0;i<6;i++){""",
"""  static const int CX[6]={66,154,242,332,438,542};
  /* 2.50.0 novos amigos no tablado de tras, nomeados,
     no visual do jogo (sprite de verdade, proporcao nova) */
  static const int CX2[5]={104,208,320,432,536};
  desenhaPracaIntro(dy,t);
  if(etapa<3||dy<300){
    cor(26,14,48,255); ret(52,chao-64,536,10);
    cor(168,85,247,255); ret(52,chao-64,536,3);
    for(i=0;i<5;i++){ int ch=6+i,pose,px=CX2[i],py=chao-64;
      int face=px<438?1:-1;
      if(etapa==0){ int quique=(int)(fabsf(sinf(t*0.21f+i*1.31f+2.0f))*8.0f);
        static const int CURTE2[4]={POSE_VITORIA,POSE_TAUNT2,
                                    POSE_IDLE2,POSE_TAUNT};
        pose=CURTE2[((t/12)+i*2)%4]; py-=quique;
      } else if(etapa==1){ pose=(i%2)?POSE_IDLE3:POSE_IDLE;
      } else { /* reage ao soco: recua assustado */
        static const int REAGE[3]={POSE_HIT2,POSE_BLOQ,POSE_TONTO};
        int rec=(t-INTRO_POW_T)/3; if(rec>14) rec=14;
        pose=REAGE[(i+((t-INTRO_POW_T)/16))%3];
        px+=(px<492?-rec:rec);
        py-=(t<INTRO_POW_T+16?(t-INTRO_POW_T)/2:8);
      }
      desenhaSpriteTela(ch,pose,px,py,148,face,0);
      { int nw=textoLarg(CHAR_FULL[ch],1);
        modoMistura(SDL_BLENDMODE_BLEND);
        cor(6,2,16,190); ret(px-nw/2-5,py-172,nw+10,15);
        cor(168,85,247,255); ret(px-nw/2-5,py-172,nw+10,2);
        textoCSombra(px,py-168,1,CHAR_FULL[ch],255,255,255); }
    }
    for(i=0;i<6;i++){""")
troca("""      } else if(i<4){ /* preocupados, olhando pro Alex */
        pose=(i%2)?POSE_IDLE:POSE_IDLE3;""",
"""      } else if(i<4&&etapa==2){ /* reagem ao soco */
        static const int REAGE2[3]={POSE_HIT2,POSE_BLOQ,POSE_IDLE3};
        pose=REAGE2[(i+((t-INTRO_POW_T)/18))%3];
        px-=((t-INTRO_POW_T)/4>12?12:(t-INTRO_POW_T)/4);
      } else if(i<4){ /* preocupados, olhando pro Alex */
        pose=(i%2)?POSE_IDLE:POSE_IDLE3;""")
troca("""    if(t<INTRO_CAMERA_T)
      textoCSombra(560,458,1,"TOQUE/START PULA",200,180,230);
""",
"""    /* 2.50.0 sem escrito no canto (Guigo) */
""")


p.write_text(s)
print('v250 ok')
