// Fotogramas sueltos de la composición, ya con textos: node tools/fotogramas.mjs salida.jpg [ancho] t1 t2 ...   (segundos; también "a:b:n")
// Reutiliza el paquete de out/paquete; con NUEVO=1 lo vuelve a generar.
import { existsSync, mkdirSync, rmSync } from "node:fs"; import path from "node:path"; import { bundle } from "@remotion/bundler"; import { openBrowser, renderStill, selectComposition } from "@remotion/renderer"; import sharp from "sharp";
const [, , sal, ancho, ...ts] = process.argv, W = Number(ancho), R = path.resolve(import.meta.dirname, ".."), paquete = process.env.PAQUETE ?? path.join(R, "out/paquete");
const T = ts.flatMap((x) => { if (!x.includes(":")) return [Number(x)]; const [a, b, n] = x.split(":").map(Number); return Array.from({ length: n }, (_, i) => a + ((b - a) * i) / (n - 1)); });
if (process.env.NUEVO || !existsSync(paquete)) { rmSync(paquete, { recursive: true, force: true }); mkdirSync(path.dirname(paquete), { recursive: true }); await bundle({ entryPoint: path.join(R, "src/index.ts"), outDir: paquete, publicDir: path.join(R, "public") }); }
if (T.length) {
  const chrome = process.env.REMOTION_CHROME ?? "/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell", o = { browserExecutable: existsSync(chrome) ? chrome : null, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 180000 };
  const b = await openBrowser("chrome", { browserExecutable: o.browserExecutable, chromiumOptions: o.chromiumOptions }), id = process.env.COMP ?? "ArteMesoamericano", inputProps = { audio: false }, comp = await selectComposition({ serveUrl: paquete, id, inputProps, puppeteerInstance: b, ...o });
  const ims = []; const uno = async (t) => { const { buffer } = await renderStill({ composition: comp, serveUrl: paquete, frame: Math.min(comp.durationInFrames - 1, Math.round(t * 30)), inputProps, puppeteerInstance: b, imageFormat: "jpeg", jpegQuality: 92, scale: 1, ...o, onBrowserLog: (l) => l.type === "error" && console.log(l.text.slice(0, 400)) }); return sharp(buffer).resize(W).toBuffer(); };
  const cola = T.map((t, i) => [t, i]); await Promise.all(Array.from({ length: Number(process.env.C ?? 2) }, async () => { for (let x; (x = cola.shift());) ims[x[1]] = await uno(x[0]); }));
  const H = Math.round((W * 16) / 9), n = Math.min(T.length, Number(process.env.N ?? 6)), f = Math.ceil(T.length / n);
  await sharp({ create: { width: n * (W + 4), height: f * (H + 4), channels: 3, background: "#444" } }).composite(ims.map((input, i) => ({ input, left: (i % n) * (W + 4), top: Math.floor(i / n) * (H + 4) }))).jpeg({ quality: 88 }).toFile(sal); await b.close({ silent: true });
}
