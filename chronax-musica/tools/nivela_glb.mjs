// Nivela un escaneo que viene inclinado: aplica un cuaternión y un origen a todos los nodos raíz.
// Uso: node tools/nivela_glb.mjs modelo.glb giro.json   (giro.json = {"q":[x,y,z,w],"o":[x,y,z]})
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import fs from 'fs';
const [,, f, j] = process.argv; const { q, o } = JSON.parse(fs.readFileSync(j, 'utf8'));
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const d = await io.read(f), e = d.getRoot().listScenes()[0], hijos = e.listChildren();
const b = d.createNode('origen').setTranslation(o.map((v) => -v)), g = d.createNode('giro').setRotation(q).addChild(b);
for (const h of hijos) { e.removeChild(h); b.addChild(h); } e.addChild(g); await io.write(f, d); console.log('listo', f, hijos.length);
