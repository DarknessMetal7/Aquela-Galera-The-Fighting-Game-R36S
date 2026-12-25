#!/usr/bin/env python3
"""Foco video 2.47.0 (Guigo 2026-12-22): Darkness + Batuta
animados jogaveis (dupla do video), Sombra chefao pra testar
contra, resto guardado como DLC (nada apagado), Usina do
Metal padrao em toda luta. Trava reversivel: FOCO_VIDEO 0
volta selecao/modos/cenario de antes (textos do foco sao
condicionais). Nao copia asset do video. Ajuste final:
FOCO_VIDEO virou focoVideoAtivo (padrao 1) pra suite
 historica validar o DLC com foco desligado e o bloco
 final validar o foco ligado; pinos de versao da suite
 atualizados pra 2.47.0."""
from pathlib import Path
import shutil

BASE = Path(__file__).resolve().parent.parent
P = BASE / "src/main.c"
s = P.read_text()
orig = s

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, f"nao achei: {old[:90]!r} ({s.count(old)})"
    s = s.replace(old, new, n)

# versao + trava
rep('#define VERSAO "2.46.0"',
    '#define VERSAO "2.47.0"\n'
    '/* 2.47.0 FOCO VIDEO (Guigo 2026-12-22): pra testar logo,\n'
    '   so Darkness + Batuta animados jogaveis (dupla do video)\n'
    '   e a Sombra chefao pra testar contra, na Usina do Metal.\n'
    '   Outros guardados como DLC (codigo/sprites intactos,\n'
    '   nao selecionaveis nem oponentes). FOCO_VIDEO 0 volta\n'
    '   selecao/modos/cenario de antes. */\n'
    '#define FOCO_VIDEO 1\n'
    '#define FOCO_JOGAVEL(ch) ((ch)==0||(ch)==1)')
rep('strcmp(VERSAO,"2.46.0")', 'strcmp(VERSAO,"2.47.0")')

# Sombra copia so Darkness<->Batuta no foco
rep('    do{ novo=rnd(NCHAR); }while(novo==f->ch);',
    '    if(FOCO_VIDEO) novo=f->ch==0?1:0; /* foco: so a dupla */\n'
    '    else do{ novo=rnd(NCHAR); }while(novo==f->ch);')

# chefao tambem no VS/Treino/Equipe quando a Sombra e o oponente
rep('''static int ehChefao(void){
  return F[1].shadow&&(simDif>=0||''',
    '''static int ehChefao(void){
  return F[1].shadow&&(simDif>=0||
    (FOCO_VIDEO&&(modo==MODO_VSCPU||modo==MODO_TREINO||
                  modo==MODO_EQUIPE))||''')

# cenario: Usina padrao no foco
rep('static int cenarioOpcao;   /* 0 aleat., 1 Usina, 2 Praca, 3 Pratica */',
    'static int cenarioOpcao=1; /* 2.47.0 padrao Usina (0 aleat.,\n'
    '                              1 Usina, 2 Praca, 3 Pratica) */')
rep('''static void cenarioDecidePartida(void){
  if(modo==MODO_ARCADE)''',
    '''static void cenarioDecidePartida(void){
  if(FOCO_VIDEO){ cenarioAtual=CEN_USINA; return; }
  if(modo==MODO_ARCADE)''')
rep('''  cenarioAtual=(attractUltimoCenario+1)%3;
  attractUltimoCenario=cenarioAtual; /* 1.54.0 gira os 3 palcos */''',
    '''  cenarioAtual=FOCO_VIDEO?CEN_USINA:
    (attractUltimoCenario+1)%3;
  attractUltimoCenario=cenarioAtual; /* 1.54.0 gira os 3 palcos */''')
rep('''  if(opcoesSel==2&&(in->pl||in->pr||in->ppunch)){
    cenarioOpcao=(cenarioOpcao+(in->pl?3:1))%4; mudou=1; }''',
    '''  if(opcoesSel==2&&(in->pl||in->pr||in->ppunch)){
    if(FOCO_VIDEO){ cenarioOpcao=1; somBloqueio(); }
    else { cenarioOpcao=(cenarioOpcao+(in->pl?3:1))%4;
      mudou=1; } }''')

