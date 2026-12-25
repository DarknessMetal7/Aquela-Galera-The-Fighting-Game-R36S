#!/usr/bin/env python3
"""v2.37.3: decisoes do Guigo (2026-12-20 17:13-17:15 -03).
1) Corredor do Terror entra como CEN_TERROR=3 (ID novo no
   fim; 0/1/2 intactos): cenario da luta do chefao Sombra
   (etapa final do Arcade + onda do Sombra na
   Sobrevivencia), fora das opcoes/aleatorio/attract.
   Desenho procedural por codigo espelhando o Terror do
   Mobile/3DS (corredor em perspectiva, portas, janela
   com lua, lampada falhando, neblina, pocas) e tema
   drone menor tenso, sem PNG novo (484 sprites).
   Replay/snapshot antigos (cenario 0..2) valem; novo
   com 3 tambem.
2) SOCD ultima apertada vence nos dois eixos, menus e
   luta (canais por jogador + fita do treino); soltar
   volta pra outra segurada.
3) Plateia generica da Usina fica (so registro).
Substituicoes exatas, cada uma conferida 1x (exceto
pinos de versao dos testes internos)."""
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
P = BASE / 'src/main.c'
t = P.read_text()


def troca(texto, velho, novo, nome):
    n = texto.count(velho)
    assert n == 1, f'{nome}: {n} ocorrencias'
    return texto.replace(velho, novo)


# ---------- cabecalho + versao ----------
t = troca(t, """   arquivo e sem asset de fora). 2.37.2:""",
"""   arquivo e sem asset de fora). 2.37.3:
   DECISOES DO GUIGO (2026-12-20): (1)
   Corredor do Terror vira o cenario do
   chefao Sombra (etapa final do Arcade +
   onda do Sombra na Sobrevivencia), fora
   das opcoes/aleatorio/attract (comuns:
   Usina do Metal/Praca da Roldao/Sala de
   Pratica); desenho procedural por codigo
   espelhando o Terror do Mobile/3DS
   (corredor/portas/lua/lampada falhando/
   neblina/pocas) + tema drone menor
   tenso, sem PNG novo (484). CEN_TERROR=3
   no fim do enum: IDs 0/1/2, config,
   replay/snapshot antigos intactos.
   (2) SOCD: vale a ULTIMA direcao
   apertada nos dois eixos, menus e luta
   (canais por jogador + fita do treino);
   soltar a ultima volta pra outra
   segurada; dois lados no mesmo quadro:
   direita/baixo vencem. (3) Plateia
   generica da Usina FICA como esta.
   Dano/caixas/frame data/super 70/
   snapshot 3380/save 3 slots+autosave/
   Carregar jogo salvo/Sombra apos
   zerar/narrador pt-BR intocados; folhas
   Darkness D, Batuta D, Nuscas D, Alex
   D, Piu C cordao reto, Mushi E, Sombra
   D. make teste/teste-asan; sem aparelho
   real, ainda nao e a vez do Guigo
   testar, sem 100%/igual ao video.
   Antes: 2.37.2:""", 'cabecalho')
t = troca(t, '#define VERSAO "2.37.2"', '#define VERSAO "2.37.3"', 'versao')
n = t.count('strcmp(VERSAO,"2.37.2")')
assert n > 100, n
t = t.replace('strcmp(VERSAO,"2.37.2")', 'strcmp(VERSAO,"2.37.3")')
print('pinos de versao nos testes internos:', n)

