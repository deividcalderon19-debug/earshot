/** Página que pinta las tomas de mapa cuadro a cuadro fuera de Remotion (tools/mapas3d.mjs). */
import {advance, createRoot, extend} from '@react-three/fiber';
import * as THREE from 'three';
import {MAPAS} from '../mapas';
import {BASES} from '../lib/mapa';
import {Mapa3D, reloj, type Texs} from './Mapa3D';

extend(THREE as never);
const W = 1080;
const H = 1920;
const lienzo = document.createElement('canvas');
document.body.appendChild(lienzo);
let raiz: ReturnType<typeof createRoot> | null = null;
let gl: THREE.WebGLRenderer;
const tx = async (url: string) => {
	const t = await new THREE.TextureLoader().loadAsync(url);
	t.colorSpace = THREE.NoColorSpace;
	t.generateMipmaps = true;
	t.minFilter = THREE.LinearMipmapLinearFilter;
	t.anisotropy = url.includes('capas') ? 1 : 6;
	t.wrapS = THREE.ClampToEdgeWrapping;
	return t;
};
const carga = async (id: string): Promise<Texs> => {
	const m = MAPAS[id];
	const [base, bin, ...cs] = await Promise.all([tx(`/mapas/${m.base}.jpg`), fetch(`/mapas/${m.base}.bin`).then((r) => r.arrayBuffer()), ...(m.capas ?? []).map((c) => tx(`/mapas/capas/${c.id}.png`))]);
	const u = new Uint16Array(bin as ArrayBuffer);
	if (u.length !== BASES[m.base].w * BASES[m.base].h) throw new Error('alturas');
	return {base: base as THREE.Texture, alt: Float32Array.from(u, (v) => v / 10), capas: Object.fromEntries((m.capas ?? []).map((c, i) => [c.id, cs[i] as THREE.Texture]))};
};
const w = window as unknown as Record<string, unknown>;
w.abre = async (id: string) => {
	const tex = await carga(id);
	raiz = createRoot(lienzo);
	await raiz.configure({frameloop: 'never', dpr: 1, size: {width: W, height: H, top: 0, left: 0}, flat: true, linear: true, gl: (p) => (gl = new THREE.WebGLRenderer({...(p as object), canvas: lienzo, antialias: true, preserveDrawingBuffer: true}))});
	raiz.render(<><color attach="background" args={['#070B0E']} /><Mapa3D m={MAPAS[id]} tex={tex} /></>);
	await new Promise((r) => setTimeout(r, 120));
	advance(0);
	return gl.capabilities.maxTextures;
};
w.pinta = async (t: number) => {
	reloj.t = t;
	advance(t * 1000);
	const b = await new Promise<Blob>((r) => lienzo.toBlob((x) => r(x as Blob), 'image/jpeg', 0.94));
	const a = new Uint8Array(await b.arrayBuffer());
	let s = '';
	for (let i = 0; i < a.length; i += 32768) s += String.fromCharCode(...a.subarray(i, i + 32768));
	return btoa(s);
};
