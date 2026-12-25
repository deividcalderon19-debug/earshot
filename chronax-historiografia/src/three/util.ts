/** Carga de recursos y utilería común a las tomas. */
import * as THREE from 'three';
import {rng} from '../lib/random';
import {LENTE, type V3} from './motor';

export type Ctx = {url: (ruta: string) => string; motor: {r: THREE.WebGLRenderer}};

const bez = (x1: number, y1: number, x2: number, y2: number) => (x: number) => {
	if (x <= 0) return 0;
	if (x >= 1) return 1;
	let a = 0;
	let b = 1;
	for (let i = 0; i < 24; i++) {
		const m = (a + b) / 2;
		const X = 3 * (1 - m) * (1 - m) * m * x1 + 3 * (1 - m) * m * m * x2 + m * m * m;
		if (X < x) a = m;
		else b = m;
	}
	const m = (a + b) / 2;
	return 3 * (1 - m) * (1 - m) * m * y1 + 3 * (1 - m) * m * m * y2 + m * m * m;
};
export const curvas = {io: bez(0.65, 0, 0.35, 1), sal: bez(0.16, 1, 0.3, 1), ent: bez(0.55, 0, 1, 0.45), cine: bez(0.45, 0.05, 0.15, 1), sua: bez(0.33, 0, 0.2, 1), lin: (x: number) => Math.min(1, Math.max(0, x))};
export const pr = (t: number, a: number, b: number, e: (x: number) => number = curvas.io) => e((t - a) / (b - a));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const mix3 = (a: V3, b: V3, k: number): V3 => [mix(a[0], b[0], k), mix(a[1], b[1], k), mix(a[2], b[2], k)];
/** interpola por tramos: [[t, valor], ...] */
export const claves = <T extends number | V3>(t: number, ks: [number, T][], e: (x: number) => number = curvas.io): T => {
	if (t <= ks[0][0]) return ks[0][1];
	for (let i = 1; i < ks.length; i++) {
		if (t <= ks[i][0]) {
			const k = pr(t, ks[i - 1][0], ks[i][0], e);
			const a = ks[i - 1][1];
			const b = ks[i][1];
			return (typeof a === 'number' ? mix(a, b as number, k) : mix3(a, b as V3, k)) as T;
		}
	}
	return ks[ks.length - 1][1];
};

const cacheT = new Map<string, Promise<THREE.Texture>>();
export const textura = (c: Ctx, ruta: string, color = false, rep: [number, number] | null = null): Promise<THREE.Texture> => {
	const k = `${ruta}|${color}|${rep}`;
	let p = cacheT.get(k);
	if (!p) {
		p = new THREE.TextureLoader().loadAsync(c.url(ruta)).then((x) => {
			x.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace;
			x.wrapS = x.wrapT = THREE.RepeatWrapping;
			x.flipY = false; // convención glTF: v crece hacia abajo en la imagen
			x.anisotropy = 4;
			if (rep) x.repeat.set(...rep);
			return x;
		});
		cacheT.set(k, p);
	}
	return p;
};

/** cuadro de luces de estudio para los reflejos */
export const entorno = (c: Ctx, tono: 'museo' | 'exterior' | 'laboratorio' | 'fuego' = 'museo') => {
	const s = new THREE.Scene();
	const pal = {
		museo: ['#15110e', '#2a211a', 9, '#ffe2bd', '#8fa3b8'],
		exterior: ['#3a2c20', '#93a9bd', 7, '#ffdcae', '#a9c0d8'],
		laboratorio: ['#141a1d', '#2c363b', 7, '#eaf3ff', '#9fc4d8'],
		fuego: ['#0c0806', '#1a100a', 5, '#ff9a4a', '#33465c'],
	}[tono] as [string, string, number, string, string];
	const cup = new THREE.Mesh(
		new THREE.SphereGeometry(20, 24, 16),
		new THREE.ShaderMaterial({
			side: THREE.BackSide,
			uniforms: {a: {value: new THREE.Color(pal[0])}, b: {value: new THREE.Color(pal[1])}},
			vertexShader: 'varying vec3 p; void main(){p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
			fragmentShader: 'varying vec3 p; uniform vec3 a,b; void main(){gl_FragColor=vec4(mix(a,b,smoothstep(-.4,.9,p.y)),1.);}',
		}),
	);
	s.add(cup);
	const panel = (x: number, y: number, z: number, w: number, h: number, col: string, k: number) => {
		const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({color: new THREE.Color(col).multiplyScalar(k), side: THREE.DoubleSide}));
		m.position.set(x, y, z);
		m.lookAt(0, 0, 0);
		s.add(m);
	};
	panel(-9, 7, 6, 7, 9, pal[3], pal[2]);
	panel(10, 4, -3, 3, 11, pal[4], pal[2] * 0.6);
	panel(0, 13, -2, 9, 4, pal[3], pal[2] * 0.45);
	const g = new THREE.PMREMGenerator(c.motor.r);
	const rt = g.fromScene(s, 0.03, 0.1, 60);
	g.dispose();
	return rt.texture;
};

