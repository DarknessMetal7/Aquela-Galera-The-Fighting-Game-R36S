# 5 novos: locomoção e golpes dedicados — 3DS 0.190.0 / R36S v2.88.0

2026-12-24, local, sem subir, não declara pronto. Frente B (só 3DS + R36S;
Mobile/manifestos intocados). Meta do Guigo: pronto hoje às 18:00 — meta não
é garantia; gate fechado, ainda não é a vez dele testar. Progresso geral
informado pela frente principal (59%/41% no início desta frente).

## O que faltava

- Os 5 novos (Jão Sequela, Jhonatan Beat Box, Rafael Magrão, Gil Kurtinho,
  PV Pvoi) já tinham assinatura dedicada (3DS 0.188.0 gesto; R36S v2.86.0
  taunt/vitória/tonto em tabelas próprias), mas locomoção e golpes ainda
  eram só o clip genérico (3DS) / clip do personagem-base emprestado
  (R36S: Jão←Alex, Jhonatan←Mushi, Rafael←Nuscas, Gil←Batuta, PV←Piu),
  sem leitura do estilo de cada um.
- Defeito achado no 3DS: o dx/dy/inclinação do gesto da 0.188.0 morava numa
  cópia (`copiaNovo`) que o desenho não lia — `transformInbetween` lê a
  tabela `CLIPS`. Só a sequência de frames f60–f71 aparecia.

## O que entrou (paridade nas duas versões)

Tabela única `ESTILO_LOCO_GOLPE_NOVOS[5][12][3]` (dx/dy/inclinação),
idêntica byte a byte nos dois `main.c` (teste confere), 12 fases
interpoladas entre quadros — triplo de quadros sobre as poses existentes,
sem repetir pose e sem PNG/atlas novo:

- **Jão Sequela (seco):** paradas secas, inclinação ≤1°, quase sem balanço.
- **Jhonatan Beat Box (beat, sem foto/rosto inventado):** pulso dy=-2 no
  tempo, balanço de cabeça ±2°.
- **Rafael Magrão (bêbado, tipo Chin do KOF):** cambaleio largo dx ±3,
  inclinação ±4°, corpo sempre baixo (dy≥1).
- **Gil Kurtinho (ritmo):** groove dy 0/-1/-2 com inclinação em
  contra-tempo (sinal oposto ao dx).
- **PV Pvoi (estilo Joe do KOF):** quique rápido dy=-3, tronco pra frente.

Categorias: locomoção (andar/correr/pular/pouso/dash frente/trás/skid/
virar/agachar/levantar/rolamento/rec-aérea no 3DS; andar/correr/pular/
pouso/dash-trás/freio/virar/agachar no R36S) e golpes (soco/chute/
especial — direcional e super entram pela base no 3DS; +super no R36S).
No 3DS a assinatura (entrada/taunt/vitória/idle/MAX/tonto) entrou no
mesmo overlay, corrigindo o defeito acima. No R36S taunt/vitória/tonto
já eram dedicados e não foram tocados.

## O que não mudou

- Só desenho: frame/pose, ticks, frame data, hurtbox/hitbox/pushbox
  (3DS: seguem do `quadroBaseAtual`; R36S: funções de caixa não leem o
  overlay — teste confere), dano, save/replay/log intactos.
- Pé de apoio pregado: dx=0 em andar/correr (e dash-frente no 3DS).
- Quadro ativo do golpe seco: dx=dy=0 e inclinação pela metade, membro
  alinhado à hitbox. Virar só dy; pouso só assenta pra baixo.
- Sombra copiando um dos novos herda o estilo dele (versão das trevas,
  sem texto do que copiou), igual ao resto dos clips.
- Derivado declarado: coreografia sobre poses existentes, não é desenho
  à mão quadro a quadro nem igual ao vídeo. Visual dos novos segue
  provisório (Jão com direção aprovada; Jhonatan sem foto).

## Arquivos

- 3DS: `source/main.c` (0.189.0→0.190.0), `README.md`,
  `tools/aplicar_novos_loco_golpes_2026_12_24.py` (idempotente, backups
  `tools/main-antes-0.190.0-…c.bak` e `tools/README-antes-0.190.0-….md`),
  `tools/testar_novos_loco_golpes_2026_12_24.py`, este detalhe.
- R36S: `src/main.c` (v2.87.0→v2.88.0, asserts do headless junto),
  `README.md`, `tools/aplicar_novos_loco_golpes_2026_12_24.py` (backups
  idem), `tools/testar_novos_loco_golpes_2026_12_24.py`, bloco novo no
  `make teste`, detalhe espelho em `docs/`.

## Testes

- `tools/testar_novos_loco_golpes_2026_12_24.py` nas duas árvores:
  tabela 5×12×3, paridade 3DS×R36S, estilos distintos e fiéis
  (Jão menor inclinação, Rafael maior cambaleio e corpo baixo, PV
  quique -3, Jhonatan pulso, Gil contra-tempo), amplitudes contidas,
  categorias, ativo seco, pé pregado, caixas intactas, versão/README.
- 3DS: `tools/check_syntax.sh` (gcc -fsyntax-only com stubs).
- R36S: `make teste` (headless completo, com bloco v2.88.0 novo).
- Sem CI/aparelho real: não prova Old 3DS nem R36S físico.
