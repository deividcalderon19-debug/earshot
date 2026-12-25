/** Hoja de contactos de una toma: node tools/vista.mjs TOMA t0,t1,... [ancho=360] [muestras=4] [salida=/tmp/vista.jpg] */
import {writeFileSync} from 'node:fs';
import {abre} from './lib_vista.mjs';

const [toma, ts, ancho = '360', n = '4', salida = '/tmp/vista.jpg', cols = '4'] = process.argv.slice(2);
const w = +ancho;
const h = Math.round((w * 16) / 9);
const v = await abre(w, h);
const t0 = Date.now();
const b64 = await v.pags[0].evaluate(([a, b, c, d]) => window.hoja(a, b, c, d), [toma, ts.split(',').map(Number), +n, +cols]);
writeFileSync(salida, Buffer.from(b64, 'base64'));
console.log(toma, 'listo en', ((Date.now() - t0) / 1000).toFixed(1), 's');
await v.cierra();
