"""Simulaciones de agua del chultún.

escorrentia  aguas someras (conservación de masa y momento con fricción de Manning) sobre la plataforma de captación.
chorro       MLS-MPM en 3D: el agua cae por el cuello y golpea la que ya hay en el fondo. Media cisterna; el plano de corte es una pared lisa.
malla        superficie del líquido a partir de las partículas (splashsurf).

El caudal del chorro está aumentado respecto de una lluvia real para que se lea en pocos segundos.
"""
import sys, time
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "blender")); C = R / "render" / "cache"; C.mkdir(parents=True, exist_ok=True)
import perfil as P
FPS = 30
CANALES = 8


def suelo(x, y):
    """Altura de la plataforma: cono de 5 % hacia la boca con ocho canales someros."""
    r = np.hypot(x, y); a = np.arctan2(y, x); z = .05 * np.clip(r - .55, 0, None)
    d = np.abs((a / (2 * np.pi / CANALES) + .5) % 1 - .5) * (2 * np.pi / CANALES) * r
    return z - .035 * np.exp(-(d / .075) ** 2) * np.clip((r - .2) / .3, 0, 1) * np.clip((3.2 - r) / 2.2, 0, 1)


def escorrentia(n=360, N=208, L=5.2, previo=14.0):
    from scipy.ndimage import map_coordinates, gaussian_filter
    dx = 2 * L / N; e = (np.arange(N) + .5) * dx - L; X, Y = np.meshgrid(e, e, indexing="ij"); r = np.hypot(X, Y); z = suelo(X, Y)
    dentro = r < 4.75; boca = r < .30; z = np.where(dentro, z, z + .5); h = np.zeros((N, N)); u = np.zeros((2, N, N)); g = 9.81; man = .016; dt = 1 / 240
    rg = np.random.default_rng(4); veta = rg.random((N, N)); ij = np.indices((N, N)).astype(float); H, S = [], []; lluvia = 1.4e-4          # m/s (didáctica)
    for k in range(int((previo + n / FPS) / dt)):
        gota = np.zeros((N, N)); i, j = rg.integers(0, N, (2, 26)); gota[i, j] = 1; gota = gaussian_filter(gota, 1.1); gota *= N * N / 26 / (gota.sum() / 26 * N * N / 26) if gota.sum() else 1
        h += dt * lluvia * (.5 + .5 * gota * 26) * dentro; eta = z + h
        gr = np.stack([np.gradient(eta, dx, axis=0), np.gradient(eta, dx, axis=1)])
        if k % 2 == 0: u = np.stack([map_coordinates(c, ij - u * dt * 2 / dx, order=1, mode="nearest") for c in u])
        v = np.hypot(*u); u = (u - dt * g * np.clip(gr, -.6, .6)) / (1 + dt * g * man ** 2 * v / np.clip(h, 2e-4, None) ** (4 / 3)); u *= np.clip(h / 2e-4, 0, 1); u = np.clip(u, -1.6, 1.6)
        fx = .5 * (u[0][1:] + u[0][:-1]); fy = .5 * (u[1][:, 1:] + u[1][:, :-1])
        qx = np.where(fx > 0, h[:-1], h[1:]) * fx; qy = np.where(fy > 0, h[:, :-1], h[:, 1:]) * fy
        h[:-1] -= dt / dx * qx; h[1:] += dt / dx * qx; h[:, :-1] -= dt / dx * qy; h[:, 1:] += dt / dx * qy
        h = np.clip(h, 0, .05); h[boca] *= .6
        if k % 8 == 0:
            f = (previo - 1) * FPS
            veta = .955 * map_coordinates(veta, ij - u * (1 / FPS) / dx, order=1, mode="nearest") + .045 * rg.random((N, N)); q = k // 8 - previo * FPS
            if q >= 0: w = (veta - gaussian_filter(veta, 5)); H.append(h.astype(np.float16)); S.append(np.clip(w / .10 * .5 + .5, 0, 1).astype(np.float16))
    np.savez_compressed(C / "escorrentia.npz", h=np.array(H[:n]), veta=np.array(S[:n]), L=L); H = np.array(H); print("tirante medio (mm)", 1e3 * H[-1][dentro].mean().astype(float), "máx", 1e3 * float(H[-1].max()), len(H))


