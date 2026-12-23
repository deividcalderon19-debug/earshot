// Hoja de contacto rápida del mundo 3D: node tools/hoja.mjs salida.jpg [ancho] t1 t2 ...   (también "a:b:n")
import { createRequire } from "node:module"; import http from "node:http"; import fs from "node:fs"; import path from "node:path";
import { build } from "esbuild"; import sharp from "sharp";
const require = createRequire("/"); let pw; try { pw = require("playwright"); } catch { pw = createRequire("/opt/node22/lib/node_modules/")("playwright"); }
const [, , out, ancho, ...ts] = process.argv; const W = Number(ancho), H = Math.round((W * 16) / 9); const extra = process.env.Q ?? "";
const T = ts.flatMap((x) => { if (!x.includes(":")) return [Number(x)]; const [a, b, n] = x.split(":").map(Number); return Array.from({ length: n }, (_, i) => a + ((b - a) * i) / (n - 1)); });
const R = path.resolve(import.meta.dirname, ".."); const js = (await build({ entryPoints: [R + "/tools/banco.ts"], bundle: true, write: false, format: "iife", loader: { ".json": "json" }, logLevel: "error" })).outputFiles[0].text;
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split("?")[0]); if (u === "/") return r.end('<body style="margin:0"><canvas></canvas><script src="/b.js"></script>'); if (u === "/b.js") return r.end(js); const f = R + u; fs.existsSync(f) ? fs.createReadStream(f).pipe(r) : (r.writeHead(404), r.end()); }).listen(0);
const b = await pw.chromium.launch({ executablePath: "/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell", args: ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const p = await b.newPage({ viewport: { width: W, height: H } }); p.on("console", (m) => /error|warn/i.test(m.type()) && !/GPU stall/.test(m.text()) && console.log(m.text().slice(0, 600))); p.on("pageerror", (e) => console.log("ERR", e.stack?.slice(0, 600)));
await p.goto(`http://localhost:${srv.address().port}/?w=${W}&${extra}`); await p.waitForFunction("window.cuadro"); const ims = [];
for (const t of T) { const r = await p.evaluate((x) => window.cuadro(x), t); if (process.env.V) console.log(t.toFixed(2), ...r); if (process.env.R) console.log(t.toFixed(2), await p.evaluate((x) => window.rot(x), t)); ims.push(await p.screenshot({ type: "jpeg", quality: 92 })); }
const n = Math.min(ims.length, Number(process.env.N ?? 6)), f = Math.ceil(ims.length / n);
await sharp({ create: { width: n * (W + 4), height: f * (H + 4), channels: 3, background: "#444" } }).composite(ims.map((input, i) => ({ input, left: (i % n) * (W + 4), top: Math.floor(i / n) * (H + 4) }))).jpeg({ quality: 88 }).toFile(out);
await b.close(); srv.close();
