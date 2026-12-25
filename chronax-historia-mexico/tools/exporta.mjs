// Exporta la lista de tomas de src/guion.ts a src/data/planos.json, que leen los programas de Python y el de mapas.
// SUAVE=1 acepta fotografías que aún no se han descargado (les asigna 1200 x 1500).
import {build} from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const R = path.resolve(import.meta.dirname, '..');
const J = JSON.parse(fs.readFileSync(`${R}/src/data/fotos.json`));
const F = process.env.SUAVE ? new Proxy(J, {}) : J;
const falta = new Set();
const out = `${R}/cache/guion.mjs`;
fs.mkdirSync(`${R}/cache`, {recursive: true});
if (process.env.SUAVE) for (const m of fs.readFileSync(`${R}/src/guion.ts`, 'utf8').matchAll(/foto: '([a-z0-9_]+)'/g)) if (!J[m[1]]) { falta.add(m[1]); F[m[1]] = {w: 1200, h: 1500, titulo: '', autor: '', fecha: '', licencia: '', url: '', corto: ''}; }
await build({entryPoints: [`${R}/src/guion.ts`], bundle: true, format: 'esm', outfile: out, logLevel: 'error', plugins: [{name: 'fotos', setup(b) { b.onLoad({filter: /fotos\.json$/}, () => ({contents: JSON.stringify(F), loader: 'json'})); }}]});
const {PLANOS, HISTORIA} = await import(pathToFileURL(out).href);
fs.writeFileSync(`${R}/src/data/planos.json`, JSON.stringify({fps: 30, planos: PLANOS}));
const c = {};
for (const p of PLANOS) c[p.tipo] = [(c[p.tipo]?.[0] ?? 0) + 1, (c[p.tipo]?.[1] ?? 0) + p.n];
console.log(PLANOS.length, 'tomas', c, 'más corta', Math.min(...PLANOS.map((p) => p.n)), 'más larga', Math.max(...PLANOS.map((p) => p.n)));
const K = new Set([...JSON.stringify(HISTORIA).matchAll(/"foto":"([a-z0-9_]+)"/g)].map((m) => m[1]));
for (const s of Object.values(HISTORIA)) for (const t of s.tomas) for (const x of [].concat(t.d?.fotos ?? [], t.d?.foto ?? [], t.d?.a ?? [])) K.add(typeof x === 'string' ? x : x.f);
const sin = [...K].filter((k) => !J[k] || falta.has(k));
if (sin.length) { console.log('faltan:', sin.join(' ')); if (!process.env.SUAVE) process.exit(1); }