# ---------- SOCD ultima apertada ----------
velho = t[t.index('/* 1.51.0 SOCD NEUTRO'):t.index('static void calculaEdges')]
novo = '''/* 2.37.3 SOCD ULTIMA APERTADA (decisao do Guigo
   2026-12-20, substitui o neutro da 1.51.0,
   paridade Mobile 0.161.3/3DS 0.156.3): direcoes
   opostas juntas (teclado, direcional+analogico,
   pad+tecla), vale a ULTIMA apertada no eixo;
   soltar a ultima volta pra outra se ainda
   segurada. Cada canal (jogador 1/2 + fita do
   treino) guarda o bruto anterior e o vencedor
   de cada eixo: borda de subida vira o vencedor;
   vencedor solto com o oposto segurado, o oposto
   reassume (calculaEdges ve a subida no resolvido:
   comando de super/dash continua possivel). Os
   dois lados subindo no MESMO quadro:
   direita/baixo vencem (desempate deterministico).
   Vale pro fisico (menus/luta, resolvido antes
   das bordas) e pra fita antiga do treino. CPU
   nunca manda opostos: balanceamento identico. */
typedef struct { int pl,pr,pu,pd,venceH,venceV; } SocdCanal;
static SocdCanal socdFis[2],socdFita;
static void resolverSOCD(Input*in,SocdCanal*c){
  if(in->l&&!c->pl) c->venceH=-1;
  if(in->r&&!c->pr) c->venceH=1;
  if(in->u&&!c->pu) c->venceV=-1;
  if(in->d&&!c->pd) c->venceV=1;
  if(c->venceH==-1&&!in->l) c->venceH=in->r?1:0;
  if(c->venceH==1&&!in->r) c->venceH=in->l?-1:0;
  if(c->venceV==-1&&!in->u) c->venceV=in->d?1:0;
  if(c->venceV==1&&!in->d) c->venceV=in->u?-1:0;
  if(!c->venceH) c->venceH=in->r?1:(in->l?-1:0);
  if(!c->venceV) c->venceV=in->d?1:(in->u?-1:0);
  c->pl=in->l; c->pr=in->r; c->pu=in->u; c->pd=in->d;
  in->l=c->venceH==-1; in->r=c->venceH==1;
  in->u=c->venceV==-1; in->d=c->venceV==1;
}
'''
t = t.replace(velho, novo)
t = troca(t, """  log->l=fis->l; log->r=fis->r; log->u=fis->u; log->d=fis->d;
  limpaSOCD(log); /* 1.51.0 opostos = neutro na luta */""",
"""  /* 2.37.3 fis ja vem resolvido pelo SOCD ultima
     apertada (canal do jogador no loop principal) */
  log->l=fis->l; log->r=fis->r; log->u=fis->u; log->d=fis->d;""",
'traduz sem limpa')
t = troca(t, """  limpaSOCD(in); /* 1.51.0 fita antiga com opostos = neutro */""",
"""  resolverSOCD(in,&socdFita); /* 2.37.3 fita: ultima apertada */""",
'fita resolve')
t = troca(t, """      limpaSOCD(&fis[0]); limpaSOCD(&fis[1]); /* 1.51.0 menus */""",
"""      resolverSOCD(&fis[0],&socdFis[0]); /* 2.37.3 menus/luta */
      resolverSOCD(&fis[1],&socdFis[1]);""", 'loop resolve')
t = troca(t, '''    textoCSombra(320,312,1,"2X TRAS DASH - ESQ+DIR/CIMA+BAIXO = NEUTRO - SELECT+START SAI",249,150,80);''',
'''    textoCSombra(320,312,1,"2X TRAS DASH - OPOSTAS: VALE A ULTIMA APERTADA - SELECT+START SAI",249,150,80);''',
'comandos socd')