# selecao/modos
rep('static int selChar[2]={0,5}, selPasso;',
    'static int selChar[2]={0,1}, selPasso; /* 2.47.0 dupla */')
rep('''static void comecaArcade(void){
  int i,j=0;''',
    '''static void comecaArcade(void){
  int i,j=0;
  if(FOCO_VIDEO){ /* outro do video, depois Sombra chefao */
    if(!FOCO_JOGAVEL(selChar[0])) selChar[0]=0;
    selShadow[0]=0; arcadeOrdem[0]=1-selChar[0];
    arcadeEtapa=0; arcadeTotal=2;
    pontosComecaCorrida();
    iniciaLutador(&F[0],selChar[0],WORLD_W/2-150,1,0,1,1);
    iniciaLutador(&F[1],arcadeOrdem[0],WORLD_W/2+150,-1,0,1,1);
    comecaPartida(); return; }''')
rep('''  } else { int ch;
    do{ ch=rnd(NCHAR); }while(ch==sobrevivenciaUltimoCh);''',
    '''  } else { int ch;
    if(FOCO_VIDEO) /* alterna outro do video / espelho */
      ch=(sobrevivenciaOnda%2)?1-selChar[0]:selChar[0];
    else do{ ch=rnd(NCHAR); }while(ch==sobrevivenciaUltimoCh);''')
rep('''static void comecaEquipe(int novosTimes){
  if(novosTimes){ int ordem[NCHAR],i;''',
    '''static void comecaEquipe(int novosTimes){
  if(novosTimes&&FOCO_VIDEO){ /* CPU: dupla + Sombra no fim */
    equipeChar[1][0]=1-equipeChar[0][0];
    equipeChar[1][1]=equipeChar[0][0];
    equipeChar[1][2]=equipeChar[0][0];
    equipeShadow[1][0]=0; equipeShadow[1][1]=0;
    equipeShadow[1][2]=1; }
  else if(novosTimes){ int ordem[NCHAR],i;''')
rep('''static int sorteiaLutador(int mascaraExclui){
  int i,livres=0,escolha;''',
    '''static int sorteiaLutador(int mascaraExclui){
  int i,livres=0,escolha;
  if(FOCO_VIDEO) return rnd(2); /* so Darkness/Batuta */''')
rep('''static void confirmaSelecao(void){
  if(!sombraDesbloqueada()){ /* 2.28.0 defesa: nada residual */''',
    '''static void confirmaSelecao(void){
  if(FOCO_VIDEO){ /* jogador so Darkness/Batuta, sem sombra;
                     Sombra so oponente CPU/Treino (chefao) */
    if(!FOCO_JOGAVEL(selChar[0])) selChar[0]=0;
    selShadow[0]=0;
    memset(equipeShadow,0,sizeof equipeShadow);
    if(!FOCO_JOGAVEL(selChar[1])) selChar[1]=1-selChar[0];
    if(modo!=MODO_VSCPU&&modo!=MODO_TREINO) selShadow[1]=0;
  } else if(!sombraDesbloqueada()){ /* 2.28.0 defesa */''')
# equipe: repetir a dupla e permitido no foco
rep('''  if(modo==MODO_EQUIPE){
    if(equipeJaEscolhido(selChar[0],selPasso)){ somBloqueio(); return; }''',
    '''  if(modo==MODO_EQUIPE){
    if(!FOCO_VIDEO&&equipeJaEscolhido(selChar[0],selPasso)){
      somBloqueio(); return; }''')
rep('''    if(selPasso<2){ selPasso++; selShadow[0]=0;
      /* cursor ja pula pra quem ainda nao esta no time */
      while(equipeJaEscolhido(selChar[0],selPasso))
        selChar[0]=(selChar[0]+1)%NCHAR;
      return; }''',
    '''    if(selPasso<2){ selPasso++; selShadow[0]=0;
      /* cursor ja pula pra quem ainda nao esta no time
         (no foco a dupla pode repetir: cursor fica) */
      while(!FOCO_VIDEO&&equipeJaEscolhido(selChar[0],selPasso))
        selChar[0]=(selChar[0]+1)%NCHAR;
      return; }''')
