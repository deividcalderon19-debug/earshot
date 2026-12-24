/** Escena 7. Laboratorio, electrones atrapados en el cristal y lectura de la luz al calentar la muestra. */
import * as THREE from 'three';
import {cue} from '../../lib/cues';
import {rng} from '../../lib/random';
import type {Camara, Escena, V3} from '../motor';
import {copias, curvas, entorno, foco, malla, mix, modelo, pbr, piedra, polvo, pon, pr, recorte, tubo, v3, vasija, type Ctx} from '../util';

const metal = (c: string, r = 0.35, m = 0.9) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m});
const plast = (c: string, r = 0.5) => new THREE.MeshStandardMaterial({color: c, roughness: r});
const caja = (w: number, h: number, d: number, m: THREE.Material, p: V3, ry = 0, r = 0.08) => {
	const g = new THREE.BoxGeometry(w, h, d, 6, 6, 6);
	const q = g.attributes.position;
	for (let i = 0; i < q.count; i++) {
		const v = [q.getX(i), q.getY(i), q.getZ(i)];
		const e = [w / 2 - r, h / 2 - r, d / 2 - r];
		const k = v.map((x, j) => Math.max(-e[j], Math.min(e[j], x)));
		const l = Math.hypot(v[0] - k[0], v[1] - k[1], v[2] - k[2]) || 1;
		q.setXYZ(i, ...(v.map((x, j) => k[j] + ((x - k[j]) / l) * r) as V3));
	}
	g.computeVertexNormals();
	const o = malla(g, m);
	o.position.set(...p);
	o.rotation.y = ry;
	return o;
};
const cil = (r0: number, r1: number, h: number, m: THREE.Material, p: V3, rot: V3 = [0, 0, 0], seg = 40) => {
	const o = malla(new THREE.CylinderGeometry(r0, r1, h, seg), m);
	o.position.set(...p);
	o.rotation.set(...rot);
	return o;
};

