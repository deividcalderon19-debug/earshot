"""Línea de tiempo a partir de la narración real: escenas, palabras y subtítulos.

Lee tools/narracion.json y audio-src/narracion/*.words.json. Escribe src/data/timeline.json,
entregables/subtitulos/*.srt (documental completo y un archivo por acto).
Uso: python tools/linea_tiempo.py
"""
import json, re, subprocess
from pathlib import Path

R = Path(__file__).resolve().parent.parent
FPS, INTRO, CARTA, ANTES, ENTRE, CIERRE, CREDITOS = 30, 8.0, 4.0, .55, .75, 8.0, 22.0
MAX = 33  # caracteres por línea
RESALTE = {
    "e01": "poblar cerámica maíz aldeas mesoamericanas", "e02": "olmecas Venta Cuicuilco intercambio", "e03": "Teotihuacan Albán Tikal Calakmul Palenque jeroglífica",
    "e04": "Occidente tiro ofrendas", "e05": "Cacaxtla Xochicalco Tula transformaciones", "e06": "Itzá purépechas Tzintzuntzan Mitla", "e07": "México-Tenochtitlan tributario Alianza diversidad",
    "e08": "1492 Colón Córdoba Grijalva", "e09": "1519 1521 alianzas viruela tlaxcaltecas", "e10": "1524 franciscanos Sahagún destrucción", "e11": "plata Zacatecas Guanajuato Chichimeca",
    "e12": "tributos epidemias nobles", "e13": "barroco africanas Juana Inés Cruz", "e14": "borbónica recaudación criollos", "e15": "1808 criolla napoleónica autonomía",
    "e16": "1810 Hidalgo Morelos Chilpancingo Apatzingán", "e17": "1821 Iguala Trigarante 1823", "e18": "1824 federal centralistas Anna", "e19": "1836 1845 1846 1848 Hidalgo",
    "e20": "Ayutla 1857 Reforma Estado", "e21": "Maximiliano Juárez 1867 deuda", "e22": "1867 1876 ferroviario", "e23": "Díaz ferrocarriles autoritario", "e24": "tierras Cananea Blanco Magón",
    "e25": "Madero 1910 1911 Zapata Ayala", "e26": "1913 Carranza Huerta 1917", "e27": "1925 Vasconcelos Cristera 1929", "e28": "Cárdenas 1934 1940 agrario 1938 petrolera", "e29": "1940 1960 industrial migración desigualdades",
    "e30": "1968 Tlatelolco endeudamiento 1982", "e31": "1982 1994 comercial desigualdades", "e32": "diversidad procesos pasado"}
FLOJAS = set("a al ante con contra de del desde durante e el en entre la las lo los más mediante para por que quien quienes se sin sobre su sus un una uno y o u como cuyo cuya sus fue entre muy no hacia tras".split())
items = json.loads((R / "tools/narracion.json").read_text())
limpia = lambda w: re.sub(r"[^\wáéíóúüñÁÉÍÓÚÜÑ-]", "", w)


punto = lambda t: t[-1] in ".;»" and not re.fullmatch(r"[A-Z]\.", t)


def reparte(W):
    """el servicio agrupa a veces varias palabras («1846 a 1848») en una sola marca: se reparte el tiempo"""
    o = []
    for w in W:
        p = w["w"].split(); q = [4 if x.isdigit() else 1 for x in p]; t = w["t"]
        for x, k in zip(p, q): d = w["d"] * k / sum(q); o.append(dict(t=t, d=d, w=x)); t += d
    return o


def corta(ws):
    """divide las palabras de una escena en subtítulos de una o dos líneas; programación dinámica"""
    n = len(ws); L = [len(w["text"]) for w in ws]
    def linea(i, j): return sum(L[i:j]) + j - i - 1
    def fin(j):
        if j == n: return 0
        t = ws[j - 1]["text"]; b = 0
        if punto(t): b = 0
        elif t[-1] in ",:": b = 6
        else: b = 34
        if limpia(t).lower() in FLOJAS: b += 90
        if t[0].isupper() and ws[j]["text"][0].isupper() and t[-1] not in ".,;:": b += 60
        return b
    mejor = [(0, None)] + [(1e9, None)] * n
    for j in range(1, n + 1):
        for i in range(max(0, j - 14), j):
            if any(punto(w["text"]) for w in ws[i:j - 1]): continue
            T = linea(i, j); d = ws[j - 1]["t1"] - ws[i]["t0"]; op = []
            if T <= MAX: op.append((22 if T < 18 else 8, j))
            for m in range(i + 1, j):
                a, b = linea(i, m), linea(m, j)
                if a <= MAX and b <= MAX: op.append((abs(a - b) * .9 + (40 if limpia(ws[m - 1]["text"]).lower() in FLOJAS else 0) + (45 if ws[m - 1]["text"][0].isupper() and ws[m]["text"][0].isupper() and ws[m - 1]["text"][-1] not in ",." else 0), m))
            if not op: continue
            c, m = min(op); c += fin(j) + (60 if d < 1.0 else 0) + (40 * (d - 4.4) if d > 4.4 else 0) + 7
            if mejor[i][0] + c < mejor[j][0]: mejor[j] = (mejor[i][0] + c, (i, m))
    out, j = [], n
    while j: i, m = mejor[j][1]; out.append([ws[i:m]] + ([ws[m:j]] if m < j else [])); j = i
    return out[::-1]


