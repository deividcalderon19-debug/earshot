/**
 * Prerrenderiza las tomas 3D a public/cache3d/<toma>/<cuadro global>.jpg.
 * Se puede interrumpir y reanudar: solo pinta los cuadros que faltan.
 *   node tools/tomas.mjs [toma,toma…] [muestras=5] [escala=0.74]
 */
import {existsSync, mkdirSync, readFileSync, renameSync, writeFileSync} from 'node:fs';
import path from 'node:path';
import {RAIZ, abre} from './lib_vista.mjs';

const lee = (f) => JSON.parse(readFileSync(path.join(RAIZ, 'src/data', f), 'utf8'));
const [solo = '', n = '5', escala = '0.74'] = process.argv.slice(2);
const TL = lee('timeline.json');
const ini = Object.fromEntries(TL.scenes.map((s) => [s.id, Math.round(s.from * TL.fps)]));
const orden = solo ? solo.split(',') : null;
const plan = lee('plan.json').filter((p) => !orden || orden.includes(p.id));
if (orden) plan.sort((a, b) => orden.indexOf(a.id) - orden.indexOf(b.id));

for (const p of plan) {
	const dir = path.join(RAIZ, 'public/cache3d', p.id);
	mkdirSync(dir, {recursive: true});
	const faltan = [];
	for (let g = Math.max(0, ini[p.escena] + Math.floor(p.de * TL.fps)); g <= Math.min(TL.totalFrames - 1, ini[p.escena] + Math.ceil(p.a * TL.fps)); g++) {
		const f = path.join(dir, `${String(g).padStart(5, '0')}.jpg`);
		if (!existsSync(f)) faltan.push([g, f]);
	}
	if (!faltan.length) continue;
	const T = Date.now();
	// una página por toma: al cerrarla se libera toda la memoria de la GPU por software
	const v = await abre(1080, 1920, 1, +escala);
	for (const [g, f] of faltan) {
		const b = await v.pags[0].evaluate(([a, t, m]) => window.pinta(a, t, m, 0.94), [p.id, (g - ini[p.escena]) / TL.fps, +n]);
		writeFileSync(`${f}.tmp`, Buffer.from(b, 'base64'));
		renameSync(`${f}.tmp`, f);
	}
	await v.cierra();
	const s = (Date.now() - T) / 1000;
	console.log(`${p.id}: ${faltan.length} cuadros en ${s.toFixed(0)} s (${(s / faltan.length).toFixed(2)} s/cuadro)`);
}
console.log('tomas completas');
