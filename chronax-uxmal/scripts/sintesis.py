"""Herramientas de síntesis sonora compartidas por musica.py y efectos.py. Todo el sonido se genera aquí, sin muestras ajenas."""
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve

SR = 48000
def t_(d): return np.arange(int(d * SR)) / SR
def filtro(x, f, tipo="low", orden=2): return sosfilt(butter(orden, f, tipo, fs=SR, output="sos"), x, axis=0)
def banda(x, a, b, orden=2): return sosfilt(butter(orden, (a, b), "band", fs=SR, output="sos"), x, axis=0)
def db(x): return 10 ** (x / 20)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def pan(x, p): a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def suma(pista, x, t, g=1.0):
    i = int(round(t * SR)); j = max(0, -i); i = max(0, i); n = min(len(x) - j, len(pista) - i)
    if n > 0: pista[i:i + n] += x[j:j + n] * g


def rosa(n, r):
    X = np.fft.rfft(r.normal(size=n)); f = np.fft.rfftfreq(n, 1 / SR); X[1:] /= np.sqrt(f[1:]); X[0] = 0; X[f < 18] = 0; x = np.fft.irfft(X, n); return x / x.std()


def lenta(n, r, f=.3):
    """Curva aleatoria suave entre 0 y 1."""
    k = max(4, int(n / SR * f * 2) + 4); return np.clip(np.interp(np.linspace(0, k - 1, n), np.arange(k), sosfiltfilt(butter(1, .5, output="sos"), r.uniform(0, 1, k), padlen=min(3, k - 1))), 0, 1)


def reverb(x, rt=3.2, brillo=.35, pre=.025, seed=7, grave=1.15):
    """Convolución con una respuesta sintética: ruido estéreo con caída distinta en graves, medios y agudos."""
    r = np.random.default_rng(seed); n = int(rt * 1.25 * SR); t = np.arange(n) / SR; h = np.zeros((n, 2))
    for (a, b), k in zip(((60, 300), (300, 1500), (1500, 5000), (5000, 12000)), (rt * grave, rt, rt * (.45 + brillo * .5), rt * (.2 + brillo * .4))):
        h += banda(r.normal(size=(n, 2)), a, b) * np.exp(-6.9 * t / k)[:, None] * (1 if a < 1500 else .75)
    h *= (1 - np.exp(-t / .012))[:, None]; h = np.vstack([np.zeros((int(pre * SR), 2)), h]); h /= np.sqrt((h ** 2).sum(0)); return np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1)
