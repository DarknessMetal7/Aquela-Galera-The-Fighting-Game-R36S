#!/usr/bin/env python3
"""Teste focado da TONTURA 1.31.0 (espelho da formula do motor).

Espelha ganhoTontura/limiarTontura/decaimento/mash de src/main.c
sem compilar nada: golpes e combos pra tontar cada arquetipo,
contra-ataque, anti-loop +25, decaimento 150f/-1 a cada 3f e
mash humano/CPU com piso de 54f. A prova no motor de verdade e
o bloco "tontura 1.31.0" do --teste-headless (make teste).

Escala: aqui a vida e ~1000 e o dano 10x o da escala de vida
100 das outras versoes, entao o ganho e
clamp(round(danoFinal/10*1,35), 3, 20), igual ao dreno da
quebra de guarda; contra-ataque x1,5 com teto 24.
"""
import math

LIMIARES = {  # ordem do elenco + Assombrado
    "DARKNESS": 100, "BATUTA": 118, "NUSCAS": 100, "PIU": 85,
    "MUSHI": 105, "ALEX": 95,
    "ASSOMBRADO JOGAVEL": 105, "ASSOMBRADO CHEFAO": 135,
}
# dano final tipico (sem escala de combo/MAX) de cada ferramenta
GOLPES = {"soco": 46, "chute": 72, "especial": 95, "onda": 115,
          "garra1": 44, "garra2": 48, "garra3": 72, "empurrao CD": 90}


def ganho(dano_final, contra=False):
    g = math.floor(dano_final * 135 / 1000 + 0.5)
    g = max(3, min(20, g))
    if contra:
        g = min(24, math.floor(g * 15 / 10 + 0.5))
    return g


def golpes_pra_tontar(limiar, dano, contra=False):
    return math.ceil(limiar / ganho(dano, contra))


def combo(danos):
    """Escala de combo do motor: 100/90/80/68/56/45%."""
    escala = [100, 90, 80, 68, 56, 45]
    total = 0
    for i, dano in enumerate(danos):
        final = dano * escala[min(i, 5)] // 100
        total += ganho(max(1, final))
    return total


def decaimento(medidor, frames_sem_acerto):
    """150f sem acerto limpo parado; depois -1 a cada 3f."""
    relogio = 0
    for _ in range(frames_sem_acerto):
        if medidor <= 0:
            break
        relogio += 1
        if relogio > 150 and (relogio - 150) % 3 == 0:
            medidor -= 1
    return medidor


def mash(intervalo, total=132, piso=54):
    """Frames ate acordar apertando 1x a cada `intervalo` frames
    (intervalo=1: humano mashando; CPU usa a tabela do motor).
    Cada aperto corta 4f sem baixar o restante do piso."""
    act_t = 0
    frames = 0
    while True:
        frames += 1
        # 1.38.0 canonico: primeiro aperto imediato e depois
        # a cada `intervalo` frames REAIS (relogio proprio
        # tonturaMashT no motor, sem o salto do actT)
        apertos = 1 if (frames - 1) % intervalo == 0 else 0
        for _ in range(apertos):
            resta = total - act_t
            if resta > piso:
                act_t += min(4, resta - piso)
        act_t += 1
        if act_t >= total:
            return frames


def main():
    # formula: valores exatos do harness C
    assert [ganho(d) for d in (46, 72, 95, 115, 10, 200)] == \
        [6, 10, 13, 16, 3, 20]
    assert [ganho(d, True) for d in (46, 115, 200)] == [9, 24, 24]
    # contra-ataque no motor: dano 46 vira 56 (+20%) e o ganho
    # de 56 e 8, x1,5 = 12
    assert ganho(56, True) == 12

    print("golpes limpos seguidos pra tontar (sem decaimento):")
    print(f"{'lutador':<20}{'limiar':>7}{'soco':>6}{'chute':>7}"
          f"{'especial':>10}{'onda':>6}")
    for nome, limiar in LIMIARES.items():
        print(f"{nome:<20}{limiar:>7}"
              f"{golpes_pra_tontar(limiar, 46):>6}"
              f"{golpes_pra_tontar(limiar, 72):>7}"
              f"{golpes_pra_tontar(limiar, 95):>10}"
              f"{golpes_pra_tontar(limiar, 115):>6}")
    assert golpes_pra_tontar(85, 46) == 15    # Piu, o mais fragil
    assert golpes_pra_tontar(118, 72) == 12   # Batuta tanque
    assert golpes_pra_tontar(135, 115) == 9   # chefao na onda

    # combos com escala: soco>chute>especial e as 3 garras
    c1 = combo([46, 72, 95])
    c2 = combo([44, 48, 72])
    print(f"combo soco+chute+especial: +{c1} de tontura "
          f"(Piu tonta em {math.ceil(85 / c1)} combos, "
          f"chefao em {math.ceil(135 / c1)})")
    print(f"sequencia de garras 1+2+3: +{c2} de tontura")
    assert c1 == 25 and c2 == 20

    # anti-loop: cada tontura no round soma +25 ao limiar
    for sofridas, esperado in [(0, 95), (1, 120), (2, 145)]:
        assert 95 + 25 * sofridas == esperado
    print("anti-loop Alex: limiar 95 -> 120 -> 145 no round")

    # decaimento
    assert decaimento(50, 150) == 50
    assert decaimento(50, 153) == 49
    assert decaimento(50, 183) == 39
    assert decaimento(5, 1000) == 0
    print("decaimento: 50 parado por 150f, 49 aos 153f, "
          "39 aos 183f, zera no fim")

    # mash: humano todo frame, CPU por dificuldade, sem mash
    humano = mash(1)
    cpu = [mash(i) for i in (18, 12, 8, 8, 8, 8, 8)]  # canonico 1.38.0
    print(f"mash: sem apertar 132f, humano 1/frame {humano}f, "
          f"CPU dif0..6 {cpu}f (piso de resto 54f)")
    assert humano == 69
    assert cpu == sorted(cpu, reverse=True)
    assert all(54 < f < 132 for f in cpu)
    assert cpu == [116, 112, 104, 104, 104, 104, 104]  # canonico, harness C dif5=104

    print("teste_tontura: OK")


if __name__ == "__main__":
    main()
