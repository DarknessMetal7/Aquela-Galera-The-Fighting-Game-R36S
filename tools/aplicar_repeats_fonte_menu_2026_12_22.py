#!/usr/bin/env python3
"""Aquela Galera - The Fighting Game / R36S v2.44.0 (mesma
leva local ainda nao subida, 2026-12-22):
1. Ultimo repeat de clip: CLIP_SOCO_MUSHI tinha SOC025 duas
   vezes seguidas; o segundo vira POSE_SOCO25_B (variante que
   ja existe pra todos, cache/NPOSE intactos). Repeats 1 -> 0.
2. Fonte vetorial desenha o acento de verdade (agudo, grave,
   circunflexo, til, trema e cedilha) acima/abaixo da letra
   base, em vez de so aproximar pela letra sem acento. Mesma
   grade/largura: nenhum layout muda, so o sinal aparece.
3. Rotulos do menu principal iguais as versoes irmas
   (Mobile/3DS): SOBREVIVENCIA->SOBREVIVÊNCIA,
   PLACAR->PONTUAÇÕES, OPCOES->OPÇÕES, CREDITOS->CRÉDITOS.
   Fluxo/indices do menu intactos (VS desdobrado segue como
   esta; unificar o fluxo e decisao de tela a parte)."""
import os

SRC = os.path.expanduser(
    '~/workspace/r36s-ports/aquela-galera/src/main.c')


def main():
    src = open(SRC, encoding='utf-8').read()
    assert 'desenhaAcento' not in src, 'ja aplicado'

    # 1. repeat do Mushi (so dentro do CLIP_SOCO_MUSHI)
    velho = """{POSE_SOC025 ,  -2.224f,0.996f,1.007f,   2.95f,0.140f,  2.95f},
{POSE_SOC025 ,  -1.242f,0.997f,1.004f,   2.10f,0.128f,  2.40f},"""
    novo = """{POSE_SOC025 ,  -2.224f,0.996f,1.007f,   2.95f,0.140f,  2.95f},
{POSE_SOCO25_B,  -1.242f,0.997f,1.004f,   2.10f,0.128f,  2.40f},"""
    assert src.count(velho) == 1
    src = src.replace(velho, novo, 1)

    # 2. acento desenhado na fonte vetorial
    ancora = 'static int textoLarg(const char*t,int s){'
    assert src.count(ancora) == 1
    func = """/* 2026-12-22 paridade de fonte: o acento e desenhado de
   verdade (antes a letra acentuada virava so a base, sem
   sinal: OPCOES/CREDITOS na tela). n = 2o byte UTF-8 faixa
   C3. Mesma grade 4x6 e mesma largura: layout intacto. */
static void desenhaAcento(unsigned char n,int x,int y,int s){
  int t=s>1?s-1:1,cx=x+2*s,topo=y-2*s;
  if(n==0x87||n==0xA7){ /* cedilha: gancho embaixo */
    linha(cx-s,y+6*s,cx,y+7*s,t);
    linha(cx,y+7*s,cx-s,y+8*s,t); return; }
  if(n==0x83||n==0x95||n==0x91||n==0xA3||n==0xB5||n==0xB1){
    /* til: onda curta acima */
    linha(cx-2*s,topo+s,cx-s,topo,t);
    linha(cx-s,topo,cx,topo+s,t);
    linha(cx,topo+s,cx+s,topo,t);
    linha(cx+s,topo,cx+2*s,topo+s,t); return; }
  if(n==0x82||n==0x8A||n==0x8E||n==0x94||n==0x9B||
     n==0xA2||n==0xAA||n==0xAE||n==0xB4||n==0xBB){
    /* circunflexo */
    linha(cx-2*s,topo+s,cx,topo-s/2,t);
    linha(cx,topo-s/2,cx+2*s,topo+s,t); return; }
  if(n==0x81||n==0x89||n==0x8D||n==0x93||n==0x9A||n==0x9D||
     n==0xA1||n==0xA9||n==0xAD||n==0xB3||n==0xBA||n==0xBD){
    /* agudo: sobe pra direita */
    linha(cx-s,topo+s,cx+s,topo-s,t); return; }
  if(n==0x80||n==0x88||n==0x8C||n==0x92||n==0x99||
     n==0xA0||n==0xA8||n==0xAC||n==0xB2||n==0xB9){
    /* grave: desce pra direita */
    linha(cx-s,topo-s,cx+s,topo+s,t); return; }
  if(n==0x84||n==0x8B||n==0x8F||n==0x96||n==0x9C||
     n==0xA4||n==0xAB||n==0xAF||n==0xB6||n==0xBC){
    /* trema: dois pontos */
    ret(cx-2*s,topo,s+1,s+1); ret(cx+s,topo,s+1,s+1); }
}
"""
    src = src.replace(ancora, func + ancora, 1)

    velho = """    if((unsigned char)c>=0xC0){ /* acento UTF-8 vira letra base (aprox.) */
      c=letraBaseAcento((unsigned char)t[i+1]); /* 2.36.0 */
      i++;
    }"""
    novo = """    if((unsigned char)c>=0xC0){ /* acento UTF-8: base + sinal */
      desenhaAcento((unsigned char)t[i+1],x,y,s); /* 2026-12-22 */
      c=letraBaseAcento((unsigned char)t[i+1]); /* 2.36.0 */
      i++;
    }"""
    assert src.count(velho) == 1
    src = src.replace(velho, novo, 1)

    # 3. rotulos do menu iguais as irmas
    velho = """static const char* MENU_ITENS[11]={"ARCADE","VS CPU","VS 2 JOGADORES",
                                  "EQUIPE 3V3","TREINO","DESAFIOS",
                                  "SOBREVIVENCIA","PLACAR","REPLAYS",
                                  "OPCOES","CREDITOS"};"""
    novo = """static const char* MENU_ITENS[11]={"ARCADE","VS CPU","VS 2 JOGADORES",
                                  "EQUIPE 3V3","TREINO","DESAFIOS",
                                  "SOBREVIVÊNCIA","PONTUAÇÕES","REPLAYS",
                                  "OPÇÕES","CRÉDITOS"};
                                  /* 2026-12-22 rotulos = Mobile/3DS */"""
    assert src.count(velho) == 1
    src = src.replace(velho, novo, 1)

    open(SRC, 'w', encoding='utf-8').write(src)
    print('r36s: repeat mushi, acento desenhado, menu rotulos ok')


if __name__ == '__main__':
    main()