# ---------- cenario Terror do chefao ----------
velho_cen = t[t.index('/* ---------- 1.52.0 CENARIOS'):t.index('/* ---------- 1.53.0 ACESSIBILIDADE')]
novo_cen = '''/* ---------- 1.52.0 CENARIOS + 1.54.0 SALA DE PRATICA
   + 2.37.3 CORREDOR DO TERROR DO CHEFAO ----
   cenarioAtual e SO desenho/musica (desenhaLuta escolhe o
   fundo, o loop aponta o tema); nenhum numero da luta le
   ele. cenarioOpcao (OPCOES, salvo): 0 ALEATORIO, 1 USINA,
   2 PRACA, 3 PRATICA (1.54.0 anexado: config antigo mantem
   o sentido) - vale pros modos livres (VS CPU/VS 2P/
   Equipe/Treino/Desafios), aleatorio sorteia os 3 comuns.
   Arcade e Sobrevivencia tem rotacao propria e ignoram a
   opcao:
   - 2.37.3 (decisao do Guigo): o Corredor do Terror e o
     cenario da luta do chefao Sombra -- etapa final do
     Arcade e onda do Sombra na Sobrevivencia -- e NAO e
     cenario comum (fora das opcoes/aleatorio/attract).
     CEN_TERROR=3 no fim do enum: IDs 0/1/2, config e
     replay/snapshot antigos intactos.
   - Arcade conta do FIM pra tras: chefao (ultima etapa)
     sempre TERROR, penultimo (Darkness) sempre PRACA,
     antes gira os 3 comuns sem repetir vizinho (total 6:
     Pratica Praca Usina Pratica Praca Terror; total 7:
     Usina Pratica Praca Usina Pratica Praca Terror).
   - Sobrevivencia gira os 3 comuns por onda (1 Praca,
     2 Usina, 3 Pratica, 4 Praca...), mas a onda do
     Sombra (chefao) e sempre no Terror. */
enum { CEN_USINA,CEN_PRACA,CEN_PRATICA,CEN_TERROR };
static int cenarioAtual;   /* 0 Usina, 1 Praca, 2 Pratica, 3 Terror */
static int cenarioOpcao;   /* 0 aleat., 1 Usina, 2 Praca, 3 Pratica */
static const char*CENARIO_NOME[4]={"USINA DO METAL",
                                   "PRAÇA DA ROLDÃO",
                                   "SALA DE PRATICA",
                                   "CORREDOR DO TERROR"};
static int cenarioArcade(int etapa,int total){
  int doFim;
  if(total<1) total=1;
  etapa=clampi(etapa,0,total-1);
  doFim=total-1-etapa; /* 0 chefao, 1 penultimo, 2 antepenultimo */
  if(doFim==0) return CEN_TERROR; /* 2.37.3 chefao no Terror */
  return doFim%3; /* 1 Praca, 2 Pratica, 0 Usina: gira sem repetir */
}
static int cenarioSobrevivencia(int onda){
  static const int GIRO[3]={CEN_PRACA,CEN_USINA,CEN_PRATICA};
  if(onda<1) onda=1;
  if(sobrevivenciaEhOndaChefao(onda)) return CEN_TERROR;
  return GIRO[(onda-1)%3];
}
static int cenarioPorOpcao(int opcao,int sorteio){
  if(opcao>=1&&opcao<=3) return opcao-1; /* fixo manda (comum) */
  return sorteio<0?0:(sorteio>2?2:sorteio); /* aleatorio 0..2 */
}
'''
t = t.replace(velho_cen, novo_cen)

# sobrevivenciaEhOndaChefao precisa existir antes: conferir
assert t.index('sobrevivenciaEhOndaChefao') < t.index('static int cenarioSobrevivencia') or \
    'static int sobrevivenciaEhOndaChefao' in t[:t.index('static int cenarioSobrevivencia')], \
    'sobrevivenciaEhOndaChefao definida depois do uso'

# clamps de cenario 0..2 -> 0..3 (replay/snapshot/VS/tema)
for velho_s, novo_s, nome in [
    ('cenarioAtual=clampi(r->cenario,0,2); /* 1.54.0 */',
     'cenarioAtual=clampi(r->cenario,0,3); /* 2.37.3 Terror */', 'clamp replay'),
    ('cenarioAtual=clampi(s->cenario,0,2); /* 1.54.0 */',
     'cenarioAtual=clampi(s->cenario,0,3); /* 2.37.3 Terror */', 'clamp snapshot'),
    ('if(s->cenario<0||s->cenario>2) return 0; /* 1.54.0 */',
     'if(s->cenario<0||s->cenario>3) return 0; /* 2.37.3 */', 'valida snapshot'),
    ('CENARIO_NOME[clampi(cenarioAtual,0,2)]);',
     'CENARIO_NOME[clampi(cenarioAtual,0,3)]);', 'vs nome'),
    ('clampi(cenarioAtual,0,2):0;',
     'clampi(cenarioAtual,0,3):0;', 'tema loop'),
]:
    t = troca(t, velho_s, novo_s, nome)

t = troca(t, '''      "CENARIO VALE VS, EQUIPE E TREINO - ARCADE E SOBREVIVENCIA GIRAM",''',
'''      "CENARIO VALE VS, EQUIPE E TREINO - TERROR E O PALCO DO CHEFAO",''',
'opcoes aviso')
t = troca(t, """  if(cenarioAtual==CEN_PRACA) desenhaFundoPraca(0,camX);
  else if(cenarioAtual==CEN_PRATICA) desenhaFundoPratica(0,camX);
  else desenhaFundo(0,camX); /* 1.54.0 palco da partida */""",
"""  if(cenarioAtual==CEN_PRACA) desenhaFundoPraca(0,camX);
  else if(cenarioAtual==CEN_PRATICA) desenhaFundoPratica(0,camX);
  else if(cenarioAtual==CEN_TERROR) desenhaFundoTerror(0,camX);
  else desenhaFundo(0,camX); /* 2.37.3 palco da partida */""",
'desenha luta palco')