export const e7a = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'laboratorio');
	s.environmentIntensity = 0.5;
	const [ge, ext, inte, canto, urna, olla, bot, caj] = await Promise.all([modelo(c, 'tep-urna'), pbr(c, 'urna', {nor: 0.5}), pbr(c, 'interior'), pbr(c, 'canto'), vasija(c, 'urna', {ext: {nor: 0.5}}), vasija(c, 'olla'), vasija(c, 'botellon'), vasija(c, 'cajete')]);
	const blanco = plast('#7f888b', 0.42);
	const gris = plast('#5b6366', 0.5);
	const negro = plast('#15181a', 0.38);
	const ac = metal('#aab2b5', 0.28);
	s.add(caja(20, 0.4, 8, plast('#8d9496', 0.32), [0, -0.2, 0]));
	const pared = malla(new THREE.PlaneGeometry(60, 30), plast('#39464b', 0.9));
	pared.position.set(0, 6, -9);
	s.add(pared);
	// anaqueles con piezas y cajas de archivo
	const ana = plast('#2c3437', 0.6);
	for (const y of [3.4, 7.2, 11]) s.add(caja(22, 0.18, 2.4, ana, [0, y, -7.4]));
	const r = rng(4);
	const carton = ['#8a6a48', '#9a7a56', '#7b5d3e', '#a88a64'];
	for (let i = 0; i < 14; i++) {
		const x = -9 + i * 1.5 + r() * 0.2;
		if (i % 4 !== 2) {
			const h = 1.5 + r() * 1.1;
			s.add(caja(1.25, h, 1.7, plast(carton[i % 4], 0.9), [x, 3.5 + h / 2, -7.4], (r() - 0.5) * 0.1, 0.03));
			s.add(caja(0.6, 0.34, 0.02, plast('#e8e2d2', 0.8), [x, 3.5 + h * 0.55, -6.52], 0, 0.008));
		}
	}
	const pone = (g: THREE.Object3D, p: V3, e: number, ry = 0) => {
		g.position.set(...p);
		g.scale.setScalar(e);
		g.rotation.y = ry;
		s.add(g);
	};
	pone(urna.g, [-1.5, 7.3, -7.2], 0.8);
	pone(olla.g, [1.4, 7.3, -7.2], 1.0);
	pone(bot.g, [3.4, 7.3, -7.2], 1.05);
	pone(caj.g, [-3.7, 7.3, -7.2], 1.5);
	// lector de termoluminiscencia
	const L = new THREE.Group();
	L.add(caja(3.6, 2.5, 2.9, blanco, [0, 1.25, 0], 0, 0.16), caja(2.7, 0.62, 0.1, negro, [0, 0.62, 1.47], 0, 0.03), caja(3.62, 0.07, 2.92, gris, [0, 1.28, 0], 0, 0.02));
	L.add(cil(0.78, 0.78, 1.7, gris, [0.35, 3.3, -0.1]), cil(0.86, 0.86, 0.16, ac, [0.35, 2.56, -0.1]), cil(0.84, 0.84, 0.12, ac, [0.35, 4.16, -0.1]), cil(0.26, 0.26, 0.4, negro, [0.35, 4.4, -0.1]));
	for (const [x, col] of [[-1.25, '#ffb14a'], [-0.98, '#58d68a']] as [number, string][]) L.add(cil(0.05, 0.05, 0.06, new THREE.MeshStandardMaterial({color: '#000', emissive: col, emissiveIntensity: 3}), [x, 1.95, 1.46], [Math.PI / 2, 0, 0], 16));
	L.add(cil(0.17, 0.17, 0.12, negro, [1.15, 1.92, 1.48], [Math.PI / 2, 0, 0]));
	L.add(caja(1.5, 0.05, 0.9, ac, [0, 0.42, 1.75], 0, 0.02));
	for (let i = 0; i < 5; i++) L.add(cil(0.1, 0.1, 0.03, metal('#d6dcde', 0.2), [-0.52 + i * 0.26, 0.47, 1.85], [0, 0, 0], 24));
	L.position.set(1.75, 0, -2.3);
	L.rotation.y = -0.28;
	s.add(L);
	// monitor con una curva de luz esquemática, sin valores
	const cv = document.createElement('canvas');
	cv.width = 640;
	cv.height = 400;
	const g = cv.getContext('2d')!;
	g.fillStyle = '#06100f';
	g.fillRect(0, 0, 640, 400);
	g.fillStyle = 'rgba(140,190,190,.22)';
	for (let i = 0; i <= 10; i++) {
		g.fillRect(50 + i * 54, 30, 1, 320);
		g.fillRect(50, 30 + i * 32, 540, 1);
	}
	const cur = (x: number, a: number) => a * (Math.exp(-(((x - 0.36) / 0.1) ** 2)) * 0.5 + Math.exp(-(((x - 0.63) / 0.13) ** 2)));
	for (const [a, col, w] of [[0.55, 'rgba(120,170,200,.6)', 3], [0.86, '#ffb54d', 5]] as [number, string, number][]) {
		g.strokeStyle = col;
		g.lineWidth = w;
		g.beginPath();
		for (let i = 0; i <= 200; i++) g.lineTo(50 + (i / 200) * 540, 350 - cur(i / 200, a) * 300);
		g.stroke();
	}
	const tx = new THREE.CanvasTexture(cv);
	tx.colorSpace = THREE.SRGBColorSpace;
	const mon = new THREE.Group();
	mon.add(caja(3.5, 2.3, 0.16, negro, [0, 2.0, 0], 0, 0.05), cil(0.12, 0.12, 1.0, negro, [0, 0.6, -0.15]), caja(1.3, 0.08, 0.9, negro, [0, 0.04, -0.1], 0, 0.03));
	const pan = new THREE.Mesh(new THREE.PlaneGeometry(3.3, 2.08), new THREE.MeshBasicMaterial({map: tx, color: new THREE.Color(1.3, 1.3, 1.3)}));
	pan.position.set(0, 2.0, 0.085);
	mon.add(pan);
	mon.position.set(-2.15, 0, -3.4);
	mon.rotation.y = 0.32;
	s.add(mon);
	// microscopio estereoscópico
	const mi = new THREE.Group();
	mi.add(caja(1.5, 0.22, 1.9, blanco, [0, 0.11, 0], 0, 0.06), cil(0.11, 0.11, 3.0, ac, [0, 1.6, -0.68]), cil(0.42, 0.42, 0.05, plast('#e4e6e4', 0.3), [0, 0.24, 0.22]));
	mi.add(caja(0.9, 0.62, 1.2, blanco, [0, 2.45, -0.05], 0, 0.14), cil(0.3, 0.24, 0.75, negro, [0, 1.85, 0.22]), cil(0.33, 0.33, 0.14, ac, [0, 1.52, 0.22]));
	for (const k of [-1, 1]) mi.add(cil(0.15, 0.15, 0.9, negro, [k * 0.25, 3.0, 0.42], [-0.75, 0, 0]), cil(0.2, 0.2, 0.26, negro, [k * 0.25, 3.32, 0.72], [-0.75, 0, 0]));
	mi.add(cil(0.24, 0.24, 1.15, gris, [0, 1.9, -0.68], [0, 0, Math.PI / 2]));
	mi.position.set(-2.0, 0, -0.4);
	mi.rotation.y = 0.75;
	s.add(mi);
	// charola con la muestra
	s.add(caja(3.0, 0.1, 2.0, plast('#d9dcd8', 0.35), [0.15, 0.05, 1.7], 0.08, 0.04), caja(2.8, 0.03, 1.8, plast('#1d2224', 0.8), [0.15, 0.105, 1.7], 0.08, 0.01));
	const te = new THREE.Group();
	for (const k of ['ext', 'int', 'canto']) te.add(malla(ge[`t17_${k}`], k === 'ext' ? ext : k === 'int' ? inte : canto));
	te.scale.setScalar(0.92);
	te.position.set(-0.1, 0.33, 1.65);
	te.quaternion.setFromEuler(new THREE.Euler(-1.32, 0.15, 0.1, 'YXZ')).multiply(new THREE.Quaternion().setFromAxisAngle(v3(0, 1, 0), 1.379));
	s.add(te);
	const vid = new THREE.MeshStandardMaterial({color: '#cfe3e6', roughness: 0.08, transparent: true, opacity: 0.32});
	for (let i = 0; i < 3; i++) {
		const x = 1.2 + i * 0.32;
		const z = 1.35 + i * 0.12;
		s.add(cil(0.12, 0.12, 0.42, vid, [x, 0.33, z], [0, 0, 0], 24), cil(0.105, 0.105, 0.14, plast(['#9a6138', '#7a4a2c', '#b47a49'][i], 0.95), [x, 0.2, z], [0, 0, 0], 24), cil(0.13, 0.13, 0.09, negro, [x, 0.58, z], [0, 0, 0], 24));
	}
	for (const k of [-1, 1]) s.add(malla(tubo([v3(1.35, 0.14, 2.5), v3(1.0 + k * 0.03, 0.17 + k * 0.05, 2.35), v3(0.65, 0.14, 2.16)], (q) => 0.03 * (1 - q * 0.6), 30, 8), ac));
	const sol = pon(s, foco('#f3f7ff', 1300, [-4.5, 9, 6.5], [0, 0.3, 1.2], 0.36));
	const calida = new THREE.PointLight('#ff8a4a', 60, 0, 2);
	calida.position.set(6.5, 6, -4.5);
	const az = new THREE.PointLight('#8fc6e0', 60, 0, 2);
	az.position.set(-6, 6.5, -4);
	s.add(calida, az, recorte('#a9d4e6', 0.6, [6, 4, -6]));
	const pv = polvo(80, [9, 5, 7], [0, 2.5, 0], 7, 6, '#dfeeff', 0.22);
	s.add(pv.p);
	return {
		escena: s,
		camara: (t): Camara => {
			const k = pr(t, -0.4, 3.9, curvas.sua);
			return {p: [mix(-2.4, 0.4, k), mix(3.5, 3.0, k), mix(9.6, 7.7, k)], m: [mix(-0.1, 0.0, k), mix(0.75, 0.2, k), 0], fov: 40, ap: 0.13, foco: mix(8.2, 6.3, k)};
		},
		sol: {luz: sol, radio: 1.0},
		cielo: {arriba: '#8fa6b0', abajo: '#4a5254', int: 0.65, centro: [0, 1, 0], radio: 7},
		grado: {exp: 1.12, vin: 0.55, bloom: 0.35, frio: 0.5, sat: 0.95},
		actualiza: (t) => {
			pv.u.t.value = t;
		},
	};
};

