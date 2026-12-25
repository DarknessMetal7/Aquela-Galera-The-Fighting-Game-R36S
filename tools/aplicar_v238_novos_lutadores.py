#!/usr/bin/env python3
"""Aplica v2.38.0 (5 novos lutadores) no src/main.c.

Substituicoes exatas com contagem conferida: se qualquer
trecho nao casar o numero esperado de vezes, nada e gravado.
IDs novos no fim (6..10); Sombra vira indice de desenho 11
(ch jogavel continua 0..10 + flag shadow: save/replay
antigos com ch 0..5 valem). Snapshot 3380 intacto: a
variante do especial reusa espForte (0 neutro/1 frente/
2 tras nos novos; Piu segue 0/1) e a direcao pendente
mora fora do Fighter.
"""
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "..", "src", "main.c")
s = open(P, encoding="utf-8").read()
orig = s
falhas = []


def troca(velho, novo, n=1):
    global s
    c = s.count(velho)
    if c != n:
        falhas.append("esperado %d, achei %d: %r" % (n, c, velho[:90]))
        return
    s = s.replace(velho, novo)


# ---------- cabecalho / versao ----------
troca("arquivo e sem asset de fora). 2.37.3:",
      "arquivo e sem asset de fora). 2.38.0:\n"
      "   5 NOVOS LUTADORES (confirmados pelo\n"
      "   Guigo em 2026-12-20): Joao Sequela\n"
      "   (6, zoner tecnico), Jonathan Coutinho\n"
      "   (7, grappler gordinho), Rafael Nazario\n"
      "   (8, keepaway magrao), Gil Marvila\n"
      "   Junior (9, all-rounder provisorio) e\n"
      "   Paulo Vitor/PV (10, rushdown\n"
      "   provisorio); Victor Saga = Piu\n"
      "   existente (ficha atualizada, folha C/\n"
      "   cordao reto intactos). IDs no fim,\n"
      "   Sombra desenho 11, elenco 11+Sombra,\n"
      "   selecao rolavel 7 de 12, Arcade 11/12\n"
      "   etapas (Darkness penultimo, Sombra\n"
      "   chefao), 3 especiais por novo\n"
      "   (ESPECIAL neutro/frente/tras, 30;\n"
      "   Troca de Marcha do PV 40) + super 70,\n"
      "   Sombra copia os 11 estilos. Sprites\n"
      "   PROVISORIOS 71/novo derivados por\n"
      "   paleta/silhueta/contorno dos frames\n"
      "   existentes (sem foto/folha A-E, rosto\n"
      "   NAO definitivo, aguardando veredito);\n"
      "   total 839. Save antigo abre (desafios\n"
      "   35->60 chars, sombra remapeada),\n"
      "   snapshot 3380 intacto, replay antigo\n"
      "   vale/recusa limpa. Sem aparelho real,\n"
      "   nada subido, nao e a vez do Guigo\n"
      "   testar, sem 100%/igual ao video.\n"
      "   Antes: 2.37.3:")
troca('#define NCHAR 6\n', '#define NCHAR 11 /* 2.38.0 +5 no fim */\n')
troca('#define VERSAO "2.37.3"', '#define VERSAO "2.38.0"')
troca('if(strcmp(VERSAO,"2.37.3")) ok=0;',
      'if(strcmp(VERSAO,"2.38.0")) ok=0;', 130)

# ---------- elenco ----------
troca("""/* 2.32.0 indice 6 = sprites proprios da Sombra (so desenho;
   o elenco jogavel continua NCHAR=6, ch dela e o copiado) */
#define CH_SOMBRA 6
static const char* CHAR_DIR[NCHAR+1]  = {"guigo","rodolpho","nuscas","piu","mushi","alex","sombra"};
static const char* CHAR_NAME[NCHAR] = {"DARKNESS","BATUTA","NUSCAS","PIU","MUSHI","ALEX"};
static const char* CHAR_FULL[NCHAR] = {"DARKNESS OF THE MOON","BATUTA, O BARBUDO",
  "NUSCAS SAMAMBAIA","PIU POI PANGUA","MUSHI SALES MUSHIMBA","ALEX FREIRE"};""",
"""/* 2.38.0 IDs no fim: 6 Joao Sequela, 7 Jonathan, 8 Rafael,
   9 Gil, 10 PV; indice 11 = sprites proprios da Sombra (so
   desenho; ch jogavel 0..10 + flag shadow, save antigo vale) */
#define CH_SOMBRA 11
static const char* CHAR_DIR[NCHAR+1]  = {"guigo","rodolpho","nuscas","piu","mushi","alex",
  "joao-sequela","jonathan-coutinho","rafael-nazario","gil-marvila",
  "paulo-vitor-pv","sombra"};
static const char* CHAR_NAME[NCHAR] = {"DARKNESS","BATUTA","NUSCAS","PIU","MUSHI","ALEX",
  "JOAO","JONATHAN","RAFAEL","GIL","PV"};
static const char* CHAR_FULL[NCHAR] = {"DARKNESS OF THE MOON","BATUTA, O BARBUDO",
  "NUSCAS SAMAMBAIA","PIU POI PANGUA (VICTOR SAGA)",
  "MUSHI SALES MUSHIMBA","ALEX FREIRE",
  "JOAO SEQUELA, O AGENTE SECO","JONATHAN COUTINHO",
  "RAFAEL NAZARIO","GIL MARVILA JUNIOR","PAULO VITOR, O PV"};""")
troca("""static const char* ESTILO_CURTO[NCHAR] = {"ESPECIAL X3: GARRAS",
  "ESPECIAL: PUNHO SÍSMICO","ESPECIAL: GIRO 2 ACERTOS",
  "ESPECIAL BEAT: 3O ACENDE","ESPECIAL: AGARRAO JUDO",
  "ESPECIAL: SOME PELAS COSTAS"}; /* 1.44.0 sem X fixo */""",
"""static const char* ESTILO_CURTO[NCHAR] = {"ESPECIAL X3: GARRAS",
  "ESPECIAL: PUNHO SÍSMICO","ESPECIAL: GIRO 2 ACERTOS",
  "ESPECIAL BEAT: 3O ACENDE","ESPECIAL: AGARRAO JUDO",
  "ESPECIAL: SOME PELAS COSTAS",
  "ESPECIAIS: DIAGNOSTICO/UPGRADE/CONTRA",
  "ESPECIAIS: ABRACO/OMBRO/PISADA",
  "ESPECIAIS: CUTUCADA/PERNA/FALA MAIS",
  "ESPECIAIS: PASSO/SUBIDA/VIRADA",
  "ESPECIAIS: ACELERADO/MARCHA/CORTE"}; /* 2.38.0 */""")
