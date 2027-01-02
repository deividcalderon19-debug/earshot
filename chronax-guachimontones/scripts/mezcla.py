"""Mezcla final: la voz manda; música y efectos bajan mientras Dalia habla. Objetivo: -14 LUFS, pico real bajo -1 dBTP."""
import json, re, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt
from sintesis import SR, db, filtro, reverb, banda
from plan import TI

R = Path(__file__).resolve().parent.parent; P = R / "audio" / "pistas"
voz, _ = sf.read(P / "voz.wav"); mus, _ = sf.read(P / "musica.wav"); efe, _ = sf.read(P / "efectos.wav"); n = min(len(voz), len(mus), len(efe)); voz, mus, efe = voz[:n], mus[:n], efe[:n]


def lufs(x):
    sf.write(P / "_m.wav", x, SR, subtype="FLOAT"); o = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", str(P / "_m.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; o = o[o.rindex("Summary"):]
    (P / "_m.wav").unlink(); return float(re.search(r"I:\s+(-?[\d.]+)", o)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", o)[1])


# voz: calor leve, presencia, compresión suave 2.2:1 y una sala muy corta
v = voz + .10 * banda(voz, 140, 320) + .12 * banda(voz, 2800, 5200); e = np.sqrt(filtro(v * v, 12, orden=1).clip(1e-10)); um = db(-22); g = np.where(e > um, (e / um) ** (1 / 2.2 - 1), 1); v = v * filtro(g, 18, orden=1)
v = np.stack([v, v], 1); v = v + reverb(v, .7, .3, .008, 3) * .055; v *= db(-16.5 - lufs(v)[0])
# atenuación por presencia de voz: bloques de 10 ms, ataque 120 ms, recuperación 550 ms
b = SR // 100; act = np.array([np.sqrt((voz[i:i + b] ** 2).mean()) for i in range(0, n, b)]) > db(-42); act = np.convolve(act, np.ones(25), "same") > 0; k = np.zeros(len(act)); y = 0.0
for i, a in enumerate(act): y += (float(a) - y) * (.08 if a else .018); k[i] = y
duck = np.interp(np.arange(n), np.arange(len(k)) * b, k)[:, None]
mus *= db(-22 - lufs(mus)[0]); efe *= db(-25.5 - lufs(efe)[0])
mus = mus - duck * .35 * sosfiltfilt(butter(2, (900, 3800), "band", fs=SR, output="sos"), mus, axis=0)      # hueco para las consonantes
# silencio tras la pregunta de la escena 5: el fondo se retira al acabar la frase y vuelve con la escena 6
q0 = max(f["fin"] for f in TI["frases"] if f["esc"] == 5); q1 = min(f["ini"] for f in TI["frases"] if f["esc"] == 6); callar = np.interp(np.arange(n) / SR, [q0 - .20, q0 + .22, q1 - .42, q1 + .10], [1, .02, .02, 1])[:, None]; mus *= callar; efe *= callar
m = v + mus * db(-9.0 * duck) + efe * db(-7.0 * duck)
for _ in range(3): m *= db(-14.0 - lufs(m)[0]); pk = np.abs(m).max(1); tope = db(-1.6); red = np.minimum(1, tope / np.maximum(pk, 1e-9)); w = 240; mn = np.lib.stride_tricks.sliding_window_view(np.pad(red, (w, w), constant_values=1), 2 * w + 1).min(1); m *= np.convolve(np.pad(mn, (w // 2, w // 2), mode="edge"), np.hanning(w + 3)[1:-1] / np.hanning(w + 3)[1:-1].sum(), "valid")[:n, None]
sf.write(P / "mezcla.wav", m, SR, subtype="PCM_24"); fon = mus * db(-9.0 * duck) + efe * db(-7.0 * duck); q = act.repeat(b)[:n]
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print("mezcla LUFS, pico:", lufs(m), "| voz sobre fondo mientras habla: %.1f dB" % (rms(v[q]) - rms(fon[q])))
for e in TI["escenas"]: s = slice(int(e["ini"] * SR), int(e["fin"] * SR)); qq = q[s]; print(f"escena {e['id']}  voz {rms(v[s][qq]):6.1f}  música {rms((mus*db(-9.0*duck))[s][qq]):6.1f}  efectos {rms((efe*db(-7.0*duck))[s][qq]):6.1f}")