export const direccional = (col: string, int: number, pos: V3, mira: V3, radio: number, tam = 1536) => {
	const l = new THREE.DirectionalLight(col, int);
	l.position.set(...pos);
	l.target.position.set(...mira);
	l.castShadow = true;
	l.shadow.mapSize.set(tam, tam);
	Object.assign(l.shadow.camera, {left: -radio, right: radio, top: radio, bottom: -radio, near: 0.1, far: 80});
	l.shadow.bias = -0.0006;
	l.shadow.normalBias = 0.012;
	l.shadow.radius = 2;
	return l;
};
export const foco = (col: string, int: number, pos: V3, mira: V3, ang: number, tam = 1536, pen = 0.7) => {
	const l = new THREE.SpotLight(col, int, 0, ang, pen, 2);
	l.position.set(...pos);
	l.target.position.set(...mira);
	l.castShadow = true;
	l.shadow.mapSize.set(tam, tam);
	l.shadow.camera.near = 0.5;
	l.shadow.camera.far = 60;
	l.shadow.bias = -0.0004;
	l.shadow.normalBias = 0.012;
	l.shadow.radius = 2;
	return l;
};
export const pon = (s: THREE.Scene, l: THREE.DirectionalLight | THREE.SpotLight) => {
	s.add(l, l.target);
	return l;
};
/** luz de recorte sin sombra */
export const recorte = (col: string, int: number, pos: V3, mira: V3 = [0, 0, 0]) => {
	const l = new THREE.DirectionalLight(col, int);
	l.position.set(...pos);
	l.target.position.set(...mira);
	return l;
};

