// Quita el piso del museo capturado en un escaneo: elimina los triángulos situados bajo un plano.
// node tools/quita_base.mjs entrada.glb salida.glb y [pendienteX pendienteZ]   (y, fracción del alto en el centro)
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { prune } from "@gltf-transform/functions";
const [, , ent, sal, Y, px = 0, pz = 0] = process.argv; await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }); const d = await io.read(ent);
const partes = d.getRoot().listNodes().filter((n) => n.getMesh()).flatMap((n) => n.getMesh().listPrimitives().map((p) => [n.getWorldMatrix(), p]));
const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; const mundo = (M, v) => [0, 1, 2].map((r) => M[r] * v[0] + M[4 + r] * v[1] + M[8 + r] * v[2] + M[12 + r]);
for (const [M, p] of partes) { const a = p.getAttribute("POSITION"); for (let i = 0; i < a.getCount(); i++) mundo(M, a.getElement(i, [])).forEach((x, k) => { mn[k] = Math.min(mn[k], x); mx[k] = Math.max(mx[k], x); }); }
const alto = mx[1] - mn[1], cx = (mn[0] + mx[0]) / 2, cz = (mn[2] + mx[2]) / 2; let antes = 0, desp = 0;
for (const [M, p] of partes) { const a = p.getAttribute("POSITION"), ix = p.getIndices(), src = ix ? ix.getArray() : Uint32Array.from({ length: a.getCount() }, (_, i) => i);
  const bajo = new Uint8Array(a.getCount()); for (let i = 0; i < bajo.length; i++) { const [x, y, z] = mundo(M, a.getElement(i, [])); bajo[i] = (y - mn[1]) / alto < Number(Y) + (Number(px) * (x - cx) + Number(pz) * (z - cz)) / alto ? 1 : 0; }
  const out = []; for (let i = 0; i < src.length; i += 3) if (!(bajo[src[i]] && bajo[src[i + 1]] && bajo[src[i + 2]])) out.push(src[i], src[i + 1], src[i + 2]); antes += src.length / 3; desp += out.length / 3;
  p.setIndices(d.createAccessor().setType("SCALAR").setArray(new Uint32Array(out)).setBuffer(d.getRoot().listBuffers()[0])); }
await d.transform(prune()); await io.write(sal, d); console.log(antes, "->", desp);
