// Renderiza fotogramas sueltos para revisión: node tools/stills.mjs <salida> <frame> [<frame>...]
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";

const [outDir, ...frames] = process.argv.slice(2);
const scale = Number(process.env.SCALE ?? 0.5);
const comp = process.env.COMP ?? "MuralReel";
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), publicDir: path.resolve("public") });
const browser = await openBrowser("chrome", { browserExecutable: process.env.REMOTION_CHROME ?? null });
const composition = await selectComposition({ serveUrl, id: comp, puppeteerInstance: browser });
for (const f of frames.length ? frames : ["0"]) {
  const output = path.resolve(outDir, `${comp}_${String(f).padStart(5, "0")}.jpg`);
  await renderStill({ composition, serveUrl, output, frame: Number(f), scale, imageFormat: "jpeg", jpegQuality: 88, puppeteerInstance: browser });
  console.log("ok", output);
}
await browser.close({ silent: true });