/** resplandor: cuadro aditivo que mira a cámara */
const halo = (n: number, col: string, tam: number) => {
	const g = new THREE.InstancedBufferGeometry();
	const q = new THREE.PlaneGeometry(1, 1);
	g.index = q.index;
	g.setAttribute('position', q.attributes.position);
	g.setAttribute('uv', q.attributes.uv);
	const p = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4);
	g.setAttribute('a', p);
	g.instanceCount = n;
	const m = new THREE.ShaderMaterial({
		transparent: true,
		depthWrite: false,
		blending: THREE.AdditiveBlending,
		uniforms: {c: {value: new THREE.Color(col)}, s: {value: tam}},
		vertexShader: 'attribute vec4 a; varying vec2 u; varying float k; uniform float s; void main(){u=uv*2.-1.; k=a.w; vec4 q=viewMatrix*vec4(a.xyz,1.); q.xy+=position.xy*s*(.5+.5*min(a.w,1.6)); gl_Position=projectionMatrix*q;}',
		fragmentShader: 'varying vec2 u; varying float k; uniform vec3 c; void main(){float d=length(u); float f=exp(-d*d*7.)*1.6+exp(-d*d*90.)*7.; gl_FragColor=vec4(c*f*k*smoothstep(1.,.7,d),1.);}',
	});
	const o = new THREE.Mesh(g, m);
	o.frustumCulled = false;
	return {o, p, m};
};

