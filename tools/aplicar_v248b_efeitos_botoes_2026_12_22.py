#!/usr/bin/env python3
# 2.48.0 (parte 2): efeitos deterministicos de corrida/pulo,
# dica de botoes intuitiva no HUD da luta e fixture deterministica
# do teste de pontos do super (a passada nova mudou o consumo de
# rng da poeira e a CPU do Arcade passou a fugir do super no
# teste de matematica de pontos: o defensor fica em hitstun).
from pathlib import Path
p = Path(__file__).resolve().parent.parent / 'src/main.c'
s = p.read_text()
def troca(velho, novo, n=1):
    global s
    assert s.count(velho) == n, (s.count(velho), velho[:80])
    s = s.replace(velho, novo)

# 1) fixture: defensor em hitstun durante o super dos pontos
troca("""    preparaTesteEstilo(0,430,505,100);
    modo=MODO_ARCADE; pontosCorridaAtiva=1; arcadePontos=0;
    dificuldadeOpcao=1; primeiroGolpeFeito=0;""",
"""    preparaTesteEstilo(0,430,505,100);
    modo=MODO_ARCADE; pontosCorridaAtiva=1; arcadePontos=0;
    dificuldadeOpcao=1; primeiroGolpeFeito=0;
    /* 2.48.0 fixture deterministica: a passada nova mudou o
       consumo de rng da poeira e a CPU passou a defender/fugir
       deste super; o teste mede a matematica dos pontos, nao
       a IA -- defensor em hitstun ate o contato (startup +
       congelada), sequencia trava igual */
    F[1].act=ACT_HIT; F[1].stunT=90;""")

# 2) efeitos deterministicos (sem rnd: rng da luta intacto)
troca("""      f->running=0;
    }
  }
  /* movimento horizontal com aceleracao""",
"""      f->running=0;
      /* 2.48.0 arrancada do pulo: anel de poeira rente ao chao,
         deterministico (sem rnd), peso na saida do solo */
      fxPoeiraImpactoPesado(f->x,f->facing,0);
    }
  }
  /* movimento horizontal com aceleracao""")
troca("""    if(f->y>=0){ if(f->vy>8.0f) fxPoeira(f->x,f->facing,6); /* pouso */""",
"""    if(f->y>=0){ if(f->vy>8.0f){ fxPoeira(f->x,f->facing,6);
        /* 2.48.0 pouso com peso: anel deterministico alem da
           poeira de sempre (queda alta = anel maior) */
        fxPoeiraImpactoPesado(f->x,f->facing,f->vy>11.0f?2:1); }""")
troca("""        if(f->running&&f->movDir>0&&(passo%2)==0)
          fxPoeira(f->x,f->facing,3);""",
"""        if(f->running&&f->movDir>0&&(passo%2)==0){
          fxPoeira(f->x,f->facing,3);
          /* 2.48.0 corrida com velocidade legivel: risquinho
             de vento atras do corpo a cada contato, na cor do
             lutador, deterministico e curto (nao cobre rosto) */
          fxParticula(FX_SPEED,f->x-f->facing*34,
            (float)FLOOR_Y-52-((passo*13)%34),
            -f->facing*5.5f,0,8,30,f->ch==1?1:2,0,0,f->facing);
        }""")

