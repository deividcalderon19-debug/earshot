"""Narración de Dalia (es-MX-DaliaNeural): un WAV por escena, pista completa, tiempos de palabra y SRT.

  python scripts/narracion.py --motor azure     Azure Speech SDK; lee AZURE_SPEECH_KEY y AZURE_SPEECH_REGION del entorno
  python scripts/narracion.py --motor edge      lector de Microsoft Edge (misma voz, sin clave); sirve para el borrador
  python scripts/narracion.py --solo-ssml       escribe guion/ssml/escena_N.ssml sin sintetizar
  python scripts/narracion.py --solo-montar     rehace pista, tiempos y SRT con las tomas que ya existen

guion/guion.json guarda cada frase como [texto, pausa del SSML en ms, silencio final en s, lectura]. La lectura es opcional:
«|» separa dos palabras que se funden al hablar («trece escalones» sonaba como «tres escalones»). Después de
sintetizar, el silencio entre frases se ajusta al valor pedido. Así la línea de tiempo apenas cambia de un motor a otro.
"""
import argparse, asyncio, json, os, subprocess, sys
from pathlib import Path
from xml.sax.saxutils import escape
import numpy as np, soundfile as sf

R = Path(__file__).resolve().parent.parent
G = json.loads((R / "guion" / "guion.json").read_text()); VOZ = G["voz"]; SR = 48000
VEL = G.get("velocidad", "+0%")


def ssml(e):
    cuerpo = []
    for texto, pausa, _, *lee in e["frases"]:
        cuerpo.append("      " + escape(lee[0] if lee else texto).replace("|", '<break time="100ms"/>'))
        if pausa: cuerpo.append(f'      <break time="{pausa}ms"/>')
    if VEL != "+0%": cuerpo = [f'    <prosody rate="{VEL}">', *cuerpo, "    </prosody>"]
    return ('<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="es-MX">\n' + f'  <voice name="{VOZ}">\n' + "\n".join(cuerpo).replace("      ", "    ") + "\n  </voice>\n</speak>\n")


def escribe_ssml():
    d = R / "guion" / "ssml"; d.mkdir(parents=True, exist_ok=True)
    for e in G["escenas"]: (d / f"escena_{e['id']}.ssml").write_text(ssml(e))


def con_azure(solo):
    import azure.cognitiveservices.speech as sp
    for v in ("AZURE_SPEECH_KEY", "AZURE_SPEECH_REGION"):
        if not os.environ.get(v): sys.exit(f"Falta la variable de entorno {v}.")
    cfg = sp.SpeechConfig(subscription=os.environ["AZURE_SPEECH_KEY"], region=os.environ["AZURE_SPEECH_REGION"])
    cfg.set_speech_synthesis_output_format(sp.SpeechSynthesisOutputFormat.Riff48Khz16BitMonoPcm)
    px = os.environ.get("HTTPS_PROXY")
    if px:
        from urllib.parse import urlparse
        u = urlparse(px); cfg.set_proxy(u.hostname, u.port, u.username or "", u.password or "")
        if os.environ.get("SSL_CERT_FILE"): cfg.set_property_by_name("OPENSSL_CONTINUE_ON_CRL_DOWNLOAD_FAILURE", "true")
    for e in G["escenas"]:
        if solo and e["id"] not in solo: continue
        pal = []; f = R / "audio" / "voz" / f"escena_{e['id']}.wav"
        syn = sp.SpeechSynthesizer(speech_config=cfg, audio_config=sp.audio.AudioOutputConfig(filename=str(f)))
        def marca(ev):
            if ev.boundary_type == sp.SpeechSynthesisBoundaryType.Word:
                pal.append(dict(p=ev.text, ini=ev.audio_offset / 1e7, dur=ev.duration.total_seconds()))
        syn.synthesis_word_boundary.connect(marca)
        r = syn.speak_ssml_async((R / "guion" / "ssml" / f"escena_{e['id']}.ssml").read_text()).get()
        if r.reason != sp.ResultReason.SynthesizingAudioCompleted:
            sys.exit(f"Azure no sintetizó la escena {e['id']}: {r.cancellation_details.reason}")      # sin detalles: no se registran credenciales
        del syn; f.with_suffix(".json").write_text(json.dumps(pal, ensure_ascii=False)); print("azure escena", e["id"])
    (R / "audio" / "voz" / "motor.txt").write_text("azure\n")


async def con_edge(solo):
    import certifi
    if os.environ.get("SSL_CERT_FILE"): certifi.where = lambda: os.environ["SSL_CERT_FILE"]
    import edge_tts
    for e in G["escenas"]:
        if solo and e["id"] not in solo: continue
        com = edge_tts.Communicate(" ".join(x[-1].replace("|", "—") if len(x) > 3 else x[0] for x in e["frases"]), VOZ, rate=VEL, proxy=os.environ.get("HTTPS_PROXY"), boundary="WordBoundary")
        pal = []; f = R / "audio" / "voz" / f"escena_{e['id']}.mp3"
        with open(f, "wb") as o:
            async for ch in com.stream():
                if ch["type"] == "audio": o.write(ch["data"])
                elif ch["type"] == "WordBoundary": pal.append(dict(p=ch["text"], ini=ch["offset"] / 1e7, dur=ch["duration"] / 1e7))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", str(f.with_suffix(".wav"))], check=True); f.unlink()
        f.with_suffix(".json").write_text(json.dumps(pal, ensure_ascii=False)); print("edge escena", e["id"])
    (R / "audio" / "voz" / "motor.txt").write_text("edge\n")


limpia = lambda s: s.strip("¿?¡!.,:;«»").lower()


