"""Ensambla la narración: coloca cada escena en la línea de tiempo, corrige «Uxmal» y escribe WAV, SRT y tiempos.

La voz lee «Uxmal» con [s] aunque se le escriba «Ushmal». Dalia sí pronuncia [ʃ] en «show», así que se toma esa
fricativa de la propia voz y se coloca en lugar de la [s]. Si los audios vienen de Azure con SSML, la x ya sale bien
y basta con ejecutar este archivo con --sin-correccion.
"""
import argparse, asyncio, json, subprocess, os
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample

R = Path(__file__).resolve().parent.parent; N = R / "audio" / "narracion"; E = R / "entregables"; SR = 48000
# id: (inicio de escena, retardo de la voz dentro de la escena)
ESCENAS = dict(s1=(0.0, .35), s2=(6.6, .25), s3=(19.1, .30), s4=(42.6, .30), s5=(51.9, .35), s6=(67.4, .30), s7=(86.7, .35)); FIN = 105.0


def lee(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-af", "aresample=48000:resampler=soxr:precision=28", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()


def env(x, n=240): return np.sqrt(np.convolve(x * x, np.ones(n) / n, "same") + 1e-12)


def fricativa(a, t0, t1, umbral=.22):
    """Tramo con más energía por encima de 3,2 kHz entre t0 y t1."""
    i0, i1 = int(t0 * SR), int(t1 * SR); s = a[i0:i1]; hi = env(sosfiltfilt(butter(4, 3200, "high", fs=SR, output="sos"), s)); lo = env(sosfiltfilt(butter(4, 2200, "low", fs=SR, output="sos"), s)); m = (hi > lo * .8) & (hi > hi.max() * umbral)
    k = int(np.argmax(hi)); a_, b_ = k, k
    while a_ > 0 and m[a_ - 1]: a_ -= 1
    while b_ < len(m) - 1 and m[b_ + 1]: b_ += 1
    return i0 + a_, i0 + b_


def centroide(x): X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); g = f > 1500; return float((f[g] * X[g]).sum() / X[g].sum())


