# -*- coding: utf-8 -*-
"""Jhonatan (ID 7) fora da folha ativa ate foto melhor
(2.118.0, revalidado na 2.122.0 poses largas sem encolher).

Confere no fonte: versao, folha ativa de 11 (10 + Sombra), selecao/
sorteio/CPU/arcade/sobrevivencia/attract/copia da Sombra sem o 7,
cards/desafios /11 e /55 com bits preservados, ID/dados/save intactos.
Simula a escada do Arcade e o ciclo do cursor a partir das constantes.
"""
import io, os, re, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = io.open(os.path.join(RAIZ, "src/main.c"), encoding="utf-8").read()
readme = io.open(os.path.join(RAIZ, "README.md"), encoding="utf-8").read()
ok = True

def conf(cond, msg):
    global ok
    if not cond:
        ok = False
        print("FALHA:", msg)

conf('#define VERSAO "2.122.0"' in s, "versao 2.122.0")
conf('"2.117.0"' not in s, "nenhum assert de versao antiga")
conf("(v2.122.0)" in readme and "JHONATAN FORA DA FOLHA" in readme
     and "PARIDADE VISUAL COM O MOBILE 0.234.0" in readme,
     "README 2.122.0 poses largas + Jhonatan fora")

# folha ativa
m = re.search(r"ATIVOS\[N_ATIVOS\]=\{([\d,]+)\}", s)
ativos = [int(x) for x in m.group(1).split(",")] if m else []
conf(ativos == [0, 1, 2, 3, 4, 5, 6, 8, 9, 10], "ATIVOS sem o 7: %r" % ativos)
m = re.search(r"CARD_ORDEM\[11\]=\{([\d,]+)\}", s)
cards = [int(x) for x in m.group(1).split(",")] if m else []
conf(cards == ativos + [11], "CARD_ORDEM 11 com Sombra, sem o 7")
conf("#define NCHAR 11" in s and "#define CH_JHONATAN 7" in s,
     "NCHAR/ID preservados")
conf('"jonathan-coutinho"' in s and '"JHONATAN BEAT BOX"' in s,
     "dados do Jhonatan preservados pra voltar")

# caminhos de entrada sem o 7
for trecho, msg in [
    ("while(selChar[c]==CH_JHONATAN)", "cursor pula o 7"),
    ("selChar[0]=sanearCh(selChar[0])", "selecao saneia"),
    ("if(ehAtivo(i)&&!(mascaraExclui&(1<<i))) livres++",
     "aleatorio so ativos"),
    ("if(ehAtivo(i)&&i!=selChar[0]) arcadeOrdem[j++]=i",
     "escada 1v1 sem o 7"),
    ("int noTime=!ehAtivo(i)", "pool arcade em time sem o 7"),
    ("do{ ch=sorteiaAtivo(); }", "sobrevivencia so ativos"),
    ("do{ novo=sorteiaAtivo(); }while(novo==f->ch)",
     "troca automatica da Sombra sem o 7"),
    ("novo=proximoAtivo(f->ch)", "alternancia da Sombra sem o 7"),
    ("int ia=rnd(N_ATIVOS)", "attract so ativos"),
    ("s->arcadeTotal==10", "replay aceita total novo de 10"),
    ("F[p2].ch=sanearCh(F[p2].ch)", "replay antigo saneia o 7"),
]:
    conf(trecho in s, msg)
conf("rnd(NCHAR)" not in s.split("testeHeadless")[0],
     "nenhum sorteio cru em NCHAR fora do teste")

# cards/desafios: contagem nova, formato do save intacto
conf('"%d/11 FICHAS LIBERADAS"' in s, "fichas /11")
conf('"FICHAS/CARDS (%d/11) >"' in s, "opcoes fichas /11")
conf("DESAFIOS %d/55" in s and '"55 sequências"' in s, "desafios 55")
conf("if(i!=CH_JHONATAN&&cardsLiberados[i]) n++" in s,
     "cardsConta ignora o bit do 7")
conf("if(n!=12) return 0" in s, "formato dos cards segue 12 chars")
conf("desafioFeitos[12][5]" in s, "bits de desafios seguem 12x5")

# simulacao: escada 1v1 (amigos ativos != jogador, Darkness
# penultimo, Sombra chefao) e ciclo do cursor da selecao
for jogador in ativos:
    ordem = [i for i in ativos if i != 0 and i != jogador] + [0]
    total = len(ordem) + 1
    conf(7 not in ordem, "escada sem Jhonatan p/ jogador %d" % jogador)
    conf(total == (11 if jogador == 0 else 10),
         "total %d p/ jogador %d" % (total, jogador))
    conf(ordem[-1] == 0, "Darkness penultimo p/ jogador %d" % jogador)
ciclo, cur = [], 0
for _ in range(11):
    ciclo.append(cur)
    cur = (cur + 1) % 12  # NCHAR+1 celulas com aleatorio
    while cur == 7:
        cur = (cur + 1) % 12
conf(ciclo == ativos + [11], "ciclo do cursor: %r" % ciclo)

print("OK: folha ativa 11 sem Jhonatan (selecao/CPU/arcade/Sombra/"
      "cards), ID 7 e save preservados" if ok else "FALHOU")
sys.exit(0 if ok else 1)
