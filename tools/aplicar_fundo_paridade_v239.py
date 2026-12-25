#!/usr/bin/env python3
"""Passe de fundo/paridade visual (mesma v2.39.0 local, so R36S/R36H).

Substitui desenhaLuzCena/desenhaPosCena por uma versao pintada em
camadas (bar metal neon roxo na Usina: parede com tijolo, nichos
arqueados, prateleiras com garrafas em duas profundidades, balcao,
luminarias com halo/cone, neon com reflexo no chao e veu
dessaturado atras dos lutadores), sem placa central gigante nem
texto empilhado. Sala de Pratica deixa de ganhar prateleira de bar
(so luz/reflexo proprios); Praca da Roldao ganha cordoes com fio
em catenaria/halo/reflexo; Corredor do Terror ganha halo/cone da
lampada falhando (continua so do chefao Sombra: logica intacta).
Plateia generica da Usina fica (desenhaFundo intocado).
So desenho: frame data/dano/caixas/balanceamento/save 3 slots/
PvP/replay intocados, zero alocacao por quadro, retangulos
agrupados por cor pro lote e culling pelo ret().
Backup pre-passe: tools/backup-fundo-paridade-2026-12-21/.
"""
import pathlib, sys

BASE = pathlib.Path(__file__).resolve().parent.parent
MAIN = BASE / "src/main.c"

