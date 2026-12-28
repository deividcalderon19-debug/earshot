"""Música y mezcla del avance: el tema del documental reducido a 36 s, con golpes en los cortes de imagen.
Lee src/data/avance.json y src/data/avance_cortes.json → public/audio/avance.wav (−14 LUFS) y audio-src/avance/*.mid"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
import mezcla as Z, musica as M
R = Path(__file__).resolve().parent.parent; A = json.load(open(R / "src/data/avance.json")); K = json.load(open(R / "src/data/avance_cortes.json")); SR, F = Z.SR, A["fps"]; T = A["total"] / F; Z.N = N = int(T * SR); Z.fx = Z.Bus(); D = R / "audio-src/avance"; D.mkdir(parents=True, exist_ok=True)
corte = [c["de"] / F for c in K]; ini = {l["id"]: l["t0"] - .06 for l in A["lineas"]}; pal = lambda l, n: [w for w in A["palabras"] if w["linea"] == l][n]["t0"]
toma = lambda i, n=0: [c["de"] / F for c in K if c["id"] == i][n]; OLM, REV, FIN = toma("e02_1"), toma("e25_5"), corte[-1]; P = M.Pieza; TAIKO = [(0, 12), .75, 1.5, (2, 8), 2.75, 3.5]
def musica():
    col, mel, per, g = M.col, M.mel, M.per, M.golpe
    # 1847: marcha contenida
    p = P(0, ini["av3"], 0, prog=[1, 1, 6, 4], comp=4); p.arpegio("cuerdas2", 66, (0, 0, 2, 0, 1, 0, 2, 1), 0, leg=.6); p.bajo("contra", 78, ((0, 1.4), (1.5, 1), (3, 1))); p.colchon("trombon", 50, -1, 1, voces=2); p.canta("corno", M.LAMENTO, 80, 0, 1); p.ritmo("bat", M.CAJA, 48, [(0, 12), .75, 1, 2, 2.5, 2.75, 3, 3.5]); p.ritmo("timbal", 38, 66, [(0, 10), 1.5, 3])
    g(.02, 108); g(pal("av1", 7) - .05, 96); g(ini["av2"], 90); g(pal("av2", 6), 112, True)
    # pregunta: casi silencio
    a, b = ini["av3"], ini["av4"]; col.nota("contra", 38, a, b - a + .3, 70); col.nota("cuerdas", 50, a, b - a, 44); [mel.nota("piano", n, a + t, 1.6, 64) for n, t in ((62, .05), (69, .6), (65, 1.2))]
    # regreso: redoble que crece
    a, b = ini["av4"], OLM; per_n = int((b - a) / .08); [per.nota("timbal", 38, a + k * .08, .1, 26 + 84 * k / per_n, .004) for k in range(per_n)]; [col.nota("tremolo", n, a, b - a, 74) for n in (50, 57, 62)]; col.expr("tremolo", a, b, 30, 124); [per.nota("tom", 45, t, .4, 70 + 6 * i) for i, t in enumerate(c for c in corte if a - .1 < c < b - .1)]
    # olmecas, Teotihuacan, Tenochtitlan: flauta y tambores
    p = P(OLM, ini["av5"], 0, modo="penta", prog=[1, 4], comp=2); g(OLM, 120, True); p.colchon("cuerdas", 70, voces=2); p.colchon("coro", 52); p.bajo("contra", 78); p.arpegio("marimba", 60, (0, 1, 2, 1, 3, 2, 1, 2), 1); p.canta("shaku", [(5, 1.5), (6, .5), (4, 2), (3, 1), (2, 1), (1, 2)], 92, 2); p.ritmo("taiko", 40, 88, TAIKO); p.ritmo("tom", 47, 62, [.5, 1, 2.5, 3])
    # de la conquista a la Revolución: crece con cada corte
    p = P(ini["av5"], ini["av6"], 0, prog=[1, 6, 5], comp=3); p.arpegio("cuerdas2", 74, (0, 0, 2, 0, 1, 0, 2, 1), 0, leg=.6); p.colchon("cuerdas", 66, sube=(80, 118)); p.colchon("metales", 50, 0, 1); p.bajo("contra", 80, ((0, 1), (1.5, 1), (3, 1))); p.canta("corno", M.TEMA, 92, 0); p.canta("violin", M.TEMA, 80, 2, 1); p.ritmo("bat", M.CAJA, 50, [(0, 12), .5, 1, 1.5, 2, 2.75, 3, 3.5]); p.ritmo("taiko", 38, 84, TAIKO)
    [g(t, 84 + 5 * i, i == 5) for i, t in enumerate(c for c in corte if ini["av5"] - .1 < c < REV + .1)]
    # quince minutos: todo junto, hasta el golpe de la tarjeta
    p = P(ini["av6"], FIN, 0, prog=[6, 5], comp=2); p.b; p.colchon("cuerdas", 84, sube=(90, 124)); p.colchon("coro", 66); p.colchon("metales", 58); p.bajo("contra", 84); p.arpegio("cuerdas2", 78, (0, 0, 2, 0), 0, leg=.6); p.canta("violin", [(4, 2), (6, 2), (5, 2), (7, 2)], 92, 2); p.canta("corno", [(4, 2), (6, 2), (5, 2), (7, 2)], 92, 0); p.crece("bat", M.CAJA, ini["av6"], FIN - ini["av6"] - .05, 40, 104); g(ini["av6"], 108, True)
    # tarjeta: re mayor, arpa y las primeras notas del tema
    g(FIN, 122, True); [col.nota("cuerdas", n, FIN, T - FIN, 78) for n in (38, 50, 57, 62, 66)]; col.expr("cuerdas", FIN, FIN + 2.5, 120, 84); col.expr("cuerdas", FIN + 2.6, FIN + 4.7, 84, 104); col.expr("cuerdas", T - 1.4, T, 104, 58); [col.nota("corno", n, FIN, 2.6, 78) for n in (50, 57)]
    [col.nota("arpa", n, FIN + .5 + .11 * k, 3, 68) for k, n in enumerate((50, 57, 62, 66, 69, 74, 78, 81))]; [mel.nota("shaku", n, FIN + t, d, 76) for n, t, d in ((74, 1.9, 1.3), (81, 3.2, 1.2), (79, 4.4, .5), (78, 4.9, 1.6))]; q = pal("av7", 13) + .55; g(q, 84); [col.nota("arpa", n, q, 3, 70) for n in (38, 50, 62, 66, 74)]
    m = np.zeros((N, 2), np.float32); PAN = dict(marimba=42, coro=64, violin=46, contra=82, arpa=38, corno=50, trombon=80, shaku=56, taiko=60, tom=46, timbal=74, piano=60)
    cola = []
    for n, x, ga in (("colchon", col, 0), ("melodia", mel, 2.5), ("percusion", per, -.5)):
        for f in x.guarda(D / n, PAN): w = f.replace(".mid", ".wav"); cola.append((w, ga, subprocess.Popen(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", str(SR), "-R", "1", "-C", "0", "-o", "synth.reverb.room-size=0.75", "-o", "synth.reverb.level=0.35", "-o", "synth.polyphony=512", "-T", "wav", "-O", "s24", "-F", w, M.SF, f])))
    for w, ga, pr in cola: assert pr.wait() == 0; x, _ = sf.read(w, dtype="float32", always_2d=True, frames=N); m[:len(x)] += x * Z.db(ga); Path(w).unlink()
    return m / np.sqrt((m ** 2).mean())
def efectos():
    fx = Z.fx; pon = fx.pon; v = lambda n, r=1.: Z.vel(Z.lee(n), r); G = Z.GENTE
    pon("golpe2", .02, -10, pico=False, largo=2.5, sale=1); pon("trueno", .1, -17, -.4, largo=2.3, sale=.6); pon(v("espada"), .5, -24, .3)
    b = ini["av2"]; Z.amb("voces", corte[1], b, -17, 0, G); Z.amb("caballo", corte[1], b, -17, .3); Z.amb("viento", corte[1], b, -26); pon("tela", pal("av1", 7) + .1, -16, .2)
    Z.amb("sierra", b, ini["av3"], -29); pon("sub", pal("av2", 6), -12, pico=True); Z.amb("voces", ini["av3"], ini["av4"], -23, 0, G); pon(v("campana"), ini["av3"], -24, .4, largo=2, sale=1)
    r = [c for c in corte if ini["av4"] - .1 < c < OLM - .1]; [pon(v("aire", 1.15 + .05 * i)[::-1], c + .05, -15 + i, .5 * (-1) ** i, pico=True) for i, c in enumerate(r)]; [pon("tic", ini["av4"] + .1 * k, -25) for k in range(int((OLM - ini["av4"]) / .1))]; pon("subida", OLM, -13, pico=True)
    pon("golpe", OLM, -8, pico=True); Z.amb("selva", OLM, toma("e03_2"), -20); pon("gong", toma("e03_2"), -22, 0, largo=2.5, sale=1.2); Z.amb("voces", toma("e03_2"), toma("e07_0"), -20, .1, G); Z.amb("orilla", toma("e07_0"), ini["av5"], -16)
    pon(v("espada"), toma("e09_2") + .1, -18, -.3); pon("papel", toma("e09_2"), -17, .3); [pon(v("martillo", .92 + .05 * (k % 3)), toma("e13_0") + .15 + .3 * k, -19, .3 * (-1) ** k) for k in range(5)]; pon("campana", toma("e16_0"), -9, 0, largo=1.6, sale=.5); pon(v("campana", 1.06), toma("e16_0") + .6, -12, .2, largo=1.6, sale=.6)
    pon("caballo", toma("e17_3"), -17, -.3, largo=.8, sale=.2); Z.amb("arboles", toma("e21_3"), REV, -22); [pon("obturador", toma(i) + .02, -13, s) for i, s in (("e25_5", -.3), ("e26_4", .3))]; pon("vapor", toma("e23_2"), -12, largo=1.4, sale=.4); pon("silbato", toma("e23_2") + .1, -19, .3, largo=1.3, sale=.4); Z.amb("taller", toma("e28_5"), toma("e32_4"), -18); Z.amb("ciudad", toma("e32_4"), FIN, -16)
    [pon("aire", c + .08, -21, .4 * (-1) ** i, pico=True) for i, c in enumerate(corte) if c > OLM + .1 and c < FIN]; pon("subida", FIN, -15, pico=True); pon("golpe2", FIN, -8, pico=True, largo=4, sale=2); pon("destello", FIN + .3, -24, 0, .3, 2)
    a, b = pal("av7", 6), pal("av7", 13) + .3; [pon(v("tecla", .95 + .1 * ((k * 7) % 5) / 5), a + (b - a) * k / 40, -24 - (k % 3)) for k in range(40)]; pon("tic", b + .28, -10)
    return fx.x
def voz():
    v = Z.Bus(); [v.pon(Z.aclara(R / f"audio-src/narracion/{l['id']}.mp3"), l["desde"]) for l in A["lineas"]]; return v.x
if __name__ == "__main__":
    db = Z.db; m, e, v = musica() * db(-20.5), efectos(), voz(); v *= db(-19) / np.sqrt((v[np.abs(v).max(1) > .02] ** 2).mean()); m -= .3 * Z.filt(m, [260, 1000], o=1)
    act = np.clip(Z.sigue(v) / db(-24), 0, 1)[:, None]; m *= 1 - act * (1 - db(-8.5)); e *= 1 - act * (1 - db(-3)); tot = v + m + e; k = int(.5 * SR); tot[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
    tmp = D / "premezcla.wav"; sf.write(tmp, tot, SR, subtype="FLOAT"); g = -14 - Z.mide(tmp)[0]; sal = R / "public/audio/avance.wav"
    for _ in range(3): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit={db(-1.8):.4f}:attack=3:release=70:level=false,aresample={SR}", "-c:a", "pcm_s24le", str(sal)], check=True); I, lra, tp = Z.mide(sal); g += -14 - I
    r = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
    print(dict(lufs=I, lra=lra, pico=tp, dur=round(T, 2))); [print(l["id"], "voz %.1f  música %.1f  efectos %.1f" % tuple(r(x, l["t0"], l["t1"]) for x in (v, m, e))) for l in A["lineas"]]; tmp.unlink()
