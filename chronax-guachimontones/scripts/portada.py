"""Portada vertical: la pregunta sobre la fotografía del Círculo 2 desde la loma (Tlatollotl, CC BY-SA 4.0)."""
import numpy as np, cv2
import grafica as G
from grafica import CREMA, W, H
from montaje import foto, LOMA_CX, LOMA_CY, R

im = foto("loma", LOMA_CX, LOMA_CY, 1.20, W / 2, 1010).astype(np.float32); y = np.arange(H, dtype=np.float32)
k = np.clip((900 - y) / 620, 0, 1); im *= (1 - .58 * k * k * (3 - 2 * k))[:, None, None]; k = np.clip((y - 1250) / 560, 0, 1); im *= (1 - .62 * k * k * (3 - 2 * k))[:, None, None]
G.escribe(im, "¿Había voladores en", W / 2, 330, "cg", 108, CREMA, 1, sombra=.95); w = 124
while G.ancho("Guachimontones?", "cg", w) > 930: w -= 2
G.escribe(im, "Guachimontones?", W / 2, 448, "cg", w, CREMA, 1, sombra=.95); G.escribe(im, "Teuchitlán, Jalisco", W / 2, 612, "ci", 60, CREMA, .95, sombra=.95); G.escribe(im, "CHRONAX", W / 2, 1560, "cg", 64, CREMA, 1, 12, sombra=.9)
im = G.acabado(im, 0); cv2.imwrite(str(R / "entregables" / "portada.jpg"), (np.clip(im, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print("portada")
