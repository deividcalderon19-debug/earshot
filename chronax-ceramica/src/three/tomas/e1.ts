/** Escena 1. Cuadro de excavación: el tepalcate sale de la tierra y encabeza la reconstrucción hipotética de la urna. */
import * as THREE from 'three';
import tep from '../../data/tep-urna.json';
import {cue} from '../../lib/cues';
import {rng} from '../../lib/random';
import type {Camara, Escena, V3} from '../motor';
import {bloque, claves, curvas, direccional, entorno, haz, malla, mate, mix, modelo, pbr, piedra, polvo, pon, pr, recorte, ruidoV, terreno, textura, tubo, v3, type Ctx} from '../util';

/** tepalcate protagonista (banda de grecas) */
export const HEROE = 17;
const urnaY = 2.1;

export const camaraE1 = (t: number): Camara => {
	const T = cue('s1', 'sube');
	const A = cue('s1', 'arma');
	const p = claves<V3>(t, [[-0.4, [0.95, 1.55, 2.35]], [T, [0.4, 1.4, 3.0]], [T + 1.15, [0.1, 1.75, 4.1]], [A + 1.1, [-0.9, 3.0, 11.6]], [8.2, [0.4, 3.3, 12.8]]], curvas.sua);
	const m = claves<V3>(t, [[-0.4, [0.05, 0.12, 0.05]], [T, [0, 0.2, 0]], [T + 1.15, [0, 1.3, 0.3]], [A + 1.1, [0, 3.75, 0]], [8.2, [0, 3.95, 0]]], curvas.sua);
	return {p, m, fov: claves(t, [[-0.4, 30], [T, 31], [T + 1.15, 31], [A + 1.1, 33.5], [8.2, 32.5]], curvas.sua), ap: claves(t, [[T, 0.045], [A + 1.1, 0.13]]), rol: claves(t, [[-0.4, 0.035], [A, 0]])};
};