troca("""  "ESPECIAL AGARRAO DE JUDO: DE PERTO, NAO DEFENDE (30)",
  "ESPECIAL SOME E ATACA PELAS COSTAS (30 ENERGIA)"};""",
"""  "ESPECIAL AGARRAO DE JUDO: DE PERTO, NAO DEFENDE (30)",
  "ESPECIAL SOME E ATACA PELAS COSTAS (30 ENERGIA)",
  "ESPECIAL: NEUTRO DIAGNOSTICO, FRENTE UPGRADE, TRAS CONTRA (30)",
  "ESPECIAL: NEUTRO ABRACO, FRENTE OMBRO, TRAS PISADA (30)",
  "ESPECIAL: NEUTRO CUTUCADA, FRENTE PERNA, TRAS FALA MAIS (30)",
  "ESPECIAL: NEUTRO PASSO, FRENTE SUBIDA, TRAS VIRADA (30)",
  "ESPECIAL: NEUTRO ACELERADO, FRENTE MARCHA (40), TRAS CORTE (30)"};""")
troca("""static const char* SUPER_NOME[NCHAR] = {
  "GARRAS DO ECLIPSE","ONDA SÍSMICA GIGANTE","GIRO SAMAMBAIA TOTAL",
  "BEAT FINAL DA TURMA","JUDÔ QUE JOGA LONGE","CORTE PELAS COSTAS"};
static const char* SUPER_CURTO[NCHAR] = {
  "5 GARRAS NO CHAO","ONDA 5 IMPACTOS","GIRO 5 ACERTOS",
  "BEAT 5 ACERTOS","5 JUDOS, JOGA LONGE","5 CORTES NO CHAO"};""",
"""static const char* SUPER_NOME[NCHAR] = {
  "GARRAS DO ECLIPSE","ONDA SÍSMICA GIGANTE","GIRO SAMAMBAIA TOTAL",
  "BEAT FINAL DA TURMA","JUDÔ QUE JOGA LONGE","CORTE PELAS COSTAS",
  "FORMATAÇÃO GERAL","TURNO COMPLETO","NÃO PARA DE FALAR",
  "MARVILA TOTAL","PV NO TALO"};
static const char* SUPER_CURTO[NCHAR] = {
  "5 GARRAS NO CHAO","ONDA 5 IMPACTOS","GIRO 5 ACERTOS",
  "BEAT 5 ACERTOS","5 JUDOS, JOGA LONGE","5 CORTES NO CHAO",
  "5 PECAS E FAISCAS","5 IMPACTOS DE TURNO","5 CUTUCADAS FALANDO",
  "5 PASSOS NO RITMO","5 ACELERADAS NO TALO"};""")
troca("""static const int CHAR_HP[NCHAR]    = { 960,1010,1060,1060,1080, 990};
static const float CHAR_SPD[NCHAR] = {3.1f,2.3f,2.6f,3.7f,3.3f,3.5f};
static const float CHAR_DMG[NCHAR] = {1.0f,1.05f,1.05f,1.08f,1.0f,0.95f};
static const float CHAR_JMP[NCHAR] = {1.0f,0.86f,0.92f,1.12f,1.05f,1.08f};""",
"""static const int CHAR_HP[NCHAR]    = { 960,1010,1060,1060,1080, 990,
                                        990,1120, 960,1020, 950};
static const float CHAR_SPD[NCHAR] = {3.1f,2.3f,2.6f,3.7f,3.3f,3.5f,
                                      2.9f,2.2f,3.0f,3.1f,3.8f};
static const float CHAR_DMG[NCHAR] = {1.0f,1.05f,1.05f,1.08f,1.0f,0.95f,
                                      1.0f,1.06f,0.94f,1.0f,0.96f};
static const float CHAR_JMP[NCHAR] = {1.0f,0.86f,0.92f,1.12f,1.05f,1.08f,
                                      0.98f,0.84f,1.05f,1.0f,1.10f};""")

# largura/ancora dos novos: tabela do base x silhueta
troca("""static int larguraPose(int ch,int pose,int dh){
  if(ch==0&&DARKD_W[pose]) return DARKD_W[pose]*dh/DARK_H[pose];""",
"""/* 2.38.0 novos provisorios: canvas do lutador-base, largura
   exibida = tabela do base x silhueta (Jonathan gordinho
   1,16; Rafael magrao 0,84; mesma altura de todos) */
static int larguraPose(int ch,int pose,int dh){
  if(ch==6&&ALEXD_W[pose]) return ALEXD_W[pose]*96*dh/(100*DARK_H[pose]);
  if(ch==7&&MUSHIE_W[pose]) return MUSHIE_W[pose]*116*dh/(100*DARK_H[pose]);
  if(ch==8&&NUSD_W[pose]) return NUSD_W[pose]*84*dh/(100*DARK_H[pose]);
  if(ch==9&&BATD_W[pose]) return BATD_W[pose]*dh/DARK_H[pose];
  if(ch==10&&PIUC_W[pose]) return PIUC_W[pose]*94*dh/(100*DARK_H[pose]);
  if(ch==0&&DARKD_W[pose]) return DARKD_W[pose]*dh/DARK_H[pose];""")
troca("""static int ancoraPose(int ch,int pose){
  if(ch==0&&DARKD_ANC[pose]) return DARKD_ANC[pose];""",
"""static int ancoraPose(int ch,int pose){
  if(ch==6&&ALEXD_ANC[pose]) return ALEXD_ANC[pose];
  if(ch==7&&MUSHIE_ANC[pose]) return MUSHIE_ANC[pose];
  if(ch==8&&NUSD_ANC[pose]) return NUSD_ANC[pose];
  if(ch==9&&BATD_ANC[pose]) return BATD_ANC[pose];
  if(ch==10&&PIUC_ANC[pose]) return PIUC_ANC[pose];
  if(ch==0&&DARKD_ANC[pose]) return DARKD_ANC[pose];""")

# ---------- sons genericos dos novos ----------
troca("""  else if(ch==4) somAgarraoMushi(); /* 2.01.0 pegada dele */
  else somSomeAlex(); /* 1.91.0 some cortando */""",
"""  else if(ch==4) somAgarraoMushi(); /* 2.01.0 pegada dele */
  else if(ch==5) somSomeAlex(); /* 1.91.0 some cortando */
  else somTom(520.0f+ch*90,260.0f+ch*40,200,6800,1); /* 2.38.0 */""")
troca("""  else if(ch==4) somJudoTotalMushi(sdm); /* 2.01.0 judo total */
  else somCorteTotalAlex(); /* 1.91.0 corte total */""",
"""  else if(ch==4) somJudoTotalMushi(sdm); /* 2.01.0 judo total */
  else if(ch==5) somCorteTotalAlex(); /* 1.91.0 corte total */
  else somTom(300.0f+ch*70,900.0f+ch*60,420,7600,1); /* 2.38.0 */""")