# ---------- tema musical do Terror (drone) ----------
t = troca(t, """/* 1.54.0 tema por palco: 0 Usina (riff de sempre), 1 Praca
   (melodico em Re menor), 2 Sala de Pratica (seco em La
   menor). O loop principal aponta pro cenario da luta;
   menu/intro ficam no 0. So o sequenciador le isto. */""",
"""/* 1.54.0 tema por palco: 0 Usina (riff de sempre), 1 Praca
   (melodico em Re menor), 2 Sala de Pratica (seco em La
   menor); 2.37.3: 3 Corredor do Terror (drone menor
   tenso, sem frase aguda, espelho do Mobile). O loop
   principal aponta pro cenario da luta; menu/intro
   ficam no 0. So o sequenciador le isto. */""", 'tema doc')
t = troca(t, """static const int MUS_RAIZ[3][4]={{40,40,36,38},{38,38,34,36},
                                 {45,45,41,43}};""",
"""static const int MUS_RAIZ[4][4]={{40,40,36,38},{38,38,34,36},
                                 {45,45,41,43},{33,33,32,31}};""",
'tema raiz')
t = troca(t, """static const int MUS_RIFF[3][16]={
  {0,-1,0,0,-1,0,12,-1,0,-1,0,7,-1,10,7,3},
  {0,0,7,0,10,0,7,3,0,0,7,0,12,10,7,3},
  {0,-1,0,-1,0,-1,3,-1,0,-1,0,-1,5,-1,3,-1}};""",
"""static const int MUS_RIFF[4][16]={
  {0,-1,0,0,-1,0,12,-1,0,-1,0,7,-1,10,7,3},
  {0,0,7,0,10,0,7,3,0,0,7,0,12,10,7,3},
  {0,-1,0,-1,0,-1,3,-1,0,-1,0,-1,5,-1,3,-1},
  {0,-1,-1,-1,-1,-1,1,-1,0,-1,-1,-1,-1,-1,6,-1}};""",
'tema riff')
t = troca(t, """static const int MUS_LEAD_TOM[3]={0,-2,5};""",
"""static const int MUS_LEAD_TOM[4]={0,-2,5,0};""", 'tema lead tom')
t = troca(t, """static const int MUS_GATE[3]={1900,3400,1200};""",
"""static const int MUS_GATE[4]={1900,3400,1200,9000};""", 'tema gate')
assert t.count('musicaTema>2?2:musicaTema') == 2
t = t.replace('musicaTema>2?2:musicaTema', 'musicaTema>3?3:musicaTema')
t = troca(t, """  if(MUS_LEAD[compasso][pos]){""",
"""  if(tema!=3&&MUS_LEAD[compasso][pos]){ /* Terror: sem frase */""",
'tema sem lead')

