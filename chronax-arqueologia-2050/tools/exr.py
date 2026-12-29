"""lectura de los cuadros clave de Blender (EXR multicapa) y revelado común"""
import numpy as np, OpenEXR
def lee(f):
    with OpenEXR.File(str(f), separate_channels=True) as e:
        c = e.parts[0].channels if len(e.parts) == 1 else {k: v for p in e.parts for k, v in p.channels.items()}
        g = lambda s: next((np.array(v.pixels, np.float32) for k, v in c.items() if k.endswith(s)), None)
        r = [g("Combined." + q) for q in "RGB"]; a = g("Combined.A"); z = next((np.array(v.pixels, np.float32) for k, v in c.items() if "Depth" in k or k.endswith(".Z")), None)
    return np.stack(r, -1), a, z
def tono(x, ex=1.0):
    """curva fílmica suave (ajuste ACES de Narkowicz) y paso a sRGB"""
    x = np.maximum(x * ex * .72, 0); y = np.clip(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0, 1); return np.where(y < .0031308, y * 12.92, 1.055 * np.power(y, 1 / 2.4, dtype=np.float32) - .055)
if __name__ == "__main__":
    import sys, cv2
    for f in sys.argv[1:]:
        r, a, z = lee(f); cv2.imwrite(f[:-4] + ".jpg", (tono(r)[..., ::-1] * 255).astype("u1")); print(f, r.shape, None if a is None else (float(a.min()), float(a.max())), float(np.nanmin(z)), float(np.nanpercentile(z, 95)))