# ---------- desafios/save 12x5 ----------
troca("static int desafioFeitos[7][5]; /* [lutador ou 6=Assombrado][5] */",
      "static int desafioFeitos[12][5]; /* 2.38.0 [0..10 lutador, 11=Sombra][5] */")
troca("static int desafioIndice(void){ return F[0].shadow?6:F[0].ch; }",
      "static int desafioIndice(void){ return F[0].shadow?11:F[0].ch; }")
troca('''    case DZ_ESPECIAL: return ch==0?"GARRAS":ch==1?"SISMICO":
      ch==2?"GIRO":ch==3?"BEAT":ch==4?"AGARRAO":"COSTAS";''',
'''    case DZ_ESPECIAL: return ch==0?"GARRAS":ch==1?"SISMICO":
      ch==2?"GIRO":ch==3?"BEAT":ch==4?"AGARRAO":ch==5?"COSTAS":
      ch==6?"DIAGNOSTICO":ch==7?"ABRACO":ch==8?"CUTUCADA":
      ch==9?"PASSO":"ACELERADO"; /* 2.38.0 */''')
troca("typedef struct { int existe,zeradas;\n                 int desafios[7][5]; int sobrev[4]; } SlotSave;",
      "typedef struct { int existe,zeradas;\n                 int desafios[12][5]; int sobrev[4]; } SlotSave; /* 2.38.0 */")
for velho, novo, n in [
    ("for(i=0;i<7;i++) for(j=0;j<5;j++)\n    if(slotsSave[slot].desafios[i][j]) n++;",
     "for(i=0;i<12;i++) for(j=0;j<5;j++)\n    if(slotsSave[slot].desafios[i][j]) n++;", 1),
    ("for(i=0;i<7;i++) for(j=0;j<5;j++)\n    slotsSave[slotAtivo].desafios[i][j]=desafioFeitos[i][j];",
     "for(i=0;i<12;i++) for(j=0;j<5;j++)\n    slotsSave[slotAtivo].desafios[i][j]=desafioFeitos[i][j];", 1),
    ("for(i=0;i<7;i++) for(j=0;j<5;j++)\n    desafioFeitos[i][j]=slotsSave[slot].desafios[i][j];",
     "for(i=0;i<12;i++) for(j=0;j<5;j++)\n    desafioFeitos[i][j]=slotsSave[slot].desafios[i][j];", 1),
]:
    troca(velho, novo, n)
troca("""static void slotFormataDesafios(int slot,char dz[36]){
  int i,j,k=0; slot=clampi(slot,0,SAVE_SLOTS-1);
  for(i=0;i<7;i++) for(j=0;j<5;j++)""",
"""static void slotFormataDesafios(int slot,char dz[61]){
  int i,j,k=0; slot=clampi(slot,0,SAVE_SLOTS-1);
  for(i=0;i<12;i++) for(j=0;j<5;j++) /* 2.38.0 60 chars */""")
troca("""static int slotDesafiosParse(const char*q,int out[7][5]){
  int i,j;
  for(i=0;i<35;i++) if(q[i]!='0'&&q[i]!='1') return 0;
  if(q[35]!=0&&!(q[35]=='\\r'&&q[36]==0)) return 0;
  for(i=0;i<7;i++) for(j=0;j<5;j++) out[i][j]=q[i*5+j]=='1';
  return 1; }""",
"""static int slotDesafiosParse(const char*q,int out[12][5]){
  /* 2.38.0 aceita 60 (novo) e 35 (save antigo: 6 lutadores +
     Sombra no indice 6, remapeada pro 11; novos zerados) */
  int i,j,n=0;
  while(q[n]=='0'||q[n]=='1') n++;
  if(q[n]!=0&&!(q[n]=='\\r'&&q[n+1]==0)) return 0;
  if(n!=35&&n!=60) return 0;
  for(i=0;i<12;i++) for(j=0;j<5;j++) out[i][j]=0;
  if(n==60){ for(i=0;i<12;i++) for(j=0;j<5;j++)
    out[i][j]=q[i*5+j]=='1'; }
  else { for(i=0;i<6;i++) for(j=0;j<5;j++)
      out[i][j]=q[i*5+j]=='1';
    for(j=0;j<5;j++) out[11][j]=q[30+j]=='1'; }
  return 1; }""")
troca("char dzSlot[SAVE_SLOTS][36];", "char dzSlot[SAVE_SLOTS][61];")
troca("""          ({ static char dz[36]; int i,j,k=0;
             for(i=0;i<7;i++) for(j=0;j<5;j++)""",
"""          ({ static char dz[61]; int i,j,k=0;
             for(i=0;i<12;i++) for(j=0;j<5;j++)""")
troca("""      /* 35 chars 0/1 e nada depois; estragada e ignorada */
      const char*q=linha+16; int i,j,ok=1;
      for(i=0;i<35;i++) if(q[i]!='0'&&q[i]!='1') ok=0;
      if(q[35]!=0&&!(q[35]=='\\r'&&q[36]==0)) ok=0;
      if(ok) for(i=0;i<7;i++) for(j=0;j<5;j++)
        desafioFeitos[i][j]=q[i*5+j]=='1';""",
"""      /* 2.38.0 60 chars (novo) ou 35 (antigo, Sombra 6->11) */
      const char*q=linha+16; int i,j,ok=1,n=0;
      while(q[n]=='0'||q[n]=='1') n++;
      if(n!=35&&n!=60) ok=0;
      if(q[n]!=0&&!(q[n]=='\\r'&&q[n+1]==0)) ok=0;
      if(ok&&n==60) for(i=0;i<12;i++) for(j=0;j<5;j++)
        desafioFeitos[i][j]=q[i*5+j]=='1';
      else if(ok){ for(i=0;i<6;i++) for(j=0;j<5;j++)
          desafioFeitos[i][j]=q[i*5+j]=='1';
        for(j=0;j<5;j++) desafioFeitos[11][j]=q[30+j]=='1'; }""")
troca("""    for(i=0;i<7;i++) for(j=0;j<5;j++)
      if(desafioFeitos[i][j])
        slotsSave[slotAtivo].desafios[i][j]=1;""",
"""    for(i=0;i<12;i++) for(j=0;j<5;j++)
      if(desafioFeitos[i][j])
        slotsSave[slotAtivo].desafios[i][j]=1;""")
troca("""    for(i=0;i<7;i++) for(j=0;j<5;j++)
      slotsSave[0].desafios[i][j]=desafioFeitos[i][j];""",
"""    for(i=0;i<12;i++) for(j=0;j<5;j++)
      slotsSave[0].desafios[i][j]=desafioFeitos[i][j];""")

