"""Mezcla final: voz, partitura y efectos colocados con los mismos tiempos que la imagen (timeline.json y planos.json).
→ public/audio/mezcla.wav (−14 LUFS, picos reales bajo −1 dBTP) y audio-src/stems/{narracion,musica,efectos}.flac"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
R = Path(__file__).resolve().parent.parent; LIB = R / "audio-src/lib"; SR = 48000; TL = json.load(open(R / "src/data/timeline.json")); PL = json.load(open(R / "src/data/planos.json"))["planos"]; FPS = 30
N = int(TL["totalFrames"] / FPS * SR); RNG = np.random.default_rng(1910); ESC = {s["id"]: (s["f0"] / FPS, s["f1"] / FPS) for s in TL["scenes"]}
db = lambda x: 10 ** (x / 20); _c = {}
def lee(n):
    if n not in _c: x, sr = sf.read(LIB / f"{n}.wav", dtype="float32", always_2d=True); assert sr == SR; x = x.mean(1); _c[n] = x / max(1e-6, np.abs(x).max())
    return _c[n]
def vel(x, r): n = int(len(x) / r); return np.interp(np.arange(n) * r, np.arange(len(x)), x).astype(np.float32)
def filt(x, b, t="band", o=2): return signal.sosfilt(signal.butter(o, b, btype=t, fs=SR, output="sos"), x, axis=0).astype(np.float32)
def bucle(n, d, cruce=1.0):
    x = lee(n); k = int(cruce * SR); s = x.copy(); w = np.sqrt(np.linspace(0, 1, k, dtype=np.float32))
    while len(s) < d * SR: s = np.concatenate([s[:-k], s[-k:] * w[::-1] + x[:k] * w, x[k:]])
    return s[:int(d * SR)]
class Bus:
    def __init__(s): s.x = np.zeros((N, 2), np.float32)
    def pon(s, x, t, g=0., pan=0., entra=0., sale=0., largo=None, pico=False):
        x = lee(x) if isinstance(x, str) else np.asarray(x, np.float32)
        if largo: x = x[:int(largo * SR)]
        if pico: t -= int(np.argmax(np.abs(x))) / SR
        a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * (np.sqrt(2) * db(g))
        for k, q in ((entra, 1), (sale, -1)):
            if k: k = min(len(x), int(k * SR)); r = np.linspace(0, 1, k, dtype=np.float32)[:, None] ** 1.5; x[:k] = x[:k] * r if q == 1 else x[:k]; x[len(x) - k:] = x[len(x) - k:] * r[::-1] if q == -1 else x[len(x) - k:]
        i = int(round(t * SR)); x, i = (x[-i:], 0) if i < 0 else (x, i); j = min(N, i + len(x))
        if j > i: s.x[i:j] += x[:j - i]
fx = Bus()
def amb(n, a, b, g, pan=0., corte=None): x = bucle(n, b - a + .9); x = filt(x, *corte) if corte else x; fx.pon(x, a - .3, g, pan, .6, .7)
# ambientes por toma: (sonido, nivel, panorama, filtro)
LEJ = (900, "low"); GENTE = ([250, 1700], "band")
AMB = {"origenes": [("viento", -25), ("fogata", -21, -.2)], "maiz": [("abismo", -30)], "cabeza": [("selva", -23)], "laventa": [("selva", -22), ("viento", -30)], "cuicuilco": [("bosque", -20), ("orilla", -30, .4)], "teo_aerea": [("viento", -25), ("voces", -33, 0, GENTE)], "teo_calzada": [("voces", -24, .1, GENTE), ("viento", -28)], "montealban": [("sierra", -23)], "tumba": [("abismo", -23), ("viento", -36)], "guachimontones": [("bosque", -21), ("voces", -32, 0, GENTE)],
       "xochicalco": [("sierra", -24)], "xochicalco_aerea": [("sierra", -23)], "tula": [("viento", -22)], "chichen": [("selva", -23), ("viento", -30)], "yacatas": [("orilla", -23, .3), ("arboles", -26)], "mitla": [("viento", -25)], "tenochtitlan": [("orilla", -24), ("voces", -31, 0, GENTE)], "chinampas": [("bosque", -22), ("orilla", -25)], "mercado": [("voces", -15, 0, GENTE)], "templo_mayor": [("fuego", -24, .2), ("viento", -27)],
       "barco": [("olas", -15), ("viento", -23)], "conquista": [("viento", -23), ("voces", -32, 0, GENTE)], "convento": [("bosque", -23), ("voces", -33, 0, GENTE)], "mina": [("abismo", -24), ("fogata", -30)], "plaza_pueblo": [("voces", -19, 0, GENTE), ("bosque", -31)], "fachada": [("viento", -28), ("voces", -34, 0, GENTE)], "retablo": [("sala", -18)], "moneda": [("sala", -22)], "cabildo": [("sala", -20), ("voces", -27, 0, GENTE)], "dolores": [("fuego", -21), ("voces", -19, 0, GENTE), ("grillos", -31)], "plaza_mayor": [("voces", -20, 0, GENTE), ("viento", -30)],
       "congreso": [("voces", -22, 0, GENTE), ("sala", -22)], "constituyente": [("voces", -20, 0, GENTE), ("sala", -22)], "chapultepec": [("arboles", -21), ("bosque", -26)], "tren_fondo": [("arboles", -26)], "loco_fondo": [("viento", -28)], "escuela": [("bosque", -23), ("voces", -30, .2, GENTE)], "hacienda": [("bosque", -24), ("viento", -28)], "jacales": [("viento", -23), ("fogata", -28, .3)], "petroleo": [("taller", -21), ("viento", -26)], "ciudad": [("ciudad", -20)], "puerto": [("olas", -24), ("taller", -30, -.3)]}
# acentos por toma: (sonido, segundo, nivel, panorama, velocidad)
AC = {"origenes": [("piedra", 1.0, -24, .3, .8), ("piedra", 1.6, -26, .3, .9)], "laventa": [("trueno", .6, -26, -.3, .9)], "teo_aerea": [("gong", .2, -26, 0, .8)], "tumba": [("gota", 1.4, -20, .3, 1), ("gota", 3.4, -23, -.3, .9)], "guachimontones": [], "chinampas": [("rana", 1.2, -24, -.4, 1), ("rana", 4.4, -27, .4, .9)], "barco": [("crujido", 1.0, -22, -.3, .7), ("crujido", 3.4, -24, .3, .6)], "conquista": [("martillo", 1.2, -23, .3, .8), ("martillo", 2.0, -24, -.2, .85), ("campana", 3.0, -25, 0, 1)], "convento": [("campana", .5, -21, .2, 1), ("campana", 2.4, -23, .2, 1)],
      "mina": [("yunque", .7, -22, -.3, .8), ("yunque", 1.9, -23, .3, .85), ("yunque", 3.1, -23, -.2, .8), ("cadena", 1.4, -26, .1, .8)], "plaza_pueblo": [("gallo", .8, -27, .5, 1), ("campana", 3.2, -26, -.3, 1)], "fachada": [("martillo", .8, -22, -.2, .9), ("martillo", 1.5, -23, .2, 1), ("martillo", 2.3, -22, -.3, .92), ("martillo", 3.2, -23, .3, 1), ("mazo", 4.2, -24, 0, .8)], "retablo": [("campana", .4, -27, .3, 1.2)], "moneda": [("monedas", .3, -14, .1, 1), ("moneda", 1.8, -16, -.2, 1), ("moneda", 2.7, -18, .3, 1.1)],
      "cabildo": [("papel", 1.0, -20, .2, 1), ("mallete", 2.4, -22, 0, .9)], "dolores": [("campana", .3, -12, 0, 1), ("campana", 1.6, -12, .1, 1.06), ("campana", 2.7, -13, 0, 1), ("campana", 3.9, -14, .1, 1.06), ("perro", 2.0, -30, -.5, 1)], "plaza_mayor": [("caballo", .3, -17, -.4, 1), ("campana", .8, -21, .2, .9), ("campana", 2.8, -23, .2, .9)], "congreso": [("mallete", .9, -17, 0, .85), ("papel", 2.6, -22, .3, 1)], "constituyente": [("mallete", .6, -17, 0, .85), ("mallete", 1.0, -18, 0, .85)], "chapultepec": [("caballo", 1.6, -26, .4, 1)],
      "tren_fondo": [("silbato", .5, -20, .3, 1), ("vapor", .2, -14, 0, 1)], "loco_fondo": [("vapor", .1, -12, 0, 1.08), ("silbato", 2.2, -23, -.3, 1.05)], "escuela": [("campana", .5, -25, .3, 1.6)], "hacienda": [("gallo", .9, -25, -.4, 1), ("caballo", 2.2, -23, .3, 1)], "jacales": [("gallina", 1.0, -26, .3, 1), ("perro", 2.6, -29, -.4, 1)], "petroleo": [("yunque", 1.6, -26, .3, .7)], "puerto": [("sirena", .6, -19, .2, 1)], "templo_mayor": [("gong", .4, -26, 0, .7)], "tenochtitlan": [("golpe2", .1, -22, 0, 1)]}
TRAN = {"barrido": ("aire", -17), "iris": ("grave", -17), "zoom": ("gran", -18), "tinta": ("tela", -16), "cortina": ("desliza", -16), "fundido": ("soplo", -26)}
DOC = {"sentimientos": [("lapiz", .5, -17), ("lapiz", 2.4, -18)], "sanluis": [("papel", .2, -16), ("reloj", .8, -25)], "c1857": [("papel", .2, -16), ("lapiz", .9, -20)], "articulos": [("carton", .2, -16), ("carton", .87, -17), ("carton", 1.5, -17), ("sello", 2.3, -18)], "iguala": [("tela", .5, -15), ("tela", 2.2, -18), ("tela", 3.8, -20)], "libro": [("libro", .35, -13), ("pagina", 1.1, -17)], "florentino": [("pagina", .5, -16), ("lapiz", 1.6, -20)], "prensa": [("papel", .15, -13), ("papel", .85, -14)] + [("tecla", 1.5 + .16 * k + .05 * (k % 3), -22) for k in range(14)],
       "glifos": [("piedra", .5 + .24 * k, -25 - (k % 2)) for k in range(12)], "encomienda": [("moneda", 2.6 + .5 * k, -23) for k in range(5)], "tierra": [("carton", .6 + .3 * k, -24) for k in range(9)], "reparto": [("carton", .6 + .28 * k, -24) for k in range(10)], "expropiacion": [("sello", .5, -14), ("papel", .2, -16)] + [("carton", 1.1 + .3 * k, -21) for k in range(6)], "crisis1808": [("tic", .4 + k, -20) for k in range(4)], "instituciones": [("tic", .4 + k, -20) for k in range(4)], "crisis82": [("tic", .4 + k, -20) for k in range(3)],
       "constituciones": [("crujido", .6, -27), ("crujido", 2.4, -28)], "iglesia_estado": [("carton", 1.3 + 1.0 * k, -18) for k in range(4)], "deuda": [("golpe", 1.6, -24), ("golpe", 2.2, -21)], "cine": [("tecla", .1 + .062 * k, -31) for k in range(60)], "piezas": [("piedra", .4, -24), ("piedra", .9, -25)], "siglos": [("destello", .4, -30)], "retratos": [("soplo", .1, -22)], "mosaico": [("subida", 0, -26), ("largo", .3, -20)]}
def efectos():
    for q in PL:
        a, b = q["f0"] / FPS, (q["f1"] - 12) / FPS; t = q["tipo"]; k = int(q["id"].split("_")[1]); lado = .35 * (-1) ** k
        if k: n, g = TRAN.get(q["tr"], ("soplo", -26)); fx.pon(vel(lee(n), RNG.uniform(.9, 1.1)), a + .2, g + RNG.uniform(-1.5, .5), lado * .6, pico=True)
        if t == "toma":
            for n, g, *r in AMB.get(q["toma"], [("viento", -28)]): amb(n, a, b, g + 4, r[0] if r else 0, r[1] if len(r) > 1 else None)
            for n, s, g, p, v in AC.get(q["toma"], []):
                if a + s < b - .4: fx.pon(vel(lee(n), v), a + s, g + 4, p, sale=.3, largo=max(.6, b - a - s + 1.2))
        elif t == "mapa": fx.pon("aire", a + .5, -30, 0, pico=True); amb("sierra", a, b, -31)
        elif t == "foto":
            if q["estilo"] == "mesa": fx.pon("papel", a + .1, -16, lado * .5)
            elif q["acto"] >= 4 and q["esc"] != "e30": fx.pon("obturador", a + .12, -23, lado)
        for d in ([q["doc"]] if q.get("doc") else []):
            for n, s, g in DOC.get(d, []):
                if a + s < b - .2: fx.pon(vel(lee(n), RNG.uniform(.95, 1.05)), a + s, g + 2, RNG.uniform(-.3, .3), sale=.05)
        # fotografías con sonido propio
        for f, n, g, c in (("nebel_plaza", "caballo", -20, None), ("puebla", "trueno", -20, None), ("chapultepec_1847", "trueno", -20, None), ("orizaba_fabrica", "taller", -20, None), ("reforma_paseo", "caballo", -20, None), ("conquista_pintura", "espada", -20, None), ("trigarante", "campana", -18, None), ("m68_a", "voces", -20, GENTE), ("madero_entrada", "voces", -20, GENTE), ("industria", "taller", -20, None), ("cu", "ciudad_lejos", -20, None), ("latino", "ciudad", -22, None), ("cdmx_actual", "ciudad", -20, None), ("presa", "olas", -20, LEJ), ("plataforma", "olas", -19, None), ("zapatistas", "caballo", -21, None), ("villa", "caballo", -20, None), ("tlatelolco", "viento", -27, None)):
            if q.get("foto") == f:
                x = lee(n); x = bucle(n, b - a) if len(x) > 8 * SR else x; x = filt(x, *c) if c else x; fx.pon(x, a, g + 2, -lado * .5, .4, .6, largo=b - a + .4)
    for e in ("c1", "c2", "c3", "c4", "c5"): t = ESC[e][0]; fx.pon("golpe2", t + .25, -13, pico=True); fx.pon("platillo", t - .2, -25, largo=2.5, sale=1)
    t = 118 / 30; fx.pon("subida", t, -20, pico=True); fx.pon("golpe", t, -11, pico=True); [fx.pon("grave", i * 25 / 30 + .1, -17, .3 * (-1) ** i, pico=True) for i in range(1, 5)]
    c = ESC["cierre"][0]; fx.pon("golpe2", c + .8, -13, pico=True); fx.pon("destello", c + 1.0, -25, 0, .4, 2)
def aclara(f):
    """voz limpia: sin graves de fondo, algo de cuerpo y presencia, y las eses contenidas"""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32); x = filt(x, 75, "high")
    x = x + .12 * filt(x, [150, 320]) + .2 * filt(x, [1800, 3800]); g = signal.sosfiltfilt(signal.butter(2, 4800, fs=SR, output="sos"), x).astype(np.float32); h = x - g; en = np.sqrt(np.maximum(signal.sosfiltfilt(signal.butter(1, 45, fs=SR, output="sos"), h ** 2), 1e-12)); x = g + .85 * h * np.clip((.045 / np.maximum(en, .045)) ** .8, .3, 1)
    return x.astype(np.float32)
def voz():
    v = Bus()
    for f in sorted((R / "audio-src/narracion").glob("e*.mp3")):
        v.pon(aclara(f), next(q["desde"] for q in TL["narration"] if q["id"] == f.stem))
    return v
def sigue(x, sube=.05, baja=.55):
    h = 480; m = np.sqrt(np.add.reduceat(x.mean(1) ** 2, np.arange(0, len(x), h)) / h); s = 0.; o = np.zeros_like(m); a, b = np.exp(-h / (sube * SR)), np.exp(-h / (baja * SR))
    for i, f in enumerate(m): k = a if f > s else b; s = k * s + (1 - k) * f; o[i] = s
    return np.interp(np.arange(len(x)), np.arange(len(o)) * h, o).astype(np.float32)
def mide(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; r = r[r.rfind("Summary:"):]; return float(r.split("I:")[1].split("LUFS")[0]), float(r.split("LRA:")[1].split("LU")[0]), float(r.split("Peak:")[1].split("dBFS")[0])
def musica():
    m = np.zeros((N, 2), np.float32)
    for f in sorted((R / "audio-src/musica").glob("*.wav")):
        x, _ = sf.read(f, dtype="float32", always_2d=True, frames=N); g = {"colchon": 0, "melodia": 2.5, "percusion": -1.5}[f.stem.split("_")[0]]; m[:len(x)] += x * db(g)
    # nivela la partitura: cada escena queda dentro de 3 dB del promedio
    h = SR // 2; e = np.sqrt(np.add.reduceat((m ** 2).mean(1), np.arange(0, N, h)) / h + 1e-9); e = signal.filtfilt(np.ones(24) / 24, 1, e); ref = np.exp(np.mean(np.log(e[20:-60]))); g = np.clip((ref / e) ** .6, db(-7), db(7)); m *= np.interp(np.arange(N), np.arange(len(g)) * h, g)[:, None].astype(np.float32)
    return m / np.sqrt((m ** 2).mean())
if __name__ == "__main__":
    efectos(); v = voz(); m = musica() * db(-28); e = fx.x
    r = np.random.default_rng(3); t = np.arange(int(2.2 * SR)) / SR; ir = filt((r.standard_normal((len(t), 2)) * np.exp(-t / .33)[:, None]).astype(np.float32), 4200, "low", 1); ir[:600] = 0; ir /= np.sqrt((ir ** 2).sum(0)); e = e * .85 + .28 * np.stack([signal.oaconvolve(e[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)
    v.x *= db(-20) / np.sqrt((v.x[np.abs(v.x).max(1) > .02] ** 2).mean()); m -= .3 * filt(m, [220, 900], o=1)
    s = sigue(v.x); act = np.clip(s / (db(-24)), 0, 1)[:, None]; m *= 1 - act * (1 - db(-12)); e *= 1 - act * (1 - db(-2.5))
    st = {"narracion": v.x, "musica": m * db(3), "efectos": e * db(2)}; k = int(.8 * SR)
    for x in st.values(): x[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
    tot = sum(st.values()); tmp = R / "audio-src/premezcla.wav"; sf.write(tmp, tot, SR, subtype="FLOAT"); I, _, _ = mide(tmp); g = -14 - I; (R / "public/audio").mkdir(parents=True, exist_ok=True); sal = R / "public/audio/mezcla.wav"
    for _ in range(2):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit={db(-1.8):.4f}:attack=3:release=70:level=false,aresample={SR}", "-c:a", "pcm_s24le", str(sal)], check=True); I2, lra, tp = mide(sal); g += -14 - I2
    (R / "audio-src/stems").mkdir(exist_ok=True); [sf.write(R / f"audio-src/stems/{n}.flac", np.clip(x * db(g), -1, 1), SR, subtype="PCM_16") for n, x in st.items()]; tmp.unlink()
    print(json.dumps(dict(lufs=I2, lra=lra, pico=tp, dur=N / SR)))