NOVO = r'''/* 2.39.0 LUZ DE CENA + FUNDO PINTADO EM CAMADAS (paridade de
   ambientacao com Mobile/3DS, direcao do video de referencia,
   desenho nosso, sem copiar asset): Usina vira bar metal neon
   roxo de verdade - parede com tijolo aparente, nichos arqueados
   com filete neon, prateleiras de madeira com garrafas em duas
   profundidades (tras menor/apagada, frente maior com rotulo e
   brilho), balcao com tampo quente, luminarias penduradas com
   halo e cone, reflexo neon/quente no chao - e um veu escuro
   dessaturado no centro, atras dos lutadores, pra leitura.
   Sem placa central gigante e sem texto empilhado no fundo.
   Sala de Pratica NAO ganha bar: so luz fria/reflexo do tatame
   (o espelho/sacos do fundo dela ficam). Praca da Roldao:
   cordoes com fio em catenaria, halo e reflexo. Corredor do
   Terror: halo/cone da lampada falhando (segue so do chefao
   Sombra; a logica de cenario nao muda aqui). Plateia generica
   da Usina fica (desenhaFundo intocado). So desenho, zero
   alocacao por quadro, retangulos agrupados por cor pro lote,
   culling pelo ret(); acessibilidade contraste desliga tudo. */
static void desenhaLuzCena(void){
  static const int NEON[4][3]={{168,85,247},{196,120,255},
                               {96,200,250},{120,220,160}};
  static const int QUENTE[4][3]={{249,170,60},{249,140,80},
                                 {200,220,255},{150,180,200}};
  const int*ne=NEON[clampi(cenarioAtual,0,3)];
  const int*qu=QUENTE[clampi(cenarioAtual,0,3)];
  int i,k;
  if(acessContraste) return;
  modoMistura(SDL_BLENDMODE_BLEND);
  /* veu base leve sobre o fundo distante (ceu/fabrica/plateia):
     derruba contraste longe dos lutadores sem apagar a cena */
  cor(9,5,18,58); ret(-24,0,LW+48,FLOOR_Y+8);
  if(cenarioAtual==CEN_USINA){
    int fila,grupo;
    /* parede do bar em degrade pintado: topo roxo frio, meio
       quente de madeira/luz, base escura (faixas do lote) */
    for(i=0;i<13;i++){ int y=112+i*16;
      cor(26+i*2,14+i,44-i,242); ret(-24,y,LW+48,16); }
    cor(52,30,74,255); ret(-24,112,LW+48,4);      /* cornija */
    cor(168,85,247,120); ret(-24,116,LW+48,2);    /* filete neon */
    /* tijolo aparente sutil (uma cor so: lote cheio) */
    cor(16,9,30,110);
    for(fila=0;fila<12;fila++){ int y=124+fila*16;
      ret(-24,y,LW+48,2);
      for(i=0;i<22;i++){ int x=px((float)(i*56+(fila%2)*28-40),
          camX,0.45f);
        if(x<-8||x>LW+8) continue;
        ret(x,y,3,16); } }
    /* nichos arqueados (profundidade): vao escuro + arco em
       degraus; o filete neon do arco entra depois do veu */
    for(i=0;i<6;i++){ int cx=px((float)(65+i*180),camX,0.55f);
      if(cx<-110||cx>LW+110) continue;
      cor(14,8,28,235);
      ret(cx-80,150,160,158);
      for(k=0;k<5;k++) ret(cx-80+k*13,150-(5-k)*7,160-k*26,7);
      cor(38,22,60,255); ret(cx-84,146,5,162); ret(cx+79,146,5,162);
      cor(70,44,104,160); ret(cx-84,146,2,162); ret(cx+82,146,2,162); }
    /* prateleiras: sombra, tabua de madeira, frente quente e
       suportes; garrafas em duas profundidades agrupadas por
       cor (tras menor/apagada, frente maior com rotulo/brilho) */
    for(fila=0;fila<3;fila++){ int sy=196+fila*48;
      static const int GARRAFA[5][3]={{214,138,44},{58,168,92},
        {186,52,72},{138,72,214},{72,158,206}};
      cor(6,3,14,150); ret(-24,sy+7,LW+48,9);        /* sombra */
      cor(58,34,30,255); ret(-24,sy,LW+48,7);        /* tabua */
      cor(122,76,44,255); ret(-24,sy,LW+48,2);       /* frente quente */
      cor(168,85,247,64); ret(-24,sy+7,LW+48,3);     /* neon embaixo */
      cor(20,12,26,255);
      for(i=0;i<12;i++){ int x=px((float)(i*92-30),camX,0.55f);
        if(x<-10||x>LW+10) continue;
        ret(x,sy+7,6,13); }                          /* suportes */
      for(grupo=0;grupo<5;grupo++){ const int*g=GARRAFA[grupo];
        /* fileira de tras: menor, dessaturada, entre as da frente */
        cor(g[0]/3+18,g[1]/3+12,g[2]/3+26,150);
        for(i=0;i<40;i++){ unsigned h=hashInt((unsigned)
            (i*67+fila*131+7));
          int x=px((float)(i*27-24),camX,0.50f);
          int alt=17+(int)(h%9), larg=6+(int)((h>>5)%4);
          if((int)(h%5)!=grupo||x<-16||x>LW+16) continue;
          ret(x,sy-alt,larg,alt);
          ret(x+larg/2-1,sy-alt-5,3,5); }
        /* fileira da frente: maior, cor cheia dessaturada */
        cor(g[0]*3/4+16,g[1]*3/4+10,g[2]*3/4+24,225);
        for(i=0;i<34;i++){ unsigned h=hashInt((unsigned)
            (i*89+fila*197+31));
          int x=px((float)(i*31-18),camX,0.58f);
          int alt=24+(int)(h%13), larg=8+(int)((h>>5)%5);
          if((int)(h%5)!=grupo||x<-18||x>LW+18) continue;
          if(h%7==0){ /* copo/taça no lugar da garrafa */
            ret(x,sy-13,larg+2,9); ret(x+larg/2-1,sy-4,3,4); }
          else { ret(x,sy-alt+7,larg,alt-7);          /* corpo */
            ret(x+2,sy-alt,larg-4,7);                 /* ombro */
            ret(x+larg/2-2,sy-alt-7,4,7); } } }      /* gargalo */
      /* rotulos claros e brilho de vidro (uma cor cada) */
      cor(232,216,180,150);
      for(i=0;i<34;i++){ unsigned h=hashInt((unsigned)
          (i*89+fila*197+31));
        int x=px((float)(i*31-18),camX,0.58f);
        int larg=8+(int)((h>>5)%5);
        if(x<-18||x>LW+18||h%7==0) continue;
        ret(x+2,sy-13,larg-4,7); }
      cor(255,244,214,72);
      for(i=0;i<34;i++){ unsigned h=hashInt((unsigned)
          (i*89+fila*197+31));
        int x=px((float)(i*31-18),camX,0.58f);
        int alt=24+(int)(h%13);
        if(x<-18||x>LW+18||h%7==0) continue;
        ret(x+1,sy-alt+9,2,alt-13); }
      cor(250,220,150,190);                           /* rolhas */
      for(i=0;i<34;i++){ unsigned h=hashInt((unsigned)
          (i*89+fila*197+31));
        int x=px((float)(i*31-18),camX,0.58f);
        int alt=24+(int)(h%13), larg=8+(int)((h>>5)%5);
        if(x<-18||x>LW+18||h%7==0) continue;
        ret(x+larg/2-2,sy-alt-9,4,3); } }
    /* balcao: tampo quente refletindo neon, frente com paineis;
       a plateia generica continua na frente dele, embaixo */
    cor(84,48,32,255); ret(-24,300,LW+48,9);
    cor(168,104,58,255); ret(-24,300,LW+48,3);
    cor(168,85,247,90); ret(-24,309,LW+48,3);
    cor(30,17,34,245); ret(-24,312,LW+48,20);
    cor(52,30,62,255);
    for(i=0;i<14;i++){ int x=px((float)(i*76-36),camX,0.62f);
      if(x<-60||x>LW+10) continue;
      moldura(x,315,56,14,3); }
    cor(249,170,60,20); ret(-24,318,LW+48,86);        /* luz na plateia */
    cor(168,85,247,14); ret(-24,318,LW+48,30);
    cor(255,230,170,120);                             /* copos no balcao */
    for(i=0;i<16;i++){ unsigned h=hashInt((unsigned)(i*43+9));
      int x=px((float)(i*64+(int)(h%26)-30),camX,0.62f);
      if(x<-12||x>LW+12||h%3==0) continue;
      ret(x,291,7,9); ret(x+1,288,5,3); }
  } else if(cenarioAtual==CEN_PRACA){
    /* cordoes de luz: fio em catenaria + halo, bulbos agrupados
       por cor (lote); Praca da Roldao, sem texto novo no fundo */
    int fila,grupo;
    static const int BULBO[4][3]={{250,204,21},{255,90,120},
      {96,200,250},{168,85,247}};
    cor(8,6,18,220);
    for(fila=0;fila<2;fila++){ int baseY=62+fila*46;
      for(i=0;i<52;i++){ int x=px((float)(i*24-48),camX,0.65f);
        int y=baseY+(int)(sinf(i*0.45f+fila*1.7f)*11.0f);
        if(x<-14||x>LW+14) continue;
        ret(x,y-9,14,2); } }                          /* fio */
    for(grupo=0;grupo<4;grupo++){ const int*b=BULBO[grupo];
      cor(b[0],b[1],b[2],34);                          /* halo */
      for(fila=0;fila<2;fila++){ int baseY=62+fila*46;
        for(i=0;i<26;i++){ int x=px((float)(i*48-48),camX,0.65f);
          int y=baseY+(int)(sinf(i*0.9f+fila*1.7f)*11.0f);
          if((i+fila)%4!=grupo||x<-14||x>LW+14) continue;
          ret(x-6,y-3,15,15); } }
      cor(b[0],b[1],b[2],200);                         /* bulbo */
      for(fila=0;fila<2;fila++){ int baseY=62+fila*46;
        for(i=0;i<26;i++){ int x=px((float)(i*48-48),camX,0.65f);
          int y=baseY+(int)(sinf(i*0.9f+fila*1.7f)*11.0f);
          if((i+fila)%4!=grupo||x<-14||x>LW+14) continue;
          ret(x-1,y-8,2,8); ret(x-3,y,7,8); } } }
  } else if(cenarioAtual==CEN_PRATICA){
    /* Sala de Pratica: sem bar/prateleira - so filete frio na
       parede e reflexo azul/roxo no tatame, espelho livre */
    cor(96,200,250,70); ret(-24,140,LW+48,3);
    cor(168,85,247,46); ret(-24,146,LW+48,2);
    for(i=0;i<5;i++){ cor(96,200,250,26-i*4);
      ret(60+i*22,FLOOR_Y+10+i*9,LW-120-i*44,4); }
  } else { /* Corredor do Terror: halo da lampada falhando */
    int falha=((cenaFrame*7)%61)<7||((cenaFrame*13)%197)<3;
    int cx=px(512,camX,0.65f);
    cor(190,255,210,falha?6:26);
    for(i=0;i<10;i++) ret(cx-26-i*15,84+i*26,52+i*30,26);
    cor(190,255,210,falha?4:16); circuloPixel(cx,86,58);
  }
  /* veu dessaturado atras dos lutadores: elipse em faixas no
     centro da arena derruba o detalhe onde o corpo le; as
     bordas do cenario continuam pintadas/vivas */
  for(i=0;i<12;i++){ int y=138+i*24, d=i<6?i:11-i;
    int meia=196+d*26;
    cor(10,8,22,44-d*3); ret(320-meia,y,meia*2,24); }
  if(cenarioAtual==CEN_USINA){
    /* filete neon roxo contornando os arcos (halo em 2 camadas,
       por cima do veu: e a assinatura do bar, sem texto) */
    for(i=0;i<6;i++){ int cx=px((float)(65+i*180),camX,0.55f);
      if(cx<-110||cx>LW+110) continue;
      cor(168,85,247,28);
      ret(cx-88,140,6,168); ret(cx+82,140,6,168);
      for(k=0;k<5;k++) ret(cx-88+k*13,138-(5-k)*7,176-k*26,6);
      cor(216,140,255,108);
      ret(cx-85,142,2,164); ret(cx+83,142,2,164);
      for(k=0;k<5;k++) ret(cx-85+k*13,140-(5-k)*7,170-k*26,2); }
    /* luminarias penduradas: fio, cupula metal com rim neon,
       bulbo quente, halo em aneis e cone em faixas (lote) */
    for(i=0;i<3;i++){ int cx=px((float)(245+i*180),camX,0.55f);
      int bal=(int)(sinf(cenaFrame*0.017f+i*2.2f)*3.0f);
      if(cx<-90||cx>LW+90) continue;
      cor(249,170,60,24);                              /* cone */
      for(k=0;k<9;k++) ret(cx+bal-16-k*11,108+k*22,32+k*22,22);
      cor(255,236,190,18);
      for(k=0;k<9;k++) ret(cx+bal-7-k*5,108+k*22,14+k*10,22);
      cor(249,190,90,44); circuloPixel(cx+bal,102,32); /* halo */
      cor(255,230,170,62); circuloPixel(cx+bal,102,18);
      cor(10,6,20,255); ret(cx+bal-1,0,3,74);          /* fio */
      for(k=0;k<4;k++){ cor(26+k*8,16+k*5,44+k*9,255);
        ret(cx+bal-10-k*7,74+k*7,20+k*14,7); }         /* cupula */
      cor(168,85,247,170); ret(cx+bal-31,100,62,3);    /* rim neon */
      cor(255,240,200,235); ret(cx+bal-6,103,12,8);    /* bulbo */
      cor(255,255,240,255); ret(cx+bal-3,105,6,4); }
    /* reflexo no chao: filetes verticais tremulando sob arcos
       (neon roxo) e luminarias (quente), agrupados por cor */
    cor(168,85,247,84);
    for(i=0;i<6;i++){ int cx=px((float)(65+i*180),camX,0.72f);
      int trem=((cenaFrame/6+i*3)%3)-1;
      if(cx<-40||cx>LW+40) continue;
      for(k=0;k<5;k++) ret(cx-24+k*4+trem*(k%2?2:-2),
                           FLOOR_Y+8+k*9,48-k*8,3); }
    cor(249,170,60,76);
    for(i=0;i<3;i++){ int cx=px((float)(245+i*180),camX,0.72f);
      int trem=((cenaFrame/5+i*2)%3)-1;
      if(cx<-40||cx>LW+40) continue;
      for(k=0;k<5;k++) ret(cx-15+k*3+trem*(k%2?2:-2),
                           FLOOR_Y+8+k*9,30-k*5,3); }
  }
  if(cenarioAtual==CEN_PRACA){ /* reflexo dos cordoes no chao */
    cor(250,204,21,40);
    for(i=0;i<10;i++){ int x=px((float)(i*112-40),camX,0.85f);
      int trem=((cenaFrame/6+i)%3)-1;
      if(x<-30||x>LW+30) continue;
      for(k=0;k<4;k++) ret(x-14+k*3+trem,FLOOR_Y+10+k*10,28-k*6,3); }
    cor(168,85,247,36);
    for(i=0;i<10;i++){ int x=px((float)(i*112+16),camX,0.85f);
      if(x<-30||x>LW+30) continue;
      for(k=0;k<4;k++) ret(x-10+k*2,FLOOR_Y+14+k*10,20-k*4,3); } }
  /* veu neon descendo do topo (paleta do cenario) */
  for(i=0;i<9;i++){ cor(ne[0],ne[1],ne[2],
      clampi((cenarioAtual==CEN_TERROR?12:27)-i*2,3,27));
    ret(-24,i*11,LW+48,11); }
  /* luz quente central (elipse em faixas, atras dos lutadores) */
  for(i=0;i<12;i++){ int y=150+i*15, meia=300-i*i*2;
    if(meia<60) meia=60;
    cor(qu[0],qu[1],qu[2],cenarioAtual==CEN_TERROR?6:12);
    ret(320-meia,y,meia*2,15); }
  /* cones de palco varrendo devagar (faixas, sem linha diagonal
     cara: mesma leitura, tudo no lote) */
  { int alvo=320+(int)(sinf(cenaFrame*0.011f)*150.0f);
    cor(ne[0],ne[1],ne[2],13);
    for(i=0;i<12;i++){ float u=i/11.0f;
      int cx=64+(int)((alvo-64)*u), larg=10+i*5;
      ret(cx-larg/2,i*36,larg,36); }
    cor(qu[0],qu[1],qu[2],10);
    for(i=0;i<12;i++){ float u=i/11.0f;
      int cx=(LW-64)+(int)(((640-alvo)-(LW-64))*u), larg=9+i*4;
      ret(cx-larg/2,i*36,larg,36); } }
  /* pilares de moldura nas bordas (profundidade): metal escuro,
     filete neon + quente e rebites */
  for(i=0;i<2;i++){ int x=i?LW-15:-1;
    cor(10,6,20,212); ret(x,0,16,LH);
    cor(ne[0],ne[1],ne[2],140); ret(i?LW-17:15,0,2,LH);
    cor(qu[0],qu[1],qu[2],58); ret(i?LW-20:18,0,2,LH);
    cor(84,62,116,255);
    for(k=0;k<8;k++) ret(x+5,36+k*58,5,5); }
  /* brilho do chao refletindo o neon */
  for(i=0;i<6;i++){ cor(ne[0],ne[1],ne[2],28-i*4);
    ret(70+i*18,FLOOR_Y+8+i*8,LW-140-i*36,4); }
}
/* 2.39.0 POS-CENA: vinheta pintada das bordas/cantos + poeira
   flutuando so dentro dos feixes (deterministica pelo relogio
   da cena, agrupada por cor). Por cima dos lutadores so nas
   bordas; HUD desenha depois, sempre legivel. */
static void desenhaPosCena(void){
  int i;
  if(acessContraste) return;
  modoMistura(SDL_BLENDMODE_BLEND);
  for(i=0;i<7;i++){ int a=66-i*9;
    cor(4,2,12,a); ret(i*7,0,7,LH); ret(LW-7-i*7,0,7,LH); }
  for(i=0;i<4;i++){ int a=46-i*10;
    cor(4,2,12,a); ret(0,i*6,LW,6); ret(0,LH-6-i*6,LW,6); }
  cor(4,2,12,52); /* cantos mais fundos (moldura de cinema) */
  ret(0,0,54,30); ret(LW-54,0,54,30);
  ret(0,LH-30,54,30); ret(LW-54,LH-30,54,30);
  cor(255,236,200,44); /* poeira quente no feixe central */
  for(i=0;i<22;i++){ unsigned h=hashInt((unsigned)i*131u+17u);
    int x=120+(int)((h%400)+(cenaFrame/(3+(int)(h%4)))+i*7)%400;
    int y=96+(int)((h>>8)%290)+((cenaFrame/9+i)%5)-2;
    ret(x,y,2,2); }
  cor(216,180,254,36); /* poeira roxa nas bordas do feixe */
  for(i=0;i<14;i++){ unsigned h=hashInt((unsigned)i*197u+41u);
    int x=60+(int)((h%520)+(cenaFrame/(4+(int)(h%3)))+i*11)%520;
    int y=110+(int)((h>>8)%270)+((cenaFrame/11+i)%5)-2;
    ret(x,y,2,2); }
}'''

