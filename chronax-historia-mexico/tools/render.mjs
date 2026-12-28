/** Render por tramos, reanudable.
 *  node tools/render.mjs tramos [desde] [hasta]     documental sin audio → out/trozos/*.mp4 y, cuando están todos, out/imagen.mp4
 *  node tools/render.mjs pieza <Composición> <salida.mp4> [props JSON]
 *  node tools/render.mjs cuadros <carpeta> <n,n,n…> [Composición] [escala]
 *  node tools/render.mjs portada <salida.png> | miniatura <salida.png>
 *  node tools/render.mjs cortes                      cortes del avance → src/data/avance_cortes.json
 *  Para rehacer un tramo se borra su archivo. */
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderMedia, renderStill, selectComposition} from '@remotion/renderer';

const R = path.resolve(import.meta.dirname, '..');
process.chdir(R);
const N = 90;
const [modo = 'tramos', ...a] = process.argv.slice(2);
const local = '/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell';
const browserExecutable = process.env.REMOTION_CHROME || (fs.existsSync(local) ? local : null);
const chromiumOptions = {gl: null};
const serveUrl = process.env.PAQUETE && fs.existsSync(process.env.PAQUETE) ? process.env.PAQUETE : await bundle({entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true, outDir: process.env.PAQUETE || undefined});
const comun = {serveUrl, browserExecutable, chromiumOptions, logLevel: 'error', timeoutInMilliseconds: 120000};
const video = {codec: 'h264', crf: 13, pixelFormat: 'yuv420p', muted: true, imageFormat: 'jpeg', jpegQuality: 94, concurrency: Number(process.env.HILOS || 4)};
const TOTAL = JSON.parse(fs.readFileSync('src/data/timeline.json', 'utf8')).totalFrames;
if (modo === 'tramos') {
	const [desde = 0, hasta = TOTAL] = a.map(Number);
	fs.mkdirSync('out/trozos', {recursive: true});
	const nombre = (i) => `out/trozos/${String(i).padStart(5, '0')}.mp4`;
	const inputProps = {sonido: false};
	const composition = await selectComposition({...comun, id: 'Documental', inputProps});
	for (let i = 0; i < TOTAL; i += N) {
		if (i < desde || Math.min(i + N, TOTAL) > hasta || fs.existsSync(nombre(i))) continue;
		const t = Date.now();
		const tmp = `${nombre(i)}.tmp.mp4`;
		await renderMedia({...comun, ...video, composition, inputProps, frameRange: [i, Math.min(i + N, TOTAL) - 1], outputLocation: tmp});
		fs.renameSync(tmp, nombre(i));
		console.log(`tramo ${i}: ${((Date.now() - t) / 1000).toFixed(0)} s`);
	}
	const todos = Array.from({length: Math.ceil(TOTAL / N)}, (_, k) => nombre(k * N));
	const faltan = todos.filter((f) => !fs.existsSync(f));
	if (faltan.length) console.log(`faltan ${faltan.length} tramos de ${todos.length}`);
	else {
		fs.writeFileSync('out/trozos/lista.txt', todos.map((f) => `file '${path.basename(f)}'`).join('\n'));
		execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-i', 'out/trozos/lista.txt', '-c', 'copy', 'out/imagen.mp4']);
		console.log('out/imagen.mp4 listo');
	}
} else if (modo === 'pieza') {
	const [id, sal, props = '{}'] = a;
	const inputProps = JSON.parse(props);
	const composition = await selectComposition({...comun, id, inputProps});
	await renderMedia({...comun, ...video, composition, inputProps, outputLocation: sal});
	console.log(sal);
} else if (modo === 'cuadros') {
	const [dir, lista, id = 'Documental', escala = '0.5'] = a;
	fs.mkdirSync(dir, {recursive: true});
	const inputProps = {sonido: false};
	const composition = await selectComposition({...comun, id, inputProps});
	const nav = await openBrowser('chrome', {browserExecutable, chromiumOptions});
	const cola = lista.split(',').map(Number);
	await Promise.all(Array.from({length: 2}, async () => {
		while (cola.length) {
			const f = cola.shift();
			await renderStill({...comun, puppeteerInstance: nav, composition, inputProps, frame: f, imageFormat: 'jpeg', jpegQuality: 88, scale: Number(escala), output: `${dir}/${String(f).padStart(5, '0')}.jpg`}).catch((e) => console.log('ERROR', f, String(e.message).slice(0, 300)));
		}
	}));
	await nav.close({silent: true});
} else if (modo === 'cortes') {
	const c = await selectComposition({...comun, id: 'Avance'});
	fs.writeFileSync('src/data/avance_cortes.json', JSON.stringify(c.defaultProps.cortes));
} else if (modo === 'miniatura') {
	const composition = await selectComposition({...comun, id: 'Miniatura'});
	await renderStill({...comun, composition, imageFormat: 'png', scale: 1.5, output: a[0]});
} else if (modo === 'portada') {
	const composition = await selectComposition({...comun, id: 'Portada'});
	await renderStill({...comun, composition, imageFormat: 'png', output: a[0]});
}
process.exit(0);
