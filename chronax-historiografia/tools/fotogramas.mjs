/**
 * Fotogramas sueltos para revisión, con un solo empaquetado y varias pestañas.
 *   node tools/fotogramas.mjs <carpeta> <escala> s3:5.5 s3:7 …   (escena:segundos, o número de cuadro)
 * COMP=Portada cambia la composición.
 */
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const [dir, esc, ...pide] = process.argv.slice(2);
const TL = JSON.parse(fs.readFileSync('src/data/timeline.json', 'utf8'));
const ini = Object.fromEntries(TL.scenes.map((s) => [s.id, Math.round(s.from * TL.fps)]));
const cuadros = pide.map((x) => (x.includes(':') ? ini[x.split(':')[0]] + Math.round(+x.split(':')[1] * TL.fps) : +x));
const local = '/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell';
const browserExecutable = process.env.REMOTION_CHROME || (fs.existsSync(local) ? local : null);
const chromiumOptions = {gl: null}; // el compositor por software es varias veces más rápido que swangle sin GPU
fs.mkdirSync(dir, {recursive: true});
const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => k.startsWith('REMOTION_')));
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true});
const nav = await openBrowser('chrome', {browserExecutable, chromiumOptions});
const id = process.env.COMP || 'Historiografia';
const comun = {serveUrl, browserExecutable, chromiumOptions, puppeteerInstance: nav, inputProps: {sonido: false}, envVariables: env};
const composition = await selectComposition({...comun, id});
let i = 0;
await Promise.all(
	Array.from({length: 3}, async () => {
		while (i < cuadros.length) {
			const j = i++;
			await renderStill({...comun, composition, frame: cuadros[j], output: path.join(dir, `${String(j).padStart(2, '0')}_${pide[j].replace(':', '-')}.jpg`), imageFormat: 'jpeg', jpegQuality: 88, scale: +esc});
		}
	}),
);
await nav.close({silent: true});
