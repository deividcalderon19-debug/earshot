"""Descarga y prepara relieve, costa, estados e imagen satelital para el mapa de la escena 2.

Fuentes: Terrain Tiles (AWS Open Data: SRTM, GMTED, ETOPO1), Natural Earth, Copernicus Sentinel-2 L2A (sentinel-cogs).
Salidas en datos/: occidente_dem.npy, tierra.png, jalisco.png, estados.png, valles_dem.npy, valles_color.jpg, geo.json
"""
import concurrent.futures as cf, gzip, io, json, math, sys
from pathlib import Path
import numpy as np, requests
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parent.parent; D = R / "datos"; D.mkdir(exist_ok=True)
S3 = "https://s3.amazonaws.com/elevation-tiles-prod"; S2 = "https://s3.us-west-2.amazonaws.com/sentinel-cogs/sentinel-s2-l2a-cogs"
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
ESCENAS = sys.argv[2:] if len(sys.argv) > 2 else []
# Sitio: coordenadas de la fotografía de La Iguana en Commons. Poblaciones: cabeceras municipales. Cumbre: máximo del relieve SRTM.
LUG = {"Guachimontones": (-103.836128, 20.694856), "Teuchitlán": (-103.8486, 20.6847), "Tequila": (-103.8361, 20.8833), "Volcán de Tequila": (-103.847, 20.787), "Guadalajara": (-103.3496, 20.6767), "Tepic": (-104.8946, 21.5042)}
ses = requests.Session()

def merc(lon, lat, z): n = 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

def occidente():
    z = 8; x0, y0 = merc(-110.5, 26.5, z); x1, y1 = merc(-97.5, 14.8, z); X0, Y0, X1, Y1 = int(x0), int(y0), int(x1), int(y1); dem = np.zeros(((Y1 - Y0 + 1) * 256, (X1 - X0 + 1) * 256), np.float32)
    def baja(xy):
        b = ses.get(f"{S3}/terrarium/{z}/{xy[0]}/{xy[1]}.png", timeout=40).content; a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(np.float32); return *xy, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    with cf.ThreadPoolExecutor(8) as ex:
        for x, y, a in ex.map(baja, [(x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1)]): dem[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = a
    np.save(D / "occidente_dem.npy", dem.astype(np.int16)); H, W = dem.shape; pix = lambda lon, lat: ((merc(lon, lat, z)[0] - X0) * 256, (merc(lon, lat, z)[1] - Y0) * 256)
    def dibuja(feats, nombre, linea=0):
        im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
        for f in feats:
            g = f["geometry"]; ps = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            for p in ps:
                for j, c in enumerate(p):
                    q = [pix(*k[:2]) for k in c]; d.line(q, fill=255, width=linea) if linea else d.polygon(q, fill=0 if j else 255)
        im.save(D / nombre)
    dibuja(ses.get(NE + "ne_10m_admin_0_countries.geojson", timeout=120).json()["features"], "tierra.png"); es = [f for f in ses.get(NE + "ne_10m_admin_1_states_provinces.geojson", timeout=120).json()["features"] if f["properties"].get("adm0_a3") == "MEX"]
    dibuja(es, "estados.png", 2); dibuja([f for f in es if f["properties"].get("iso_3166_2") == "MX-JAL"], "jalisco.png"); dibuja([f for f in es if f["properties"].get("iso_3166_2") == "MX-NAY"], "nayarit.png")
    return dict(z=z, X0=X0, Y0=Y0, W=W, H=H, lugares={k: pix(*v) for k, v in LUG.items()})

def valles():
    import rasterio
    from pyproj import Transformer
    from rasterio.warp import reproject, Resampling
    from rasterio.transform import from_origin
    from rasterio.vrt import WarpedVRT
    t = Transformer.from_crs(4326, 32613, always_xy=True); x0, y0, an, al = 600500, 2312000, 42000, 46000; tr = from_origin(x0, y0, 10, 10); w, h = an // 10, al // 10; dem = np.full((al // 30, an // 30), np.nan, np.float32)
    for n, la, lo in (("N20W104", 20, -104), ("N20W105", 20, -105)):
        a = np.frombuffer(gzip.decompress(ses.get(f"{S3}/skadi/{n[:3]}/{n}.hgt.gz", timeout=90).content), ">i2").reshape(3601, 3601).astype(np.float32); q = np.full_like(dem, np.nan)
        reproject(a, q, src_transform=from_origin(lo - .5 / 3600, la + 1 + .5 / 3600, 1 / 3600, 1 / 3600), src_crs="EPSG:4326", dst_transform=from_origin(x0, y0, 30, 30), dst_crs="EPSG:32613", resampling=Resampling.bilinear, src_nodata=-32768, dst_nodata=np.nan); dem = np.where(np.isnan(dem), q, dem)
    np.save(D / "valles_dem.npy", np.nan_to_num(dem).astype(np.float32)); color = np.zeros((3, h, w), np.uint8)
    for n in ESCENAS:
        u = f"/vsicurl/{S2}/13/Q/{n[7:9]}/{n[10:14]}/{int(n[14:16])}/{n}/TCI.tif"
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR"), rasterio.open(u) as s, WarpedVRT(s, crs="EPSG:32613", transform=tr, width=w, height=h, resampling=Resampling.bilinear) as v: a = v.read([1, 2, 3])
        color = np.where(color.sum(0) == 0, a, color)
    Image.fromarray(color.transpose(1, 2, 0)).save(D / "valles_color.jpg", quality=92)
    lug = {k: (t.transform(*v)[0] - x0, y0 - t.transform(*v)[1]) for k, v in LUG.items()}; vx, vy = (int(c // 30) for c in lug["Volcán de Tequila"]); q = dem[vy - 60:vy + 60, vx - 60:vx + 60]; j, i = np.unravel_index(np.nanargmax(q), q.shape); lug["Volcán de Tequila"] = ((vx - 60 + i + .5) * 30, (vy - 60 + j + .5) * 30); print("cumbre", float(np.nanmax(q)), "m")
    return dict(x0=x0, y0=y0, ancho=an, alto=al, escenas=ESCENAS, lugares={k: v for k, v in lug.items() if 0 < v[0] < an and 0 < v[1] < al})

if __name__ == "__main__":
    f = D / "geo.json"; g = json.loads(f.read_text()) if f.exists() else {}; n = sys.argv[1]; g[n] = globals()[n](); print(n, g[n]); f.write_text(json.dumps(g, indent=1, ensure_ascii=False))