def donante():
    """[ʃ] de Dalia en «show», localizada con las marcas de palabra."""
    f = N / "donante_show.mp3"; g = N / "donante_show.json"
    if not f.exists():
        import edge_tts
        async def baja():
            au, m = b"", []
            async for x in edge_tts.Communicate("un gran show hoy", "es-MX-DaliaNeural", rate="-30%", boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY")).stream():
                if x["type"] == "audio": au += x["data"]
                elif x["type"] == "WordBoundary": m.append([x["text"], x["offset"] / 1e7, x["duration"] / 1e7])
            f.write_bytes(au); g.write_text(json.dumps(m))
        asyncio.run(baja())
    t = next(x[1] for x in json.loads(g.read_text()) if x[0] == "show"); a = lee(f); i, j = fricativa(a, t - .04, t + .30); x = a[i:j]
    # inclina el espectro hacia 2,5-5 kHz, donde se reconoce la [ʃ], y baja el siseo por encima de 7 kHz
    return x + .9 * sosfiltfilt(butter(2, (2300, 4800), "band", fs=SR, output="sos"), x) - .62 * sosfiltfilt(butter(2, 7000, "high", fs=SR, output="sos"), x)


def estira(x, n):
    """Cambia la duración de un ruido fricativo por solape de granos, sin alterar su timbre."""
    if n <= len(x): k = (len(x) - n) // 2; return x[k:k + n]
    g = min(len(x) // 2, 1400); w = np.hanning(2 * g); y = np.zeros(n + 2 * g); s = np.zeros_like(y); r = np.random.default_rng(1); p = 0
    while p < n + g: q = r.integers(0, max(1, len(x) - 2 * g)); gr = x[q:q + 2 * g]; y[p:p + len(gr)] += gr * w[:len(gr)]; s[p:p + len(gr)] += w[:len(gr)]; p += g
    return (y / np.maximum(s, .3))[g // 2:g // 2 + n]


def corrige(a, pal, don):
    for w in pal:
        if w["palabra"].lower() not in ("ushmal", "uxmal"): continue
        i, j = fricativa(a, w["ini"] + .02, min(w["ini"] + .34, w["fin"]), .07); n = j - i; o = a[i:j].copy(); d = estira(don, n); d = d / (env(d, 480) + 1e-5); nuevo = d * env(o, 480); c0 = centroide(o)
        # el traspaso dura 6 ms en cada borde
        m = 288; f = np.ones(n); f[:m] = np.sin(np.linspace(0, np.pi / 2, m)) ** 2; f[-m:] = f[:m][::-1]; a[i:j] = o * (1 - f) + nuevo * f * 1.05; print(f"  Uxmal en {i/SR:.2f}-{j/SR:.2f} s: centroide {c0:.0f} -> {centroide(a[i:j]):.0f} Hz")
    return a


DEBILES = set("el la los las un una unos unas de del al a en por con para y o su sus se que como estas esta buena entre hasta es han cómo grandes treinta cinco mil podían".split())


def corta(pal, tope=42):
    """Reparte las palabras en subtítulos de hasta 42 caracteres: corta en los signos y evita terminar en artículo, preposición o nexo."""
    n = len(pal); mejor = [0.0] + [1e9] * n; prev = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - 9), j):
            g = pal[i:j]; L = len(" ".join(x["p"] for x in g)); d = g[-1]["fin"] - g[0]["ini"]
            if g[0]["esc"] != g[-1]["esc"] or (L > tope and len(g) > 1) or any(x["p"][-1] in ".?:" for x in g[:-1]): continue
            f = g[-1]["p"]; c = 1.0 + ((26 - L) / 26) ** 2 * 1.2 + (3 * (1.0 - d) if d < 1.0 else 0) + (5 if L < 11 else 0) + sum(1.6 for x in g[:-1] if x["p"][-1] == ",")
            if f[-1] not in ".?:,": c += 6 if f.lower() in DEBILES else 1.1; c -= .9 if j < n and pal[j]["p"].lower() in ("y", "como", "para", "por", "en", "de", "hasta", "entre") else 0
            if mejor[i] + c < mejor[j]: mejor[j], prev[j] = mejor[i] + c, i
    R_, j = [], n
    while j: R_.append((prev[j], j)); j = prev[j]
    return R_[::-1]


def main():
    p = argparse.ArgumentParser(); p.add_argument("--sin-correccion", action="store_true"); a_ = p.parse_args(); cfg = json.loads((R / "guion" / "guion.json").read_text()); E.mkdir(exist_ok=True); tot = np.zeros(int(FIN * SR)); pal, dur = [], {}
    don = None if a_.sin_correccion else donante()
    if don is not None: print("donante", len(don) / SR, "s, centroide", round(centroide(don)))
    for e in cfg["escenas"]:
        k = e["id"]; f = next(x for x in (N / f"{k}.wav", N / f"{k}.mp3") if x.exists()); a = lee(f); w = json.loads((N / f"{k}.palabras.json").read_text()); print(k)
        if don is not None: a = corrige(a, w, don)
        t0 = sum(ESCENAS[k]); i = int(t0 * SR); tot[i:i + len(a)] += a; tx = e["texto"].split(); assert len(tx) == len(w), (k, len(tx), len(w))
        pal += [dict(p=x, ini=round(q["ini"] + t0, 3), fin=round(q["fin"] + t0, 3), esc=k) for x, q in zip(tx, w)]
    # limpieza: paso alto a 70 Hz, presencia suave y nivel de habla a -19 LUFS aproximados
    tot = sosfiltfilt(butter(2, 70, "high", fs=SR, output="sos"), tot); v = tot[np.abs(tot) > 10 ** (-45 / 20)]; tot *= 10 ** (-20 / 20) / np.sqrt((v ** 2).mean()); tot = np.tanh(tot * 1.02) if np.abs(tot).max() > .97 else tot
    sf.write(E / "dalia_uxmal.wav", tot, SR, subtype="PCM_24"); (R / "guion" / "tiempos.json").write_text(json.dumps(dict(fin=FIN, escenas={k: v[0] for k, v in ESCENAS.items()}, palabras=pal), ensure_ascii=False, indent=0))
    B = [[pal[i] for i in range(x, y)] for x, y in corta(pal)]
    T = lambda t: f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round(t%1*1000))%1000:03d}"; L = []
    for n, b in enumerate(B):
        ini = b[0]["ini"] - .04; fin = b[-1]["fin"] + .25; fin = min(fin, B[n+1][0]["ini"] - .05) if n + 1 < len(B) else fin; L.append(f"{n+1}\n{T(ini)} --> {T(fin)}\n{' '.join(x['p'] for x in b)}\n")
    d = json.loads((R / "guion" / "tiempos.json").read_text()); d["subs"] = [dict(ini=b[0]["ini"] - .04, fin=min(b[-1]["fin"] + .25, B[n + 1][0]["ini"] - .05) if n + 1 < len(B) else b[-1]["fin"] + .25, texto=" ".join(x["p"] for x in b)) for n, b in enumerate(B)]; (R / "guion" / "tiempos.json").write_text(json.dumps(d, ensure_ascii=False, indent=0))
    (E / "uxmal.srt").write_text("\n".join(L), encoding="utf-8"); print(len(B), "subtítulos;", "voz termina en", pal[-1]["fin"])


main()