/** suelo y paredes del cuadro; opciones para reutilizarlo en el cierre */
export const excavacion = async (c: Ctx) => {
	const s = new THREE.Scene();
	const [mTierra, mPiedra, mMadera, pelo] = await Promise.all([mate(c, 'tierra', {nor: 1.1, tinte: '#d2c8bb'}), mate(c, 'adobe', {tinte: '#a5978a'}), pbr(c, 'madera', {}), pbr(c, 'madera', {tinte: '#caa878'})]);
	const {fbm, n3} = ruidoV(11);
	const hoyo = (x: number, z: number) => Math.exp(-((x / 0.62) ** 2 + ((z - 0.05) / 0.4) ** 2));
	const alto = (x: number, z: number) => {
		const lomo = 0.1 * Math.exp(-((Math.hypot(x / 0.95, z / 0.75) - 1) ** 2) / 0.06);
		return fbm(x * 0.35, 0, z * 0.35, 5) * 0.42 + fbm(x * 2.2, 3, z * 2.2, 4) * 0.075 + lomo * (0.7 + 0.6 * n3(x * 3, 1, z * 3)) - 0.13 * hoyo(x, z) - 0.02;
	};
	const cerca = malla(terreno(7, 7, 260, 260, (x, z) => alto(x, z) + n3(x * 17, 0, z * 17) * 0.012, 0.32), mTierra);
	const lejosG = terreno(26, 22, 120, 100, (x, z) => (Math.abs(x) < 3.35 && Math.abs(z) < 3.35 ? -0.6 : alto(x, z)), 0.32);
	const lejos = malla(lejosG, mTierra);
	s.add(cerca, lejos);

	// paredes con estratos
	const estr = new THREE.MeshLambertMaterial({map: mTierra.map, normalMap: mTierra.normalMap, color: '#c4b8aa'});
	estr.normalScale.set(1.6, -1.6);
	estr.onBeforeCompile = (sh) => {
		sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vM;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvM=position;');
		sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vM;').replace(
			'#include <map_fragment>',
			`#include <map_fragment>
			float y=vM.y*1.0+1.6+.16*sin(vM.x*.9)+.07*sin(vM.x*2.7+1.)+.5*(diffuseColor.r-.3);
			vec3 e=vec3(.95,.80,.62); e=mix(e,vec3(.52,.40,.31),smoothstep(-1.1,-.95,y)); e=mix(e,vec3(1.35,1.08,.78),smoothstep(-.25,-.12,y)); e=mix(e,vec3(.36,.30,.26),smoothstep(.62,.72,y)*(1.-smoothstep(.86,.98,y))); e=mix(e,vec3(.86,.62,.44),smoothstep(.9,1.05,y)); e=mix(e,vec3(.42,.33,.25),smoothstep(1.85,2.05,y));
			diffuseColor.rgb*=e;`,
		);
	};
	const pared = (w: number, sem: number) => {
		const g = new THREE.PlaneGeometry(w, 13, 170, 110);
		const p = g.attributes.position;
		const uv = g.attributes.uv;
		const {fbm: f} = ruidoV(sem);
		for (let i = 0; i < p.count; i++) {
			const x = p.getX(i);
			const y = p.getY(i);
			p.setZ(i, f(x * 0.6, y * 0.6, 1, 5) * 0.34 + f(x * 3, y * 3, 5, 3) * 0.08);
			uv.setXY(i, x * 0.3, y * 0.3);
		}
		g.computeVertexNormals();
		return malla(g, estr);
	};
	const fondo = pared(18, 3);
	fondo.position.set(0, 6.2, -6.2);
	const izq = pared(16, 5);
	izq.position.set(-5.8, 6.2, 0);
	izq.rotation.y = Math.PI / 2;
	izq.castShadow = false;
	s.add(fondo, izq);

	// piedrecillas y terrones
	const r = rng(7);
	for (let k = 0; k < 4; k++) {
		const n = 90;
		const im = new THREE.InstancedMesh(piedra(20 + k, 2, 0.3, 0.5), k % 2 ? mPiedra : mTierra, n);
		const M = new THREE.Matrix4();
		const Q = new THREE.Quaternion();
		for (let i = 0; i < n; i++) {
			const a = r() * 6.283;
			const d = 0.75 + r() ** 1.6 * 6;
			const x = Math.cos(a) * d;
			const z = Math.sin(a) * d;
			const e = 0.018 + r() ** 5 * 0.16;
			if (e > 0.045 && Math.abs(x) < 0.9 && z > 0.2 && z < 2.4) {
				im.setMatrixAt(i, M.makeScale(0, 0, 0));
				continue;
			}
			Q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6));
			im.setMatrixAt(i, M.compose(v3(x, alto(x, z) + e * 0.15, z), Q, v3(e, e, e)));
		}
		im.castShadow = im.receiveShadow = true;
		s.add(im);
	}
	// grano grueso alrededor del hallazgo
	const nf = 1500;
	const fino = new THREE.InstancedMesh(piedra(31, 1, 0.35, 0.8), mTierra, nf);
	{
		const M = new THREE.Matrix4();
		const Q = new THREE.Quaternion();
		for (let i = 0; i < nf; i++) {
			const a = r() * 6.283;
			const d = 0.5 + r() ** 1.3 * 2.6;
			const x = Math.cos(a) * d * 1.15;
			const z = Math.sin(a) * d;
			const e = 0.007 + r() ** 4 * 0.03;
			Q.setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6));
			fino.setMatrixAt(i, M.compose(v3(x, alto(x, z) + e * 0.2, z), Q, v3(e, e, e)));
		}
		fino.castShadow = false;
		fino.receiveShadow = true;
		s.add(fino);
	}
	// cordel de la cuadrícula y estacas
	const hilo = new THREE.MeshStandardMaterial({color: '#d8cdb4', roughness: 0.9});
	const cuerda = (a: V3, b: V3) => {
		const m = v3(...a).lerp(v3(...b), 0.5);
		m.y -= 0.05;
		s.add(malla(tubo([v3(...a), m, v3(...b)], () => 0.013, 30, 6), hilo));
	};
	cuerda([-5, 0.85, -3.4], [5, 0.85, -3.4]);
	cuerda([-3.3, 0.85, -5.4], [-3.3, 0.85, 3]);
	const estaca = bloque(0.16, 1.5, 0.16, 4, 0.03, 0.5, 6);
	for (const [x, z] of [[-3.3, -3.4], [3.6, -3.4]]) {
		const e = malla(estaca, mMadera);
		e.position.set(x, 0.55, z);
		e.rotation.set(0.03, 0.5, 0.04);
		s.add(e);
	}
	// escala fotográfica de 10 cm
	const esc = new THREE.Group();
	for (let i = 0; i < 10; i++) {
		const q = malla(new THREE.BoxGeometry(0.1, 0.03, 0.16), new THREE.MeshStandardMaterial({color: i % 2 ? '#e9e2d2' : '#17130f', roughness: 0.6}));
		q.position.x = (i - 4.5) * 0.1;
		esc.add(q);
	}
	esc.position.set(0.95, alto(0.95, 0.75) + 0.05, 0.72);
	esc.rotation.set(0.06, 0.32, 0.03);
	s.add(esc);

	// tepalcates menores a medio enterrar
	const [olla, mOlla, mCanto] = await Promise.all([modelo(c, 'tep-olla'), pbr(c, 'olla', {tinte: '#c9b59d'}), pbr(c, 'canto', {})]);
	([[3, -1.75, -1.35, 0.5, 1.1], [8, 1.9, -1.9, 2.1, 1.3], [12, -2.3, 0.5, 4.0, 0.5]] as number[][]).forEach(([k, x, z, a, inc]) => {
		const n = `t${String(k).padStart(2, '0')}`;
		const g = new THREE.Group();
		for (const q of ['ext', 'int', 'canto']) {
			g.add(malla(olla[`${n}_${q}`], q === 'canto' ? mCanto : mOlla));
		}
		g.position.set(x, alto(x, z) + 0.04, z);
		g.rotation.set(inc, a, 0.4);
		s.add(g);
	});
	void pelo;
	return {s, alto, mTierra, mMadera};
};

