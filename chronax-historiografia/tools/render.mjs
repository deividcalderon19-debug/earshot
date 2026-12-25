/**
 * Render por tramos, reanudable: cada tramo de 90 cuadros queda en out/trozos/ y al final se unen en out/imagen.mp4 (sin audio).
 *   node tools/render.mjs [desde] [hasta]      cuadros globales; sin argumentos, todo el reel
 * Usa los cuadros de public/cache3d si existen (npm run tomas). Para rehacer un tramo se borra su archivo.
 */
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';

const N = 90;
const TOTAL = JSON.parse(fs.readFileSync('src/data/timeline.json', 'utf8')).totalFrames;
const [desde = 0, hasta = TOTAL] = process.argv.slice(2).map(Number);
const local = '/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell';
const browserExecutable = process.env.REMOTION_CHROME || (fs.existsSync(local) ? local : null);
const chromiumOptions = {gl: null}; // el compositor por software es varias veces más rápido que swangle sin GPU
const envVariables = {REMOTION_CACHE3D: fs.existsSync('public/cache3d') ? '1' : '0'};
const dir = 'out/trozos';
fs.mkdirSync(dir, {recursive: true});
const nombre = (i) => path.join(dir, `${String(i).padStart(5, '0')}.mp4`);
const pide = [];
for (let i = 0; i < TOTAL; i += N) if (i >= desde && Math.min(i + N, TOTAL) <= hasta && !fs.existsSync(nombre(i))) pide.push(i);

if (pide.length) {
	const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true});
	const comun = {serveUrl, browserExecutable, chromiumOptions, envVariables, inputProps: {sonido: false}, logLevel: 'error'};
	const composition = await selectComposition({...comun, id: 'Historiografia'});
	for (const i of pide) {
		const t = Date.now();
		const fin = Math.min(i + N, TOTAL) - 1;
		await renderMedia({...comun, composition, codec: 'h264', crf: 13, pixelFormat: 'yuv420p', muted: true, imageFormat: 'jpeg', jpegQuality: 94, concurrency: Number(process.env.HILOS || 4), frameRange: [i, fin], outputLocation: `${nombre(i)}.tmp.mp4`, timeoutInMilliseconds: 120000});
		fs.renameSync(`${nombre(i)}.tmp.mp4`, nombre(i));
		console.log(`tramo ${i}-${fin}: ${((Date.now() - t) / 1000).toFixed(0)} s`);
	}
}
const todos = [];
for (let i = 0; i < TOTAL; i += N) todos.push(nombre(i));
const faltan = todos.filter((f) => !fs.existsSync(f));
if (faltan.length) console.log(`faltan ${faltan.length} tramos de ${todos.length}`);
else {
	fs.writeFileSync('out/trozos/lista.txt', todos.map((f) => `file '${path.basename(f)}'`).join('\n'));
	execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-i', 'out/trozos/lista.txt', '-c', 'copy', 'out/imagen.mp4']);
	console.log('out/imagen.mp4 listo');
}
process.exit(0);
