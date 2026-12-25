#!/usr/bin/env python3
# v2.88.0 (2026-12-24, local, sem subir, nao declara pronto):
# locomoção + golpes dedicados dos 5 novos no R36S, mesma
# tabela de estilo do 3DS 0.190.0 (12 fases interpoladas =
# triplo de quadros sobre as poses existentes). So desenho:
# dx/dy/rot por cima do clip do personagem-base; pose, ticks,
# frame data, hurtbox/hitbox/pushbox, dano e replay intactos,
# nenhum PNG novo, Jhonatan sem foto/rosto inventado.
# Derivado declarado: nao e desenho a mao nem igual ao video.
import pathlib, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIN = ROOT / 'src/main.c'
README = ROOT / 'README.md'
MARCA = 'NOVOS_LOCO_GOLPES_2026_12_24'

TABELA = """static const float ESTILO_LOCO_GOLPE_NOVOS[5][12][3]={
 /* Jao seco: paradas secas, quase sem balanco */
 {{0,0,1},{0,0,1},{0,-1,0},{0,0,-1},{0,0,-1},{0,0,0},
  {0,0,1},{0,0,1},{0,-1,0},{0,0,-1},{0,0,0},{0,0,0}},
 /* Jhonatan beat: pulso no tempo, dy marca o beat */
 {{0,-2,2},{1,0,0},{0,-1,-2},{-1,0,0},{0,-2,2},{1,0,0},
  {0,-1,-2},{-1,0,0},{0,-2,2},{1,0,0},{0,-1,-1},{0,0,0}},
 /* Rafael bebado (Chin): cambaleia largo, corpo baixo */
 {{0,1,0},{1.5f,2,2},{2.6f,2,3.5f},{3,1,4},{2.6f,2,3.5f},
  {1.5f,2,2},{0,1,0},{-1.5f,2,-2},{-2.6f,2,-3.5f},
  {-3,1,-4},{-2.6f,2,-3.5f},{-1.5f,1,-2}},
 /* Gil ritmo: groove com inclinacao em contra-tempo */
 {{0,0,0},{1,-1,-1.5f},{1.7f,-2,-2.6f},{2,-1,-3},
  {1.7f,0,-2.6f},{1,-1,-1.5f},{0,-2,0},{-1,-1,1.5f},
  {-1.7f,0,2.6f},{-2,-1,3},{-1.7f,-2,2.6f},{-1,-1,1.5f}},
 /* PV Joe: quique rapido, tronco pra frente */
 {{2,-3,3},{2,-1,1},{1,0,-2},{0,-2,-3},{1,-3,-1},{2,-1,2},
  {2,-3,3},{1,-1,1},{0,0,-2},{1,-2,-3},{2,-3,-1},{1,-1,1}}};"""