# ---------- altura / kits ----------
troca("""  if(act==ACT_SUPER) return ch==4?ALT_AGARRAO:ALT_MEDIO; /* 1.33.0 */
  if(act==ACT_SPECIAL) return ch==4?ALT_AGARRAO:ALT_MEDIO;""",
"""  if(act==ACT_SUPER) return (ch==4||ch==7)?ALT_AGARRAO:ALT_MEDIO;
  /* 2.38.0 etapa=variante nos novos: Jonathan neutro agarra,
     pisada/PV acelerado sao BAIXO, subida do Gil e ALTO */
  if(act==ACT_SPECIAL){
    if(ch==4||(ch==7&&etapa==0)) return ALT_AGARRAO;
    if((ch==7&&etapa==2)||(ch==10&&etapa==0)) return ALT_BAIXO;
    if(ch==9&&etapa==1) return ALT_ALTO;
    return ALT_MEDIO; }""")

# CPU kit dos novos + afinidades
troca("""  } else { /* Alex: some e ataca pelas costas */""",
"""  } else if(f->ch==6){ /* Joao: diagnostico de longe, upgrade perto */
    if(o->y<-60) return -1;
    if(dist>=170) chance+=8; else if(dist<80) chance-=4;
    if(defendendo) chance+=2;
  } else if(f->ch==7){ /* Jonathan: abraco colado, ombro de perto */
    if(o->y<0) return -1;
    if(defendendo) chance+=8;
    if(dist<75) chance+=8; else if(dist>150) chance-=16;
  } else if(f->ch==8){ /* Rafael: cutuca de media, perna de longe */
    if(o->y<-60) return -1;
    if(dist>=120) chance+=6;
    if(dist<60) chance-=8; /* encurralado e fraco */
  } else if(f->ch==9){ /* Gil: all-rounder, sem veto duro */
    if(o->y<-80) return -1;
    if(cpuKitEmRecuperacao(o)) chance+=6;
  } else if(f->ch==10){ /* PV: rushdown colado/media */
    if(o->y<-60) return -1;
    if(dist<170) chance+=8; else chance-=6;
    if(defendendo) chance+=4;
  } else { /* Alex: some e ataca pelas costas */""")
troca("static const int AFIN[NCHAR]={-6,-14,-6,0,8,20};",
      "static const int AFIN[NCHAR]={-6,-14,-6,0,8,20,-2,4,-4,0,6};")
troca("static const int AFIN[NCHAR]={0,0,0,0,0,4};",
      "static const int AFIN[NCHAR]={0,0,0,0,0,4,-2,2,0,0,6};")
troca("static const int AFIN[NCHAR]={0,-8,0,0,6,12};",
      "static const int AFIN[NCHAR]={0,-8,0,0,6,12,0,2,-2,0,4};")
troca("""    static const int SUP_MIN[NCHAR]={70,180,60,55,0,90};
    static const int SUP_MAX[NCHAR]={230,520,220,200,105,380};""",
"""    static const int SUP_MIN[NCHAR]={70,180,60,55,0,90,60,0,55,60,50};
    static const int SUP_MAX[NCHAR]={230,520,220,200,105,380,220,120,210,220,200};""")
troca("""  { static const int ESP_MIN[NCHAR]={66,120,60,55,0,90};
    static const int ESP_MAX[NCHAR]={160,430,180,135,98,330};""",
"""  { static const int ESP_MIN[NCHAR]={66,120,60,55,0,90,55,0,60,55,50};
    static const int ESP_MAX[NCHAR]={160,430,180,135,98,330,360,170,240,200,210};""")
# CPU escolhe variante pela distancia (direcao+especial)
troca("""    if(f->energy>=(f->ch==0?16:30)&&dist>ESP_MIN[f->ch]&&
       dist<espMax&&!(f->ch==1&&projetilAtivoDe(p))&&
       chanceKit>=0&&rnd(100)<chanceKit){
      in->special=1; f->aiT=20; return;
    } }""",
"""    if(f->energy>=(f->ch==0?16:30)&&dist>ESP_MIN[f->ch]&&
       dist<espMax&&!(f->ch==1&&projetilAtivoDe(p))&&
       !(f->ch==6&&projetilAtivoDe(p))&&
       chanceKit>=0&&rnd(100)<chanceKit){
      in->special=1; f->aiT=20;
      /* 2.38.0 variante dos novos pela distancia: longe
         neutro/frente, colado tras/frente conforme o kit */
      if(f->ch>=6){ int frente=(f->ch==6&&dist<170)||
          (f->ch==7&&dist>=85)||(f->ch==8&&dist>=170)||
          (f->ch==9&&o->y<0)||(f->ch==10&&dist>=110);
        int tras=(f->ch==7&&dist>=150)||(f->ch==8&&dist<75)||
          (f->ch==9&&dist>=170&&rnd(100)<35)||
          (f->ch==10&&dist<85&&rnd(100)<40);
        if(frente&&!tras){ if(f->facing>0) in->r=1; else in->l=1; }
        else if(tras){ if(f->facing>0) in->l=1; else in->r=1; } }
      return;
    } }""")

# ---------- frame data especial/super ----------
troca("""  else if(ch==5){ g.startup=18; g.active=6; g.total=42; g.dmg=80;
    g.hitstun=20; g.blockstun=13; g.push=6.0f; }""",
"""  else if(ch==5){ g.startup=18; g.active=6; g.total=42; g.dmg=80;
    g.hitstun=20; g.blockstun=13; g.push=6.0f; }
  /* 2.38.0 novos: forte=variante 0 neutro/1 frente/2 tras */
  else if(ch==6){ /* Joao: diagnostico(proj)/upgrade/contra */
    if(forte==1){ g.startup=10; g.active=6; g.total=34; g.dmg=88;
      g.hitstun=19; g.blockstun=12; g.push=8.0f; }
    else if(forte==2){ g.startup=8; g.active=10; g.total=36; g.dmg=70;
      g.hitstun=18; g.blockstun=11; g.push=6.0f; }
    else { g.startup=16; g.active=1; g.total=42; g.dmg=78;
      g.hitstun=20; g.blockstun=12; g.push=6.0f; } }
  else if(ch==7){ /* Jonathan: abraco/ombro armadura/pisada */
    if(forte==1){ g.startup=12; g.active=8; g.total=40; g.dmg=96;
      g.hitstun=21; g.blockstun=14; g.push=9.0f; }
    else if(forte==2){ g.startup=13; g.active=5; g.total=38; g.dmg=84;
      g.hitstun=19; g.blockstun=12; g.push=6.0f; }
    else { g.startup=10; g.active=4; g.total=38; g.dmg=130;
      g.hitstun=26; g.blockstun=0; g.push=7.0f; } }
  else if(ch==8){ /* Rafael: cutucada 2x/perna longa/fala mais */
    if(forte==1){ g.startup=13; g.active=6; g.total=42; g.dmg=92;
      g.hitstun=20; g.blockstun=13; g.push=6.0f; }
    else if(forte==2){ g.startup=6; g.active=8; g.total=30; g.dmg=0;
      g.hitstun=0; g.blockstun=0; g.push=0; }
    else { g.startup=8; g.active=12; g.total=34; g.dmg=38;
      g.hitstun=14; g.blockstun=9; g.push=3.5f; } }
  else if(ch==9){ /* Gil: passo/subida anti-aereo/virada */
    if(forte==1){ g.startup=9; g.active=8; g.total=36; g.dmg=90;
      g.hitstun=20; g.blockstun=13; g.push=6.0f; }
    else if(forte==2){ g.startup=14; g.active=6; g.total=44; g.dmg=82;
      g.hitstun=19; g.blockstun=12; g.push=6.0f; }
    else { g.startup=10; g.active=6; g.total=34; g.dmg=86;
      g.hitstun=19; g.blockstun=12; g.push=6.5f; } }
  else if(ch==10){ /* PV: acelerado baixo/marcha 2x/corte salto */
    if(forte==1){ g.startup=8; g.active=14; g.total=40; g.dmg=44;
      g.hitstun=15; g.blockstun=10; g.push=4.0f; }
    else if(forte==2){ g.startup=11; g.active=8; g.total=38; g.dmg=88;
      g.hitstun=20; g.blockstun=13; g.push=6.0f; }
    else { g.startup=9; g.active=7; g.total=32; g.dmg=80;
      g.hitstun=18; g.blockstun=12; g.push=5.5f; } }""")
