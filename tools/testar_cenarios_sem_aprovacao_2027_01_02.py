#!/usr/bin/env python3
"""Nuscas/Alex/Piu/PV sem cenario proprio aprovado (2027-01-02):
mapa aprovado igual nas 3 versoes, os 4 fora do mapa (fallback
existente, nada inventado) e giro do Arcade aleatorio em paridade."""
import pathlib, re, sys
W = pathlib.Path.home() / "workspace"
mob = (W/"jogo-luta-3ds/mobile/app/src/main/java/br/com/darknessmetal7/guigofighters/MainActivity.kt").read_text()
ds  = (W/"jogo-luta-3ds/3ds/source/main.c").read_text()
r36 = (W/"r36s-ports/aquela-galera/src/main.c").read_text()
falhas=[]
def chk(cond,msg):
    print(("OK  " if cond else "FALHA ")+msg)
    if not cond: falhas.append(msg)
# mapa por adversario (IDs de cada versao; nomes conferidos no roster)
chk("0 -> return 2; 1 -> return 6; 4 -> return 1" in mob and "7 -> return 5; 9 -> return 4; 10 -> return 7" in mob,
    "mobile: Darkness=Usina Batuta=Garage Mushi=manha Jao=Amarelinho Rafael=tarde Gil=noite")
chk(all(s in ds for s in ["lut[1].quem==0)return 1","lut[1].quem==1)return 6","lut[1].quem==4)return 3",
    "lut[1].quem==7)return 5","lut[1].quem==9)return 4","lut[1].quem==10)return 7"]),
    "3ds: mesmo mapa semantico")
chk(all(s in r36 for s in ["op==0){cenarioAtual=CEN_USINA","op==1){cenarioAtual=CEN_GARAGE",
    "op==4){cenarioAtual=CEN_PRATICA","op==6){cenarioAtual=CEN_AMARELINHO",
    "op==8){cenarioAtual=CEN_PRACA","op==9){cenarioAtual=CEN_PRACA_NOITE"]),
    "r36s: mesmo mapa semantico (roster sem Sombra: Jao=6 Rafael=8 Gil=9)")
# os 4 sem palco: nenhum branch proprio nas 3 (Nuscas2 Piu3 Alex5 PV11/11/10)
for nome,txt,pats in [("mobile",mob,[r"\b2 -> return",r"\b3 -> return",r"\b5 -> return",r"\b11 -> return"]),
                      ("3ds",ds,[r"quem==2\)return",r"quem==3\)return",r"quem==5\)return",r"quem==11\)return"]),
                      ("r36s",r36,[r"op==2\)\{cenarioAtual",r"op==3\)\{cenarioAtual",r"op==5\)\{cenarioAtual",r"op==10\)\{cenarioAtual"])]:
    chk(not any(re.search(p,txt) for p in pats), f"{nome}: Nuscas/Alex/Piu/PV sem palco inventado (fallback)")
    chk("SEM cenario proprio aprovado" in txt, f"{nome}: fallback documentado no codigo")
# padrao = Usina nas 3 (fallback do dia a dia)
chk("private var cenarioOpcao = 2" in mob, "mobile padrao Usina (opcao 2)")
chk("optCenario=1" in ds, "3ds padrao Usina (opcao 1)")
chk("static int cenarioOpcao=1" in r36, "r36s padrao Usina (opcao 1)")
# giro Arcade aleatorio: mesma sequencia semantica Usina/tarde/manha/Amar/Gar/noite por doFim%6
chk("listOf(2, 4, 1, 5, 6, 7)[((doFim % 6) + 6) % 6]" in mob, "mobile giro arcade")
chk("giroArcade[6]={1,4,3,5,6,7}" in ds, "3ds giro arcade")
chk("G[6]={CEN_USINA,CEN_PRACA,CEN_PRATICA," in r36, "r36s giro arcade alinhado (era tarde/manha/Usina)")
print("RESULTADO:", "FALHOU "+str(falhas) if falhas else "TODOS OK")
sys.exit(1 if falhas else 0)