/** tepalcates de la urna, cada uno con pivote en su centro */
export const piezasUrna = async (c: Ctx) => {
	const [geo, ext, inte, canto, tierra] = await Promise.all([modelo(c, 'tep-urna'), pbr(c, 'urna', {nor: 0.5, rug: 0.85}), pbr(c, 'interior'), pbr(c, 'canto'), textura(c, 'tex/tierra-color.jpg', true)]);
	const barrido = {value: -9};
	const sucio = ext.clone();
	sucio.onBeforeCompile = (sh) => {
		sh.uniforms.tT = {value: tierra};
		sh.uniforms.bx = barrido;
		sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
		sh.fragmentShader = sh.fragmentShader
			.replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform sampler2D tT; uniform float bx; float suc;')
			.replace(
				'#include <map_fragment>',
				`#include <map_fragment>
				vec3 tt=texture2D(tT,vMapUv*vec2(9.,3.4)).rgb; vec3 t2=texture2D(tT,vMapUv*vec2(3.1,1.3)+.3).rgb;
				float base=smoothstep(.30,.10,t2.r)*.55; float cubre=smoothstep(bx-.16,bx+.12,vW.x+(t2.g-.2)*.5);
				suc=clamp(max(base*.7,cubre*(.62+.9*t2.r)),0.,.96); diffuseColor.rgb=mix(diffuseColor.rgb,tt*1.15,suc);`,
			)
			.replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,1.,suc);');
	};
	const P = tep.map((d) => {
		const n = `t${String(d.id).padStart(2, '0')}`;
		const g = new THREE.Group();
		for (const q of ['ext', 'int', 'canto']) {
			const x = geo[`${n}_${q}`];
			if (!x) continue;
			g.add(malla(x, q === 'canto' ? canto : q === 'int' ? inte : d.id === HEROE ? sucio : ext));
		}
		return {id: d.id, g, c: v3(d.c[0], d.c[1], d.c[2])};
	});
	return {P, barrido};
};