troca("""static const int SUPER_DMG[2][NCHAR]={
  {241,235,217,227,245,235},   /* normal */
  {326,317,296,310,331,317}};  /* SDM +35% */""",
"""static const int SUPER_DMG[2][NCHAR]={
  {241,235,217,227,245,235,232,248,222,236,228},   /* normal */
  {326,317,296,310,331,317,313,335,300,319,308}};  /* SDM +35% */""")
troca("""  else if(ch==4){ g.startup=11; g.active=5; g.total=52;
    g.hitstun=26; g.blockstun=0; g.push=8.0f; }
  else { g.startup=16; g.active=6; g.total=56;
    g.hitstun=24; g.blockstun=16; g.push=7.0f; }""",
"""  else if(ch==4){ g.startup=11; g.active=5; g.total=52;
    g.hitstun=26; g.blockstun=0; g.push=8.0f; }
  else if(ch==5){ g.startup=16; g.active=6; g.total=56;
    g.hitstun=24; g.blockstun=16; g.push=7.0f; }
  else if(ch==6){ g.startup=14; g.active=24; g.total=60;
    g.hitstun=16; g.blockstun=11; g.push=4.0f; }
  else if(ch==7){ g.startup=12; g.active=20; g.total=58;
    g.hitstun=22; g.blockstun=0; g.push=8.0f; }
  else if(ch==8){ g.startup=11; g.active=28; g.total=58;
    g.hitstun=15; g.blockstun=10; g.push=3.6f; }
  else if(ch==9){ g.startup=12; g.active=26; g.total=60;
    g.hitstun=16; g.blockstun=11; g.push=4.2f; }
  else { g.startup=10; g.active=26; g.total=54; /* PV */
    g.hitstun=15; g.blockstun=10; g.push=4.0f; }""")

# hitbox especial novos / projetil joao / fala mais sem hitbox
troca("""  if(f->act==ACT_SPECIAL&&f->ch==1) return c; /* Punho Sísmico: so a onda */""",
"""  if(f->act==ACT_SPECIAL&&f->ch==1) return c; /* Punho Sísmico: so a onda */
  if(f->act==ACT_SPECIAL&&f->ch==6&&f->espForte==0) return c; /* diagnostico */
  if(f->act==ACT_SPECIAL&&f->ch==8&&f->espForte==2) return c; /* fala mais */""")
troca("""  else if(f->act==ACT_SPECIAL&&f->ch==5){ x0=14; x1=96; topo=-170; h=70; }""",
"""  else if(f->act==ACT_SPECIAL&&f->ch==5){ x0=14; x1=96; topo=-170; h=70; }
  else if(f->act==ACT_SPECIAL&&f->ch==7&&f->espForte==0){
    x0=8; x1=92; topo=-176; h=120; } /* abraco de obra */
  else if(f->act==ACT_SPECIAL&&f->ch==8&&f->espForte==1){
    x0=16; x1=128; topo=-188; h=80; } /* perna de compasso */
  else if(f->act==ACT_SPECIAL&&f->ch==9&&f->espForte==1){
    x0=10; x1=92; topo=-210; h=130; } /* subida limpa */
  else if(f->act==ACT_SPECIAL&&f->ch>=6){
    x0=14; x1=104; topo=-176; h=96; } /* demais novos */""")
troca("static const int TONTURA_LIMIAR[NCHAR]={100,118,100,85,105,95};",
      "static const int TONTURA_LIMIAR[NCHAR]={100,118,100,85,105,95,95,120,85,100,88};")

# armadura Jonathan + contra Joao + agarrao fura armadura
troca("""  if(d->ch==1&&d->act==ACT_SPECIAL&&d->actT>=4&&d->actT<=18&&
     !d->armaduraUsada&&!(a->ch==4&&(a->act==ACT_SPECIAL||
     a->act==ACT_SUPER))){ /* 1.33.0 agarrao do super fura igual */""",
"""  /* 2.38.0 contra do Joao (tras): absorve e devolve ombrada */
  if(d->ch==6&&d->act==ACT_SPECIAL&&d->espForte==2&&
     d->actT>=2&&d->actT<18&&!ehProjetil&&a->y==0&&
     a->act!=ACT_DOWN){
    d->armaduraUsada=1; d->flashT=2; d->flashTipo=3;
    a->act=ACT_HIT; a->actT=0; a->stunT=18;
    a->vx=(a->x>=d->x?1:-1)*6.5f; a->garraEtapa=0;
    a->superEtapa=0; a->superSeqT=0; a->superExtra=0;
    hitstop=4; treme(3,7);
    fxImpacto(contatoX,contatoY,-dir,3,1);
    simRegistraContato(atk,ehProjetil,0,2);
    treinoRegistraContato(atk,altura,THIST_ARMADURA,0,0);
    somArmaduraBatuta();
    return;
  }
  if(((d->ch==1&&d->act==ACT_SPECIAL&&d->actT>=4&&d->actT<=18)||
      (d->ch==7&&d->act==ACT_SPECIAL&&d->espForte==1&&
       d->actT>=4&&d->actT<=20))&&
     !d->armaduraUsada&&!((a->ch==4||a->ch==7)&&
     (a->act==ACT_SPECIAL||a->act==ACT_SUPER))){
    /* agarrao (Mushi/Jonathan) fura a armadura */""")

