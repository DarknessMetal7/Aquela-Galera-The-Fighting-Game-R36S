#!/usr/bin/env python3
"""Empacota a voz TTS pt-BR do narrador de combo (Aquela Galera).

Entrada: MP3s gerados por TTS (voz sintetizada pt-BR, NAO e voz
gravada humana nem imitacao de ninguem), um por marco:
  combo3.mp3  "Combinacao de tres golpes..."   (meio entediado)
  combo5.mp3  "Combinacao de cinco golpes!"    (entusiasmo)
  combo7.mp3  "Combinacao de sete golpes!!"    (muito empolgado)
  combo10/13/16/19/22/25/28/31/34/37/40.mp3    (idem, subindo)

Saida: pacote binario unico (mesmo arquivo nas tres versoes):
  cabecalho: "AGNR" u8 versao=1 u8 qtd u16 taxa(22050)
  entradas:  u8 marco u8 reserva u16 amostras u32 offset u32 bytes
  dados:     IMA ADPCM 4 bits, mono, nibble baixo primeiro

Emocao por marco no processamento: 3 grave/lento/baixo, 5 cheio,
7+ mais agudo/rapido/alto com baque+plateia sintetizados por baixo
(5 ganha sino discreto). Uso:
  gerar_narrador_combo_tts.py <pasta_mp3> <saida.bin> [preview.mp3]
"""
import struct, subprocess, sys
from pathlib import Path
import numpy as np

TAXA = 22050
MARCOS = [3, 5, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34, 37, 40]
# marco -> (pitch, tempo, pico)  tempo>1 acelera
EMOCAO = {3: (0.88, 1.25, 0.55), 5: (1.00, 1.32, 0.85),
          7: (1.05, 1.40, 0.95)}
def emocao(marco):
    if marco in EMOCAO: return EMOCAO[marco]
    degrau = min((marco - 10) // 3, 5)
    return (1.07 + degrau * 0.012, 1.45, 0.97)

def decodifica_mp3(path, pitch, tempo):
    filtro = (
        "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.02,"
        "areverse,"
        "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.03,"
        "areverse,"
        f"asetrate=24000*{pitch},aresample={TAXA},atempo={tempo/pitch:.4f},"
        "highpass=f=70")
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path),
                        "-af", filtro, "-f", "f32le", "-ac", "1",
                        "-ar", str(TAXA), "-"], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg falhou em {path}: {r.stderr.decode()[:300]}")
    return np.frombuffer(r.stdout, dtype=np.float32).copy()

def sons_por_baixo(x, marco):
    """Sino discreto no 5; baque+plateia sintetizados no 7+."""
    n = len(x); t = np.arange(n) / TAXA
    if marco == 5:
        sino = 0.10 * np.sin(2*np.pi*1568*t) * np.exp(-t*14)
        x[:n] += sino.astype(np.float32)
    elif marco >= 7:
        forca = min(1.0, 0.7 + (marco - 7) / 33 * 0.3)
        baque = 0.22*forca*np.sin(2*np.pi*(150-80*np.minimum(t*4,1))*t)*np.exp(-t*11)
        rng = np.random.default_rng(1234 + marco)
        ruido = rng.standard_normal(n).astype(np.float32)
        # plateia: ruido passa-baixas simples, sobe e cai
        lp = np.zeros(n, dtype=np.float32); acc = 0.0
        for i in range(n):
            acc += 0.06 * (ruido[i] - acc); lp[i] = acc
        env = np.minimum(t/0.25, 1) * np.exp(-np.maximum(t-0.35, 0)*2.2)
        x[:n] += (baque + 0.55*forca*lp*env).astype(np.float32)
    return x

# --- IMA ADPCM ---
PASSO = [7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,
         60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,
         337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,
         1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,
         5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,
         16818,18500,20350,22385,24623,27086,29794,32767]
INDICE = [-1,-1,-1,-1,2,4,6,8]
def codifica_adpcm(pcm):
    pred, idx, out, nibble_alto = 0, 0, bytearray(), False
    for amostra in pcm:
        passo = PASSO[idx]
        dif = int(amostra) - pred
        codigo = 0
        if dif < 0: codigo, dif = 8, -dif
        quant = passo >> 3
        if dif >= passo: codigo |= 4; dif -= passo; quant += passo
        if dif >= passo >> 1: codigo |= 2; dif -= passo >> 1; quant += passo >> 1
        if dif >= passo >> 2: codigo |= 1; quant += passo >> 2
        pred += -quant if codigo & 8 else quant
        pred = max(-32768, min(32767, pred))
        idx = max(0, min(88, idx + INDICE[codigo & 7]))
        if nibble_alto: out[-1] |= codigo << 4
        else: out.append(codigo)
        nibble_alto = not nibble_alto
    return bytes(out)

def main():
    pasta, saida = Path(sys.argv[1]), Path(sys.argv[2])
    clips = []
    for marco in MARCOS:
        pitch, tempo, pico = emocao(marco)
        x = decodifica_mp3(pasta / f"combo{marco}.mp3", pitch, tempo)
        x = sons_por_baixo(x, marco)
        # fades anti-clique
        f = min(110, len(x)//4)
        x[:f] *= np.linspace(0, 1, f, dtype=np.float32)
        x[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
        x *= pico / max(np.max(np.abs(x)), 1e-6)
        pcm = np.clip(x * 32767, -32768, 32767).astype(np.int16)
        clips.append((marco, pcm, codifica_adpcm(pcm)))
        print(f"marco {marco}: {len(pcm)/TAXA:.2f}s pico {pico}")
    cab = 8 + 12 * len(clips); offset = cab
    buf = bytearray(struct.pack("<4sBBH", b"AGNR", 1, len(clips), TAXA))
    for marco, pcm, dados in clips:
        buf += struct.pack("<BBHII", marco, 0, len(pcm), offset, len(dados))
        offset += len(dados)
    for _, _, dados in clips: buf += dados
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_bytes(bytes(buf))
    print(f"{saida}: {len(buf)} bytes, {len(clips)} marcos")
    if len(sys.argv) > 3:  # preview 3/5/7/10 com pausa
        partes = []
        for marco, pcm, _ in clips:
            if marco in (3, 5, 7, 10):
                partes += [pcm, np.zeros(TAXA//2, dtype=np.int16)]
        bruto = np.concatenate(partes).tobytes()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le",
                        "-ar", str(TAXA), "-ac", "1", "-i", "-",
                        "-codec:a", "libmp3lame", "-q:a", "3", sys.argv[3]],
                       input=bruto, check=True)
        print(f"preview: {sys.argv[3]}")

if __name__ == "__main__":
    main()
