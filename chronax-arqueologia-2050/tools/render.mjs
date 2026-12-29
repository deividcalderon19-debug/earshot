// Render final por tramos reanudables:  node tools/render.mjs [cuadros por tramo = 240]
// Cada tramo queda en out/tramos; si se interrumpe, al repetir la orden solo se hacen los que faltan.
// Con ULTIMOS=k un segundo proceso hace los k últimos tramos, del final hacia atrás, y no une nada.
// Con SOLO=3400,4000 hace únicamente los tramos que empiezan en esos cuadros, para repetir los corregidos.
// PAQUETE=nombre usa otra carpeta para el código empaquetado, útil si cambió src/ con un render en marcha.
// Al terminar une los tramos, añade la mezcla y deja el archivo para redes en entregables/.
import { execFileSync } from "node:child_process"; import { existsSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs"; import path from "node:path"; import { bundle } from "@remotion/bundler"; import { renderMedia, selectComposition } from "@remotion/renderer";
const R = path.resolve(import.meta.dirname, ".."), out = path.join(R, "out"), dir = path.join(out, "tramos"), paso = Number(process.argv[2] ?? 240); mkdirSync(dir, { recursive: true });
const paquete = path.join(out, process.env.PAQUETE ?? "paquete-final"); if (!existsSync(paquete)) await bundle({ entryPoint: path.join(R, "src/index.ts"), outDir: paquete, publicDir: path.join(R, "public"), symlinkPublicDir: true });
const chrome = process.env.REMOTION_CHROME ?? "/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell", o = { serveUrl: paquete, browserExecutable: existsSync(chrome) ? chrome : null, chromiumOptions: { gl: process.env.GL ?? "swangle" }, timeoutInMilliseconds: 180000, inputProps: { audio: false } };
const comp = await selectComposition({ ...o, id: "Reel" }), n = comp.durationInFrames, tramos = []; for (let a = 0; a < n; a += paso) tramos.push([a, Math.min(n, a + paso) - 1]);
const ultimos = Number(process.env.ULTIMOS ?? 0), solo = process.env.SOLO?.split(",").map(Number);
const aparta = (a) => path.join(dir, `${String(a).padStart(5, "0")}.enproceso`); for (const a of solo ?? []) writeFileSync(aparta(a), String(process.pid));      // los aparta para que otro proceso no los tome
for (const [a, b] of solo ? tramos.filter(([a]) => solo.includes(a)) : ultimos ? tramos.slice(-ultimos).reverse() : tramos) {
  const f = path.join(dir, `${String(a).padStart(5, "0")}.mp4`), aviso = f.replace(".mp4", ".enproceso"); if (existsSync(f)) continue; const t = Date.now(), tmp = f.replace(".mp4", `.parcial-${process.pid}.mp4`);
  if (existsSync(aviso) && !process.env.REPITE) try { const q = Number(readFileSync(aviso, "utf8")); process.kill(q, 0); if (q !== process.pid) continue; } catch { /* quedó de una corrida interrumpida */ } writeFileSync(aviso, String(process.pid));
  await renderMedia({ ...o, composition: comp, frameRange: [a, b], codec: "h264", crf: 14, pixelFormat: "yuv420p", colorSpace: "bt709", imageFormat: "jpeg", jpegQuality: 96, muted: true, concurrency: Number(process.env.C ?? 3), outputLocation: tmp, onBrowserLog: (l) => l.type === "error" && console.log("navegador:", l.text.slice(0, 300)) });
  renameSync(tmp, f); rmSync(aviso, { force: true }); console.log(`tramo ${a}-${b} de ${n}: ${((Date.now() - t) / 1000 / (b - a + 1)).toFixed(2)} s por cuadro`);
}
if (ultimos || solo) process.exit(0);
for (const [a] of tramos) while (!existsSync(path.join(dir, `${String(a).padStart(5, "0")}.mp4`))) await new Promise((r) => setTimeout(r, 5000));      // espera a los otros procesos
// tasa máxima de 2.7 Mb/s: el archivo queda por debajo de los 100 MB que admite GitHub
writeFileSync(path.join(dir, "lista.txt"), tramos.map(([a]) => `file '${String(a).padStart(5, "0")}.mp4'`).join("\n")); const ff = (...a) => execFileSync("ffmpeg", ["-y", "-v", "error", ...a], { stdio: "inherit" }); mkdirSync(path.join(R, "entregables"), { recursive: true });
ff("-f", "concat", "-safe", "0", "-i", path.join(dir, "lista.txt"), "-i", path.join(R, "public/audio/mezcla.flac"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slower", "-crf", "19", "-maxrate", "2700k", "-bufsize", "8100k", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", path.join(R, "entregables/chronax-arqueologia-2050.mp4"));
console.log("listo: entregables/chronax-arqueologia-2050.mp4");