# 3) dica de botoes no HUD (botoes atuais remapeados)
troca("static void desenhaHUD(void){",
"""static const char* botaoPadAtual(int acao); /* 2.48.0 fwd */
/* 2.48.0 dica intuitiva de botoes na luta: mostra o proximo
   passo util conforme a energia do jogador humano, com os
   botoes ATUAIS (remapeados) do pad -- no R36S, A/B/X/Y/L/R
   fisicos. Pura (testavel), sem estado novo. */
static void dicaBotaoLuta(int p,char*buf,int n){
  Fighter*f=&F[p];
  if(f->energy>=SUPER_CUSTO)
    snprintf(buf,n,"J%d SUPER: BAIXO FRENTE BAIXO FRENTE + [%s]",
             p+1,botaoPadAtual(ACAO_ESPECIAL));
  else if(f->energy>=50&&f->maxT<=0)
    snprintf(buf,n,"J%d [%s] MODO MAX (50)  [%s] ESPECIAL (30)",
             p+1,botaoPadAtual(ACAO_MAX),
             botaoPadAtual(ACAO_ESPECIAL));
  else if(f->energy>=30)
    snprintf(buf,n,"J%d [%s] ESPECIAL (30)  [%s] SOCO  [%s] CHUTE",
             p+1,botaoPadAtual(ACAO_ESPECIAL),
             botaoPadAtual(ACAO_SOCO),botaoPadAtual(ACAO_CHUTE));
  else
    snprintf(buf,n,"J%d [%s] SOCO  [%s] CHUTE  TRAS DEFENDE  "
             "2X FRENTE CORRE",p+1,botaoPadAtual(ACAO_SOCO),
             botaoPadAtual(ACAO_CHUTE));
}
static void desenhaHUD(void){""")
troca("""    if(pontosPopupT>0&&pontosPopupValor>0){
      snprintf(buf,sizeof buf,"+%d",pontosPopupValor);
      textoCSombra(320,404+(50-pontosPopupT)/3,2,buf,
                   74,222,128);
    }
  }
}""",
"""    if(pontosPopupT>0&&pontosPopupValor>0){
      snprintf(buf,sizeof buf,"+%d",pontosPopupValor);
      textoCSombra(320,404+(50-pontosPopupT)/3,2,buf,
                   74,222,128);
    }
  }
  /* 2.48.0 chip de botoes no rodape central, acima da placa
     de pontos/cenario (y402, pes em 424 livres nas pontas):
     so na luta, so jogador humano; VS 2P alterna J1/J2 a
     cada 3s. Borda dourada pulsando com o SUPER pronto. */
  if(fase==FASE_LUTA&&!attractAtivo){
    int p=(!ehCPU(1)&&(cenaFrame/180)%2)?1:0;
    if(!ehCPU(p)){ char buf[96]; int w;
      dicaBotaoLuta(p,buf,sizeof buf);
      w=textoLarg(buf,1)+16;
      modoMistura(SDL_BLENDMODE_BLEND);
      cor(8,4,16,165); ret(320-w/2,402,w,18);
      if(F[p].energy>=SUPER_CUSTO&&piscaHUD(24,15))
        cor(250,204,21,255);
      else cor(140,100,200,170);
      moldura(320-w/2,402,w,18,1);
      textoCSombra(320,407,1,buf,230,220,250);
    }
  }
}""")

# 4) teste: dica por energia + efeitos deterministicos
troca("""    { int tt; for(tt=0;tt<700;tt+=37){ introT=tt; desenhaIntro(); } }""",
"""    { int tt; for(tt=0;tt<700;tt+=37){ introT=tt; desenhaIntro(); } }
    { /* 2.48.0 botoes/efeitos: dica muda com a energia e usa
         os botoes atuais; arrancada/pouso/corrida geram FX
         deterministico sem consumir rng da luta */
      char buf[96]; unsigned rngAntes;
      preparaTesteEstilo(0,430,560,0); modo=MODO_VSCPU;
      F[0].energy=0; dicaBotaoLuta(0,buf,sizeof buf);
      if(!strstr(buf,"SOCO")||!strstr(buf,"CORRE")) ok=0;
      F[0].energy=30; dicaBotaoLuta(0,buf,sizeof buf);
      if(!strstr(buf,"ESPECIAL (30)")) ok=0;
      F[0].energy=50; F[0].maxT=0; dicaBotaoLuta(0,buf,sizeof buf);
      if(!strstr(buf,"MODO MAX")) ok=0;
      F[0].energy=70; dicaBotaoLuta(0,buf,sizeof buf);
      if(!strstr(buf,"SUPER: BAIXO FRENTE")) ok=0;
      fase=FASE_LUTA; desenhaHUD(); /* chip desenha sem cair */
      memset(part,0,sizeof part); rngAntes=rngState;
      fxPoeiraImpactoPesado(430,1,1);
      if(contaFX(FX_POEIRA)<6||rngState!=rngAntes) ok=0;
      memset(part,0,sizeof part);
      fxParticula(FX_SPEED,400,370,-5.5f,0,8,30,2,0,0,1);
      if(contaFX(FX_SPEED)!=1||rngState!=rngAntes) ok=0;
      memset(part,0,sizeof part);
    }""")
p.write_text(s)
print('v248b ok')
# (conferencia visual da captura real: faixa escura atras dos
# creditos do titulo + piscada ligada 70% do ciclo -- aplicado
# direto no main.c apos ver a captura; ver git-less diff no
# relatorio. Ancora: "TOQUE OU APERTE START" em desenhaIntro.)
