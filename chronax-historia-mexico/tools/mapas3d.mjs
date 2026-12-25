/** Pinta las tomas de mapa y globo cuadro a cuadro.
 *  node tools/mapas3d.mjs prueba salida/ id:t [id:t…]   → cuadros sueltos
 *  node tools/mapas3d.mjs tomas [parte/partes]          → public/cache/<toma>/00000.jpg, según src/data/planos.json */
import {build} from 'esbuild';
import {createReadStream, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync} from 'node:fs';
import {createServer} from 'node:http';
import {createRequire} from 'node:module';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MIME = {'.jpg': 'image/jpeg', '.png': 'image/png', '.bin': 'application/octet-stream'};
const abre = async () => {
	const out = await build({entryPoints: [path.join(RAIZ, 'src/three/vista.tsx')], bundle: true, format: 'iife', write: false, logLevel: 'error', jsx: 'automatic', define: {'process.env.NODE_ENV': '"production"'}, loader: {'.json': 'json'}});
	const js = out.outputFiles[0].text;
	const srv = createServer((q, s) => {
		const u = decodeURIComponent(new URL(q.url, 'http://x').pathname);
		if (u === '/') return s.writeHead(200, {'content-type': 'text/html'}).end('<!doctype html><body style="margin:0;background:#000"><script src="/v.js"></script>');
		if (u === '/v.js') return s.writeHead(200, {'content-type': 'text/javascript; charset=utf-8'}).end(js);
		const f = path.join(RAIZ, 'public', path.normalize(u));
		if (!f.startsWith(path.join(RAIZ, 'public')) || !existsSync(f) || !statSync(f).isFile()) return s.writeHead(404).end();
		s.writeHead(200, {'content-type': MIME[path.extname(f)] ?? 'application/octet-stream'});
		createReadStream(f).pipe(s);
	});
	await new Promise((r) => srv.listen(0, '127.0.0.1', r));
	const {chromium} = createRequire('/opt/pw-browsers/')('playwright');
	const nav = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
	const pagina = async () => {
		const p = await nav.newPage({viewport: {width: 400, height: 700}});
		p.on('pageerror', (e) => console.error('[página]', e.message));
		p.on('console', (m) => ['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && console.error('[consola]', m.text().slice(0, 900)));
		await p.goto(`http://127.0.0.1:${srv.address().port}/`);
		return p;
	};
	return {pagina, cierra: async () => (await nav.close(), srv.close())};
};
const [modo, ...args] = process.argv.slice(2);
const {pagina, cierra} = await abre();
if (modo === 'prueba') {
	const [dir, ...ts] = args;
	mkdirSync(dir, {recursive: true});
	let act = '', p;
	for (const x of ts) {
		const [id, t] = x.split(':');
		if (id !== act) { await p?.close(); p = await pagina(); await p.evaluate((i) => window.abre(i), id); act = id; }
		const t0 = Date.now();
		writeFileSync(path.join(dir, `${id}_${t}.jpg`), Buffer.from(await p.evaluate((v) => window.pinta(v), +t), 'base64'));
		console.log(id, t, Date.now() - t0, 'ms');
	}
} else {
	const [k, n] = (args[0] ?? '1/1').split('/').map(Number);
	const solo = args.slice(1);
	const {planos, fps} = JSON.parse(readFileSync(path.join(RAIZ, 'src/data/planos.json'), 'utf8'));
	const ms = planos.filter((q) => q.tipo === 'mapa' && (!solo.length || solo.includes(q.id)));
	for (const [i, q] of ms.entries()) {
		if (i % n !== k - 1) continue;
		const dir = path.join(RAIZ, 'public/cache', q.id);
		mkdirSync(dir, {recursive: true});
		if (readdirSync(dir).filter((f) => /^\d+\.jpg$/.test(f)).length >= (process.env.MITAD ? q.n / 2 : q.n)) continue;
		const p = await pagina();
		await p.evaluate((j) => window.abre(j), q.mapa);
		const t0 = Date.now();
		for (let f = 0; f < q.n; f++) {
			if (process.env.MITAD && f % 2 && f < q.n - 1) continue; // los impares los completa tools/intermedios.py
			const s = path.join(dir, `${String(f).padStart(5, '0')}.jpg`);
			if (existsSync(s)) continue;
			writeFileSync(`${s}.tmp`, Buffer.from(await p.evaluate((v) => window.pinta(v), (f / fps) * (q.ritmo ?? 1)), 'base64'));
			renameSync(`${s}.tmp`, s);
		}
		await p.close();
		console.log(q.id, q.n, ((Date.now() - t0) / 1000).toFixed(0), 's');
	}
}
await cierra();
