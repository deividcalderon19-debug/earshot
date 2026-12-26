// Prepara un escaneo para el render: une vértices, simplifica a N triángulos y reduce texturas.
// Uso: node tools/optimizar_glb.mjs entrada.glb salida.glb [triángulos=150000] [textura=2048]
import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {metalRough, dedup, prune, simplify, weld, textureCompress, flatten, join} from '@gltf-transform/functions';
import {MeshoptSimplifier} from 'meshoptimizer';
import sharp from 'sharp';
const [,, inp, out, tris = '150000', tex = '2048'] = process.argv;
await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(inp);
const count = () => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((a, p) => a + (p.getIndices() ? p.getIndices().getCount() : p.getAttribute('POSITION').getCount()) / 3, 0);
for (const a of doc.getRoot().listAnimations()) a.dispose();
const n0 = count();
await doc.transform(metalRough(), dedup(), flatten(), weld());
const ratio = Math.min(1, Number(tris) / n0);
if (ratio < 1) await doc.transform(simplify({simplifier: MeshoptSimplifier, ratio, error: 0.02}));
await doc.transform(prune(), textureCompress({encoder: sharp, targetFormat: 'jpeg', quality: 88, resize: [Number(tex), Number(tex)]}));
await io.write(out, doc);
console.log(out.split('/').pop(), Math.round(n0), '->', Math.round(count()), 'tex', doc.getRoot().listTextures().length);