/** brocha de cerdas */
const brocha = (madera: THREE.Material) => {
	const g = new THREE.Group();
	const mango = malla(tubo([v3(0, 0.55, 0), v3(0, 1.1, 0.02), v3(0, 1.9, 0.05), v3(0, 2.6, 0.06)], (s) => 0.085 + 0.05 * Math.sin(s * 5.2) * (1 - s) + (s > 0.97 ? -0.05 : 0), 60, 16), madera);
	mango.scale.set(1.5, 1, 0.8);
	const vir = malla(bloque(0.52, 0.34, 0.2, 2, 0.004, 1, 6), new THREE.MeshStandardMaterial({color: '#9a8b78', metalness: 0.85, roughness: 0.38}));
	vir.position.y = 0.46;
	const r = rng(3);
	const n = 520;
	const pelo = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.004, 0.0085, 0.46, 5), new THREE.MeshStandardMaterial({color: '#c9a878', roughness: 0.75}), n);
	const M = new THREE.Matrix4();
	const Q = new THREE.Quaternion();
	const col = new THREE.Color();
	for (let i = 0; i < n; i++) {
		const x = (r() - 0.5) * 0.46;
		const z = (r() - 0.5) * 0.16;
		Q.setFromEuler(new THREE.Euler(-z * 0.9 + (r() - 0.5) * 0.1, 0, x * 0.35 + (r() - 0.5) * 0.12));
		pelo.setMatrixAt(i, M.compose(v3(x * 1.05, 0.1 + r() * 0.03, z), Q, v3(1, 1, 1)));
		pelo.setColorAt(i, col.set('#c9a878').multiplyScalar(0.55 + r() * 0.7));
	}
	pelo.castShadow = true;
	pelo.receiveShadow = true;
	g.add(mango, vir, pelo);
	return g;
};