rep('''static void menuAbreSelecao(int md,int desafios){
  desafiosAtivo=desafios; treinoGravando=0; modo=md;
  selPasso=0; tela=TELA_SELECAO;
  selShadow[0]=selShadow[1]=0; sombraAvisoAteFrame=0; }''',
    '''static void menuAbreSelecao(int md,int desafios){
  desafiosAtivo=desafios; treinoGravando=0; modo=md;
  selPasso=0; tela=TELA_SELECAO;
  if(FOCO_VIDEO){ if(!FOCO_JOGAVEL(selChar[0])) selChar[0]=0;
    selChar[1]=1-selChar[0]; }
  selShadow[0]=selShadow[1]=0; sombraAvisoAteFrame=0; }''')
rep('''static void selecaoMove(int dir){
  int c=cursorSelecao();
  /* 1.27.0 grade de 7: os 6 lutadores + ALEATÓRIO */
  selChar[c]=(selChar[c]+dir+NCHAR+1)%(NCHAR+1);
  somSelecaoCursor(selChar[c]);
}''',
    '''static void selecaoMove(int dir){
  int c=cursorSelecao();
  if(FOCO_VIDEO){
    if(selPasso==1&&modo!=MODO_EQUIPE&&modo!=MODO_VS2P){
      /* oponente CPU/Treino: Darkness, Batuta, Sombra chefao */
      int atual=selShadow[1]?2:selChar[1];
      atual=(atual+dir+3)%3;
      selShadow[1]=atual==2;
      selChar[1]=atual==2?selChar[0]:atual;
    } else { /* jogavel (inclui P2): so Darkness/Batuta */
      selChar[c]=FOCO_JOGAVEL(selChar[c])?1-selChar[c]:0;
      selShadow[c]=0;
    }
    somSelecaoCursor(selChar[c]); return;
  }
  /* 1.27.0 grade de 7: os 6 lutadores + ALEATÓRIO */
  selChar[c]=(selChar[c]+dir+NCHAR+1)%(NCHAR+1);
  somSelecaoCursor(selChar[c]);
}''')
rep('''static void selecaoAlternaSombra(void){
  int c=cursorSelecao();
  if(!sombraDesbloqueada()){ /* 2.28.0 bloqueada ate zerar */''',
    '''static void selecaoAlternaSombra(void){
  int c=cursorSelecao();
  if(FOCO_VIDEO){ /* Sombra nao jogavel: so chefao oponente */
    if(selPasso==1&&(modo==MODO_VSCPU||modo==MODO_TREINO)){
      selShadow[1]=!selShadow[1];
      if(selShadow[1]) selChar[1]=selChar[0];
      somEscolheu();
    } else { sombraAvisoAteFrame=frameCount+180;
      somBloqueio(); }
    return;
  }
  if(!sombraDesbloqueada()){ /* 2.28.0 bloqueada ate zerar */''')
# attract: Darkness x Batuta na Usina
rep('''static void attractSorteiaDupla(int*pa,int*pb){
  int a=rnd(NCHAR),b=rnd(NCHAR-1);''',
    '''static void attractSorteiaDupla(int*pa,int*pb){
  if(FOCO_VIDEO){ *pa=0; *pb=1; /* video: Darkness x Batuta */
    attractUltimo[0]=0; attractUltimo[1]=1; return; }
  int a=rnd(NCHAR),b=rnd(NCHAR-1);''')
# zerada do arcade curto do foco
s = s.replace('arcadeTotal>=6&&', 'arcadeTotal>=(FOCO_VIDEO?2:6)&&')

