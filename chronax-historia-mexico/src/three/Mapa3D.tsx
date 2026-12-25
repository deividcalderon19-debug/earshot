import {useFrame, useThree} from '@react-three/fiber';
import {useMemo} from 'react';
import * as THREE from 'three';
import {ALZA, ANCHO, BASES, type Arco, type Capa, type Mapa, camara, matriz, punto, relieve} from '../lib/mapa';

export type Texs = {base: THREE.Texture; alt: Float32Array; capas: Record<string, THREE.Texture>};
export const reloj = {t: 0};
const rgb = (h: string) => new THREE.Color(h).convertSRGBToLinear();
void ANCHO;

const V = /* glsl */ `
varying vec2 vU; varying vec3 vN; varying vec3 vP;
void main(){ vU=uv; vN=normal; vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`;

/** cada capa se dibuja en el propio material del relieve: sigue las montañas sin despegarse */
const trozo = (c: Capa, i: number) => {
	const tipo = c.tipo ?? 'region';
	const cab = `{ vec4 k=texture2D(c${i}, vU); float p=p${i}; float a=a${i};`;
	if (tipo === 'region' || tipo === 'incierta')
		return `${cab} float r=1.-smoothstep(p-.05,p+.01,k.g); float fr=exp(-pow((k.g-p)*26.,2.))*step(.005,p)*step(p,.995);
		${tipo === 'incierta' ? 'float ra=.55+.45*smoothstep(.35,.65,abs(fract((vU.x*esc.x+vU.y*esc.y)*150.)-.5)*2.);' : 'float ra=1.;'}
		vec3 t=q${i}; col=mix(col, col*(t*1.9+.12)+t*.10, k.r*r*a*ra); col+=t*(k.b*r*.42+k.r*fr*.8)*a; }`;
	if (tipo === 'limite') return `${cab} float r=1.-smoothstep(p-.03,p+.005,k.g); col=mix(col, q${i}, clamp(k.r*r*a,0.,1.)); col*=1.-k.b*r*a*.25; }`;
	const dash = tipo === 'punteada' ? `*smoothstep(.30,.42,abs(fract(k.g*${(34).toFixed(1)})-.5)*2.)` : '';
	const flujo = tipo === 'flujo' ? `*(.55+1.1*pow(.5+.5*sin(k.g*46.-T*5.),4.))` : '';
	return `${cab} float r=step(k.g,p)*step(.004,p); float ca=exp(-pow((k.g-p)*60.,2.))*step(p,.995); col*=1.-k.b*r*a*.45; col=mix(col, q${i}*1.15${flujo}, clamp(k.r*r*a,0.,1.)${dash}); col+=q${i}*(k.b*r*.20+k.b*ca*1.6)*a; }`;
};

const geometria = (m: Mapa, alt: Float32Array) => {
	const b = BASES[m.base];
	const g = new THREE.BufferGeometry();
	const nx = b.w;
	const ny = b.h;
	const pos = new Float32Array(nx * ny * 3);
	const uv = new Float32Array(nx * ny * 2);
	const ex = (m.ex ?? 1) * relieve(m.base) / 1000;
	const p = new THREE.Vector3();
	for (let j = 0; j < ny; j++)
		for (let i = 0; i < nx; i++) {
			const k = j * nx + i;
			const u = b.esfera ? i / (nx - 1) : (i + 0.5) / nx;
			const v = b.esfera ? j / (ny - 1) : (j + 0.5) / ny;
			if (b.esfera) p.copy(punto(m.base, -180 + 360 * u, 90 - 180 * v, alt[k], m.ex ?? 1));
			else p.set((u - 0.5) * ANCHO, alt[k] * ex, (v - 0.5) * ANCHO * b.asp);
			pos.set([p.x, p.y, p.z], k * 3);
			uv.set([u, 1 - v], k * 2);
		}
	const idx = new Uint32Array((nx - 1) * (ny - 1) * 6);
	let q = 0;
	for (let j = 0; j < ny - 1; j++)
		for (let i = 0; i < nx - 1; i++) {
			const a = j * nx + i;
			idx.set([a, a + nx, a + 1, a + 1, a + nx, a + nx + 1], q);
			q += 6;
		}
	g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
	g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
	g.setIndex(new THREE.BufferAttribute(idx, 1));
	return g;
};
const pasa = (t: number, c: {en: number; dur?: number; hasta?: number}, d = 1.6) => {
	const x = Math.min(1, Math.max(0, (t - c.en) / (c.dur ?? d)));
	return {p: x * x * (3 - 2 * x), a: c.hasta === undefined ? 1 : 1 - Math.min(1, Math.max(0, (t - c.hasta) / 0.8))};
};

