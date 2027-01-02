"""Genera las texturas del modelo 3D (2048 px, se repiten sin costura): basalto, tierra, pasto, relleno y cielo de tarde."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
from scipy.spatial import cKDTree
SAL = Path(__file__).resolve().parent.parent / "modelos" / "texturas"; SAL.mkdir(parents=True, exist_ok=True); N = 2048
c = lambda *v: np.array(v, np.float32) / 255
mez = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]


def ruido(beta, lo=1, hi=900, sem=0, anis=(1, 1)):
    """Ruido fractal periódico (espectro 1/f^beta), media 0 y desviación 1."""
    r = np.random.default_rng(sem); f = np.fft.fftfreq(N) * N; k = np.hypot(f[:, None] * anis[0], f[None] * anis[1]); k[0, 0] = 1
    a = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * np.where((k >= lo) & (k <= hi), k ** (-beta / 2), 0)).real; return ((a - a.mean()) / a.std()).astype(np.float32)


def guarda(n, col, alto):
    Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(SAL / f"{n}_color.jpg", quality=92); lo, hi = np.percentile(alto, [.3, 99.7])
    Image.fromarray((np.clip((alto - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)).save(SAL / f"{n}_alto.jpg", quality=92); print(n, (col.mean((0, 1)) * 255).round())


def basalto():
    f1, f2, f3, f4 = ruido(2.0, 1, 900, 1), ruido(1.0, 60, 900, 2), ruido(2.4, 1, 30, 3), ruido(1.4, 12, 400, 4)
    col = mez(np.broadcast_to(c(112, 98, 84), (N, N, 3)), c(76, 67, 60), .5 + .35 * f1); col = mez(col, c(142, 116, 88), (f3 - .5) * .5); col = mez(col, c(150, 146, 128), (f4 - 1.25) * .9)   # óxidos y líquenes
    poro = np.clip(ruido(.8, 140, 900, 5) - 1.35, 0, 2); col = col * (1 + .07 * f2 - .22 * poro)[..., None]; guarda("basalto", col, f1 * 1.2 + f4 * .8 + f2 * .35 - poro * 2.2)


def tierra():
    """Tierra apisonada. Sin manchas grandes: la variación amplia se añade en el material para que no se note la repetición."""
    f1, f2, f4 = ruido(1.9, 10, 900, 11), ruido(.9, 90, 900, 12), ruido(1.5, 20, 500, 14)
    col = mez(np.broadcast_to(c(150, 120, 88), (N, N, 3)), c(118, 90, 66), .5 + .28 * f1)
    paja = np.clip(ruido(1.1, 40, 900, 15, (1, 4)) + ruido(1.1, 40, 900, 16, (4, 1)) - 1.7, 0, 2); col = mez(col, c(196, 174, 126), paja * .6); gra = np.clip(ruido(.7, 60, 260, 17) - 1.9, 0, 1); col = mez(col, c(100, 90, 80), gra * 2)
    guarda("tierra", col * (1 + .07 * f2)[..., None], f4 + f2 * .6 + gra * 3 + paja * .8)


def pasto():
    """Pasto corto, verde y seco; igual que la tierra, sin manchas grandes."""
    f1, f3 = ruido(1.9, 10, 400, 21), ruido(1.6, 14, 300, 23); br = ruido(.9, 60, 900, 24, (1, 5)) + ruido(.9, 60, 900, 25, (5, 1)); br /= br.std()
    col = mez(np.broadcast_to(c(140, 138, 78), (N, N, 3)), c(104, 120, 56), .5 + .35 * f1); col = mez(col, c(178, 162, 108), (f3 - .1) * .5)
    guarda("pasto", col * (1 + .17 * br)[..., None], br + f1 * .6)


def relleno():
    """Corte del núcleo: piedra irregular en tierra (esquemático)."""
    r = np.random.default_rng(31); p = r.random((420, 2)) * N; q = np.concatenate([p + np.array([i, j]) * N for i in (-1, 0, 1) for j in (-1, 0, 1)]); t = cKDTree(q); yy, xx = np.mgrid[0:N, 0:N]; w = np.stack([xx + 16 * ruido(2.0, 3, 90, 32), yy + 16 * ruido(2.0, 3, 90, 33)], -1).reshape(-1, 2)
    d, i = t.query(w, k=2, workers=-1); e = ((d[:, 1] - d[:, 0]) / 26).reshape(N, N).astype(np.float32); k = (i[:, 0] % len(p)).reshape(N, N); tam = r.random(len(p))[k]; pi = np.clip((e - .45 - .9 * tam) * 3, 0, 1); f1, f2 = ruido(1.9, 2, 900, 34), ruido(.9, 90, 900, 35)
    ti = mez(np.broadcast_to(c(138, 98, 66), (N, N, 3)), c(104, 72, 48), .5 + .35 * f1); pe = mez(np.broadcast_to(c(118, 104, 90), (N, N, 3)), c(78, 69, 62), r.random(len(p))[k]); guarda("relleno", mez(ti, pe, pi) * (1 + .06 * f2)[..., None], pi * 3 + f1 * .5 + f2 * .3)


def cielo():
    """Panorámica equirrectangular: cielo de tarde con nubes altas y bruma clara cerca del horizonte."""
    H, W = 1024, 2048; v = np.linspace(90, -90, H)[:, None]; u = np.linspace(-180, 180, W)[None]; z = np.clip(v / 90, 0, 1)
    xs = [0, .05, .14, .32, .6, 1]; cs = np.array([c(214, 220, 222), c(200, 214, 226), c(170, 196, 224), c(122, 166, 216), c(78, 130, 200), c(52, 100, 178)]); col = np.stack([np.interp(z, xs, cs[:, i]) for i in range(3)], -1) * np.ones((1, W, 1))
    a = ruido(2.3, 2, 500, 41, (1, 2.6))[:H]; b = ruido(1.9, 6, 700, 42, (1, 1.8))[:H]; n = np.clip((a + .35 * b - .75) * .62, 0, 1) * np.clip((v - 3) / 14, 0, 1) * np.clip((88 - v) / 25, 0, 1); col = mez(col, c(250, 240, 224), n * .80); col = mez(col, c(214, 212, 212), np.clip(n - .55, 0, 1) * .7)
    col = np.where(v[..., None] < 0, c(150, 130, 104), col); Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(SAL / "cielo.jpg", quality=93); print("cielo")


if __name__ == "__main__":
    for f in (basalto, tierra, pasto, relleno, cielo): f()
