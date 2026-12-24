"""Genera el patrón de fractura (celdas de Voronói) con el que se descubren algunas escenas -> src/data/fractura.json"""
import json, pathlib
import numpy as np
from scipy.spatial import Voronoi
from shapely.geometry import Polygon, box
from shapely import segmentize

W, H = 1080, 1920
r = np.random.default_rng(12)
p = []
while len(p) < 34:
    q = r.uniform([-60, -60], [W + 60, H + 60])
    if all(np.hypot(*(q - o)) > 215 for o in p):
        p.append(q)
    elif r.random() < .002:
        break
p = np.array(p)
lejos = np.array([[-4000, -4000], [5000, -4000], [-4000, 6000], [5000, 6000]])
v = Voronoi(np.vstack([p, lejos]))
sal = []
for i in range(len(p)):
    pol = Polygon(v.vertices[v.regions[v.point_region[i]]]).intersection(box(-140, -140, W + 140, H + 140))
    # borde irregular, igual para las dos celdas vecinas porque depende solo de la posición
    xy = np.array(segmentize(pol, 46).exterior.coords)[:-1]
    n = np.sin(xy[:, 0] * .071 + xy[:, 1] * .043) + np.sin(xy[:, 0] * .031 - xy[:, 1] * .087 + 2)
    m = np.sin(xy[:, 0] * .059 - xy[:, 1] * .067 + 1) + np.sin(xy[:, 0] * .093 + xy[:, 1] * .028 + 4)
    xy = xy + np.stack([n, m], 1) * 5.5
    c = xy.mean(0)
    sal.append({'c': [round(float(a), 1) for a in c], 'p': [[round(float(a), 1), round(float(b), 1)] for a, b in xy]})
json.dump(sal, open(pathlib.Path(__file__).resolve().parent.parent / 'src/data/fractura.json', 'w'))
print(len(sal), 'celdas')
