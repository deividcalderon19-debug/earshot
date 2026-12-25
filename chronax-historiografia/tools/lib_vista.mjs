/** Empaqueta las tomas 3D y las sirve a Chromium para verlas o renderizarlas fuera de Remotion. */
import {createServer} from 'node:http';
import {createReadStream, existsSync, statSync} from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {build} from 'esbuild';

export const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const req = createRequire('/opt/pw-browsers/');
const MIME = {'.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.glb': 'model/gltf-binary', '.json': 'application/json', '.bin': 'application/octet-stream', '.js': 'text/javascript'};

export const abre = async (w, h, n = 1, escala = 0.8) => {
	const out = await build({entryPoints: [path.join(RAIZ, 'src/three/vista.ts')], bundle: true, format: 'iife', write: false, logLevel: 'error', loader: {'.json': 'json'}});
	const js = out.outputFiles[0].text;
	const srv = createServer((q, s) => {
		const u = decodeURIComponent(new URL(q.url, 'http://x').pathname);
		if (u === '/') return s.writeHead(200, {'content-type': 'text/html'}).end('<!doctype html><body style="margin:0;background:#000"><script src="/v.js"></script>');
		if (u === '/v.js') return s.writeHead(200, {'content-type': 'text/javascript'}).end(js);
		const f = path.join(RAIZ, 'public', path.normalize(u));
		if (!f.startsWith(path.join(RAIZ, 'public')) || !existsSync(f) || !statSync(f).isFile()) return s.writeHead(404).end();
		s.writeHead(200, {'content-type': MIME[path.extname(f)] ?? 'application/octet-stream'});
		createReadStream(f).pipe(s);
	});
	await new Promise((r) => srv.listen(0, '127.0.0.1', r));
	let pw;
	try {
		pw = await import('playwright');
	} catch {
		pw = req('playwright');
	}
	const chromium = pw.chromium ?? pw.default.chromium;
	const nav = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
	const pags = [];
	for (let i = 0; i < n; i++) {
		const p = await nav.newPage({viewport: {width: 400, height: 700}});
		p.on('pageerror', (e) => console.error('[página]', e.message));
		p.on('console', (m) => ['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text()) && console.error('[consola]', m.text().slice(0, 600)));
		await p.goto(`http://127.0.0.1:${srv.address().port}/`);
		await p.evaluate(([a, b, e]) => window.prepara(a, b, e), [w, h, escala]);
		pags.push(p);
	}
	return {pags, cierra: async () => (await nav.close(), srv.close())};
};