HELPER = """/* NOVOS_LOCO_GOLPES_2026_12_24 (v2.88.0, local, sem subir):
   locomoção (andar/correr/pular/pouso/dash-tras/freio/
   virar/agachar) e golpes (soco/chute/especial/super) dos
   5 novos ganham a coreografia do estilo sobre as poses
   existentes do clip do personagem-base: Jao seco,
   Jhonatan pulso de beat, Rafael bebado cambaleando
   (Chin), Gil groove em contra-tempo, PV quique estilo
   Joe. Mesma tabela do 3DS 0.190.0, 12 fases interpoladas
   (triplo de quadros sem repetir pose). So dx/dy/rot do
   desenho: pose/ticks/frame data/hurtbox/hitbox/pushbox/
   dano/replay (snapshot 3380) intactos, nenhum PNG novo,
   Jhonatan sem foto/rosto inventado. Pe de apoio nao
   desliza (dx=0 em andar/correr no chao), quadro ativo do
   golpe seco (dx=dy=0, rot pela metade: membro alinhado a
   hitbox), virar so dy, pouso so assenta pra baixo.
   Taunt/vitoria/tonto ja tinham tabelas dedicadas
   (v2.86.0) e nao sao tocados. Derivado declarado. */
""" + TABELA + """
static const QuadroClip* estiloNovosQuadro(Fighter*f,
 const QuadroClip*q,QuadroClip*out){
 float fase,t,ox,oy,oi; int k,k2,ciclo=0,golpe=0;
 if(!q||f->ch<6||f->ch>10) return q;
 if(f->act==ACT_PUNCH||f->act==ACT_KICK||
    f->act==ACT_SPECIAL||f->act==ACT_GARRA||
    f->act==ACT_SUPER){
  Golpe g=golpeLutador(f); int tot=g.total>1?g.total:2;
  golpe=1; fase=f->actT*11.0f/(tot-1);
 } else if(f->act==ACT_DASHBACK){
  fase=f->actT*11.0f/(DASH_TRAS_FRAMES-1);
 } else if(f->act!=ACT_NONE) return q;
 else if(f->y<0){
  fase=(12.0f-f->vy)/24.0f;
  if(fase<0)fase=0;
  if(fase>1)fase=1;
  fase*=11.0f;
 } else if(f->running||f->walkAnim>0){
  float fr=f->animFase-(float)floor((double)f->animFase);
  ciclo=1; fase=fr*12.0f;
 } else if(f->pousoT<POUSO_FRAMES){
  fase=f->pousoT*11.0f/(POUSO_FRAMES-1);
 } else if(f->freioT<FREIO_FRAMES){
  fase=f->freioT*11.0f/(FREIO_FRAMES-1);
 } else if(f->viraT<VIRAR_FRAMES){
  fase=f->viraT*11.0f/(VIRAR_FRAMES-1);
 } else if(f->crouch){
  fase=(cenaFrame%24)*11.0f/23.0f;
 } else return q;
 if(fase<0)fase=0; if(fase>11.999f)fase=11.999f;
 k=(int)fase; if(k>11)k=11; t=fase-k;
 if(t<0)t=0; if(t>1)t=1;
 k2=ciclo?(k+1)%12:(k<11?k+1:11);
 ox=ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k][0]+
  (ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k2][0]-
   ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k][0])*t;
 oy=ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k][1]+
  (ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k2][1]-
   ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k][1])*t;
 oi=ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k][2]+
  (ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k2][2]-
   ESTILO_LOCO_GOLPE_NOVOS[f->ch-6][k][2])*t;
 if(golpe){ Golpe g=golpeLutador(f);
  if(f->actT>=g.startup&&f->actT<g.startup+g.active){
   ox=0; oy=0; oi*=0.5f; } } /* ativo seco, caixa intacta */
 else if(f->y==0&&(f->running||f->walkAnim>0))
  ox=0; /* pe de apoio pregado */
 else if(f->y==0&&f->pousoT<POUSO_FRAMES){
  ox*=0.5f; oi*=0.5f; oy=oy>0?oy*0.5f:0; }
 else if(f->y==0&&f->viraT<VIRAR_FRAMES){
  ox=0; oi=0; oy*=0.5f; }
 *out=*q; out->dx+=ox; out->dy+=oy; out->rot+=oi;
 return out; }
"""

