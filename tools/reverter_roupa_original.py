#!/usr/bin/env python3
"""v1.7.2: reverte Alex, Nuscas e Mushi ao visual DE ANTES das
repinturas de roupa recentes (v1.7.1, tools/skin_unica.py):

- Alex SEM mafioso/paleto Poderoso Chefao/chapeu fedora: volta a
  bandana azul e a roupa escura de antes, boca original nitida e
  pescoco conferidos no idle (sem borrao, sem overlay).
- Nuscas SEM casaco/touca: volta a camiseta verde de antes.
- Mushi SEM tatuador/avental/luva: volta a camiseta vermelha.

Fonte: sprites originais skin1 do backup do Mobile
(~/workspace/jogo-luta-3ds/mobile/tools/sprites-antes-roupa-unica.zip;
Nuscas/Mushi sao byte a byte iguais aos do backup local
tools/sprites-antes-skin-unica.zip). Darkness principal (maos em
garra), Batuta (Punho Sismico) e Piu azul detalhado NAO sao
tocados. Nenhuma roupa nova e reaplicada e a ferramenta de
expressoes NAO roda: o rosto e o do sprite original.

A proporcao do Darkness nao mora no sprite: e do motor
(larguraPose/DARK_W/H em src/main.c - idle 216x98 na luta e
168x76 na selecao, larguras igualadas por pose), entao restaurar
o canvas original de cada pose ja reaplica a proporcao. As
dimensoes de cada pose sao conferidas contra o sprite atual
antes de escrever; se algo nao bater, nada e escrito.

Backup do estado repintado (so na 1a rodada, nunca sobrescreve):
tools/sprites-antes-reversao-v172.zip (90 sprites).
"""
import io
import os
import sys
import zipfile

from PIL import Image

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SPRITES = os.path.join(BASE, "gamedata", "sprites")
BACKUP = os.path.join(BASE, "tools", "sprites-antes-reversao-v172.zip")
FONTE = os.path.expanduser(
    "~/workspace/jogo-luta-3ds/mobile/tools/"
    "sprites-antes-roupa-unica.zip")
REVERTIDOS = ["alex", "nuscas", "mushi"]
POSES = ["idle", "idle2", "idle3", "andar", "andar2", "andar3",
         "correr", "correr2", "correr3", "pular", "pular2", "soco",
         "soco2", "chute", "chute2", "especial", "especial2",
         "hit", "hit2", "bloquear", "bloquear2", "agachar",
         "agachar2", "cair", "cair2", "levantar", "taunt",
         "taunt2", "vitoria", "vitoria2"]


def main():
    if not os.path.exists(FONTE):
        print("fonte nao encontrada:", FONTE)
        return 1
    # valida tudo antes de escrever qualquer coisa
    novos = {}
    with zipfile.ZipFile(FONTE) as z:
        nomes = set(z.namelist())
        for ch in REVERTIDOS:
            for pose in POSES:
                nome = "sprites/%s/skin1/%s.png" % (ch, pose)
                if nome not in nomes:
                    print("falta na fonte:", nome)
                    return 1
                dados = z.read(nome)
                im = Image.open(io.BytesIO(dados))
                atual = os.path.join(SPRITES, ch, "skin1",
                                     pose + ".png")
                if im.size != Image.open(atual).size:
                    print("dimensao diferente:", nome, im.size,
                          Image.open(atual).size)
                    return 1
                novos[(ch, pose)] = dados
    if len(novos) != 90:
        print("esperava 90 sprites, achei", len(novos))
        return 1
    # backup do estado repintado, so na primeira rodada
    if not os.path.exists(BACKUP):
        with zipfile.ZipFile(BACKUP, "w",
                             zipfile.ZIP_DEFLATED) as z:
            for ch in REVERTIDOS:
                for pose in POSES:
                    z.write(os.path.join(SPRITES, ch, "skin1",
                                         pose + ".png"),
                            "sprites/%s/skin1/%s.png" % (ch, pose))
        print("backup do estado repintado:", BACKUP)
    for (ch, pose), dados in sorted(novos.items()):
        destino = os.path.join(SPRITES, ch, "skin1", pose + ".png")
        with open(destino, "wb") as f:
            f.write(dados)
    print("revertidos 90 sprites (alex/nuscas/mushi, skin1); "
          "darkness/batuta/piu intocados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
