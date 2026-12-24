/** Carga de recursos, materiales de arcilla y utilería común a las tomas. */
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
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

const cacheG = new Map<string, Promise<Record<string, THREE.BufferGeometry>>>();
/** geometrías de un GLB por nombre */
export const modelo = (c: Ctx, n: string) => {
	let p = cacheG.get(n);
	if (!p) {
		p = new GLTFLoader().loadAsync(c.url(`modelos/${n}.glb`)).then((g) => {
			const o: Record<string, THREE.BufferGeometry> = {};
			g.scene.traverse((x) => {
				if ((x as THREE.Mesh).isMesh) o[x.name || x.parent?.name || ''] = (x as THREE.Mesh).geometry;
			});
			return o;
		});
		cacheG.set(n, p);
	}
	return p;
};

export type OpMat = {rep?: [number, number]; tinte?: string; rug?: number; nor?: number; lado?: THREE.Side; env?: number};
export const pbr = async (c: Ctx, n: string, o: OpMat = {}) => {
	const rep = o.rep ?? null;
	const [map, normalMap, roughnessMap] = await Promise.all([textura(c, `tex/${n}-color.jpg`, true, rep), textura(c, `tex/${n}-normal.jpg`, false, rep), textura(c, `tex/${n}-rug.jpg`, false, rep)]);
	const m = new THREE.MeshStandardMaterial({map, normalMap, roughnessMap, roughness: o.rug ?? 1, metalness: 0, color: o.tinte ?? '#ffffff', side: o.lado ?? THREE.FrontSide});
	m.normalScale.set(o.nor ?? 1, -(o.nor ?? 1));
	m.envMapIntensity = o.env ?? 1;
	return m;
};

/** superficie mate barata para suelos y muros */
export const mate = async (c: Ctx, n: string, o: OpMat = {}) => {
	const [map, normalMap] = await Promise.all([textura(c, `tex/${n}-color.jpg`, true, o.rep ?? null), textura(c, `tex/${n}-normal.jpg`, false, o.rep ?? null)]);
	const m = new THREE.MeshLambertMaterial({map, normalMap, color: o.tinte ?? '#ffffff', side: o.lado ?? THREE.FrontSide});
	m.normalScale.set(o.nor ?? 1, -(o.nor ?? 1));
	return m;
};

export const malla = (g: THREE.BufferGeometry, m: THREE.Material, sombra = true) => {
	const x = new THREE.Mesh(g, m);
	x.castShadow = x.receiveShadow = sombra;
	return x;
};

