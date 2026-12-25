#!/usr/bin/env python3
"""v2.54.0: paridade do card com Mobile 0.170/3DS 0.166.

Auditoria cards/historia/visual (2026-12-22 noite, local, sem
subir, nao declara pronto):
- A frente do R36S ainda tinha placa de nome/apelido/nome real
  e ilustracao menor (224px); Mobile/3DS ja sao SO o personagem
  enchendo o card, info so no verso. Agora frente = so o
  personagem grande (292px, asset idle existente, nenhuma arte
  nova), mantido apenas o selo VISUAL PROVISORIO de quem nao
  tem folha aprovada (Jhonatan/Rafael/Gil/PV; Jao aprovado sem
  selo) e o ??? do bloqueado, sem spoiler.
- O verso nao tinha apelido nem nome real; agora tem, na mesma
  ordem das irmas (nome, apelido/nome real, estilo, golpes,
  super, historia), cor de tema igual nos dois lados.
- Nomes: GIL MARVILA JUNIOR -> GIL MARVILA (Junior nao foi
  ensinado pelo Guigo), RAFAEL NAZARIO -> RAFAEL NAZARIO com
  acento na string, e o final do Gil dizia "Kurtinho Gil".
- Historia final: FRASE_FINAL dos 4 novos divergia da tabela
  canonica do Mobile (fonte registrada em
  docs/menu-historias-canonicos-2026-12-22.md); alinhada.
  Nenhum rosto inventado, nenhum visual novo aplicado."""
import pathlib, shutil, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
main = RAIZ / "src" / "main.c"
s = main.read_text(encoding="utf-8")

def troca(velho, novo, n=1):
    global s
    c = s.count(velho)
    if c != n:
        sys.exit(f"esperava {n}, achei {c}: {velho[:90]!r}")
    s = s.replace(velho, novo)

# backup datado antes de mexer
bk = RAIZ / "tools" / "backup-v254-cards-frente-2026-12-22"
bk.mkdir(exist_ok=True)
shutil.copy2(main, bk / "main.c.antes-v254")

troca('#define VERSAO "2.53.0"', '#define VERSAO "2.54.0"')
s = s.replace('"2.53.0"', '"2.54.0"')  # pinos do harness
troca("""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.53.0 CARDS IGUAIS, COR DE CADA UM""",
"""/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   2.54.0 CARD FRENTE SO PERSONAGEM (local, sem subir,
   2026-12-22): paridade com Mobile 0.170/3DS 0.166 -- a
   frente do card e SO o personagem grande (292px, asset
   existente), sem placa de nome/apelido/nome real; info
   toda no verso (nome, apelido/nome real, estilo, golpes,
   super, historia), cor de tema de cada um nos dois lados,
   mesmo molde pros 12. Selo VISUAL PROVISORIO mantido na
   frente de quem nao tem folha aprovada (Jhonatan sem foto
   boa ainda, Rafael/Gil/PV; Jao Sequela aprovado sem selo).
   Gil Marvila sem Junior, Nazario com acento, final do Gil
   Kurtinho e finais dos novos na tabela canonica do Mobile.
   2.53.0 CARDS IGUAIS, COR DE CADA UM""")

# --- nomes reais ---
troca('"JOÃO MONTEIRO","JONATHAN COUTINHO","RAFAEL NAZARIO",\n  "GIL MARVILA JUNIOR","PAULO VITOR","SOMBRA"};',
      '"JOÃO MONTEIRO","JONATHAN COUTINHO","RAFAEL NAZÁRIO",\n  "GIL MARVILA","PAULO VITOR","SOMBRA"};')
troca('strcmp(CARD_REAL[8],"RAFAEL NAZARIO")||\n       strcmp(CARD_REAL[9],"GIL MARVILA JUNIOR")||',
      'strcmp(CARD_REAL[8],"RAFAEL NAZÁRIO")||\n       strcmp(CARD_REAL[9],"GIL MARVILA")||')

# --- finais canonicos (fonte: Mobile textosEnding) ---
troca('''  {"Jhonatan Beat Box trabalhou o turno todo",
   "no ritmo: grave, palma e caixa na boca,",''',
'''  {"Jhonatan Beat Box trabalhou o turno todo,",
   "no beat: abraço de obra, ombro sem mimimi",''')
troca('''   "beatbox do turno, vitória da turma."},''',
'''   "turno completo, vitória da turma."},''')
troca('''  {"Rafael Magrão cutucou de longe, com os",''',
'''  {"Rafael Magrão cambaleou de longe, com os",''')
troca('''  {"Kurtinho Gil entrou no ritmo da turma:",
   "passo rápido, subida limpa e a",
   "virada de ritmo na hora certa.",
   "A galera comemorou junto na praça:",
   "Kurtinho total, vitória de todo mundo."},''',
'''  {"Gil Kurtinho entrou no ritmo da",
   "turma: passo rápido, subida limpa e a",
   "virada de ritmo na hora certa.",
   "A galera comemorou junto na praça:",
   "Gil Kurtinho total, vitória de todo mundo."},''')