# projetil: dono generico (Batuta/Joao), velocidade/caixa/desenho
troca("""static Caixa caixaProjetil(Projetil*q){
  /* 1.33.0 onda gigante do super: caixa 92x84, casa com o desenho */
  Caixa c=q->super?caixa(q->x,q->y-42,92,84)
                   :caixa(q->x,q->y-28,58,56);""",
"""static Caixa caixaProjetil(Projetil*q){
  /* 2.38.0 diagnostico do Joao: caixa menor e mais alta */
  if(!q->super&&F[q->dono].ch==6){
    Caixa c=caixa(q->x,q->y-20,42,40); c.ativa=q->ativo; return c; }
  /* 1.33.0 onda gigante do super: caixa 92x84, casa com o desenho */
  Caixa c=q->super?caixa(q->x,q->y-42,92,84)
                   :caixa(q->x,q->y-28,58,56);""")
troca("""    proj[i].x=f->x+f->facing*64; proj[i].y=(float)FLOOR_Y-96;
    proj[i].t=0; proj[i].id=projProxId++; proj[i].super=0;
    fxEstilo(proj[i].x,proj[i].y,f->facing,1,1);""",
"""    proj[i].x=f->x+f->facing*64;
    proj[i].y=(float)FLOOR_Y-(f->ch==6?128:96); /* 2.38.0 */
    proj[i].t=0; proj[i].id=projProxId++; proj[i].super=0;
    fxEstilo(proj[i].x,proj[i].y,f->facing,f->ch,1);""")
troca("    q->t++; q->x+=q->dir*(q->super?4.6f:6.4f); /* 1.33.0 */",
      "    q->t++; q->x+=q->dir*(q->super?4.6f:\n"
      "      (F[q->dono].ch==6?4.2f:6.4f)); /* diagnostico lento */")
troca("""    g=q->super?golpeSuper(1,F[q->dono].superSDM)
              :golpeEspecial(1,0); /* 1.33.0 */""",
"""    g=q->super?golpeSuper(1,F[q->dono].superSDM)
              :golpeEspecial(F[q->dono].ch,
                             F[q->dono].espForte); /* 2.38.0 */""")
troca("""    aplicaDanoEx(q->dono,1-q->dono,
                 (int)(g.dmg*F[q->dono].dmgMul),g.hitstun,g.blockstun,
                 g.push,1,2,ALT_MEDIO,cx,cy,q->dir,1);
    fxEstilo(cx,cy,q->dir,1,1);""",
"""    aplicaDanoEx(q->dono,1-q->dono,
                 (int)(g.dmg*F[q->dono].dmgMul),g.hitstun,g.blockstun,
                 g.push,F[q->dono].ch==1,2,ALT_MEDIO,cx,cy,q->dir,1);
    fxEstilo(cx,cy,q->dir,F[q->dono].ch,1);""")

# variante pendente fora do Fighter + captura/comeca
troca("static int esquivaOrigem[2];      /* 1 especial/garra, 2 taunt */",
      "static int esquivaOrigem[2];      /* 1 especial/garra, 2 taunt */\n"
      "static int espVariantePendente[2]; /* 2.38.0 0/1/2 novos */")
troca("""  else if(in->pspecial){ /* 1.33.0 comando pronto: ESPECIAL = super */
    f->bufAct=f->superProntoT>0?ACT_SUPER:ACT_SPECIAL;
    f->bufT=8; f->bufBaixo=0; }""",
"""  else if(in->pspecial){ /* 1.33.0 comando pronto: ESPECIAL = super */
    f->bufAct=f->superProntoT>0?ACT_SUPER:ACT_SPECIAL;
    f->bufT=8; f->bufBaixo=0;
    /* 2.38.0 direcao do aperto escolhe o especial dos novos */
    espVariantePendente[f==&F[0]?0:1]=
      ((f->facing>0?in->r:in->l)&&!(f->facing>0?in->l:in->r))?1:
      ((f->facing>0?in->l:in->r)&&!(f->facing>0?in->r:in->l))?2:0; }""")
troca("""    if(f->shadow){
      int prox=(f->ch+1)%NCHAR;
      if(f->y!=0||f->energy<(prox==0?16:30)) return 0;
      if(prox==1&&projetilAtivoDe(f==&F[0]?0:1)) return 0;
      sombraAlternaEstilo(f);
    }
    if(f->ch==0) return comecaGarra(f,1);
    if(f->ch==1&&projetilAtivoDe(f==&F[0]?0:1)) return 0;
    if(f->energy<30||f->y!=0) return 0;
    f->energy-=30; f->espAcertos=0; f->armaduraUsada=0; f->espForte=0;
    if(f->ch==3){ f->espContador++; /* a cada 3o uso ele acende */
      f->espForte=(f->espContador%3==0); }""",
"""    if(f->shadow){
      int prox=(f->ch+1)%NCHAR;
      if(f->y!=0||f->energy<(prox==0?16:30)) return 0;
      if((prox==1||prox==6)&&projetilAtivoDe(f==&F[0]?0:1)) return 0;
      sombraAlternaEstilo(f);
    }
    if(f->ch==0) return comecaGarra(f,1);
    if((f->ch==1||(f->ch==6&&
        espVariantePendente[f==&F[0]?0:1]==0))&&
       projetilAtivoDe(f==&F[0]?0:1)) return 0;
    { int custo=(f->ch==10&&
          espVariantePendente[f==&F[0]?0:1]==1)?40:30;
      if(f->energy<custo||f->y!=0) return 0;
      f->energy-=custo; }
    f->espAcertos=0; f->armaduraUsada=0; f->espForte=0;
    if(f->ch>=6) f->espForte=espVariantePendente[f==&F[0]?0:1];
    if(f->ch==3){ f->espContador++; /* a cada 3o uso ele acende */
      f->espForte=(f->espContador%3==0); }""")
troca("static int custoEspecial(Fighter*f){ return f->ch==0?16:30; }",
      "static int custoEspecial(Fighter*f){ return f->ch==0?16:\n"
      "  (f->ch==10&&f->espForte==1)?40:30; } /* 2.38.0 marcha */")
troca("  f->atkAltura=alturaDeGolpe(act,f->crouchAtk,f->y<0,0,f->ch);",
      "  f->atkAltura=alturaDeGolpe(act,f->crouchAtk,f->y<0,\n"
      "    f->ch>=6?f->espForte:0,f->ch); /* 2.38.0 variante */")