# ---------- desenho do Terror ----------
terror = '''
/* ---------- 2.37.3 cenario: Corredor do Terror ----------
   Palco do chefao Sombra (decisao do Guigo), pixel art
   por codigo espelhando o Terror do Mobile/3DS: corredor
   em perspectiva com portas dos lados, janela com lua no
   fundo, lampada pendurada falhando com cone de luz,
   neblina baixa andando, pocas com anel de goteira e
   poeira no ar. So desenho deterministico pelo cenaFrame
   (congela no hitstop igual aos outros palcos), zero
   alocacao, nenhum sprite novo (484). */
static void desenhaFundoTerror(int escuro,float cam){
  int i,k;
  /* fundo frio quase preto, clareando pro centro do corredor */
  for(i=0;i<30;i++){ int u=i<15?i*255/14:(29-i)*255/14;
    cor(5+u/28,7+u/24,13+u/16,255); ret(-24,i*16,LW+48,16); }
  /* parede do fundo do corredor (0.30) com tijolo aparente */
  { int cx=px(512,cam,0.30f);
    cor(26,30,42,255); ret(cx-150,66,300,300);
    cor(18,21,32,255);
    for(i=0;i<10;i++) ret(cx-150,92+i*28,300,3);
    for(i=0;i<8;i++) ret(cx-150+i*40+(i%2)*18,66,3,300);
    cor(40,46,64,255); moldura(cx-150,66,300,300,5);
    /* janela com lua crescente no fundo */
    cor(10,14,30,255); ret(cx-58,96,116,132);
    cor(52,60,84,255); moldura(cx-58,96,116,132,5);
    cor(180,200,230,255); circuloPixel(cx-6,150,34);
    cor(10,14,30,255); circuloPixel(cx+12,140,30);
    for(k=0;k<10;k++){ unsigned h=hashInt((unsigned)k*53u+7u);
      cor(220,235,255,110+(int)(h%110));
      ret(cx-50+(int)(h%100),104+(int)((h>>6)%112),3,3); }
    cor(52,60,84,255); ret(cx-3,96,6,132); ret(cx-58,158,116,6);
    /* porta do fundo, fechada, com fresta de luz embaixo */
    cor(34,26,22,255); ret(cx-42,252,84,114);
    cor(22,16,14,255); moldura(cx-42,252,84,114,5);
    cor(48,38,30,255); ret(cx-30,266,24,40); ret(cx+6,266,24,40);
    ret(cx-30,316,24,38); ret(cx+6,316,24,38);
    cor(250,220,140,150+((cenaFrame/9)%2)*60);
    ret(cx-42,362,84,4);
    cor(120,110,90,255); circuloPixel(cx+30,312,5); }
  /* paredes laterais em degraus de perspectiva (0.55) */
  for(i=0;i<2;i++){ int lado=i?1:-1;
    for(k=0;k<6;k++){ int x=px(512.0f+lado*(196+k*118),cam,0.55f);
      int alt=286+k*24,y=FLOOR_Y-alt;
      if(x<-140||x>LW+20) continue;
      cor(16+k*2,19+k*2,29+k*3,255);
      ret(lado<0?x-118:x,y,118,alt);
      cor(30,34,48,255); ret(lado<0?x-118:x,y,118,5);
      /* porta lateral com batente e macaneta */
      { int dx=lado<0?x-92:x+26,dw=66,dy=y+44;
        cor(38,29,24,255); ret(dx,dy,dw,FLOOR_Y-dy-6);
        cor(24,18,15,255); moldura(dx,dy,dw,FLOOR_Y-dy-6,5);
        cor(50,39,31,255);
        ret(dx+10,dy+16,dw-20,52); ret(dx+10,dy+82,dw-20,52);
        cor(130,118,96,255);
        circuloPixel(lado<0?dx+dw-14:dx+14,dy+104,5);
        /* numero da porta apagado */
        cor(150,160,180,120); ret(dx+dw/2-7,dy+24,14,4); }
      /* quadro torto na parede entre as portas */
      if(k%2==0){ int qx=lado<0?x-30:x+6;
        cor(12,12,22,255); ret(qx,y+30,34,44);
        cor(70,58,40,255); moldura(qx,y+30,34,44,4);
        cor(90,100,130,160); circuloPixel(qx+17,y+48,9);
        cor(12,12,22,255); circuloPixel(qx+21,y+45,7); } } }
  /* lampada pendurada falhando (0.65): fio, bulbo e cone */
  { int cx=px(512,cam,0.65f);
    int bal=(int)(sinf(cenaFrame*0.021f)*9.0f);
    int falha=((cenaFrame*7)%61)<7||((cenaFrame*13)%197)<3;
    int luz=falha?36:150;
    cor(8,8,16,255); linha(cx,0,cx+bal,58,3);
    cor(40,44,58,255); ret(cx+bal-16,58,32,10);
    cor(250,240,190,luz+60); circuloPixel(cx+bal,78,10);
    SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
    cor(250,240,190,luz/3);
    circuloPixel(cx+bal,86,42);
    cor(250,240,190,luz/6);
    for(k=0;k<9;k++) ret(cx+bal-34-k*17,92+k*37,68+k*34,37);
    SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_NONE); }
  /* piso de tabuas escuras com reflexo frio (1.00) */
  for(i=0;i<17;i++){ int x=px((float)(i*64),cam,1.0f);
    if(x<-70||x>LW+10) continue;
    cor(i%2?17:21,i%2?19:23,i%2?28:34,255);
    ret(x,FLOOR_Y,64,LH-FLOOR_Y);
    cor(8,9,15,255); ret(x,FLOOR_Y,3,LH-FLOOR_Y); }
  cor(56,64,88,255); ret(-24,FLOOR_Y,LW+48,4);
  /* pocas com anel de goteira e reflexo da lua */
  for(i=0;i<5;i++){ unsigned h=hashInt((unsigned)i*97u+31u);
    int x=px(120.0f+(float)(h%800),cam,1.0f);
    int y=FLOOR_Y+16+(int)((h>>6)%30);
    int anel=(cenaFrame/6+i*7)%26;
    if(x<-90||x>LW+90) continue;
    SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
    cor(120,150,200,54); circuloPixel(x,y,34);
    cor(170,200,240,44); circuloPixel(x-8,y-2,16);
    cor(200,225,255,90-anel*3);
    ret(x-anel,y-2,anel*2,2); ret(x-anel/2,y+3,anel,2);
    SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_NONE); }
  /* neblina baixa andando (0.90) */
  SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_BLEND);
  for(i=0;i<12;i++){ int ciclo=(cenaFrame+i*47)%420;
    int x=px((float)((i*173)%1100),cam,0.90f)+ciclo/3-70;
    int y=FLOOR_Y-34-(i%3)*17;
    if(x<-240||x>LW+40) continue;
    cor(180,200,220,26);
    circuloPixel(x+70,y+16,30); circuloPixel(x+120,y+12,36);
    circuloPixel(x+170,y+18,28); ret(x+40,y+14,170,20); }
  SDL_SetRenderDrawBlendMode(ren,SDL_BLENDMODE_NONE);
  /* poeira no cone de luz */
  for(i=0;i<20;i++){ unsigned h=hashInt((unsigned)i*67u+13u);
    int ciclo=(cenaFrame+i*31)%260;
    int x=px(360.0f+(float)(h%320),cam,0.80f)+
          (int)(sinf(ciclo*0.05f+i)*10);
    int y=90+(int)((h>>6)%300)+ciclo/9;
    if(x<-4||x>LW+4||y>FLOOR_Y) continue;
    cor(230,225,200,60+(int)(h%80)); ret(x,y,3,3); }
  if(escuro){ cor(3,4,10,130); ret(-24,0,LW+48,LH); }
}
'''
t = troca(t, """/* Familia da pose (1.4.0, movida pra ca na 1.24.0): serve pro""",
          terror + """/* Familia da pose (1.4.0, movida pra ca na 1.24.0): serve pro""",
'desenho terror')

