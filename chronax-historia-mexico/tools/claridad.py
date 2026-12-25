"""Mide la claridad de cada plano detrás del pie y los subtítulos y escribe la intensidad de la franja oscura que los respalda.
python tools/claridad.py → src/data/claridad.json (usa los cuadros de public/cache)"""
import json
import cv2
import numpy as np

SAL = {}
for q in json.load(open("src/data/planos.json"))["planos"]:
    if q["tipo"] not in ("foto", "toma") or q.get("estilo") == "vitrina": continue
    k = 0.
    for x in (.05, .3, .5, .7, .95):
        im = cv2.imread(f"public/cache/{q['id']}/{int((q['n'] - 1) * x):05d}.jpg")
        if im is None or im.shape[:2] != (1920, 1080): continue
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        for z in (g[1330:1500, 130:950], g[1190:1330, 84:700]):
            k = max(k, (np.percentile(z, 80) - .6) * 1.7 + max(0., float(z.std()) - .14) * 1.4)
    if k > .08: SAL[q["id"]] = round(float(min(k, .74)), 2)
json.dump(SAL, open("src/data/claridad.json", "w"), indent=0); print(len(SAL), "planos con franja", SAL)