/** vasija completa con sus tres superficies */
export const vasija = async (c: Ctx, n: string, o: {tex?: string; ext?: OpMat; inte?: OpMat} = {}) => {
	const [g, ext, inte] = await Promise.all([modelo(c, n), pbr(c, o.tex ?? n, o.ext), pbr(c, 'interior', o.inte)]);
	const G = new THREE.Group();
	for (const k in g) G.add(malla(g[k], k === 'int' ? inte : ext));
	return {g: G, ext, inte, geo: g};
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

/** ruido de valor 2D/3D determinista */
export const ruidoV = (semilla: number) => {
	const r = rng(semilla);
	const T = new Float32Array(4096).map(() => r() * 2 - 1);
	const h = (x: number, y: number, z: number) => T[(Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & 4095];
	const n3 = (x: number, y: number, z: number) => {
		const X = Math.floor(x);
		const Y = Math.floor(y);
		const Z = Math.floor(z);
		const s = (q: number) => q * q * (3 - 2 * q);
		const u = s(x - X);
		const v = s(y - Y);
		const w = s(z - Z);
		const L = (a: number, b: number, k: number) => a + (b - a) * k;
		return L(L(L(h(X, Y, Z), h(X + 1, Y, Z), u), L(h(X, Y + 1, Z), h(X + 1, Y + 1, Z), u), v), L(L(h(X, Y, Z + 1), h(X + 1, Y, Z + 1), u), L(h(X, Y + 1, Z + 1), h(X + 1, Y + 1, Z + 1), u), v), w);
	};
	const fbm = (x: number, y: number, z: number, o = 4) => {
		let a = 0.5;
		let s = 0;
		for (let i = 0; i < o; i++) {
			s += a * n3(x, y, z);
			x = x * 2.03 + 11.3;
			y = y * 2.03 + 5.1;
			z = z * 2.03 + 7.7;
			a *= 0.5;
		}
		return s;
	};
	return {n3, fbm};
};

/** superficie de terreno con altura f(x,z) */
export const terreno = (ancho: number, fondo: number, nx: number, nz: number, f: (x: number, z: number) => number, uvEsc = 0.12) => {
	const g = new THREE.PlaneGeometry(ancho, fondo, nx, nz);
	g.rotateX(-Math.PI / 2);
	const p = g.attributes.position;
	const uv = g.attributes.uv;
	for (let i = 0; i < p.count; i++) {
		const x = p.getX(i);
		const z = p.getZ(i);
		p.setY(i, f(x, z));
		uv.setXY(i, x * uvEsc, z * uvEsc);
	}
	g.computeVertexNormals();
	return g;
};

/** piedra o terrón: icosaedro deformado con UV por cara dominante */
export const piedra = (semilla: number, det = 3, asp = 0.28, uvEsc = 0.4) => {
	const g = new THREE.IcosahedronGeometry(1, det);
	const {fbm} = ruidoV(semilla);
	const r = rng(semilla);
	const e = [0.8 + r() * 0.4, 0.55 + r() * 0.35, 0.8 + r() * 0.4];
	const p = g.attributes.position;
	for (let i = 0; i < p.count; i++) {
		const x = p.getX(i);
		const y = p.getY(i);
		const z = p.getZ(i);
		const k = 1 + asp * fbm(x * 1.3 + 9, y * 1.3, z * 1.3, 4) * 1.6;
		p.setXYZ(i, x * k * e[0], y * k * e[1], z * k * e[2]);
	}
	return cajaUV(suaviza(g), uvEsc);
};
/** normales suaves para geometría sin índice, soldando por posición */
export const suaviza = (g: THREE.BufferGeometry) => {
	const p = g.attributes.position;
	const m = new Map<string, THREE.Vector3>();
	const a = new THREE.Vector3();
	const b = new THREE.Vector3();
	const c = new THREE.Vector3();
	const k = (i: number) => `${p.getX(i).toFixed(4)},${p.getY(i).toFixed(4)},${p.getZ(i).toFixed(4)}`;
	for (let i = 0; i < p.count; i += 3) {
		a.fromBufferAttribute(p, i);
		b.fromBufferAttribute(p, i + 1).sub(a);
		c.fromBufferAttribute(p, i + 2).sub(a);
		b.cross(c);
		for (let j = 0; j < 3; j++) {
			const q = k(i + j);
			const v = m.get(q);
			if (v) v.add(b);
			else m.set(q, b.clone());
		}
	}
	const n = new Float32Array(p.count * 3);
	for (let i = 0; i < p.count; i++) m.get(k(i))!.clone().normalize().toArray(n, i * 3);
	g.setAttribute('normal', new THREE.BufferAttribute(n, 3));
	return g;
};
export const cajaUV = (g: THREE.BufferGeometry, esc = 0.3) => {
	const G = g.index ? g.toNonIndexed() : g;
	const p = G.attributes.position;
	const uv = new Float32Array(p.count * 2);
	const a = new THREE.Vector3();
	const b = new THREE.Vector3();
	const c = new THREE.Vector3();
	for (let i = 0; i < p.count; i += 3) {
		a.fromBufferAttribute(p, i);
		b.fromBufferAttribute(p, i + 1).sub(a);
		c.fromBufferAttribute(p, i + 2).sub(a);
		b.cross(c);
		const x = Math.abs(b.x);
		const y = Math.abs(b.y);
		const z = Math.abs(b.z);
		for (let j = 0; j < 3; j++) {
			a.fromBufferAttribute(p, i + j);
			const [u, v] = x > y && x > z ? [a.z, a.y] : y > z ? [a.x, a.z] : [a.x, a.y];
			uv[(i + j) * 2] = u * esc;
			uv[(i + j) * 2 + 1] = v * esc;
		}
	}
	G.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
	return G;
};
/** caja con biselado irregular (piedra, adobe, madera) */
export const bloque = (w: number, h: number, d: number, sem = 1, asp = 0.02, uvEsc = 0.25, div = 10) => {
	const g = new THREE.BoxGeometry(w, h, d, div, div, div);
	const {fbm} = ruidoV(sem);
	const p = g.attributes.position;
	const r = Math.min(w, h, d) * 0.12;
	for (let i = 0; i < p.count; i++) {
		const v = [p.getX(i), p.getY(i), p.getZ(i)];
		const e = [w / 2 - r, h / 2 - r, d / 2 - r];
		const q = v.map((x, j) => Math.max(-e[j], Math.min(e[j], x)));
		const l = Math.hypot(v[0] - q[0], v[1] - q[1], v[2] - q[2]) || 1;
		const k = v.map((x, j) => q[j] + ((x - q[j]) / l) * Math.min(l, r));
		const n = 1 + asp * 3 * fbm(v[0] * 1.7 + sem, v[1] * 1.7, v[2] * 1.7);
		p.setXYZ(i, k[0] * n, k[1] * n, k[2] * n);
	}
	const G = cajaUV(g, uvEsc);
	G.computeVertexNormals();
	return suaviza(G);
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

/** haz de luz: cono con caída suave */
export const haz = (col: string, op: number, desde: V3, hasta: V3, r0: number, r1: number) => {
	const a = v3(...desde);
	const b = v3(...hasta);
	const L = a.distanceTo(b);
	const g = new THREE.CylinderGeometry(r0, r1, L, 48, 1, true);
	const m = new THREE.ShaderMaterial({
		transparent: true,
		depthWrite: false,
		side: THREE.DoubleSide,
		blending: THREE.AdditiveBlending,
		uniforms: {c: {value: new THREE.Color(col)}, op: {value: op}},
		vertexShader: 'varying vec3 n,v; varying float y; void main(){y=uv.y; vec4 q=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); v=normalize(-q.xyz); gl_Position=projectionMatrix*q;}',
		fragmentShader: 'varying vec3 n,v; varying float y; uniform vec3 c; uniform float op; void main(){float f=pow(abs(dot(normalize(n),normalize(v))),2.2); gl_FragColor=vec4(c*op*f*smoothstep(0.,.45,y)*mix(.35,1.,y),1.);}',
	});
	const x = new THREE.Mesh(g, m);
	x.position.copy(a).add(b).multiplyScalar(0.5);
	x.quaternion.setFromUnitVectors(v3(0, 1, 0), a.clone().sub(b).normalize());
	return x;
};

const RUIDO_GLSL = `
float h2(vec2 p){p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+vec2(1.,1.)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.1+3.)*.27+vn(p*4.3+7.)*.15;}`;

/** lenguas de fuego o humo: cuadros que miran a cámara, con vida cíclica y forma por ruido */
export const llamas = (n: number, o: {centro: V3; radio: number; alto: number; tam: number; vel?: number; sem?: number; humo?: boolean; color?: string; op?: number}) => {
	const r = rng(o.sem ?? 1);
	const g = new THREE.InstancedBufferGeometry();
	const q = new THREE.PlaneGeometry(1, 1);
	g.index = q.index;
	g.setAttribute('position', q.attributes.position);
	g.setAttribute('uv', q.attributes.uv);
	const a = new Float32Array(n * 4);
	const b = new Float32Array(n * 2);
	for (let i = 0; i < n; i++) {
		const an = r() * 6.283;
		const d = Math.sqrt(r()) * o.radio;
		a.set([Math.cos(an) * d, Math.sin(an) * d, r(), 0.6 + 0.8 * r()], i * 4);
		b.set([r() * 40, 1 - d / (o.radio + 1e-3)], i * 2);
	}
	g.setAttribute('a', new THREE.InstancedBufferAttribute(a, 4));
	g.setAttribute('b', new THREE.InstancedBufferAttribute(b, 2));
	g.instanceCount = n;
	const m = new THREE.ShaderMaterial({
		transparent: true,
		depthWrite: false,
		blending: o.humo ? THREE.NormalBlending : THREE.AdditiveBlending,
		uniforms: {t: {value: 0}, v: {value: o.vel ?? 1}, H: {value: o.alto}, S: {value: o.tam}, C: {value: new THREE.Vector3(...o.centro)}, op: {value: o.op ?? 1}, col: {value: new THREE.Color(o.color ?? '#8a8078')}},
		vertexShader: `uniform float t,v,H,S; uniform vec3 C; attribute vec4 a; attribute vec2 b; varying vec2 vU; varying float l,s;
			void main(){ l=fract(a.z+t*v*a.w); s=b.x+floor(a.z+t*v*a.w)*7.3; vU=uv;
				vec3 p=C+vec3(a.x*(1.-l*.55),l*H*(.55+.6*b.y),a.y*(1.-l*.55)); p.x+=sin(t*3.+s)*.10*l*S; 
				vec4 q=viewMatrix*vec4(p,1.); float e=S*(${o.humo ? '.45+l*1.5' : '(1.15-l*.75)*(.55+.6*b.y)'}); q.xy+=position.xy*vec2(e*${o.humo ? '1.' : '.62'},e*${o.humo ? '1.' : '1.5'}); gl_Position=projectionMatrix*q; }`,
		fragmentShader: `${RUIDO_GLSL} varying vec2 vU; varying float l,s; uniform float t,op; uniform vec3 col;
			void main(){ vec2 u=vU*2.-1.; ${
				o.humo
					? 'float d=length(u); float k=fb(u*1.6+vec2(s,s*.7-t*.35)); float al=smoothstep(1.,.15,d+(k-.45)*.9)*sin(l*3.1416)*op; gl_FragColor=vec4(col*(.55+k),al*.5);'
					: `float k=fb(vec2(u.x*1.7+s,u.y*1.3-t*2.6+s)); float w=mix(.78,.12,smoothstep(-1.,1.,u.y)); float d=abs(u.x+(k-.45)*.8*(u.y*.5+.6))/w; float al=smoothstep(1.,.0,d)*smoothstep(-1.,-.55,u.y)*smoothstep(1.,.25,u.y+(k-.4)*.8)*sin(min(l*1.25,1.)*3.1416);
					vec3 c=mix(vec3(1.0,.16,.02),vec3(1.0,.52,.12),smoothstep(.1,.6,al)); c=mix(c,vec3(1.,.86,.5),smoothstep(.55,1.,al)*(1.-l*.6)); gl_FragColor=vec4(c*al*op*1.5,1.);`
			} }`,
	});
	const x = new THREE.Mesh(g, m);
	x.frustumCulled = false;
	x.renderOrder = o.humo ? 2 : 3;
	return {x, u: m.uniforms};
};

/** leño: tubo curvo con corteza */
export const leno = (a: V3, b: V3, r0: number, sem: number) => {
	const {n3} = ruidoV(sem);
	const A = v3(...a);
	const B = v3(...b);
	const pts = [0, 0.25, 0.5, 0.75, 1].map((s) => A.clone().lerp(B, s).add(v3(n3(s * 3, sem, 0), n3(s * 3, sem, 5) * 0.6, n3(s * 3, sem, 9)).multiplyScalar(r0 * 0.7)));
	return tubo(pts, (s) => (s < 0.012 || s > 0.988 ? 0.001 : r0 * (1 + 0.22 * n3(s * 7, sem, 2))), 40, 12, false, 3);
};
/** instancias sencillas con matriz por elemento */
export const copias = (g: THREE.BufferGeometry, m: THREE.Material, ts: {p: V3; e?: V3 | number; r?: V3; c?: string}[]) => {
	const im = new THREE.InstancedMesh(g, m, ts.length);
	const M = new THREE.Matrix4();
	const Q = new THREE.Quaternion();
	const col = new THREE.Color();
	ts.forEach((t, i) => {
		Q.setFromEuler(new THREE.Euler(...(t.r ?? [0, 0, 0])));
		const e = t.e ?? 1;
		im.setMatrixAt(i, M.compose(v3(...t.p), Q, typeof e === 'number' ? v3(e, e, e) : v3(...e)));
		if (t.c) im.setColorAt(i, col.set(t.c));
	});
	im.castShadow = im.receiveShadow = true;
	return im;
};

export type OpTri = {esc?: number; relieve?: number; rug?: number; tinte?: string; env?: number; vcol?: boolean; /** usa la pose de reposo (atributos pb y nb) para fijar la textura */ pb?: boolean};
/** textura triplanar en espacio del objeto (o del atributo `pb`), con relieve por derivadas; para mallas sin UV */
export const triplanar = async (c: Ctx, n: string, o: OpTri = {}) => {
	const map = await textura(c, `tex/${n}-color.jpg`, true);
	const m = new THREE.MeshStandardMaterial({color: o.tinte ?? '#fff', roughness: o.rug ?? 0.85, vertexColors: o.vcol ?? false});
	m.envMapIntensity = o.env ?? 1;
	if (o.pb) Object.assign(m, {defines: {STANDARD: '', CON_PB: 1}});
	const u = {tri: {value: map}, eT: {value: o.esc ?? 0.5}, kT: {value: o.relieve ?? 0.02}};
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, u);
		sh.vertexShader = sh.vertexShader
			.replace('#include <common>', '#include <common>\nvarying vec3 vPb,vNb;\n#ifdef CON_PB\nattribute vec3 pb,nb;\n#endif')
			.replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef CON_PB\nvPb=pb; vNb=nb;\n#else\nvPb=position; vNb=normal;\n#endif');
		sh.fragmentShader = sh.fragmentShader
			.replace('#include <common>', '#include <common>\nvarying vec3 vPb,vNb; uniform sampler2D tri; uniform float eT,kT; vec3 wT; vec3 cTri(vec3 p){return texture2D(tri,p.zy*eT).rgb*wT.x+texture2D(tri,p.xz*eT+.37).rgb*wT.y+texture2D(tri,p.xy*eT+.71).rgb*wT.z;} float hTri(vec3 p){return dot(cTri(p),vec3(.3,.5,.2));}')
			.replace(
				'#include <map_fragment>',
				'wT=pow(abs(normalize(vNb)),vec3(4.)); wT/=wT.x+wT.y+wT.z; vec3 cT=cTri(vPb); float hT=dot(cT,vec3(.3,.5,.2)); diffuseColor.rgb*=cT;',
			)
			.replace(
				'#include <normal_fragment_maps>',
				'vec3 sX=dFdx(-vViewPosition),sY=dFdy(-vViewPosition); vec3 R1=cross(sY,normal),R2=cross(normal,sX); float dT=dot(sX,R1)*faceDirection; vec3 gT=sign(dT)*((hTri(vPb+dFdx(vPb))-hT)*R1+(hTri(vPb+dFdy(vPb))-hT)*R2); normal=normalize(abs(dT)*normal-kT*gT);',
			);
	};
	return m;
};