def chorro(n=250, dx=.05):
    import taichi as ti
    ti.init(arch=ti.cpu, cpu_max_num_threads=4, default_fp=ti.f32)
    lo = np.array([-2.08, -.12, -5.6], np.float32); tam = np.ceil(np.array([4.16, 2.24, 5.92]) / dx).astype(int); inv = 1 / dx; p_vol = (dx / 2) ** 3; rho = 1000.; c0 = 32.; E = rho * c0 ** 2; dt = 3.0e-4; sub = int(round(1 / FPS / dt)); M = 420000
    x = ti.Vector.field(3, ti.f32, M); v = ti.Vector.field(3, ti.f32, M); Cc = ti.Matrix.field(3, 3, ti.f32, M); J = ti.field(ti.f32, M); cuenta = ti.field(ti.i32, ())
    gv = ti.Vector.field(3, ti.f32, tuple(tam)); gm = ti.field(ti.f32, tuple(tam)); rad = ti.field(ti.f32, int(tam[2])); der = ti.field(ti.f32, int(tam[2]))
    zg = lo[2] + np.arange(tam[2]) * dx; rr = P.radio(zg).astype(np.float32); rr[zg > -.02] = 1.2; rad.from_numpy(rr); der.from_numpy(np.gradient(rr, dx).astype(np.float32)); L0 = ti.Vector(lo.tolist())
    rg = np.random.default_rng(2)
    def mete(q, w):
        k = cuenta[None]; m = min(len(q), M - k)
        if m > 0: pon(q[:m].astype(np.float32), w[:m].astype(np.float32), k, m); cuenta[None] = k + m
    @ti.kernel
    def pon(q: ti.types.ndarray(), w: ti.types.ndarray(), k: ti.i32, m: ti.i32):
        for i in range(m):
            for d in ti.static(range(3)): x[k + i][d] = q[i, d]; v[k + i][d] = w[i, d]
            J[k + i] = 1.0; Cc[k + i] = ti.Matrix.zero(ti.f32, 3, 3)
    @ti.kernel
    def paso(nn: ti.i32):
        for I in ti.grouped(gm): gm[I] = 0; gv[I] = ti.Vector.zero(ti.f32, 3)
        for p in range(nn):
            q = (x[p] - L0) * inv; b = (q - .5).cast(int); f = q - b.cast(ti.f32); w = [.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2]
            s = -dt * 4 * E * p_vol * (J[p] - 1) * inv * inv; A = ti.Matrix.identity(ti.f32, 3) * s + rho * p_vol * Cc[p]
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                o = ti.Vector([i, j, k]); d = (o.cast(ti.f32) - f) * dx; W = w[i][0] * w[j][1] * w[k][2]
                gv[b + o] += W * (rho * p_vol * v[p] + A @ d); gm[b + o] += W * rho * p_vol
        for I in ti.grouped(gm):
            if gm[I] > 0:
                V = gv[I] / gm[I]; V[2] -= dt * 9.81; X = L0 + I.cast(ti.f32) * dx; r = ti.sqrt(X[0] ** 2 + X[1] ** 2)
                if X[1] < .5 * dx and V[1] < 0: V[1] = 0
                if r > rad[I[2]] - .5 * dx:                         # pared de estuco: deslizamiento con algo de fricción
                    nr = ti.Vector([X[0] / (r + 1e-6), X[1] / (r + 1e-6), -der[I[2]]]).normalized(); vn = V.dot(nr)
                    if vn > 0: V = (V - vn * nr) * .998
                if X[2] < P.FONDO + .5 * dx and V[2] < 0: V[2] = 0
                if I[0] < 2 or I[0] > tam[0] - 3: V[0] = 0
                if I[1] > tam[1] - 3: V[1] = 0
                gv[I] = V
        for p in range(nn):
            q = (x[p] - L0) * inv; b = (q - .5).cast(int); f = q - b.cast(ti.f32); w = [.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2]; nv = ti.Vector.zero(ti.f32, 3); nC = ti.Matrix.zero(ti.f32, 3, 3)
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                o = ti.Vector([i, j, k]); d = (o.cast(ti.f32) - f) * dx; W = w[i][0] * w[j][1] * w[k][2]; g = gv[b + o]; nv += W * g; nC += 4 * inv * inv * W * g.outer_product(d)
            v[p] = nv; Cc[p] = nC; x[p] += dt * nv; J[p] *= 1 + dt * nC.trace(); J[p] = ti.min(ti.max(J[p], .9), 1.0 if J[p] > 1.0 else J[p])
            for d in ti.static(range(3)): x[p][d] = ti.min(ti.max(x[p][d], L0[d] + 2 * dx), L0[d] + (tam[d] - 3) * dx)
    # agua inicial en el fondo
    e = dx / 2; gx, gy, gz = np.meshgrid(np.arange(-1.95, 1.95, e), np.arange(.01, 1.95, e), np.arange(P.FONDO + .01, P.FONDO + .24, e), indexing="ij"); q = np.c_[gx.ravel(), gy.ravel(), gz.ravel()]
    q = q[np.hypot(q[:, 0], q[:, 1]) < P.radio(q[:, 2]) - .02]; q += rg.uniform(-e / 4, e / 4, q.shape); mete(q, np.zeros_like(q)); print("partículas iniciales", len(q))
    # cinco canales de la mitad visible
    vel, ancho, alto = 1.05, .125, .055; cada = e / vel; ac = 0.0; t0 = time.time()
    for fr in range(n):
        for s in range(sub):
            ac += dt
            if ac >= cada:
                ac -= cada; Q, W = [], []
                for k in range(5):
                    a = k * np.pi / 4; c, s_ = np.cos(a), np.sin(a); ta = np.arange(-ancho / 2, ancho / 2, e) + e / 2; al = np.arange(0, alto, e) + .012; T, A_ = np.meshgrid(ta, al); T, A_ = T.ravel(), A_.ravel(); po = np.c_[.40 * c - s_ * T, .40 * s_ + c * T, A_] + rg.uniform(-e / 4, e / 4, (len(T), 3))
                    o = po[:, 1] > .004; Q.append(po[o]); W.append(np.c_[np.full(o.sum(), -vel * c), np.full(o.sum(), -vel * s_), np.zeros(o.sum())] * rg.uniform(.9, 1.1))
                mete(np.concatenate(Q), np.concatenate(W))
            paso(cuenta[None])
        k = cuenta[None]; np.save(C / f"part_{fr:04d}.npy", x.to_numpy()[:k].astype(np.float16 if False else np.float32))
        if fr % 10 == 0: print("cuadro", fr, k, f"{time.time() - t0:.0f}s", "vmax", float(np.abs(v.to_numpy()[:k]).max()), flush=True)