TESTE = """  /* v2.88.0 locomoção/golpes dedicados dos 5 novos:
     overlay de estilo sobre o clip do base, ativo seco,
     pe de apoio pregado, principais intactos */
  { int ok=1,i; QuadroClip base,out; const QuadroClip*q;
    base.pose=POSE_IDLE; base.dy=0; base.escX=1; base.escY=1;
    base.rot=0; base.ghost=0; base.dx=0;
    for(i=6;i<=10;i++){ /* golpe: startup tem estilo */
      F[0].ch=i; F[0].shadow=0; F[0].act=ACT_PUNCH;
      F[0].actT=0; F[0].crouchAtk=0; F[0].y=0;
      q=estiloNovosQuadro(&F[0],&base,&out);
      if(q!=&out||out.pose!=POSE_IDLE) ok=0;
      /* ativo: dx=dy=0, so rot pela metade */
      { Golpe g=golpeLutador(&F[0]);
        F[0].actT=g.startup;
        q=estiloNovosQuadro(&F[0],&base,&out);
        if(q!=&out||out.dx!=0||out.dy!=0) ok=0; }
      /* locomoção no chao: dx=0 (pe pregado), dy/rot estilo */
      F[0].act=ACT_NONE; F[0].running=1; F[0].walkAnim=1;
      F[0].animFase=0.25f; F[0].pousoT=99; F[0].freioT=99;
      F[0].viraT=99; F[0].crouch=0;
      q=estiloNovosQuadro(&F[0],&base,&out);
      if(q!=&out||out.dx!=0) ok=0;
      F[0].running=0; F[0].walkAnim=0;
    }
    /* Rafael cambaleia mais que o Jao; PV quica mais alto */
    if(!(ESTILO_LOCO_GOLPE_NOVOS[2][3][2]>
         ESTILO_LOCO_GOLPE_NOVOS[0][3][2]+2)) ok=0;
    if(!(ESTILO_LOCO_GOLPE_NOVOS[4][0][1]<
         ESTILO_LOCO_GOLPE_NOVOS[1][0][1])) ok=0;
    /* principal e reacao dedicada nao sao tocados */
    F[0].ch=0; F[0].act=ACT_PUNCH; F[0].actT=0;
    if(estiloNovosQuadro(&F[0],&base,&out)!=&base) ok=0;
    F[0].ch=8; F[0].act=ACT_TAUNT; F[0].actT=0;
    if(estiloNovosQuadro(&F[0],&base,&out)!=&base) ok=0;
    F[0].act=ACT_NONE; F[0].y=0;
    if(strcmp(VERSAO,"2.88.0")) ok=0;
    printf("novos loco/golpes v2.88.0: 5 estilos, ativo "
           "seco, pe pregado, snapshot 3380, ok %d\\n",ok);
    if(!ok){ printf("FALHA: v2.88.0 novos loco/golpes\\n");
      erros++; }
  }
"""

def backup(path, nome):
    destino = ROOT / 'tools' / nome
    if not destino.exists():
        shutil.copyfile(path, destino)
        print('backup', destino.name)

def troca(s, velho, novo, nome):
    if novo in s:
        return s
    if s.count(velho) != 1:
        sys.exit(f'FALHA {nome}: ocorrencias={s.count(velho)} de {velho[:70]!r}')
    return s.replace(velho, novo)

backup(MAIN, 'main-antes-v288-novos-loco-golpes-2026-12-24.c.bak')
backup(README, 'README-antes-v288-novos-loco-golpes-2026-12-24.md')
s = MAIN.read_text(encoding='utf-8')
orig = s
# versao + asserts do headless (so strings de versao)
if MARCA in s:
    pass  # ja aplicado; outra frente pode ter bumpado depois
elif '"2.87.0"' in s:
    s = s.replace('"2.87.0"', '"2.88.0"')
elif '"2.88.0"' not in s:
    sys.exit('FALHA versao: nem 2.87.0 nem 2.88.0')
# cabecalho
cab = """/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)
   v2.88.0 NOVOS_LOCO_GOLPES_2026_12_24 (local, sem subir,
   nao declara pronto): locomoção e golpes dos 5 novos com
   coreografia de estilo (mesma tabela do 3DS 0.190.0, 12
   fases interpoladas sobre poses existentes, triplo de
   quadros). So desenho: pose/ticks/frame data/caixas/
   dano/replay intactos, nenhum PNG novo, Jhonatan sem
   rosto inventado. Derivado declarado.
"""
if MARCA not in s[:2000]:
    s = troca(s, '/* Aquela Galera - The Fighting Game - port R36S/R36H (PortMaster/ArkOS)\n',
              cab, 'cabecalho')