def main():
    s = MAIN.read_text()
    ini = s.index("/* 2.39.0 LUZ DE CENA")
    fim = s.index("static void desenhaLuta(void){")
    assert "desenhaLuzCena" in s[ini:fim] and "desenhaPosCena" in s[ini:fim]
    assert "FUNDO PINTADO" not in s, "passe ja aplicado"
    s = s[:ini] + NOVO + "\n" + s[fim:]
    # cabecalho do arquivo: registra o passe sem trocar a versao
    ancora = """   Declutter (mesma v2.39.0 local, conferencia do render 471):"""
    assert ancora in s
    s = s.replace(ancora, """   Fundo pintado em camadas (mesma v2.39.0 local, paridade de
   ambientacao Mobile/3DS): Usina bar metal neon roxo (parede/
   nichos/prateleiras com garrafas em 2 profundidades/balcao/
   luminarias com halo-cone/reflexo no chao/veu dessaturado atras
   dos lutadores, sem placa central); Sala sem bar (luz/reflexo
   proprios), Praca da Roldao cordoes com halo/reflexo, Terror
   halo da lampada (so chefao). So desenho agrupado por cor.
""" + ancora, 1)
    MAIN.write_text(s)
    print("fundo paridade aplicado em", MAIN)

if __name__ == "__main__":
    sys.exit(main())