# ---------- testes internos: SOCD ----------
velho_socd_teste = t[t.index('  /* 1.51.0 SOCD NEUTRO: opostos se cancelam'):
                     t.index('  /* 1.52.0 SEGUNDO CENARIO')]
novo_socd_teste = '''  /* 2.37.3 SOCD ULTIMA APERTADA (decisao do Guigo,
     substitui o neutro da 1.51.0): ultima apertada
     vence nos dois eixos (fisico/menus/logico/fita),
     soltar volta pra outra segurada, diagonal intacta;
     no motor anda pra ultima e nao defende andando. */
  { int ok=1,k; Input fis,log,prev; float x0; SocdCanal canal;
    memset(&canal,0,sizeof canal);
    memset(&fis,0,sizeof fis); memset(&prev,0,sizeof prev);
    /* aperta esq+cima, depois dir+baixo: ultima vence */
    fis.l=1; fis.u=1; resolverSOCD(&fis,&canal);
    if(!fis.l||fis.r||!fis.u||fis.d) ok=0;
    memset(&fis,0,sizeof fis);
    fis.l=1; fis.r=1; fis.u=1; fis.d=1;
    resolverSOCD(&fis,&canal);
    if(fis.l||!fis.r||fis.u||!fis.d) ok=0;
    /* solta a ultima (dir/baixo): esq/cima reassumem */
    memset(&fis,0,sizeof fis); fis.l=1; fis.u=1;
    resolverSOCD(&fis,&canal);
    if(!fis.l||fis.r||!fis.u||fis.d) ok=0;
    /* aperta dir de novo: vence de novo; solta tudo: neutro */
    memset(&fis,0,sizeof fis); fis.l=1; fis.r=1;
    resolverSOCD(&fis,&canal);
    if(fis.l||!fis.r) ok=0;
    memset(&fis,0,sizeof fis); resolverSOCD(&fis,&canal);
    if(fis.l||fis.r||fis.u||fis.d) ok=0;
    /* dois lados no mesmo quadro: direita/baixo vencem */
    memset(&canal,0,sizeof canal);
    memset(&fis,0,sizeof fis);
    fis.l=1; fis.r=1; fis.u=1; fis.d=1;
    resolverSOCD(&fis,&canal);
    if(fis.l||!fis.r||fis.u||!fis.d) ok=0;
    /* diagonal normal continua valendo */
    memset(&canal,0,sizeof canal);
    memset(&fis,0,sizeof fis); fis.r=1; fis.d=1;
    resolverSOCD(&fis,&canal);
    if(!fis.r||!fis.d) ok=0;
    /* logico: fis resolvido atravessa o traduz */
    memset(&canal,0,sizeof canal);
    memset(&fis,0,sizeof fis); fis.l=1;
    resolverSOCD(&fis,&canal);
    memset(&fis,0,sizeof fis); fis.l=1; fis.r=1; fis.d=1;
    resolverSOCD(&fis,&canal);
    traduzControles(&fis,&log); calculaEdges(&log,&prev);
    if(log.l||!log.r||!log.d||!log.pr) ok=0;
    /* fita antiga com os 4 bits + provocacao: ultima
       (direita/baixo) vence e o MAX nao sai do nada */
    memset(&socdFita,0,sizeof socdFita);
    treinoRecDesempacota(1|2|4|8|128,0,&log);
    if(log.l||!log.r||log.u||!log.d||log.maxAtalho||!log.taunt)
      ok=0;
    /* motor: esq segurada + dir apertada depois = anda
       pra frente sem defender; soltar dir volta a tras */
    preparaTesteEstilo(0,300,560,0); modo=MODO_VS2P;
    fase=FASE_LUTA; x0=F[0].x;
    memset(&canal,0,sizeof canal);
    memset(&prev,0,sizeof prev);
    for(k=0;k<10;k++){ memset(&fis,0,sizeof fis); fis.l=1;
      resolverSOCD(&fis,&canal);
      traduzControles(&fis,&log); calculaEdges(&log,&prev);
      prev=log; frameCount++; atualizaLutador(0,&log); }
    if(F[0].x>=x0) ok=0; /* andou pra tras defendendo */
    x0=F[0].x;
    for(k=0;k<30;k++){ memset(&fis,0,sizeof fis);
      fis.l=1; fis.r=1; /* dir foi a ultima apertada */
      resolverSOCD(&fis,&canal);
      traduzControles(&fis,&log); calculaEdges(&log,&prev);
      prev=log; frameCount++; atualizaLutador(0,&log);
      if(F[0].blocking||F[0].crouch||F[0].y!=0) ok=0; }
    if(F[0].x<=x0+10.0f) ok=0; /* avancou sem defender */
    x0=F[0].x;
    for(k=0;k<20;k++){ memset(&fis,0,sizeof fis); fis.l=1;
      resolverSOCD(&fis,&canal);
      traduzControles(&fis,&log); calculaEdges(&log,&prev);
      prev=log; frameCount++; atualizaLutador(0,&log); }
    if(F[0].x>=x0) ok=0; /* soltou a ultima: tras reassume */
    /* texto da pausa cabe; letterbox 640/720/16:9 sem esticar */
    if(textoLarg("2X TRAS DASH - OPOSTAS: VALE A ULTIMA "
                 "APERTADA - SELECT+START SAI",1)>604) ok=0;
    { int x,y,w,h; calculaLetterbox(640,480,&x,&y,&w,&h);
      if(x!=0||y!=0||w!=640||h!=480) ok=0;
      calculaLetterbox(720,720,&x,&y,&w,&h);
      if(x!=0||y!=90||w!=720||h!=540) ok=0;
      calculaLetterbox(1280,720,&x,&y,&w,&h);
      if(x!=160||y!=0||w!=960||h!=720) ok=0; }
    if(TEX_MAX!=142) ok=0;
    tela=TELA_MENU; modo=MODO_VS2P; pausa=0;
    if(strcmp(VERSAO,"2.37.3")) ok=0;
    printf("socd 2.37.3: ultima apertada vence nos dois eixos "
           "(fisico/logico/fita), soltar volta pra outra, "
           "motor avanca sem defender e reassume tras, "
           "letterbox 640/720/16:9, cache teto %d, versao %s, "
           "ok %d\\n",TEX_MAX,VERSAO,ok);
    if(!ok){ printf("FALHA: socd 2.37.3\\n"); erros++; }
  }
'''
t = t.replace(velho_socd_teste, novo_socd_teste)

