#!/usr/bin/env python3
"""Render-espelho 473 (fundo pintado em camadas (paridade Mobile/3DS)) + video
curto do MOTOR de verdade (headless).

Compila src/main.c com o rasterizador por software
(tools/sdl_raster.c), roda --espelho-motor 300 (Darkness x Batuta,
roteiro deterministico pelo atualizaLuta/desenhaLuta reais) e
compõe renders/473-fundo-paridade-darkness-batuta-motor.png +
.mp4 com faixa de rotulo. NAO e captura de aparelho R36S/R36H:
e o motor rodando no host, sem GPU/vsync do aparelho."""
import pathlib, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

BASE = pathlib.Path(__file__).resolve().parent.parent
ROTULO = ("RENDER-ESPELHO DO MOTOR HEADLESS - NAO E CAPTURA DE "
          "APARELHO - v2.39.0")
QUADRO = 155  # 5o golpe do super: combo frase unica pt-BR, fundo bar neon sem placa central

def faixa(im):
    out = Image.new("RGB", (640, 504), (8, 4, 16))
    out.paste(im.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
    w = d.textlength(ROTULO, font=f)
    d.text(((640 - w) / 2, 484), ROTULO, font=f, fill=(250, 204, 21))
    return out

def main():
    # /tmp da VM e pequeno (512M): quadros PPM vao pro workspace
    tmp = BASE / "tools/.tmp-espelho473"
    shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    exe = tmp / "aquela-galera-espelho"
    subprocess.run(
        ["cc", "-O1", "-std=c99", "-Wall", "-Wextra", "-Isrc",
         "-Isrc/sdl_stub", "-o", str(exe), "src/main.c",
         "src/lodepng.c", "tools/sdl_raster.c", "-lm"],
        cwd=BASE, check=True)
    frames = tmp / "frames"; frames.mkdir()
    env = {"ESPELHO_DIR": str(frames), "PATH": "/usr/bin:/bin"}
    subprocess.run([str(exe), "--espelho-motor", "300"],
                   cwd=BASE, env=env, check=True)
    rotulados = tmp / "rotulados"; rotulados.mkdir()
    for i in range(300):
        im = Image.open(frames / f"frame_{i:04d}.ppm")
        faixa(im).save(rotulados / f"frame_{i:04d}.png")
    destino = BASE / "renders/473-fundo-paridade-darkness-batuta-motor"
    faixa(Image.open(frames / f"frame_{QUADRO:04d}.ppm")).save(
        str(destino) + ".png")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "60",
         "-i", str(rotulados / "frame_%04d.png"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
         str(destino) + ".mp4"], check=True)
    print(destino.with_suffix(".png"))
    print(destino.with_suffix(".mp4"))
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    sys.exit(main())