const Relieve: React.FC<{m: Mapa; tex: Texs}> = ({m, tex}) => {
	const b = BASES[m.base];
	const geo = useMemo(() => geometria(m, tex.alt), [m, tex]);
	const mat = useMemo(() => {
		const cs = m.capas ?? [];
		const un: Record<string, THREE.IUniform> = {base: {value: tex.base}, T: {value: 0}, esc: {value: new THREE.Vector2(1, b.asp)}, tinte: {value: new THREE.Vector3(...(m.tinte ?? [1, 1, 1]))}, ojo: {value: new THREE.Vector3()}, foco: {value: new THREE.Vector3()}, dist: {value: 5}};
		cs.forEach((c, i) => { un[`c${i}`] = {value: tex.capas[c.id]}; un[`p${i}`] = {value: 0}; un[`a${i}`] = {value: 0}; un[`q${i}`] = {value: rgb(c.c)}; });
		return new THREE.ShaderMaterial({
			uniforms: un, vertexShader: V,
			fragmentShader: `varying vec2 vU; varying vec3 vP; uniform sampler2D base; uniform float T; uniform vec2 esc; uniform vec3 tinte; uniform vec3 ojo; uniform vec3 foco; uniform float dist;
			${cs.map((_, i) => `uniform sampler2D c${i}; uniform float p${i}; uniform float a${i}; uniform vec3 q${i};`).join('\n')}
			void main(){ vec3 col=pow(texture2D(base,vU).rgb,vec3(2.2))*tinte;
			${cs.map(trozo).join('\n')}
			${b.esfera ? 'vec3 n=normalize(vP); vec3 v=normalize(ojo-vP); float r=clamp(dot(n,v),0.,1.); float l=clamp(dot(n,normalize(v+vec3(-.55,.45,0.)))*1.15,0.,1.); col*=.16+1.05*l; col+=vec3(.16,.30,.40)*pow(1.-r,3.2)*.85;'
				: 'vec2 e=smoothstep(vec2(0.),vec2(.035),vU)*smoothstep(vec2(0.),vec2(.035),1.-vU); col*=e.x*e.y; float f=length(vP.xz-foco.xz)/dist; col=mix(col, vec3(.020,.030,.036), smoothstep(.27,.80,f)*.80);'}
			gl_FragColor=vec4(pow(max(col,0.),vec3(1./2.2)),1.); }`,
		});
	}, [m, tex, b]);
	useFrame(() => {
		const t = reloj.t;
		mat.uniforms.T.value = t;
		(m.capas ?? []).forEach((c, i) => { const q = pasa(t, c); mat.uniforms[`p${i}`].value = q.p * 1.06; mat.uniforms[`a${i}`].value = q.a * (c.a ?? 0.85); });
		const k = camara(m, t);
		mat.uniforms.foco.value.copy(punto(m.base, k.lo, k.la));
		mat.uniforms.dist.value = k.d;
		mat.uniforms.ojo.value.copy(matriz(m, t).ojo);
	});
	return <mesh geometry={geo} material={mat} frustumCulled={false} />;
};

/** arco luminoso sobre el relieve, con pulsos que viajan de origen a destino */
const ArcoLuz: React.FC<{m: Mapa; a: Arco}> = ({m, a}) => {
	const {geo, mat} = useMemo(() => {
		const p = punto(m.base, ...a.de, 0);
		const q = punto(m.base, ...a.a, 0);
		const L = p.distanceTo(q);
		const pts = Array.from({length: 49}, (_, i) => {
			const u = i / 48;
			const alto = Math.sin(Math.PI * u) * L * (a.alto ?? 0.22);
			if (BASES[m.base].esfera) { const v = p.clone().lerp(q, u).normalize(); return v.multiplyScalar(3.01 + alto); }
			return p.clone().lerp(q, u).add(new THREE.Vector3(0, alto + 0.02, 0));
		});
		return {geo: new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 96, 0.0085 * (BASES[m.base].esfera ? 1.2 : 1), 8), mat: new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {p: {value: 0}, T: {value: 0}, q: {value: rgb(a.c)}}, vertexShader: V, fragmentShader: 'varying vec2 vU; uniform float p; uniform float T; uniform vec3 q; void main(){ if(vU.x>p) discard; float s=pow(.5+.5*sin(vU.x*16.-T*5.),6.); vec3 c=q*(.75+s*1.6)+s*.25; gl_FragColor=vec4(pow(c,vec3(1./2.2)),.62+.38*s); }'})};
	}, [m, a]);
	useFrame(() => { mat.uniforms.p.value = pasa(reloj.t, {en: a.en}, 1.3).p * 1.01; mat.uniforms.T.value = reloj.t; });
	return <mesh geometry={geo} material={mat} />;
};

const Camara: React.FC<{m: Mapa}> = ({m}) => {
	const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	useFrame(() => {
		const {v, p} = matriz(m, reloj.t);
		cam.matrixAutoUpdate = false;
		cam.matrixWorld.copy(v).invert();
		cam.matrixWorldInverse.copy(v);
		cam.matrix.copy(cam.matrixWorld);
		cam.projectionMatrix.copy(p);
		cam.projectionMatrixInverse.copy(p).invert();
	}, -1);
	return null;
};
const Estrellas: React.FC = () => {
	const g = useMemo(() => {
		let s = 7;
		const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
		const p = new Float32Array(1500 * 3);
		for (let i = 0; i < 1500; i++) { const v = new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(40); p.set([v.x, v.y, v.z], i * 3); }
		return new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(p, 3));
	}, []);
	return <points geometry={g}><pointsMaterial size={1.7} sizeAttenuation={false} color="#B9C4C8" transparent opacity={0.5} /></points>;
};
export const Mapa3D: React.FC<{m: Mapa; tex: Texs}> = ({m, tex}) => (
	<>
		<Camara m={m} />
		{BASES[m.base].esfera ? <Estrellas /> : null}
		<Relieve m={m} tex={tex} />
		{(m.arcos ?? []).map((a, i) => <ArcoLuz key={i} m={m} a={a} />)}
	</>
);
void ALZA;