def mallas(a, b):
    import pysplashsurf as ps
    for fr in range(a, b, 2):                                # los planos se renderizan a 15 cuadros por segundo
        q = np.load(C / f"part_{fr:04d}.npy"); rc = ps.reconstruct_surface(q, particle_radius=.0145, rest_density=1000.0, compact_support_radius=.0145 * 4.8, cube_size=.0155, iso_surface_threshold=.42)
        me = rc.mesh; v, t = np.asarray(me.vertices, np.float32), np.asarray(me.triangles, np.int32); v[:, 1] = np.maximum(v[:, 1], .0)
        # suavizado laplaciano con pesos uniformes
        from scipy.sparse import coo_matrix
        ed = np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]; ed = np.r_[ed, ed[:, ::-1]]; A = coo_matrix((np.ones(len(ed), np.float32), (ed[:, 0], ed[:, 1])), shape=(len(v),) * 2).tocsr(); g = np.asarray(A.sum(1)).ravel(); g[g == 0] = 1
        for _ in range(7): v = .45 * v + .55 * (A @ v) / g[:, None]
        v[:, 1] = np.maximum(v[:, 1], .001); np.savez(C / f"malla_{fr:04d}.npz", v=v.astype(np.float32), t=t)
        if fr % 20 == 0: print("malla", fr, v.shape, t.shape, flush=True)


if __name__ == "__main__":
    que = sys.argv[1]
    if que == "escorrentia": escorrentia()
    elif que == "chorro": chorro(*(int(x) for x in sys.argv[2:3]))
    elif que == "malla": mallas(int(sys.argv[2]), int(sys.argv[3]))