# movimento especial/super dos novos + rearme 2 acertos
troca("""      else if(f->ch==5){
        /* 1.91.0 sumico azul dele, sem fumaca roxa */""",
"""      else if(f->ch>=6){ /* 2.38.0 movimento dos novos */
        int v=f->espForte;
        if(f->ch==6&&v==0){ if(f->actT<g.startup)
            f->vx=-f->facing*0.6f;
          else if(f->actT==g.startup) lancaProjetil(p,f); }
        else if(f->ch==6&&v==1){ if(f->actT<=g.startup+g.active)
            f->vx=f->facing*5.2f; }
        else if(f->ch==6){ f->vx=0; } /* contra plantado */
        else if(f->ch==7&&v==0){ if(f->actT<=g.startup+g.active)
            f->vx=f->facing*3.2f; }
        else if(f->ch==7&&v==1){ if(f->actT<=g.startup+g.active)
            f->vx=f->facing*4.6f; }
        else if(f->ch==7){ if(f->actT==g.startup)
            fxPoeira(f->x+f->facing*56,f->facing,10); }
        else if(f->ch==8&&v==0){ if(f->actT<=g.startup+g.active)
            f->vx=f->facing*2.6f; }
        else if(f->ch==8&&v==1){ f->vx=0; }
        else if(f->ch==8){ if(f->actT<=g.startup+g.active)
            f->vx=-f->facing*5.4f; /* fala mais recuando */
          if(f->actT==1) f->invulnT=10; }
        else if(f->ch==9&&v==0){ if(f->actT<=g.startup+g.active)
            f->vx=f->facing*5.6f; }
        else if(f->ch==9&&v==1){ if(f->actT==g.startup)
            f->vy=-7.5f; if(f->actT<=g.startup+g.active)
            f->vx=f->facing*2.2f; }
        else if(f->ch==9){ if(f->actT==12){
            f->x=clampf(o->x-o->facing*84,42,WORLD_W-42);
            f->facing=o->facing; f->vx=0; disparaSpeed(f->facing,5); }
          if(f->actT>12&&f->actT<=g.startup+g.active)
            f->vx=f->facing*2.4f; }
        else if(f->ch==10&&v==0){ if(f->actT<=g.startup+g.active)
            f->vx=f->facing*6.4f; }
        else if(f->ch==10&&v==1){ if(f->actT<=g.startup+g.active)
            f->vx=f->facing*(f->actT<g.startup+7?4.2f:6.8f); }
        else if(f->ch==10){ if(f->actT==g.startup) f->vy=-8.5f;
          if(f->actT<=g.startup+g.active) f->vx=f->facing*5.0f; }
      }
      else if(f->ch==5){
        /* 1.91.0 sumico azul dele, sem fumaca roxa */""")
troca("""      if(f->ch==2&&f->actT==g.startup+7&&f->espAcertos==1){
        f->hasHit=0; somLeveArNuscas(0,0,1); }""",
"""      if(f->ch==2&&f->actT==g.startup+7&&f->espAcertos==1){
        f->hasHit=0; somLeveArNuscas(0,0,1); }
      /* 2.38.0 cutucada/marcha: 2o acerto rearmado */
      if(((f->ch==8&&f->espForte==0)||
          (f->ch==10&&f->espForte==1))&&
         f->actT==g.startup+6&&f->espAcertos==1) f->hasHit=0;""")
# derruba/agarrao Jonathan + pisada
troca("""        int derruba=(f->act==ACT_KICK&&
                     (f->crouchAtk||f->empurraoCD))||
                    (f->act==ACT_GARRA&&f->garraEtapa==3)||
                    (f->act==ACT_SPECIAL&&(f->ch==4||
                     (f->ch==3&&f->espForte)))||
                    f->act==ACT_SUPER;""",
"""        int derruba=(f->act==ACT_KICK&&
                     (f->crouchAtk||f->empurraoCD))||
                    (f->act==ACT_GARRA&&f->garraEtapa==3)||
                    (f->act==ACT_SPECIAL&&(f->ch==4||
                     (f->ch==3&&f->espForte)||
                     (f->ch==7&&f->espForte!=1)))||
                    f->act==ACT_SUPER;""")
troca("""         !((f->act==ACT_SPECIAL||f->act==ACT_SUPER)&&f->ch==4&&
           (o->y!=0||o->act==ACT_GETUP))){""",
"""         !((f->act==ACT_SPECIAL||f->act==ACT_SUPER)&&
           (f->ch==4||f->ch==7)&&(o->y!=0||o->act==ACT_GETUP))){""")
troca("""        if(f->ch==4&&(f->act==ACT_SPECIAL||f->act==ACT_SUPER)&&
           f->superEtapa==0&&o->hp<hpAntes){""",
"""        if((f->ch==4||(f->ch==7&&(f->act==ACT_SUPER||
             f->espForte==0)))&&
           (f->act==ACT_SPECIAL||f->act==ACT_SUPER)&&
           f->superEtapa==0&&o->hp<hpAntes){""")
# super movimento novos
troca("""      else if(f->ch==5){
        /* 1.91.0 sumico azul do total, sem fumaca */""",
"""      else if(f->ch>=6){ if(f->actT<=g.startup+g.active)
          f->vx=f->facing*(f->ch==7?3.4f:f->ch==10?5.2f:4.4f); }
      else if(f->ch==5){
        /* 1.91.0 sumico azul do total, sem fumaca */""")

# ---------- selecao rolavel 7 de 12 ----------
troca("""  /* grade de 7: os 6 + aleatorio, cabeca inteira na celula */
  for(i=0;i<=NCHAR;i++){ int x=24+i*86, sel=(i==atual);""",
"""  /* 2.38.0 grade rolavel: 7 celulas visiveis de 12
     (11 lutadores + aleatorio), mesmo tamanho legivel */
  { int ini=clampi(atual-3,0,NCHAR+1-7), vi;
  for(vi=0;vi<7;vi++){ i=ini+vi; { int x=24+vi*86, sel=(i==atual);""")
troca("""      if(selPasso==1&&modo!=MODO_EQUIPE&&i==selChar[0]){
        cor(168,85,247,255); ret(x+4,SEL_GRADE_Y+4,24,16);
        textoCSombra(x+16,SEL_GRADE_Y+8,1,"1P",255,255,255);
      }
    }
  }""",
"""      if(selPasso==1&&modo!=MODO_EQUIPE&&i==selChar[0]){
        cor(168,85,247,255); ret(x+4,SEL_GRADE_Y+4,24,16);
        textoCSombra(x+16,SEL_GRADE_Y+8,1,"1P",255,255,255);
      }
    }
  } }
  if(ini>0) textoCSombra(14,SEL_GRADE_Y+24,2,"<",250,204,21);
  if(ini<NCHAR+1-7) textoCSombra(626,SEL_GRADE_Y+24,2,">",250,204,21);
  }""")

# placar/creditos/final com 11
troca("""    for(i=0;i<NCHAR;i++)
      desenhaSpriteTela(i,POSE_IDLE,92+i*92,372,132,1,0);""",
"""    for(i=0;i<NCHAR;i++)
      desenhaSpriteTela(i,POSE_IDLE,48+i*55,372,104,1,0);""")
