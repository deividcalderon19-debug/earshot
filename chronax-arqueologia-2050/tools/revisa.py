"""Busca saltos y parpadeos en los clips:  python tools/revisa.py [clip…]
Compara cada cuadro con el anterior a baja resolución y avisa si la diferencia o el brillo saltan respecto de sus vecinos."""
import subprocess, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; sel = sys.argv[1:] or sorted(p.stem for p in (R / "public/clips").glob("*.mp4") if "parcial" not in p.stem)
for n in sel:
    f = Path(n) if n.endswith(".mp4") else R / f"public/clips/{n}.mp4"; b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    x = np.frombuffer(b, np.uint8).reshape(-1, 192, 108).astype(np.float32)
    if len(x) < 8 or x.std() < 1: print(f"{n}: vacío o provisional"); continue
    d = np.abs(np.diff(x, axis=0)).mean((1, 2)); med = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); m = x.mean((1, 2)); s = [i + 1 for i in np.flatnonzero((d > 2.6 * med + .6))]; q = [i + 1 for i in np.flatnonzero(np.abs(m[2:] - 2 * m[1:-1] + m[:-2]) > 1.2)]
    print(f"{n}: {len(x)} cuadros, brillo {m.mean():.0f}, movimiento {d.mean():.2f}" + (f"; saltos en {s[:12]}" if s else "") + (f"; parpadeo en {q[:12]}" if q else ""))
