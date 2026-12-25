"""Guarda cada reconstrucción como archivo .blend editable, con materiales, luces y cámara animada.
python blender/guarda_modelos.py carpeta [escena …]   (sin escenas: todas)"""
import sys, math
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import escenas_a, escenas_b, escenas_c
from comun import _catmull, SOBRA
D = Path(sys.argv[1]).resolve(); D.mkdir(parents=True, exist_ok=True); hecho = set()
def guarda(toma, ojo, mira, fov=40, claves=3, estados=None, spp=None, lejos=20000, luces=4):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = spp or 64; s.render.resolution_x, s.render.resolution_y, s.render.fps = 1080, 1920, 30
    cam = s.camera
    if not cam: cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); s.collection.objects.link(cam); s.camera = cam
    cam.data.sensor_fit = "VERTICAL"; cam.data.clip_start = .05; cam.data.clip_end = lejos; fovs = fov if isinstance(fov, (list, tuple)) else [fov]; cam.rotation_mode = "QUATERNION"; s.frame_start, s.frame_end = 1, 121
    for k in range(13):
        u = k / 12; o, m = Vector(_catmull(ojo, u)), Vector(_catmull(mira, u)); cam.location = o; cam.rotation_quaternion = (o - m).to_track_quat("Z", "Y"); cam.data.angle = math.radians(float(_catmull([[f] for f in fovs], u)[0]))
        for q, c in ((cam, "location"), (cam, "rotation_quaternion"), (cam.data, "lens")): q.keyframe_insert(c, frame=1 + k * 10)
    f = D / f"{toma}.blend"; bpy.ops.wm.save_as_mainfile(filepath=str(f), compress=True, copy=True); print(toma, f"{f.stat().st_size / 1048576:.1f} MB", len(bpy.data.objects), "objetos", flush=True)
for m in (escenas_a, escenas_b, escenas_c): m.graba = guarda
import inspect
todas = {n: f for m in (escenas_a, escenas_b, escenas_c) for n, f in vars(m).items() if inspect.isfunction(f) and f.__module__ == m.__name__ and all(q.default is not q.empty for q in inspect.signature(f).parameters.values()) and ("graba(" in inspect.getsource(f) or n == "tren_convoy")}
if __name__ == "__main__":
    for n in sys.argv[2:] or todas: todas[n]()