export const e7b = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'laboratorio');
	s.environmentIntensity = 0.7;
	s.fog = new THREE.Fog('#05070a', 7, 17);
	const [NX, NY, NZ] = [9, 15, 9];
	const pos = (i: number, j: number, k: number): V3 => [i - (NX - 1) / 2 + (j % 2) * 0.12, j - (NY - 1) / 2, k - (NZ - 1) / 2 - 1.5];
	const r = rng(17);
	// defectos: posiciones vacías de la red, cerca del plano de foco
	const cand: [number, number, number][] = [[3, 9, 8], [5, 7, 8], [4, 5, 8], [3, 6, 7], [5, 10, 7], [5, 5, 7], [3, 10, 6], [4, 4, 7], [5, 8, 6], [4, 8, 7], [3, 7, 6], [4, 10, 8], [3, 4, 8], [4, 6, 6]];
	const hueco = new Set(cand.map((x) => x.join()));
	const T = cand.map((x) => pos(...x));
	const A: {p: V3; e: number}[] = [];
	const B: {p: V3; e: number}[] = [];
	const en: {p: V3; e: V3; r: V3}[] = [];
	for (let i = 0; i < NX; i++)
		for (let j = 0; j < NY; j++)
			for (let k = 0; k < NZ; k++) {
				if (hueco.has([i, j, k].join())) continue;
				const p = pos(i, j, k);
				((i + j + k) % 2 ? A : B).push({p, e: (i + j + k) % 2 ? 0.2 : 0.135});
				if (i < NX - 1 && !hueco.has([i + 1, j, k].join())) en.push({p: [p[0] + 0.5, p[1], p[2]], e: [1, 1, 1], r: [0, 0, Math.PI / 2]});
				if (j < NY - 1 && !hueco.has([i, j + 1, k].join())) en.push({p: [p[0] + (j % 2 ? -0.06 : 0.06), p[1] + 0.5, p[2]], e: [1, 1, 1], r: [0, 0, j % 2 ? 0.12 : -0.12]});
				if (k < NZ - 1 && !hueco.has([i, j, k + 1].join())) en.push({p: [p[0], p[1], p[2] + 0.5], e: [1, 1, 1], r: [Math.PI / 2, 0, 0]});
			}
	const mA = new THREE.MeshStandardMaterial({color: '#c98a5a', roughness: 0.32, emissive: '#ff5a14', emissiveIntensity: 0});
	const mB = new THREE.MeshStandardMaterial({color: '#e8ddcc', roughness: 0.25, emissive: '#ff5a14', emissiveIntensity: 0});
	const mE = new THREE.MeshStandardMaterial({color: '#6d6a68', roughness: 0.45, metalness: 0.3, emissive: '#ff5a14', emissiveIntensity: 0});
	const esf = new THREE.SphereGeometry(1, 20, 14);
	const R = new THREE.Group();
	R.add(copias(esf, mA, A), copias(esf, mB, B), copias(new THREE.CylinderGeometry(0.035, 0.035, 1, 7, 1, true), mE, en));
	s.add(R);
	// electrones atrapados
	const h = halo(T.length, '#6fc2ff', 1.7);
	const cen = new THREE.InstancedMesh(esf, new THREE.MeshBasicMaterial({color: new THREE.Color('#bfe6ff').multiplyScalar(5)}), T.length);
	cen.frustumCulled = false;
	R.add(h.o, cen);
	const F = cue('s7', 'cristal');
	const G = cue('s7', 'lector');
	const t0 = T.map((_, i) => F + 0.95 + i * 0.19 + r() * 0.08);
	// trayectorias de la radiación natural
	const ray = Array.from({length: 7}, (_, i) => {
		const d = v3(r() - 0.5, r() - 0.5, (r() - 0.5) * 0.3).normalize();
		const m = new THREE.MeshBasicMaterial({color: '#ffcf8a', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false});
		const o = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 1, 6), m);
		o.quaternion.setFromUnitVectors(v3(0, 1, 0), d);
		R.add(o);
		return {a: v3(...T[i * 2]), d, o, m, t0: t0[i * 2] - 0.12};
	});
	const des = T.map(() => v3(r() - 0.5, r() - 0.5, r() * 0.7).normalize().multiplyScalar(2.6));
	const sol = pon(s, foco('#ffe6cc', 700, [-5, 5.5, 7.5], [0, 0, 0.5], 0.5, 1024));
	s.add(recorte('#7fb4e0', 1.6, [6, 2, -4]), recorte('#7fb4e0', 0.5, [2, -5, 5]));
	const M = new THREE.Matrix4();
	const V = v3(0, 0, 0);
	const QI = new THREE.Quaternion();
	return {
		escena: s,
		camara: (t): Camara => {
			const k = (t - F) / (G - F);
			return {p: [mix(1.9, -1.1, k), mix(0.9, 0.2, k), mix(9.2, 7.6, k)], m: [0, 0, 0.4], fov: 38, ap: 0.17, foco: mix(7.0, 5.4, k), rol: mix(0.14, 0.04, k)};
		},
		sol: {luz: sol, radio: 0.8},
		muestras: 11,
		cielo: {arriba: '#7d94a6', abajo: '#594236', int: 0.55, centro: [0, 0, -1], radio: 8},
		grado: (t) => ({exp: 1.15, vin: 0.6, bloom: 0.55 + 0.5 * (1 - pr(t, F, F + 1.0)), umbral: 0.9, frio: 0.4}),
		actualiza: (t) => {
			// la cocción deja la red sin electrones atrapados; al enfriarse empieza la cuenta
			const cal = 1 - pr(t, F + 0.15, F + 1.05, curvas.io);
			mA.emissiveIntensity = mB.emissiveIntensity = 1.0 * cal;
			mE.emissiveIntensity = 1.3 * cal;
			R.position.set(cal * 0.03 * Math.sin(t * 90), cal * 0.03 * Math.sin(t * 77 + 1), 0);
			T.forEach((p, i) => {
				const k = pr(t, t0[i], t0[i] + 0.3, curvas.sal);
				V.set(...p).addScaledVector(des[i], 1 - k);
				const pul = k * (0.95 + 0.2 * Math.sin(t * 4 + i * 1.7));
				h.p.setXYZW(i, V.x + 0.03 * Math.sin(t * 9 + i), V.y + 0.03 * Math.cos(t * 8 + i * 2), V.z, pul);
				const e = k > 0 ? 0.075 : 0;
				cen.setMatrixAt(i, M.compose(v3(h.p.getX(i), h.p.getY(i), h.p.getZ(i)), QI, v3(e, e, e)));
			});
			h.p.needsUpdate = true;
			cen.instanceMatrix.needsUpdate = true;
			for (const x of ray) {
				const u = (t - x.t0) / 0.28;
				const L = 9;
				x.o.visible = u > 0 && u < 1.6;
				x.o.scale.y = L * Math.min(1, Math.max(0.01, u));
				x.o.position.copy(x.a).addScaledVector(x.d, -L * 0.5 + (L * Math.min(1, Math.max(0, u))) / 2);
				x.m.opacity = u < 1 ? 1 : Math.max(0, 1 - (u - 1) / 0.6);
			}
		},
	};
};

