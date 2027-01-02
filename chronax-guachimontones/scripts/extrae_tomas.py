"""Tomas 3D en video de alta calidad. Sin argumentos recupera los cuadros en render/; con --empaca los comprime en tomas3d/."""
import json, subprocess, sys
from pathlib import Path
import shutil
R = Path(__file__).resolve().parent.parent; T, D = R / "tomas3d", R / "render"
if "--empaca" in sys.argv:
    T.mkdir(exist_ok=True)
    for d in sorted(D.iterdir()):
        I = sorted(f for f in d.glob("[0-9][0-9][0-9][0-9].png")) if d.is_dir() else []
        if not I or not (d / "camara.json").exists(): continue
        o = T / d.name; o.mkdir(exist_ok=True); [shutil.copy(f, o) for f in d.glob("*.json")]; (o / "cuadros.json").write_text(json.dumps([int(f.stem) for f in I]))
        if len(I) == 1: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(I[0]), "-q:v", "2", str(o / "0000.jpg")], check=True); continue
        (d / "lista.txt").write_text("".join(f"file '{f.name}'\nduration 0.0333333\n" for f in I))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(d / "lista.txt"), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-fps_mode", "passthrough", "-c:v", "libx264", "-preset", "slow", "-crf", "13", "-pix_fmt", "yuv444p", "-colorspace", "bt709", str(o / "toma.mp4")], check=True); print(d.name, len(I), (o / "toma.mp4").stat().st_size // 1024, "KB")
else:
    for o in sorted(T.iterdir()):
        d = D / o.name; d.mkdir(parents=True, exist_ok=True); [shutil.copy(f, d) for f in o.glob("*.json") if f.name != "cuadros.json"]; I = json.loads((o / "cuadros.json").read_text())
        if all((d / f"{i:04d}.png").exists() for i in I): continue
        if len(I) == 1: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(o / "0000.jpg"), str(d / "0000.png")], check=True); continue
        subprocess.run(["ffmpeg", "-v", "fatal", "-y", "-i", str(o / "toma.mp4"), "-vf", "scale=in_color_matrix=bt709:in_range=tv,setpts=N/25/TB", "-fps_mode", "passthrough", str(d / "q%04d.png")], check=True)
        Q = sorted(d.glob("q*.png"))[:len(I)]; assert len(Q) == len(I), o.name; [q.rename(d / f"{i:04d}.png") for q, i in zip(Q, I)]; [q.unlink() for q in d.glob("q*.png")]; print(o.name, len(I))