def silencios(x):
    """Inicio y fin reales de la voz en una toma, por energía (ventanas de 5 ms)."""
    n = SR // 200; e = np.sqrt(np.mean(x[:len(x) // n * n].reshape(-1, n) ** 2, 1)); on = np.where(e > 10 ** (-46 / 20))[0]
    return on[0] * n, (on[-1] + 1) * n


def monta():
    """Ajusta los silencios entre frases, une las escenas y escribe tiempos.json y el SRT."""
    pista = []; t = 0.0; PAL = []; FR = []; ESC = []
    for e in G["escenas"]:
        x, sr = sf.read(R / "audio" / "voz" / f"escena_{e['id']}.wav"); assert sr == SR
        pal = json.loads((R / "audio" / "voz" / f"escena_{e['id']}.json").read_text())
        esperadas = [[limpia(p) for p in f[0].split()] for f in e["frases"]]; todas = [p for f in esperadas for p in f]
        assert [limpia(p["p"]) for p in pal] == todas, f"escena {e['id']}: las palabras no coinciden con el guion: {[p['p'] for p in pal]}"
        t0 = t; pista.append(np.zeros(int(round(e["antes"] * SR)))); t += e["antes"]; k = 0
        for j, (f, ps) in enumerate(zip(e["frases"], esperadas)):
            w = pal[k:k + len(ps)]; a = w[0]["ini"]; b = w[-1]["ini"] + w[-1]["dur"]
            lim0 = (pal[k - 1]["ini"] + pal[k - 1]["dur"] + .06) if k else 0; lim1 = pal[k + len(ps)]["ini"] - .03 if k + len(ps) < len(pal) else len(x) / SR
            i0 = int(max(lim0, a - .12) * SR); i1 = int(min(lim1, b + .35) * SR); s0, s1 = silencios(x[i0:i1]); i1 = i0 + s1 + int(.05 * SR); i0 = max(0, i0 + s0 - int(.03 * SR))
            y = x[i0:i1].copy(); m = int(.008 * SR); y[:m] *= np.linspace(0, 1, m); m = int(.04 * SR); y[-m:] *= np.linspace(1, 0, m)
            for q, orig in zip(w, f[0].split()): PAL.append(dict(esc=e["id"], fr=j, p=orig, ini=round(t + q["ini"] - i0 / SR, 3), fin=round(t + q["ini"] + q["dur"] - i0 / SR, 3)))
            FR.append(dict(esc=e["id"], fr=j, txt=f[0], ini=round(t, 3), fin=round(t + len(y) / SR, 3))); pista.append(y); t += len(y) / SR
            sil = int(round(f[2] * SR)); pista.append(np.zeros(sil)); t += sil / SR; k += len(ps)
        ESC.append(dict(id=e["id"], titulo=e["titulo"], ini=round(t0, 3), fin=round(t, 3)))
    x = np.concatenate(pista); n = int(np.ceil(len(x) / SR * 30)); x = np.r_[x, np.zeros(int(n / 30 * SR) - len(x))]
    g = 10 ** (-1.5 / 20) / np.abs(x).max(); sf.write(R / "audio" / "pistas" / "voz.wav", x * g, SR, subtype="PCM_24")
    S = subtitulos(PAL, FR); motor = (R / "audio" / "voz" / "motor.txt").read_text().strip()
    (R / "guion" / "tiempos.json").write_text(json.dumps(dict(motor=motor, duracion=n / 30, cuadros=n, escenas=ESC, frases=FR, palabras=PAL, subs=S), ensure_ascii=False, indent=1))
    E = R / "entregables"; sf.write(E / ("narracion_dalia.wav" if motor == "azure" else "narracion_dalia_BORRADOR_edge.wav"), x * g, SR, subtype="PCM_24")
    h = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)) % 1000:03d}"
    (E / "subtitulos.srt").write_text("\n".join(f"{i + 1}\n{h(s['ini'])} --> {h(s['fin'])}\n" + "\n".join(s["lineas"]) + "\n" for i, s in enumerate(S)))
    print(f"{motor}: {n / 30:.2f} s, {n} cuadros"); [print(f"  escena {e['id']}  {e['ini']:6.2f}-{e['fin']:6.2f}  ({e['fin'] - e['ini']:.2f} s)") for e in ESC]


def subtitulos(PAL, FR):
    """Cortes por unidad de sentido, definidos a mano en guion/subtitulos.txt: una unidad por renglón, «/» separa las dos líneas."""
    L = [l.strip() for l in (R / "guion" / "subtitulos.txt").read_text().splitlines() if l.strip() and not l.startswith("#")]; k = 0; S = []
    for l in L:
        lin = [x.strip() for x in l.split("/")]; n = sum(len(x.split()) for x in lin); w = PAL[k:k + n]; assert [limpia(p["p"]) for p in w] == [limpia(x) for q in lin for x in q.split()], l
        S.append(dict(ini=w[0]["ini"], fin=w[-1]["fin"], lineas=lin, pal=[k, k + n], esc=w[0]["esc"])); k += n
    assert k == len(PAL), "sobran palabras sin subtítulo"
    for a, b in zip(S, S[1:]): a["fin"] = round(min(a["fin"] + .45, b["ini"] - .04) if b["ini"] - a["fin"] > .12 else b["ini"] - .01, 3)
    S[-1]["fin"] = round(S[-1]["fin"] + .6, 3)
    return S


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--motor", choices=["azure", "edge"]); a.add_argument("--solo-ssml", action="store_true"); a.add_argument("--solo-montar", action="store_true"); a.add_argument("--escenas", type=int, nargs="*"); a = a.parse_args()
    escribe_ssml()
    if not a.solo_ssml:
        if not a.solo_montar:
            if not a.motor: sys.exit("Indica --motor azure o --motor edge.")
            con_azure(a.escenas) if a.motor == "azure" else asyncio.run(con_edge(a.escenas))
        monta()