# helper depois do tauntNaTela (quadroReacaoNovos acima)
s = troca(s, """static int tauntNaTela(Fighter*f){
  return f->act==ACT_TAUNT; }""",
          """static int tauntNaTela(Fighter*f){
  return f->act==ACT_TAUNT; }
""" + HELPER, 'helper')
# overlay nos dois sitios de desenho (principal + fantasma)
s = troca(s, """    QuadroClip suave;
    if(locoQualquerNaTela(f)&&
       locoSuave(f,&suave)) q=&suave; /* 2.48.0 sem salto */""",
          """    QuadroClip suave;
    if(locoQualquerNaTela(f)&&
       locoSuave(f,&suave)) q=&suave; /* 2.48.0 sem salto */
    QuadroClip estiloNovo; /* v2.88.0 estilo dos novos */
    q=estiloNovosQuadro(f,q,&estiloNovo);""", 'desenho principal')
s = troca(s, """          QuadroClip suave;
          if(locoQualquerNaTela(f)&&
             locoSuave(f,&suave)) q=&suave; /* 2.48.0 idem */""",
          """          QuadroClip suave;
          if(locoQualquerNaTela(f)&&
             locoSuave(f,&suave)) q=&suave; /* 2.48.0 idem */
          QuadroClip estiloNovo; /* v2.88.0 idem */
          q=estiloNovosQuadro(f,q,&estiloNovo);""", 'desenho fantasma')
# bloco de teste headless antes do veredito final
if 'novos loco/golpes v2.88.0' not in s:
    s = troca(s, '  printf(erros?"TESTE HEADLESS:',
              TESTE + '  printf(erros?"TESTE HEADLESS:', 'teste headless')
if s.count('estiloNovosQuadro(f,q,&estiloNovo)') != 2:
    sys.exit('FALHA: chamadas do overlay != 2')
if s != orig:
    MAIN.write_text(s, encoding='utf-8')
    print('editado', MAIN.name)
else:
    print('sem mudanca', MAIN.name)

r = README.read_text(encoding='utf-8')
orig_r = r
r = r.replace('(v2.87.0)', '(v2.88.0)', 1)
if 'v2.88.0 LOCAL (5 NOVOS: LOCOMOÇÃO E GOLPES DEDICADOS' not in r:
    entrada = (
        '> **v2.88.0 LOCAL (5 NOVOS: LOCOMOÇÃO E GOLPES DEDICADOS, '
        '2026-12-24, sem subir, não declara pronto):** andar/correr/pular/'
        'pouso/dash-trás/freio/virar/agachar e soco/chute/especial/super '
        'dos 5 novos ganham a coreografia do estilo sobre as poses '
        'existentes do clip do personagem-base — Jão seco, Jhonatan pulso '
        'de beat, Rafael bêbado cambaleando (Chin), Gil groove em '
        'contra-tempo, PV quique estilo Joe — mesma tabela de 12 fases '
        'interpoladas do 3DS 0.190.0 (triplo de quadros sem repetir pose). '
        'Só dx/dy/rot do desenho (principal e fantasma): pé de apoio '
        'pregado (dx=0 em andar/correr no chão), quadro ativo seco '
        'alinhado à hitbox, pose/ticks/frame data/hurtbox/hitbox/pushbox/'
        'dano/replay intactos, nenhum PNG novo, Jhonatan sem foto/rosto '
        'inventado. Taunt/vitória/tonto já dedicados na v2.86.0, '
        'intocados. Derivado declarado, não é desenho à mão nem igual ao '
        'vídeo. Aplicar `tools/aplicar_novos_loco_golpes_2026_12_24.py`, '
        'teste `tools/testar_novos_loco_golpes_2026_12_24.py` + bloco no '
        '`make teste`, detalhe '
        '`docs/novos-loco-golpes-dedicados-2026-12-24.md`. Sem CI/aparelho '
        '— ainda não é a vez do Guigo testar.\n\n')
    linhas = r.split('\n', 2)
    r = linhas[0] + '\n\n' + entrada + linhas[2].lstrip('\n')
if r != orig_r:
    README.write_text(r, encoding='utf-8')
    print('editado', README.name)
else:
    print('sem mudanca', README.name)