T, palabras, escenas, voz, cues, acto = 0.0, [], [dict(id="intro", acto=0, desde=0.0)], [], [], 0
T = INTRO
for it in items:
    if it["acto"] != acto and it["id"] != "e32": acto = it["acto"]; escenas.append(dict(id=f"c{acto}", acto=acto, desde=T)); T += CARTA
    ini = T; W = reparte(json.loads((R / f"audio-src/narracion/{it['id']}.words.json").read_text())); tx = it["texto"].split(); assert len(tx) == len(W), (it["id"], len(tx), len(W))
    base = ini + ANTES - W[0]["t"]; hl = set(RESALTE[it["id"]].split()); ws = []
    for s, w in zip(tx, W): ws.append(dict(scene=it["id"], text=s, t0=round(base + w["t"], 3), t1=round(base + w["t"] + max(w["d"], .08), 3), hl=limpia(s) in hl))
    palabras += ws; voz.append(dict(id=it["id"], file=f"{it['id']}.mp3", desde=round(base, 3), t0=ws[0]["t0"], t1=ws[-1]["t1"])); T = ws[-1]["t1"] + ENTRE; escenas.append(dict(id=it["id"], acto=it["acto"] if it["id"] != "e32" else 6, titulo=it["titulo"], desde=ini))
    for c in corta(ws): cues.append(dict(scene=it["id"], t0=c[0][0]["t0"], t1=c[-1][-1]["t1"], lines=[[dict(text=w["text"], hl=w["hl"], t0=w["t0"]) for w in l] for l in c]))
escenas.append(dict(id="cierre", acto=6, desde=T)); T += CIERRE; escenas.append(dict(id="creditos", acto=6, desde=T)); T += CREDITOS
for a, b in zip(escenas, escenas[1:] + [dict(desde=T)]): a["f0"], a["f1"] = round(a.pop("desde") * FPS), round((b["desde"] if "desde" in b else b["f0"]) * FPS)
for k, c in enumerate(cues): sig = cues[k + 1]["t0"] if k + 1 < len(cues) else 1e9; c["t1"] = round(min(c["t1"] + .5, sig - .04), 3)
(R / "src/data").mkdir(exist_ok=True); (R / "src/data/timeline.json").write_text(json.dumps(dict(fps=FPS, totalFrames=round(T * FPS), scenes=escenas, narration=voz, words=palabras, cues=cues), ensure_ascii=False, indent=0))
ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round((x % 1) * 1000)) % 1000:03d}"
D = R / "entregables/subtitulos"; D.mkdir(parents=True, exist_ok=True)
def srt(f, L, d=0.0): f.write_text("\n".join(f"{k}\n{ts(c['t0'] - d)} --> {ts(c['t1'] - d)}\n" + "\n".join(" ".join(w["text"] for w in l) for l in c["lines"]) + "\n" for k, c in enumerate(L, 1)))
srt(D / "mexico-un-viaje.srt", cues); act = {e["id"]: e["acto"] for e in escenas}  # la portadilla de cada episodio dura lo mismo que la del acto
for a in range(1, 6): c0 = next(e for e in escenas if e["id"] == f"c{a}")["f0"] / FPS; srt(D / f"acto-{a}.srt", [c for c in cues if act[c["scene"]] == a and c["scene"] != "e32"], c0)
print(f"total {T:.1f} s = {T // 60:.0f}:{T % 60:04.1f}; {len(cues)} subtítulos; línea más larga {max(sum(len(w['text']) + 1 for w in l) - 1 for c in cues for l in c['lines'])}")