/** puntos del lector que señalan los rótulos 2D */
export const PARTES7: Record<'tubo' | 'muestra' | 'calentador', V3> = {tubo: [0.66, 2.2, 0], muestra: [0.36, 0.16, 0.2], calentador: [-0.95, 0.04, 0.45]};
export const camaraE7c = (t: number): Camara => {
	const k = (t - cue('s7', 'lector')) / 3.6;
	return {p: [mix(-1.1, 0.4, k), mix(1.7, 1.55, k), mix(8.7, 8.1, k)], m: [0, 0.82, 0], fov: 34, ap: 0.08};
};
export const e7c = async (c: Ctx): Promise<Escena> => {
	const s = new THREE.Scene();
	s.environment = entorno(c, 'laboratorio');
	s.environmentIntensity = 0.42;
	const pol = await pbr(c, 'canto', {});
	const ac = metal('#8e979b', 0.32);
	const osc = metal('#33393c', 0.42);
	const pared = malla(new THREE.PlaneGeometry(40, 30), plast('#14181b', 0.8));
	pared.position.set(0, 4, -5);
	s.add(pared, cil(3.1, 3.1, 0.3, osc, [0, -0.45, 0], [0, 0, 0], 96));
	for (const x of [-1.5, 1.5]) s.add(caja(0.5, 0.5, 0.9, ac, [x, -0.08, 0], 0, 0.06), cil(0.1, 0.1, 0.3, metal('#c9a25a', 0.3), [x, 0.25, 0]));
	const plancha = new THREE.MeshStandardMaterial({color: '#6a6f72', roughness: 0.42, metalness: 0.8, emissive: '#ff6a24', emissiveIntensity: 0});
	s.add(caja(2.9, 0.07, 0.95, plancha, [0, 0, 0], 0, 0.02), cil(0.62, 0.62, 0.05, plancha, [0, 0.06, 0], [0, 0, 0], 64));
	const r = rng(9);
	const gm = pol.clone();
	gm.emissive = new THREE.Color('#5fb4ff');
	gm.emissiveIntensity = 0;
	s.add(
		copias(piedra(6, 1, 0.35, 0.5), gm, Array.from({length: 700}, () => {
			const a = r() * 6.283;
			const d = r() ** 0.62 * 0.46;
			return {p: [Math.cos(a) * d, 0.09 + (1 - d / 0.48) ** 1.2 * 0.2 * r() ** 0.4, Math.sin(a) * d] as V3, e: 0.016 + r() ** 3 * 0.034, r: [r() * 6, r() * 6, 0] as V3, c: ['#ffffff', '#ffe0c0', '#c8a48a'][Math.floor(r() * 3)]};
		})),
	);
	// tubo fotomultiplicador
	const vid = new THREE.MeshStandardMaterial({color: '#a9cfe0', roughness: 0.05, metalness: 0, transparent: true, opacity: 0.1, side: THREE.DoubleSide, depthWrite: false});
	const G = new THREE.Group();
	const vidrio = new THREE.Mesh(new THREE.LatheGeometry([[0, 0], [0.55, 0.02], [0.66, 0.1], [0.68, 0.25], [0.68, 1.7], [0.6, 1.9], [0.0, 1.95]].map(([x, y]) => new THREE.Vector2(x, y)), 72), vid);
	vidrio.renderOrder = 4;
	const cat = new THREE.MeshStandardMaterial({color: '#7a5a3a', roughness: 0.3, metalness: 0.5, emissive: '#5fb4ff', emissiveIntensity: 0, side: THREE.DoubleSide});
	const dc = malla(new THREE.CircleGeometry(0.6, 48), cat);
	dc.rotation.x = Math.PI / 2;
	dc.position.y = 0.07;
	G.add(vidrio, dc);
	const lam = metal('#cfd6d8', 0.22);
	for (let i = 0; i < 7; i++) {
		const q = caja(0.62, 0.035, 0.5, lam, [(i % 2 ? 1 : -1) * 0.13, 0.36 + i * 0.2, 0], 0, 0.01);
		q.rotation.z = (i % 2 ? 1 : -1) * 0.55;
		G.add(q);
	}
	for (const [x, z] of [[-0.5, 0.2], [0.5, 0.2], [-0.5, -0.2], [0.5, -0.2]]) G.add(cil(0.014, 0.014, 1.6, lam, [x, 1.0, z], [0, 0, 0], 8));
	G.add(cil(0.74, 0.74, 0.7, osc, [0, 2.2, 0], [0, 0, 0], 64), cil(0.76, 0.76, 0.08, ac, [0, 1.86, 0], [0, 0, 0], 64), cil(0.12, 0.12, 2.5, plast('#101214'), [0, 3.7, 0]));
	G.position.set(0, 1.35, 0);
	s.add(G);
	// fotones
	const nF = 90;
	const h = halo(nF, '#7cc4ff', 0.2);
	s.add(h.o);
	const F = Array.from({length: nF}, () => {
		const a = r() * 6.283;
		const d = Math.sqrt(r()) * 0.4;
		const b = Math.sqrt(r()) * 0.5;
		const e = r() * 6.283;
		return {a: v3(Math.cos(a) * d, 0.22, Math.sin(a) * d), b: v3(Math.cos(e) * b, 1.42, Math.sin(e) * b), f: r(), v: 0.7 + r() * 0.6};
	});
	const brillo = new THREE.PointLight('#6fbcff', 0, 0, 2);
	brillo.position.set(0, 0.55, 0.15);
	const cal = new THREE.PointLight('#ff6a24', 0, 0, 2);
	cal.position.set(0, 0.3, 0.9);
	s.add(brillo, cal);
	const sol = pon(s, foco('#e6f1ff', 460, [-5.5, 6.5, 6], [0, 0.8, 0], 0.36, 1024));
	s.add(recorte('#86b8d6', 1.5, [6, 3, -5]));
	const T0 = cue('s7', 'lector');
	const L0 = cue('s7', 'luz');
	return {
		escena: s,
		camara: camaraE7c,
		sol: {luz: sol, radio: 0.8},
		cielo: {arriba: '#6f8794', abajo: '#3a3634', int: 0.35, centro: [0, 0.8, 0], radio: 3.6},
		grado: {exp: 1.12, vin: 0.6, bloom: 0.75, umbral: 0.8, frio: 0.4},
		actualiza: (t) => {
			const q = pr(t, T0 + 0.35, L0 + 1.2, curvas.sua);
			plancha.emissiveIntensity = 1.0 * q ** 2;
			cal.intensity = 5 * q ** 2;
			const lu = pr(t, L0 - 0.75, L0 + 0.35, curvas.sua) * (0.93 + 0.07 * Math.sin(t * 40));
			gm.emissiveIntensity = 1.9 * lu;
			cat.emissiveIntensity = 1.2 * lu;
			brillo.intensity = 7 * lu;
			F.forEach((x, i) => {
				const u = (x.f + t * x.v * 1.25) % 1;
				const p = x.a.clone().lerp(x.b, u);
				h.p.setXYZW(i, p.x, p.y, p.z, (lu > x.f * 0.98 ? 1 : 0) * lu * Math.sin(u * 3.14) * 1.3);
			});
			h.p.needsUpdate = true;
		},
	};
};