/** tubo de sección variable sobre una curva, con puntas cerradas */
export const tubo = (pts: THREE.Vector3[], radio: (s: number) => number, nl = 80, nr = 14, cerrada = false, uvR = 4) => {
	const cu = new THREE.CatmullRomCurve3(pts, cerrada);
	const fr = cu.computeFrenetFrames(nl, cerrada);
	const P: number[] = [];
	const U: number[] = [];
	const I: number[] = [];
	const q = new THREE.Vector3();
	for (let i = 0; i <= nl; i++) {
		const s = i / nl;
		cu.getPointAt(s, q);
		const r = Math.max(radio(s), 1e-4);
		for (let j = 0; j <= nr; j++) {
			const a = (j / nr) * Math.PI * 2;
			const x = Math.cos(a) * r;
			const y = Math.sin(a) * r;
			const N = fr.normals[i];
			const B = fr.binormals[i];
			P.push(q.x + N.x * x + B.x * y, q.y + N.y * x + B.y * y, q.z + N.z * x + B.z * y);
			U.push(s * uvR, j / nr);
		}
	}
	for (let i = 0; i < nl; i++)
		for (let j = 0; j < nr; j++) {
			const a = i * (nr + 1) + j;
			const b = a + nr + 1;
			I.push(a, a + 1, b, a + 1, b + 1, b);
		}
	const g = new THREE.BufferGeometry();
	g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
	g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2));
	g.setIndex(I);
	g.computeVertexNormals();
	// costura
	const n = g.attributes.normal;
	for (let i = 0; i <= nl; i++) {
		const a = i * (nr + 1);
		const b = a + nr;
		q.set(n.getX(a) + n.getX(b), n.getY(a) + n.getY(b), n.getZ(a) + n.getZ(b)).normalize();
		n.setXYZ(a, q.x, q.y, q.z);
		n.setXYZ(b, q.x, q.y, q.z);
	}
	return g;
};
export const v3 = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** motas de polvo a contraluz */
export const polvo = (n: number, caja: V3, centro: V3, tam: number, sem = 5, color = '#ffdcae', op = 0.5) => {
	const r = rng(sem);
	const base = new Float32Array(n * 3).map((_, i) => centro[i % 3] + (r() - 0.5) * caja[i % 3]);
	const fase = new Float32Array(n).map(() => r());
	const g = new THREE.BufferGeometry();
	g.setAttribute('position', new THREE.BufferAttribute(base, 3));
	g.setAttribute('fase', new THREE.BufferAttribute(fase, 1));
	const m = new THREE.ShaderMaterial({
		transparent: true,
		depthWrite: false,
		blending: THREE.AdditiveBlending,
		uniforms: {t: {value: 0}, s: {value: tam}, c: {value: new THREE.Color(color)}, op: {value: op}, foco: LENTE.foco, ap: LENTE.ap},
		vertexShader:
			'uniform float t,s,foco,ap; attribute float fase; varying float a; void main(){vec3 p=position; float f=fase*6.283; p+=vec3(sin(t*.35+f)*.35, sin(t*.23+f*2.)*.25+t*.04*(fase-.3), cos(t*.29+f*3.)*.35); vec4 q=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*q; float b=clamp(s*(.4+fase)*projectionMatrix[1][1]/-q.z,1.,26.); float co=abs(-q.z-foco)/-q.z*ap*projectionMatrix[1][1]*2.6; gl_PointSize=min(b+co,60.); a=min(1.,2.2*b*b/((b+co)*(b+co)))*(.3+.7*fase)*(.6+.4*sin(t*1.3+f*5.))*smoothstep(.3,1.5,-q.z);}',
		fragmentShader: 'uniform vec3 c; uniform float op; varying float a; void main(){float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(c*op*a*smoothstep(1.,.1,d),1.);}',
	});
	const p = new THREE.Points(g, m);
	p.frustumCulled = false;
	return {p, u: m.uniforms};
};

/** malla de alturas a partir de una retícula Float32; u, v siguen la imagen (v crece hacia +z) */
export const alturas = async (c: Ctx, ruta: string, nx: number, nz: number, ancho: number, fondo: number) => {
	const h = new Float32Array(await (await fetch(c.url(ruta))).arrayBuffer());
	const g = new THREE.PlaneGeometry(ancho, fondo, nx - 1, nz - 1);
	g.rotateX(-Math.PI / 2);
	const p = g.attributes.position;
	const u = g.attributes.uv;
	for (let i = 0; i < p.count; i++) {
		p.setY(i, h[i]);
		u.setY(i, 1 - u.getY(i));
	}
	const f = new THREE.BufferGeometry(); // otro tipo de geometría para que sí proyecte sombra
	f.setAttribute('position', p);
	f.setAttribute('uv', u);
	f.setIndex(g.index);
	f.computeVertexNormals();
	const en = (x: number, y: number) => {
		const i = Math.min(nx - 1, Math.max(0, Math.round(x * (nx - 1))));
		const j = Math.min(nz - 1, Math.max(0, Math.round(y * (nz - 1))));
		return h[j * nx + i];
	};
	return {g: f, en};
};

/** hoja de papel: plano vertical con la imagen derecha, listo para curvarse */
export const hoja = (w: number, h: number, nx = 1, ny = 1) => {
	const g = new THREE.PlaneGeometry(w, h, nx, ny);
	const u = g.attributes.uv;
	for (let i = 0; i < u.count; i++) u.setY(i, 1 - u.getY(i));
	return g;
};