troca("""    for(i=0;i<NCHAR;i++)
      desenhaSpriteTela(i,POSE_IDLE,72+i*99,368,168,1,0);""",
"""    for(i=0;i<NCHAR;i++)
      desenhaSpriteTela(i,POSE_IDLE,42+i*56,368,118,1,0);""")
troca('"LUTADORES: DARKNESS, BATUTA, NUSCAS, PIU, MUSHI E ALEX",',
      '"LUTADORES: A TURMA TODA, 11 + SOMBRA (ARTE PROVISORIA DOS NOVOS)",')
troca("  static const int CX[6]={72,166,258,348,442,540};\n  if(cena==0){",
      "  static const int CX[11]={36,92,148,204,260,320,380,436,492,548,604};\n  if(cena==0){")
troca("""    for(i=0;i<NCHAR;i++)
      desenhaSpriteTela(i,finalPoseFesta(i,t),CX[i],402+dy,176,1,
                        i==ch?selShadow[0]:0);""",
"""    for(i=0;i<NCHAR;i++)
      desenhaSpriteTela(i,finalPoseFesta(i,t),CX[i],402+dy,132,1,
                        i==ch?selShadow[0]:0);""")
troca("  static const int CX[6]={72,166,258,348,442,540};",
      "  static const int CX[11]={36,92,148,204,260,320,380,436,492,548,604};")
troca("""                        x,(vencedor?412:402)-quique,
                        vencedor?224:176,destino<320?1:-1,""",
"""                        x,(vencedor?412:402)-quique,
                        vencedor?190:132,destino<320?1:-1,""")

# frases/reacao/retrato
troca("""  "Judô de verdade não pede licença.",
  "Some, volta e resolve."};""",
"""  "Judô de verdade não pede licença.",
  "Some, volta e resolve.",
  "Diagnosticado. Sem mimimi tecnico.",
  "Turno completo, sem mimimi!",
  "Falei, falei e ganhei!",
  "No ritmo, ate o fim!",
  "PV no talo, sem freio!"};""")
troca("""  {"Sem sumiço: dessa vez fiquei.",
   "Galera reunida até o fim."}};""",
"""  {"Sem sumiço: dessa vez fiquei.",
   "Galera reunida até o fim."},
  {"A sombra foi formatada.",
   "Sistema da turma limpo de novo."},
  {"Turno encerrado com sucesso.",
   "A galera pode comemorar."},
  {"Falei ate a sombra cansar.",
   "E continuo falando na praca!"},
  {"Ritmo da turma restaurado.",
   "Marvila total na usina!"},
  {"Acelerado ate o fim.",
   "PV no talo na praca!"}};""")
troca("""static const int FINAL_REACAO_QUEM[NCHAR][2]={
  {1,3},{0,4},{3,5},{1,2},{5,0},{4,1}};""",
"""static const int FINAL_REACAO_QUEM[NCHAR][2]={
  {1,3},{0,4},{3,5},{1,2},{5,0},{4,1},
  {0,7},{6,3},{3,10},{0,8},{8,3}};""")
troca("""  {"Dessa vez voce ficou!","Eita! Ate que enfim!"}};""",
"""  {"Dessa vez voce ficou!","Eita! Ate que enfim!"},
  {"Formatou a sombra, parceiro!","Sem mimimi, turno feito!"},
  {"Diagnostico: vitoria!","Qua?! Show pra comemorar!"},
  {"Qua?! Falou e venceu!","Acelerado demais!"},
  {"Ritmo salvo, parceiro!","Falei que ele ganhava!"},
  {"Falei, falei e ele venceu!","Qua?! Encore acelerado!"}};""")
troca("static const int ROSTO_X0[NCHAR+1]={380,380,430,500,350,500,400}; /* 2.32.0 +Sombra D */",
      "static const int ROSTO_X0[NCHAR+1]={380,380,430,500,350,500,500,350,430,380,500,400};")
troca("static const int ROSTO_X1[NCHAR+1]={820,870,840,950,770,900,820};",
      "static const int ROSTO_X1[NCHAR+1]={820,870,840,950,770,900,900,770,840,870,950,820};")
troca("static const int RETRATO_OLHO_X[NCHAR]={55,57,75,62,55,53};",
      "static const int RETRATO_OLHO_X[NCHAR]={55,57,75,62,55,53,53,55,75,57,62};")
troca("static const int RETRATO_OLHO_Y[NCHAR]={38,27,43,42,38,35};",
      "static const int RETRATO_OLHO_Y[NCHAR]={38,27,43,42,38,35,35,38,43,27,42};")

# replay sanidade arcade 11/12 (antigo 6/7 vale)
troca("""  if(!faixaInt(s->arcadeEtapa,0,7)||
     !(s->arcadeTotal==0||s->arcadeTotal==6||
       s->arcadeTotal==7)||""",
"""  if(!faixaInt(s->arcadeEtapa,0,11)||
     !(s->arcadeTotal==0||s->arcadeTotal==6||
       s->arcadeTotal==7||s->arcadeTotal==11||
       s->arcadeTotal==12)|| /* 2.38.0 escada maior */""")

# comandos pausa: linha dos novos (troca linha alex por 2 linhas? mantem espacamento: junta)
troca('''    textoCSombra(320,279,1,"ALEX ESPECIAL SOME E ATACA PELAS COSTAS: VIRE A GUARDA!",255,255,255);''',
'''    textoCSombra(320,279,1,"ALEX COSTAS - NOVOS: ESPECIAL NEUTRO/FRENTE/TRAS = 3 GOLPES (30)",255,255,255);''')

# ---------- testes hardcoded ----------
troca("if(NCHAR*NPOSE!=426) ok=0; /* 1.41.0: 58 poses */",
      "if(NCHAR*NPOSE!=781) ok=0; /* 2.38.0 11x71 */")
troca("if(TEX_MAX!=142||2*NPOSE!=142||NCHAR*NPOSE!=426) ok=0;",
      "if(TEX_MAX!=142||2*NPOSE!=142||NCHAR*NPOSE!=781) ok=0;")
# desafio sombra indice nos testes
s = s.replace("desafioFeitos[6][", "desafioFeitos[11][")
# arcade harness: visto[6] e total esperado -- generico via NCHAR onde seguro
troca("    { int visto[6]={0,0,0,0,0,0};",
      "    { int visto[11]={0}; /* 2.38.0 */")

if falhas:
    print("FALHAS (%d):" % len(falhas))
    for f in falhas:
        print(" -", f)
    sys.exit(1)
assert s != orig
open(P, "w", encoding="utf-8").write(s)
print("aplicado v2.38.0, bytes", len(orig), "->", len(s))
