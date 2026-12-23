"""Busca saltos bruscos de luz entre cuadros consecutivos (velos que se encienden de golpe, cuadros sueltos).
Uso: python tools/parpadeo.py video.mp4 [cuadro inicial]     Un salto aislado es sospechoso; una rampa de varios cuadros es un fundido."""
import subprocess, sys
import numpy as np
W, H = 90, 160; ini = int(sys.argv[2]) if len(sys.argv) > 2 else 0
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float); zonas = {"arriba": x[:, 14:46].mean((1, 2)), "centro": x[:, 55:95].mean((1, 2)), "abajo": x[:, 104:].mean((1, 2))}
for n, y in zonas.items():
    d = np.diff(y); s = [(i + 1 + ini, round(d[i], 1)) for i in range(1, len(d) - 1) if abs(d[i]) > 3 and abs(d[i] - (d[i - 1] + d[i + 1]) / 2) > 0.6 * abs(d[i])]
    print(f"{n}: {len(y)} cuadros, {len(s)} saltos aislados", [(f"{k / 30:.2f} s", v) for k, v in s])
