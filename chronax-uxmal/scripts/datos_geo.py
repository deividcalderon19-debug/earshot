"""Descarga y prepara el relieve, la costa y la imagen satelital de los mapas de la escena 2.

Fuentes: Terrain Tiles (AWS Open Data: SRTM, GMTED, ETOPO1), Natural Earth 1:50 m,
Copernicus Sentinel-2 L2A (colección abierta sentinel-cogs).
Salidas en datos/: mexico_dem.npy, mexico_mascara.png, puuc_dem.npy, puuc_color.jpg, geo.json
"""
import concurrent.futures as cf, gzip, io, json, math, sys
from pathlib import Path
import numpy as np, requests
from PIL import Image, ImageDraw
RAIZ = Path(__file__).resolve().parent.parent; D = RAIZ / "datos"; D.mkdir(exist_ok=True)
S3 = "https://s3.amazonaws.com/elevation-tiles-prod"
S2 = "https://s3.us-west-2.amazonaws.com/sentinel-cogs/sentinel-s2-l2a-cogs"
ESCENAS = ["16/Q/BH/2024/3/S2A_16QBH_20240329_0_L2A", "15/Q/ZC/2024/3/S2A_15QZC_20240329_0_L2A"]
UXMAL = (-89.7714, 20.3597)
ses = requests.Session()

def merc(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def mexico():
    z = 7
    x0, y0 = merc(-118.5, 33.5, z); x1, y1 = merc(-85.0, 13.5, z)
    X0, Y0, X1, Y1 = int(x0), int(y0), int(x1), int(y1)
    dem = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.float32)
    def baja(xy):
        x, y = xy
        b = ses.get(f"{S3}/terrarium/{z}/{x}/{y}.png", timeout=40).content
        a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(np.float32)
        return x, y, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    with cf.ThreadPoolExecutor(8) as ex:
        for x, y, a in ex.map(baja, [(x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1)]):
            dem[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a
    np.save(D / "mexico_dem.npy", dem.astype(np.int16))
    H, W = dem.shape
    pix = lambda lon, lat: ((merc(lon, lat, z)[0] - X0) * 256, (merc(lon, lat, z)[1] - Y0) * 256)
    NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    def mascara(features, nombre):
        im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
        for f in features:
            g = f["geometry"]; ps = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            for p in ps:
                d.polygon([pix(*c[:2]) for c in p[0]], fill=255)
                for h in p[1:]: d.polygon([pix(*c[:2]) for c in h], fill=0)
        im.save(D / nombre)
    pa = ses.get(NE + "ne_50m_admin_0_countries.geojson", timeout=60).json()["features"]
    mascara(pa, "tierra.png")
    mascara([f for f in pa if f["properties"]["ADM0_A3"] == "MEX"], "mexico.png")
    es = ses.get(NE + "ne_10m_admin_1_states_provinces.geojson", timeout=90).json()["features"]
    yuc = [f for f in es if f["properties"].get("iso_3166_2") == "MX-YUC"]
    mascara(yuc, "yucatan.png")
    return {"z": z, "X0": X0, "Y0": Y0, "W": W, "H": H, "uxmal_px": pix(*UXMAL)}

def puuc():
    import rasterio
    from pyproj import Transformer
    from rasterio.warp import reproject, Resampling
    from rasterio.transform import from_origin
    from rasterio.vrt import WarpedVRT
    t = Transformer.from_crs(4326, 32616, always_xy=True); ux, uy = t.transform(*UXMAL)
    an, al = 64000, 72000                      # metros
    x0, y0 = ux - an / 2, uy + al * 0.60        # Uxmal al 60 % del alto
    tr = from_origin(x0, y0, 20, 20); w, h = an // 20, al // 20
    dem = np.full((h // 2, w // 2), np.nan, np.float32)
    for n, lat, lon in (("N20W090", 20, -90), ("N19W090", 19, -90), ("N20W091", 20, -91), ("N19W091", 19, -91)):
        r = ses.get(f"{S3}/skadi/{n[:3]}/{n}.hgt.gz", timeout=90)
        a = np.frombuffer(gzip.decompress(r.content), ">i2").reshape(3601, 3601).astype(np.float32)
        tmp = np.full_like(dem, np.nan)
        reproject(a, tmp, src_transform=from_origin(lon - .5 / 3600, lat + 1 + .5 / 3600, 1 / 3600, 1 / 3600), src_crs="EPSG:4326",
                  dst_transform=from_origin(x0, y0, 40, 40), dst_crs="EPSG:32616", resampling=Resampling.bilinear,
                  src_nodata=-32768, dst_nodata=np.nan)
        dem = np.where(np.isnan(dem), tmp, dem)
    np.save(D / "puuc_dem.npy", np.nan_to_num(dem).astype(np.float32))
    color = np.zeros((3, h, w), np.uint8)
    for e in ESCENAS:
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"), rasterio.open(f"/vsicurl/{S2}/{e}/TCI.tif") as src:
            with WarpedVRT(src, crs="EPSG:32616", transform=tr, width=w, height=h, resampling=Resampling.average) as v:
                a = v.read([1, 2, 3])
        falta = color.sum(0) == 0
        color = np.where(falta, a, color)
    Image.fromarray(color.transpose(1, 2, 0)).save(D / "puuc_color.jpg", quality=92)
    lugares = {"Uxmal": UXMAL, "Kabah": (-89.6467, 20.2483), "Ticul": (-89.5339, 20.3953), "Santa Elena": (-89.6444, 20.3297), "Muna": (-89.7119, 20.4847)}
    return {"x0": x0, "y0": y0, "ancho": an, "alto": al, "lugares": {k: [(t.transform(*v)[0] - x0), (y0 - t.transform(*v)[1])] for k, v in lugares.items()}}

if __name__ == "__main__":
    f = D / "geo.json"; g = json.loads(f.read_text()) if f.exists() else {}
    for n in sys.argv[1:] or ["mexico", "puuc"]:
        g[n] = globals()[n](); print(n, g[n], flush=True); f.write_text(json.dumps(g, indent=1, ensure_ascii=False))
