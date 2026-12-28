"""Archivos finales: maestro H.264, cinco episodios, narración y pistas de audio.
python tools/entrega.py maestro | publicacion | episodio <1-5> | audio | avance
Necesita out/imagen.mp4, out/portadilla_<n>.mp4, out/salida.mp4 y public/audio/mezcla.wav"""
import json, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; V = R / "entregables/video"; A = R / "entregables/audio"; O = R / "out"
T = json.load(open(R / "src/data/timeline.json")); FPS = T["fps"]; E = {e["id"]: e for e in T["scenes"]}
NOMBRE = {1: "acto-1-mexico-prehispanico", 2: "acto-2-conquista-y-nueva-espana", 3: "acto-3-independencia-y-estado", 4: "acto-4-porfiriato-y-revolucion", 5: "acto-5-siglo-xx"}
COLOR = "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=limited,format=yuv420p"
CV = "-c:v libx264 -preset slow -profile:v high -level 4.2 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv".split()
CA = "-c:a aac -b:a 256k -ar 48000 -movflags +faststart".split()
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
def meta(t): return ["-metadata", f"title={t}", "-metadata", "artist=CHRONAX", "-metadata:s:a:0", "language=spa"]
def maestro():
    s = V / "chronax-mexico-un-viaje-a-traves-de-su-historia.mp4"; V.mkdir(parents=True, exist_ok=True)
    ff("-i", O / "imagen.mp4", "-i", R / "public/audio/mezcla.wav", "-map", "0:v", "-map", "1:a", "-vf", COLOR, *CV, "-crf", 20, "-maxrate", "9000k", "-bufsize", "18000k", *CA, *meta("México: un viaje a través de su historia"), s); print(s)
def publicacion(tope_mb=385):
    """el documental completo en dos pasadas, por debajo del límite de envío de 400 MB"""
    s = V / "chronax-mexico-un-viaje-a-traves-de-su-historia-publicacion.mp4"; d = T["scenes"][-1]["f1"] / FPS; k = int(tope_mb * 8 * 1048576 / 1000 / d - 262); r = [*CV, "-b:v", f"{k}k", "-maxrate", f"{2 * k}k", "-bufsize", f"{4 * k}k", "-passlogfile", O / "pasada"]
    if not (O / "pasada-0.log").exists(): ff("-i", O / "imagen.mp4", "-vf", COLOR, *r, "-pass", 1, "-an", "-f", "null", "/dev/null")
    ff("-i", O / "imagen.mp4", "-i", R / "public/audio/mezcla.wav", "-map", "0:v", "-map", "1:a", "-vf", COLOR, *r, "-pass", 2, *CA, *meta("México: un viaje a través de su historia"), s); print(s, f"{s.stat().st_size / 1048576:.0f} MB")
def tramo(a):
    e = [x for x in T["scenes"] if x["acto"] == a and x["id"][0] == "e" and x["id"] != "e32"]; return e[0]["f0"], e[-1]["f1"]
def episodio(a, tope_mb=93):
    """portadilla propia (4 s) + acto + salida con la fuente (8 s). El audio sale de la mezcla: la cortina del acto coincide con la portadilla y el cierre con la salida"""
    V.mkdir(parents=True, exist_ok=True); f0, f1 = tramo(a); c = E[f"c{a}"]["f0"]; z = E["cierre"]["f0"]; d = (f1 - c + 240) / FPS; k = min(8500, int(tope_mb * 8 * 1024 * 1024 / 1000 / d - 270))
    g = (f"[0:v]setpts=PTS-STARTPTS[p];[1:v]trim=0:{(f1 - f0) / FPS:.4f},setpts=PTS-STARTPTS[m];[2:v]setpts=PTS-STARTPTS[s];[p][m][s]concat=n=3:v=1:a=0,{COLOR},fps={FPS}[v];"
         f"[3:a]atrim={c / FPS:.4f}:{f1 / FPS:.4f},asetpts=PTS-STARTPTS,afade=t=out:st={(f1 - c) / FPS - .5:.3f}:d=0.5[a1];[3:a]atrim={z / FPS:.4f}:{(z + 240) / FPS:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st=6.6:d=1.4[a2];[a1][a2]concat=n=2:v=0:a=1[a]")
    s = V / f"chronax-{NOMBRE[a]}.mp4"; ent = ["-i", O / f"portadilla_{a}.mp4", "-ss", f"{f0 / FPS:.4f}", "-i", O / "imagen.mp4", "-i", O / "salida.mp4", "-i", R / "public/audio/mezcla.wav"]
    ff(*ent, "-filter_complex", g, "-map", "[v]", "-map", "[a]", *CV, "-crf", 20, "-maxrate", f"{k}k", "-bufsize", f"{2 * k}k", *CA, *meta(f"México: un viaje a través de su historia. Acto {a}"), s); print(s, f"{s.stat().st_size / 1048576:.0f} MB")
def audio():
    A.mkdir(parents=True, exist_ok=True)  # la narración por escena está en audio-src/narracion
    for n in ("narracion", "musica", "efectos"): ff("-i", R / f"audio-src/stems/{n}.flac", "-b:a", "256k", A / f"pista-{n}.mp3")
    ff("-i", R / "public/audio/mezcla.wav", "-b:a", "320k", A / "mezcla-completa.mp3"); ff("-i", R / "public/audio/mezcla.wav", "-b:a", "192k", R / "public/audio/mezcla.mp3")
    (A / "partitura").mkdir(exist_ok=True)
    for m in (R / "audio-src/musica").glob("*.mid"): (A / "partitura" / m.name).write_bytes(m.read_bytes())
    print("audio listo")
def avance():
    s = R / "entregables/avance"; s.mkdir(parents=True, exist_ok=True); v = s / "chronax-avance-mexico.mp4"
    ff("-i", O / "avance.mp4", "-i", R / "public/audio/avance.wav", "-map", "0:v", "-map", "1:a", "-vf", COLOR, *CV, "-crf", 19, "-maxrate", "12000k", "-bufsize", "24000k", *CA, "-shortest", *meta("México: un viaje a través de su historia. Avance"), v)
    ff("-i", v, "-frames:v", 1, "-q:v", 2, s / "portada-avance.jpg"); print(v, f"{v.stat().st_size / 1048576:.0f} MB")
if __name__ == "__main__":
    m, *r = sys.argv[1:] or ["maestro"]
    {"maestro": maestro, "publicacion": publicacion, "audio": audio, "avance": avance, "episodio": lambda: [episodio(int(x)) for x in r or "12345"]}[m]()
