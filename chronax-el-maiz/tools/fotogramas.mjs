// Renderiza fotogramas sueltos para revisión, con un solo empaquetado.
// Uso: node tools/fotogramas.mjs <carpeta> <escala> <fotograma> [<fotograma> ...]
import path from 'node:path';
import fs from 'node:fs';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const [dir, scaleArg, ...frames] = process.argv.slice(2);
const scale = Number(scaleArg || 0.4);
const comp = process.env.COMP || 'ElMaiz';
const local = '/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell';
const browserExecutable = process.env.REMOTION_CHROME || (fs.existsSync(local) ? local : null);
fs.mkdirSync(dir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const composition = await selectComposition({serveUrl, id: comp, browserExecutable, chromiumOptions: {gl: 'swangle'}});
for (const f of frames) {
	const out = path.join(dir, `${comp}_${String(f).padStart(4, '0')}.jpg`);
	await renderStill({composition, serveUrl, frame: Number(f), output: out, imageFormat: 'jpeg', jpegQuality: 85, scale, browserExecutable, chromiumOptions: {gl: 'swangle'}});
	console.log(out);
}
