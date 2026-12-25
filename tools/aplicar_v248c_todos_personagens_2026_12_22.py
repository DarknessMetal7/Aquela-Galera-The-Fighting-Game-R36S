#!/usr/bin/env python3
# 2.48.0 (parte 3): locomocao suave pra TODOS os personagens
# (Guigo quer logo todos; foco Darkness+Batuta+Sombra segue como
# trava de selecao, mas a animacao fluida ja vale pro elenco
# inteiro quando o DLC abrir -- e pra Sombra em qualquer estilo).
from pathlib import Path
p = Path(__file__).resolve().parent.parent / 'src/main.c'
s = p.read_text()
def troca(velho, novo, n=1):
    global s
    assert s.count(velho) == n, (s.count(velho), velho[:80])
    s = s.replace(velho, novo)

troca("""/* 2.48.0 LOCOMOCAO SUAVE da dupla do video (Darkness ch0,
   Batuta ch1; a Sombra herda por copiar o estilo): a pose segue""",
"""/* 2.48.0 LOCOMOCAO SUAVE de TODOS os personagens (clips
   proprios dos 6 da turma; os 5 novos usam a transformacao do
   clip do Darkness sobre a pose generica deles; a Sombra herda
   por copiar o estilo): a pose segue""")
troca("""  const QuadroClip*clip; int n,i,j; float u,t;
  if(f->ch!=0&&f->ch!=1) return 0;""",
"""  const QuadroClip*clip; int n,i,j; float u,t;
  static const QuadroClip*ANDAR[6]={CLIP_ANDAR_DARK,
    CLIP_ANDAR_BATUTA,CLIP_ANDAR_NUSCAS,CLIP_ANDAR_PIU,
    CLIP_ANDAR_MUSHI,CLIP_ANDAR_ALEX};
  static const QuadroClip*CORRER[6]={CLIP_CORRER_DARK,
    CLIP_CORRER_BATUTA,CLIP_CORRER_NUSCAS,CLIP_CORRER_PIU,
    CLIP_CORRER_MUSHI,CLIP_CORRER_ALEX};
  static const QuadroClip*PULO[6]={CLIP_PULO_DARK,
    CLIP_PULO_BATUTA,CLIP_PULO_NUSCAS,CLIP_PULO_PIU,
    CLIP_PULO_MUSHI,CLIP_PULO_ALEX};
  int ci=(f->ch>=0&&f->ch<6)?f->ch:0; /* novos: transformacao
     do Darkness sobre a pose generica (pose nao sai daqui) */""")
troca("    clip=f->ch?CLIP_PULO_BATUTA:CLIP_PULO_DARK; n=33;",
      "    clip=PULO[ci]; n=33;")
troca("""    clip=f->ch?(f->running?CLIP_CORRER_BATUTA:CLIP_ANDAR_BATUTA)
              :(f->running?CLIP_CORRER_DARK:CLIP_ANDAR_DARK);""",
"""    clip=f->running?CORRER[ci]:ANDAR[ci];""")
# helper de gate pro desenho + uso nos 2 pontos
troca("""static int guardaNaTela(Fighter*f); /* def. junto do freadaSaidaNaTela */""",
"""/* 2.48.0 locomocao de qualquer personagem na tela (gate do
   locoSuave no desenho principal e no fantasma) */
static int locoQualquerNaTela(Fighter*f){
  if(locoDarkNaTela(f)||locoBatutaNaTela(f)||
     locoNuscasNaTela(f)||locoAlexNaTela(f)||
     locoPiuNaTela(f)||locoMushiNaTela(f)) return 1;
  return f->ch>=6&&f->act==ACT_NONE&&!f->crouch&&
         (f->y<0||f->running||f->walkAnim>0);
}
static int guardaNaTela(Fighter*f); /* def. junto do freadaSaidaNaTela */""")
troca("""    if((locoDarkNaTela(f)||locoBatutaNaTela(f))&&
       locoSuave(f,&suave)) q=&suave; /* 2.48.0 sem salto */""",
"""    if(locoQualquerNaTela(f)&&
       locoSuave(f,&suave)) q=&suave; /* 2.48.0 sem salto */""")
troca("""          if((locoDarkNaTela(f)||locoBatutaNaTela(f))&&
             locoSuave(f,&suave)) q=&suave; /* 2.48.0 idem */""",
"""          if(locoQualquerNaTela(f)&&
             locoSuave(f,&suave)) q=&suave; /* 2.48.0 idem */""")
# teste: todos os 11 + narrador emocao 3/5/7
troca("""    F[1].shadow=0;
    /* intro: curtindo -> preocupada -> POW -> titulo */""",
"""    F[1].shadow=0;
    { int c2; /* 2.48.0 TODOS os personagens fluidos: andar,
         correr e pulo interpolam sem salto nos 11 (foco de
         selecao segue Darkness+Batuta+Sombra; a animacao ja
         esta pronta pro elenco inteiro) */
      for(c2=0;c2<NCHAR;c2++){
        F[0].ch=c2; F[0].act=ACT_NONE; F[0].y=0; F[0].vy=0;
        F[0].running=1; F[0].walkAnim=1; F[0].animFase=0.31f;
        if(!locoSuave(&F[0],&suave)) ok=0;
        F[0].running=0; F[0].animFase=0.73f;
        if(!locoSuave(&F[0],&suave)) ok=0;
        F[0].y=-80; F[0].vy=3.0f; F[0].walkAnim=0;
        if(!locoSuave(&F[0],&suave)) ok=0;
        if(passadaPx(c2,0)<=0||passadaPx(c2,1)<=passadaPx(c2,0))
          ok=0;
      }
      F[0].ch=0; F[0].y=0; F[0].vy=0;
      /* narrador emocao: 3 entediado, 5 video, 7+ empolgado */
      if(comboNarradorNivel(3)!=1||comboNarradorNivel(4)!=1||
         comboNarradorNivel(5)!=2||comboNarradorNivel(6)!=2||
         comboNarradorNivel(7)!=3||comboNarradorNivel(12)!=3)
        ok=0;
    }
    /* intro: curtindo -> preocupada -> POW -> titulo */""")
troca('''           "interpolacao sem salto andar/correr/pulo, Sombra "''',
'''           "interpolacao sem salto andar/correr/pulo todos 11, "
           "narrador 3/5/7, Sombra "''')
p.write_text(s)
print('v248c ok')