troca('''  {"PV Pvoi acelerou do começo ao fim:",
   "troca de marcha, corte rápido",''',
'''  {"PV Pvoi entrou de joelho, Muay Thai",
   "ao fim: chute tornado, cotovelo rápido",''')

# --- frente: so o personagem grande ---
troca('''static void desenhaFichaFrente(int idx,int liberado,float escX){
  const int*t=CARD_TEMA[clampi(idx,0,11)];
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(t[0]/2,t[1]/2,t[2]/2,150); linha(150,296,490,84,4);
  cor(t[0],t[1],t[2],180); linha(150,308,490,96,2);
  cor(t[0]/3,t[1]/3,t[2]/3,140); linha(490,296,150,84,4);
  desenhaFichaSpriteEscala(idx,320,298,224,liberado,escX);
  if(escX<=0.35f) return;
  if(liberado){
    textoCGrosso(320,306,2,idx==11?"SOMBRA":CHAR_FULL[idx],
                 255,255,255);
    textoCSombra(320,334,1,CARD_APELIDO[idx],t[0],t[1],t[2]);
    textoCSombra(320,350,1,CARD_REAL[idx],216,180,254);
    if(cardVisualProvisorio(idx))
      textoCSombra(320,366,1,"VISUAL PROVISÓRIO",
                   250,204,21);
  } else {
    textoCGrosso(320,306,2,"???",160,150,190);
    textoCSombra(320,334,1,"FICHA BLOQUEADA",216,180,254);
    textoCSombra(320,350,1,"SILHUETA SEM NOME, POR ENQUANTO",
                 160,150,190);
  }
  textoCSombra(320,382,1,"A OU TOQUE: VIRAR O CARD",
               250,204,21);
}''',
'''static void desenhaFichaFrente(int idx,int liberado,float escX){
  /* 2.54.0 frente SO com o personagem enchendo o card, igual
     Mobile/3DS: sem placa de nome/apelido/nome real (info so
     no verso). Ficam so o selo de visual provisorio de quem
     nao tem folha aprovada e o ??? do bloqueado. */
  const int*t=CARD_TEMA[clampi(idx,0,11)];
  modoMistura(SDL_BLENDMODE_BLEND);
  cor(t[0]/2,t[1]/2,t[2]/2,150); linha(150,368,490,84,4);
  cor(t[0],t[1],t[2],180); linha(150,380,490,96,2);
  cor(t[0]/3,t[1]/3,t[2]/3,140); linha(490,368,150,84,4);
  desenhaFichaSpriteEscala(idx,320,376,292,liberado,escX);
  if(escX<=0.35f) return;
  if(!liberado){
    textoCGrosso(320,88,3,"???",160,150,190);
    textoCSombra(320,356,1,"FICHA BLOQUEADA",216,180,254);
  } else if(cardVisualProvisorio(idx))
    textoCSombra(320,356,1,"VISUAL PROVISÓRIO",
                 250,204,21);
  textoCSombra(320,382,1,"A OU TOQUE: VIRAR O CARD",
               250,204,21);
}''')

# --- verso: apelido + nome real na ordem das irmas ---
troca('''  if(liberado){
    textoSombra(x,116,1,"ESTILO",t[0],t[1],t[2]);
    textoQuebra(x,132,54,CARD_ESTILO[idx],255,255,255);
    textoSombra(x,172,1,"GOLPES",t[0],t[1],t[2]);''',
'''  if(liberado){
    /* 2.54.0 apelido + nome real no verso, mesma ordem do
       Mobile/3DS (nome, estilo, nome real, apelido...) */
    snprintf(buf,sizeof buf,"%s - %s",
             CARD_APELIDO[idx],CARD_REAL[idx]);
    textoCSombra(320,106,1,buf,t[0],t[1],t[2]);
    textoSombra(x,124,1,"ESTILO",t[0],t[1],t[2]);
    textoQuebra(x,140,54,CARD_ESTILO[idx],255,255,255);
    textoSombra(x,176,1,"GOLPES",t[0],t[1],t[2]);''')
troca('textoQuebra(x,188,54,\n        "COPIA OS GOLPES DE QUEM ENFRENTA, VERSAO TREVAS.",',
      'textoQuebra(x,192,54,\n        "COPIA OS GOLPES DE QUEM ENFRENTA, VERSAO TREVAS.",')
troca('textoQuebra(x,188,54,COMANDO_ESTILO[idx],',
      'textoQuebra(x,192,54,COMANDO_ESTILO[idx],')
troca('textoSombra(x,228,1,"SUPER",t[0],t[1],t[2]);',
      'textoSombra(x,232,1,"SUPER",t[0],t[1],t[2]);')
troca('textoQuebra(x,244,54,\n        "O SUPER DE QUEM ELA COPIOU, NAS TREVAS.",',
      'textoQuebra(x,248,54,\n        "O SUPER DE QUEM ELA COPIOU, NAS TREVAS.",')
troca('textoQuebra(x,244,54,buf,255,255,255);',
      'textoQuebra(x,248,54,buf,255,255,255);')

main.write_text(s, encoding="utf-8")
print("v2.54.0 aplicada; backup em", bk)