# ---------- testes internos: cenario ----------
for velho_s, novo_s, nome in [
    ('static const int SEQ6[6]={2,1,0,2,1,0};',
     'static const int SEQ6[6]={2,1,0,2,1,CEN_TERROR};', 'seq6'),
    ('static const int SEQ7[7]={0,2,1,0,2,1,0};',
     'static const int SEQ7[7]={0,2,1,0,2,1,CEN_TERROR};', 'seq7'),
    ('if(cenarioArcade(99,6)!=CEN_USINA) ok=0; /* clamp chefao */',
     'if(cenarioArcade(99,6)!=CEN_TERROR) ok=0; /* clamp chefao */', 'clamp chefao'),
    ('if(cenarioArcade(-3,7)!=CEN_USINA) ok=0;',
     'if(cenarioArcade(-3,7)!=CEN_USINA) ok=0; /* clamp inicio */', 'clamp inicio'),
    ('''    arcadeEtapa=5; cenarioDecidePartida();
    if(cenarioAtual!=CEN_USINA) ok=0; /* chefao na Usina */
    modo=MODO_SOBREVIVENCIA; sobrevivenciaOnda=5;
    cenarioDecidePartida(); if(cenarioAtual!=CEN_USINA) ok=0;
    sobrevivenciaOnda=10; cenarioDecidePartida();
    if(cenarioAtual!=CEN_PRACA) ok=0; /* 1.54.0 giro dos 3 */''',
     '''    arcadeEtapa=5; cenarioDecidePartida();
    if(cenarioAtual!=CEN_TERROR) ok=0; /* 2.37.3 chefao no Terror */
    modo=MODO_SOBREVIVENCIA; sobrevivenciaOnda=5;
    cenarioDecidePartida(); if(cenarioAtual!=CEN_TERROR) ok=0;
    sobrevivenciaOnda=10; cenarioDecidePartida();
    if(cenarioAtual!=CEN_TERROR) ok=0; /* onda do Sombra: Terror */
    sobrevivenciaOnda=4; cenarioDecidePartida();
    if(cenarioAtual!=CEN_PRACA) ok=0; /* comum segue o giro */''',
     'decisao chefao'),
    ('''    if(textoLarg("CENARIO VALE VS, EQUIPE E TREINO - ARCADE E "
                  "SOBREVIVENCIA GIRAM",1)>620) ok=0;''',
     '''    if(textoLarg("CENARIO VALE VS, EQUIPE E TREINO - TERROR E "
                  "O PALCO DO CHEFAO",1)>620) ok=0;
    if(strcmp(CENARIO_NOME[CEN_TERROR],"CORREDOR DO TERROR")) ok=0;
    /* Terror nunca sai da opcao/aleatorio (so do chefao) */
    for(k=0;k<300;k++){ int op=k%5;
      if(cenarioPorOpcao(op,k)==CEN_TERROR) ok=0; }''',
     'aviso + terror fora da opcao'),
]:
    t = troca(t, velho_s, novo_s, nome)

# giro da sobrevivencia no teste: onda chefao vira Terror
t = troca(t, """    { static const int GIRO[3]={CEN_PRACA,CEN_USINA,CEN_PRATICA};
      for(k=1;k<=12;k++)
        if(cenarioSobrevivencia(k)!=GIRO[(k-1)%3]) ok=0; }""",
"""    { static const int GIRO[3]={CEN_PRACA,CEN_USINA,CEN_PRATICA};
      for(k=1;k<=12;k++)
        if(cenarioSobrevivencia(k)!=
           (sobrevivenciaEhOndaChefao(k)?CEN_TERROR:GIRO[(k-1)%3]))
          ok=0; } /* 2.37.3 onda do Sombra no Terror */""",
'giro sobrevivencia')

assert 'limpaSOCD' not in t, t.count('limpaSOCD')
P.write_text(t)
print('R36S v2.37.3 aplicado')