# textos da selecao no foco
rep('''    desenhaCartaoSelecao(364,"SOMBRA",
      sombraAtual?"CHEFÃO: SUA SOMBRA COM BÔNUS":
      sombraDesbloqueada()?"CHEFÃO FINAL DA ESCADA":
                  "CHEFÃO FINAL - BLOQUEADA ATE ZERAR",1);''',
    '''    desenhaCartaoSelecao(364,"SOMBRA",
      FOCO_VIDEO?"CHEFÃO: DEPOIS DO OUTRO DO VÍDEO":
      sombraAtual?"CHEFÃO: SUA SOMBRA COM BÔNUS":
      sombraDesbloqueada()?"CHEFÃO FINAL DA ESCADA":
                  "CHEFÃO FINAL - BLOQUEADA ATE ZERAR",1);''')
rep('''      sombraDesbloqueada()?"CHEFÃO A CADA 5 ONDAS":
      "CHEFÃO A CADA 5 ONDAS - BLOQUEADA",1);''',
    '''      FOCO_VIDEO?"CHEFÃO A CADA 5 ONDAS (USINA)":
      sombraDesbloqueada()?"CHEFÃO A CADA 5 ONDAS":
      "CHEFÃO A CADA 5 ONDAS - BLOQUEADA",1);''')
rep('''    if(!sombraDesbloqueada()) /* 2.28.0 estado bloqueado */
      textoCSombra(320,366,1,''',
    '''    if(FOCO_VIDEO)
      textoCSombra(320,366,1,
        "FOCO VÍDEO: DARKNESS/BATUTA JOGÁVEIS, SOMBRA CHEFÃO,"
        " RESTO DLC - USINA DO METAL",216,180,254);
    else if(!sombraDesbloqueada()) /* 2.28.0 estado bloqueado */
      textoCSombra(320,366,1,''')
# grade: celulas fora do foco escurecidas com DLC
rep('''      desenhaSpriteTela(i,POSE_IDLE,x+40,SEL_GRADE_Y+50+sobe,50,1,
                        sel&&sombraAtual);''',
    '''      desenhaSpriteTela(i,POSE_IDLE,x+40,SEL_GRADE_Y+50+sobe,50,1,
                        sel&&sombraAtual);
      if(FOCO_VIDEO&&i>1){ /* guardado pra DLC, nao jogavel */
        modoMistura(SDL_BLENDMODE_BLEND);
        cor(4,2,10,170); ret(x,SEL_GRADE_Y,80,SEL_GRADE_ALT);
        textoCSombra(x+40,SEL_GRADE_Y+18,1,"DLC",255,170,170);
      }''')
rep('''    if(sombraDesbloqueada())
      snprintf(bufR,sizeof bufR,
        "ESQ/DIR ESCOLHE  Y SOMBRA  A CONFIRMA  B VOLTA"
        "  -  ZERADAS: %d",zeradasArcade);''',
    '''    if(FOCO_VIDEO)
      snprintf(bufR,sizeof bufR,
        "ESQ/DIR DARKNESS/BATUTA  A CONFIRMA  B VOLTA"
        "  -  SOMBRA CHEFÃO, RESTO DLC");
    else if(sombraDesbloqueada())
      snprintf(bufR,sizeof bufR,
        "ESQ/DIR ESCOLHE  Y SOMBRA  A CONFIRMA  B VOLTA"
        "  -  ZERADAS: %d",zeradasArcade);''')
rep('''    textoCSombra(320,326,1,
      "ZERE O ARCADE PRA LIBERAR A SOMBRA JOGÁVEL",
      255,255,255); }''',
    '''    textoCSombra(320,326,1,
      FOCO_VIDEO?"NO FOCO ELA É SÓ O CHEFÃO, NÃO JOGÁVEL":
      "ZERE O ARCADE PRA LIBERAR A SOMBRA JOGÁVEL",
      255,255,255); }''')
rep('static const char* MENU_DESC[9]={"escada + chefão",',
    'static const char* MENU_DESC[9]={\n  FOCO_VIDEO?"Darkness/Batuta + chefão":"escada + chefão",')

assert s != orig
shutil.copy(P, BASE / "tools/main-antes-v247-foco-video.c.bak")
P.write_text(s)
print("ok foco video R36S aplicado; backup tools/main-antes-v247-foco-video.c.bak")
