#!/usr/bin/env python3
"""Renders-espelho 244-246 (R36S v1.57.0 BIBLIOTECA DE REPLAYS).
244: tela REPLAYS com lista (fixado com *, data/duracao/KB).
245: confirmacao de apagar na linha selecionada.
246: biblioteca em letterbox 720x720 sem esticar.
Espelho da desenhaBiblioteca, nao captura. Guardados."""
import pathlib
BASE = pathlib.Path(__file__).resolve().parent.parent
src = (BASE / 'tools/gerar_renders_v151_socd.py').read_text()
helpers = src.split('def placa(')[0].replace('"1.51.0"', '"1.57.0"')
exec(helpers)

ROXO = (168, 85, 247)
LINHAS = [
    ('VS CPU - >DARKNESS X ALEX',
     '18/12/2026 21:42 - 0:52 - 333 KB', False),
    ('* ARCADE - MUSHI X >ASSOMBRADO',
     '18/12/2026 21:30 - 1:04 - 401 KB - FIXADO', True),
    ('EQUIPE 3V3 - >BATUTA X PIU',
     '18/12/2026 20:58 - 2:31 - 812 KB', False),
    ('SOBREVIVENCIA - NUSCAS X >MUSHI',
     '17/12/2026 22:15 - 0:47 - 298 KB', False),
    ('VS 2P - ALEX X >DARKNESS',
     '17/12/2026 21:03 - 0:39 - 244 KB', False),
    ('ARCADE - PIU X >DARKNESS',
     '17/12/2026 20:41 - 0:58 - 361 KB', False),
]


def biblioteca(sel=0, confirmando=False):
    im, d = fundo()
    d.rectangle([0, 0, 640, 480], fill=(4, 2, 10, 150))
    d.rectangle([170, 14, 470, 64], fill=(52, 12, 30, 242),
                outline=AMARELO, width=2)
    d.text((320, 24), 'REPLAYS', font=fonte(30), fill=AMARELO,
           anchor='ma')
    d.text((320, 72), 'BIBLIOTECA - 6 DE 12 - 2449 KB DE 64 MB',
           font=fonte(12), fill=(216, 180, 254), anchor='ma')
    for i, (titulo, sub, fixado) in enumerate(LINHAS):
        y = 92 + i * 50
        x = 40 if i == sel else 52
        w = 560 if i == sel else 536
        d.rectangle([x, y, x + w, y + 44],
                    fill=(96, 34, 150, 242) if i == sel
                    else (30, 16, 58, 242),
                    outline=AMARELO if i == sel else ROXO,
                    width=2)
        if i == sel and confirmando:
            d.text((320, y + 4), 'APAGAR ESTE REPLAY?',
                   font=fonte(17), fill=(255, 120, 120),
                   anchor='ma')
            d.text((320, y + 27),
                   'A CONFIRMA APAGAR - B CANCELA',
                   font=fonte(11), fill=BRANCO, anchor='ma')
            continue
        d.text((68, y + 5), titulo, font=fonte(15),
               fill=BRANCO, anchor='la')
        d.text((68, y + 27), sub, font=fonte(11),
               fill=(200, 180, 230), anchor='la')
        if i == sel:
            d.line([18, y + 14, 34, y + 22], fill=AMARELO,
                   width=4)
            d.line([34, y + 22, 18, y + 30], fill=AMARELO,
                   width=4)
    d.rectangle([64, 432, 576, 466], fill=(30, 16, 58, 242),
                outline=ROXO, width=2)
    d.text((320, 443),
           'A ASSISTE  Y FIXA/DESFIXA  X APAGA  B MENU',
           font=fonte(12), fill=(255, 220, 160), anchor='ma')
    return im


salva(biblioteca(0), '244-biblioteca-replays-lista.png')
salva(biblioteca(1, confirmando=True),
      '245-biblioteca-apagar-confirmacao.png')
im = biblioteca(2)
tela = Image.new('RGB', (720, 720), (0, 0, 0))
tela.paste(im.convert('RGB').resize((720, 540), Image.LANCZOS),
           (0, 90))
salva(tela, '246-biblioteca-replays-letterbox-720.png')
print('renders 244-246 ok')