export const e1 = async (c: Ctx): Promise<Escena> => {
	const {s, alto, mTierra, mMadera} = await excavacion(c);
	const {P, barrido} = await piezasUrna(c);
	s.environment = entorno(c, 'exterior');
	s.environmentIntensity = 0.34;
	s.fog = new THREE.Fog('#1a120c', 9, 24);
	const sol = pon(s, direccional('#ffdcb2', 7.6, [-8.5, 9.2, 8.2], [0, 2.2, 0], 7.2));
	const rec = recorte('#9fbbe0', 1.5, [6, 5, -7]);
	s.add(rec);
	const hz = haz('#ffcf96', 0.05, [-8, 9, 1], [0.6, -1, -0.5], 0.8, 4.2);
	s.add(hz);
	const pv = polvo(260, [8, 5, 8], [0, 2.4, 0.5], 9, 5, '#ffd9a6', 0.42);
	s.add(pv.p);

	const T = cue('s1', 'sube');
	const A = cue('s1', 'arma');
	const r = rng(99);
	const heroe = P.find((x) => x.id === HEROE)!;
	const qSuelo = new THREE.Quaternion();
	{
		// en el suelo: cara decorada hacia arriba, inclinada hacia la cámara y con una orilla enterrada
		const n = heroe.c.clone().setY(0).normalize();
		const az = Math.atan2(n.x, n.z);
		const q1 = new THREE.Quaternion().setFromAxisAngle(v3(0, 1, 0), -az);
		qSuelo.setFromEuler(new THREE.Euler(-1.16, 0.2, 0.3, 'YXZ')).multiply(q1);
	}
	const datos = P.map((x) => {
		const a = r() * 6.283;
		const d = 1.6 + r() * 2.4;
		return {
			...x,
			ini: v3(Math.cos(a) * d, 0.1 + r() * 0.4, Math.sin(a) * d - 0.6),
			q0: new THREE.Quaternion().setFromEuler(new THREE.Euler(r() * 6, r() * 6, r() * 6)),
			ret: x.c.y * 0.24 + r() * 0.22,
		};
	});
	const urna = new THREE.Group();
	for (const d of datos) urna.add(d.g);
	s.add(urna);
	const QI = new THREE.Quaternion();
	const vA = v3(0, 0, 0);
	const vB = v3(0, 0, 0);
	const qA = new THREE.Quaternion();
	const eje = v3(0, 1, 0);

	// tierra que cae del tepalcate al levantarlo
	const nG = 420;
	const granos = new THREE.InstancedMesh(piedra(77, 1, 0.3, 0.6), mTierra, nG);
	granos.castShadow = true;
	granos.frustumCulled = false;
	s.add(granos);
	const gr = Array.from({length: nG}, () => ({x: (r() - 0.5) * 1.15, z: (r() - 0.5) * 0.75, t0: r() ** 1.7 * 1.3, e: 0.008 + r() ** 4 * 0.05, vx: (r() - 0.5) * 0.7, vz: (r() - 0.5) * 0.7, w: r() * 9}));
	const M = new THREE.Matrix4();
	const br = brocha(mMadera);
	s.add(br);

	const alzado = (t: number) => pr(t, T, T + 1.55, curvas.io);
	const giro = (t: number) => mix(0.55, -0.12, pr(t, A - 0.2, 8.1, curvas.sal)) + (t - A) * 0.035;
	return {
		escena: s,
		camara: camaraE1,
		sol: {luz: sol, radio: 0.75},
		cielo: {arriba: '#b9cbe0', abajo: '#e2b98a', int: 1.15, centro: [0, 1.6, 0], radio: 6, tam: 1024},
		grado: (t) => ({exp: 1.15, vin: 0.6, bloom: 0.3, frio: 0.35, sat: 0.94}),
		actualiza: (t) => {
			pv.u.t.value = t;
			const g = giro(t);
			const k = alzado(t);
			for (const d of datos) {
				vB.copy(d.c).applyAxisAngle(eje, g);
				vB.y += urnaY;
				QI.setFromAxisAngle(eje, g);
				if (d.id === HEROE) {
					vA.set(0, 0.1, 0.02);
					const j = pr(t, A - 0.15, A + 1.15, curvas.io);
					// sube frente a la cámara y después toma su lugar en la vasija
					vA.lerp(v3(0, 1.45, 0.55), k);
					qA.copy(qSuelo).slerp(new THREE.Quaternion().setFromAxisAngle(eje, -Math.atan2(d.c.x, d.c.z) + 0.22 * Math.sin(t * 1.1)), k * 0.94);
					d.g.position.copy(vA).lerp(vB, j);
					d.g.quaternion.copy(qA).slerp(QI, j);
				} else {
					const j = pr(t, A - 0.25 + d.ret * 1.35, A + 0.75 + d.ret * 1.35, curvas.sal);
					d.g.visible = j > 0.001;
					vA.copy(d.ini);
					const m = 1 - j;
					vA.lerp(vB, j);
					vA.y += Math.sin(j * Math.PI) * 0.5;
					vA.addScaledVector(vB.clone().setY(0).normalize(), 0.7 * m * j * 2);
					d.g.position.copy(vA);
					d.g.quaternion.copy(d.q0).slerp(QI, Math.min(1, j * 1.02));
					d.g.scale.setScalar(Math.min(1, j * 7));
				}
			}
			// brocha: dos pasadas y sale de cuadro
			const b = claves(t, [[-0.4, -0.95], [0.75, 0.3], [1.05, -0.05], [1.75, 1.0]], curvas.io);
			barrido.value = Math.max(claves(t, [[-0.4, -1.0], [0.75, 0.16], [1.12, 0.16], [1.72, 1.3]], curvas.io), -2) + 0.06;
			const fuera = pr(t, 1.45, 2.3, curvas.ent);
			br.position.set(b + fuera * 3.2, 0.34 + 0.05 * Math.sin(t * 9) + fuera * 2.2, 0.12 + fuera * 0.8);
			br.rotation.set(-0.55, 0.35, -0.62 + 0.22 * Math.sin(t * 5.2) - fuera * 0.5);
			br.visible = t < 2.4;
			for (let i = 0; i < nG; i++) {
				const q = gr[i];
				const u = t - T - q.t0;
				const y0 = 0.12 + 1.33 * alzado(T + q.t0);
				const x = q.x * (1 - 0.3 * k) + (u > 0 ? q.vx * u : 0);
				const z = q.z + (u > 0 ? q.vz * u : 0) + 0.55 * alzado(T + q.t0);
				const suelo = alto(x, z) + q.e * 0.3;
				const y = u > 0 ? Math.max(suelo, y0 - 9 * u * u) : 0.12 + 1.33 * k;
				const e = t < T || u < 0 ? 0 : q.e;
				qA.setFromEuler(new THREE.Euler(q.w + Math.max(u, 0) * 7, q.w * 2, 0));
				granos.setMatrixAt(i, M.compose(vA.set(x, y, u > 0 ? z : q.z * 0.4 + 0.04 + 0.51 * k), qA, vB.set(e, e, e)));
			}
			granos.instanceMatrix.needsUpdate = true;
		},
	};
};
