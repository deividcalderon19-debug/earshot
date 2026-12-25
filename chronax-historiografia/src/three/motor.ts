/**
 * Motor de acumulación: cada cuadro es la suma de N muestras con desplazamientos fijos de píxel, lente, luz y tiempo.
 * De ahí salen el antialias, la profundidad de campo, las sombras suaves, la oclusión ambiental y el desenfoque de movimiento.
 */
import * as THREE from 'three';
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js';

export type V3 = [number, number, number];
export type Camara = {p: V3; m: V3; fov: number; foco?: number; ap?: number; rol?: number};
export type Grado = {exp: number; bloom: number; umbral: number; vin: number; frio: number; sat: number; contraste: number; negro: number};

export interface Escena {
	escena: THREE.Scene;
	camara: (t: number) => Camara;
	/** luz principal con sombra; `radio` es el tamaño angular aparente (unidades de escena) */
	sol?: {luz: THREE.DirectionalLight | THREE.SpotLight; radio: number};
	/** cúpula de luz difusa: una direccional distinta por muestra, con sombra (hace de oclusión ambiental) */
	cielo?: {arriba: string; abajo: string; int: number; centro: V3; radio: number; tam?: number; minY?: number};
	/** mueve objetos; se llama en cada muestra con el tiempo de obturación */
	actualiza?: (t: number) => void;
	/** trabajo caro que basta hacer una vez por cuadro */
	porCuadro?: (t: number) => void;
	grado?: Partial<Grado> | ((t: number) => Partial<Grado>);
	obturador?: number;
	muestras?: number;
}

const GRADO: Grado = {exp: 1, bloom: 0.35, umbral: 1.1, vin: 0.55, frio: 0.25, sat: 1.0, contraste: 1.0, negro: 0};

const halton = (i: number, b: number) => {
	let f = 1;
	let r = 0;
	while (i > 0) {
		f /= b;
		r += f * (i % b);
		i = Math.floor(i / b);
	}
	return r;
};

/** Sombra de 4 tomas giradas por píxel: la acumulación completa la penumbra y cuesta la quinta parte que PCFSoft. */
THREE.ShaderChunk.shadowmap_pars_fragment = THREE.ShaderChunk.shadowmap_pars_fragment.replace(
	'shadow = texture2DCompare( shadowMap, shadowCoord.xy, shadowCoord.z );',
	`{ float ig=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832+fract(shadowRadius)*62.832;
	vec2 q=vec2(cos(ig),sin(ig))*floor(shadowRadius)/shadowMapSize; vec2 q2=vec2(-q.y,q.x);
	shadow=(texture2DCompare(shadowMap,shadowCoord.xy+q*.5,shadowCoord.z)+texture2DCompare(shadowMap,shadowCoord.xy-q,shadowCoord.z)+texture2DCompare(shadowMap,shadowCoord.xy+q2*.8,shadowCoord.z)+texture2DCompare(shadowMap,shadowCoord.xy-q2*.65,shadowCoord.z))*.25; }`,
);

/** datos de la lente para los puntos sin profundidad (polvo, chispas) */
export const LENTE = {foco: {value: 5}, ap: {value: 0}};

const VS = 'varying vec2 vUv; void main(){vUv=uv; gl_Position=vec4(position.xy,0.,1.);}';

export class Motor {
	r: THREE.WebGLRenderer;
	private a: THREE.WebGLRenderTarget;
	private s: THREE.WebGLRenderTarget;
	private f: THREE.WebGLRenderTarget;
	private b: THREE.WebGLRenderTarget[];
	private qSuma: FullScreenQuad;
	private qFoco: FullScreenQuad;
	private qBrillo: FullScreenQuad;
	private qBlur: FullScreenQuad;
	private qFin: FullScreenQuad;
	private cam = new THREE.PerspectiveCamera(35, 9 / 16, 0.05, 400);
	private cielo = new THREE.DirectionalLight('#fff', 1);

	constructor(
		canvas: HTMLCanvasElement,
		public w: number,
		public h: number,
		/** resolución interna: las muestras se realinean al acumular, así que 0,8 conserva casi todo el detalle */
		public escala = 0.8,
	) {
		const r = new THREE.WebGLRenderer({canvas, antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'});
		r.setPixelRatio(1);
		r.setSize(w, h, false);
		r.toneMapping = THREE.NoToneMapping;
		r.shadowMap.enabled = true;
		r.shadowMap.type = THREE.BasicShadowMap;
		r.autoClear = true;
		r.localClippingEnabled = true;
		this.r = r;
		const op = {type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false} as const;
		const lw = Math.round(w * escala);
		const lh = Math.round(h * escala);
		this.a = new THREE.WebGLRenderTarget(lw, lh, {...op, depthBuffer: true, depthTexture: new THREE.DepthTexture(lw, lh, THREE.UnsignedIntType)});
		this.s = new THREE.WebGLRenderTarget(w, h, op);
		this.f = new THREE.WebGLRenderTarget(w, h, op);
		const q = [4, 4, 12, 12].map((k) => new THREE.WebGLRenderTarget(Math.ceil(w / k), Math.ceil(h / k), op));
		this.b = q;
		const mat = (fs: string, uniforms: Record<string, THREE.IUniform>, extra: Partial<THREE.ShaderMaterialParameters> = {}) =>
			new FullScreenQuad(new THREE.ShaderMaterial({vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra}));
		// cada muestra se difumina con el radio que separa a dos muestras vecinas de la lente, según su propia profundidad
		this.qSuma = mat(
			`varying vec2 vUv; uniform sampler2D t; uniform sampler2D d; uniform float k,fase,n; uniform vec2 o,px; uniform vec4 par;
			float coc(vec2 u){float q=texture2D(d,u).x*2.-1.; float Z=2.*par.x*par.y/(par.y+par.x-q*(par.y-par.x)); return min(abs(Z-par.z)/max(Z,1e-3)*par.w,70.)*1.25/sqrt(n);}
			vec3 T(vec2 u){vec3 c=min(max(texture2D(t,u).rgb,0.),vec3(60.)); return c/(1.+.3*max(c.r,max(c.g,c.b)));}
			void main(){ vec2 u=vUv+o; vec3 c=T(u); float R=coc(u);
				if(R>.7){ float w=1.; float a=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+fase)*6.2832;
					for(int i=0;i<9;i++){ float r=sqrt((float(i)+.5)/9.)*R; a+=2.39996; vec2 q=u+vec2(cos(a),sin(a))*r*px; float m=smoothstep(.35,1.,coc(q)/max(r,.5)); c+=T(q)*m; w+=m; }
					c/=w; }
				gl_FragColor=vec4(c*k,1.); }`,
			{t: {value: this.a.texture}, d: {value: this.a.depthTexture}, k: {value: 1}, fase: {value: 0}, n: {value: 8}, o: {value: new THREE.Vector2()}, px: {value: new THREE.Vector2(1 / lw, 1 / lh)}, par: {value: new THREE.Vector4()}},
			{blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true},
		);
		this.qFoco = mat('varying vec2 vUv; uniform sampler2D t; void main(){vec3 c=texture2D(t,vUv).rgb; float m=max(c.r,max(c.g,c.b)); gl_FragColor=vec4(c/max(1.-.3*m,1e-3),1.);}', {t: {value: this.s.texture}});
		this.qBrillo = mat(
			'varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float u; void main(){vec3 s=vec3(0.); for(int i=0;i<4;i++){vec2 o=vec2(i==0||i==2?-1.:1., i<2?-1.:1.); vec3 c=min(texture2D(t,vUv+o*px).rgb,vec3(12.)); float m=max(c.r,max(c.g,c.b)); s+=c*max(0.,m-u)/max(m,1e-3);} gl_FragColor=vec4(s*.25,1.);}',
			{t: {value: this.f.texture}, px: {value: new THREE.Vector2(1 / w, 1 / h)}, u: {value: 1}},
		);
		this.qBlur = mat(
			'varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){vec3 s=texture2D(t,vUv).rgb*.1964; s+=(texture2D(t,vUv+d*1.411).rgb+texture2D(t,vUv-d*1.411).rgb)*.2969; s+=(texture2D(t,vUv+d*3.294).rgb+texture2D(t,vUv-d*3.294).rgb)*.0945; s+=(texture2D(t,vUv+d*5.176).rgb+texture2D(t,vUv-d*5.176).rgb)*.0104; gl_FragColor=vec4(s,1.);}',
			{t: {value: null}, d: {value: new THREE.Vector2()}},
		);
		this.qFin = mat(
			`varying vec2 vUv; uniform sampler2D t,b1,b2; uniform vec2 px; uniform float exp_,bl,vin,frio,sat,con,neg;
			vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
			void main(){
				vec3 c0=texture2D(t,vUv).rgb, n1=texture2D(t,vUv+vec2(px.x,0.)).rgb, n2=texture2D(t,vUv-vec2(px.x,0.)).rgb, n3=texture2D(t,vUv+vec2(0.,px.y)).rgb, n4=texture2D(t,vUv-vec2(0.,px.y)).rgb;
				vec3 lo=min(c0,min(min(n1,n2),min(n3,n4))), hi=max(c0,max(max(n1,n2),max(n3,n4)));
				c0=clamp(c0+(c0-(n1+n2+n3+n4)*.25)*.75,lo-(hi-lo)*.12,hi+(hi-lo)*.12);
				vec3 c=max(c0,0.)+bl*(texture2D(b1,vUv).rgb*.55+texture2D(b2,vUv).rgb*.75);
				vec2 q=(vUv-.5)*vec2(.86,1.); float v=1.-vin*smoothstep(.12,.72,dot(q,q)*2.1);
				c=aces(c*exp_*v*.72);
				float l=dot(c,vec3(.2126,.7152,.0722));
				c=mix(vec3(l),c,sat);
				c=mix(c,c*vec3(.90,1.0,1.10)+vec3(0.,.002,.006),frio*(1.-smoothstep(0.,.42,l)));
				c=mix(c,c*vec3(1.03,1.0,.955),smoothstep(.3,.9,l)*.6);
				c=pow(max(c,0.),vec3(1.));
				c=mix(c,smoothstep(0.,1.,c),(con-1.)+.12);
				c*=1.-neg;
				gl_FragColor=vec4(mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c)),1.);
			}`,
			{t: {value: this.f.texture}, b1: {value: q[0].texture}, b2: {value: q[2].texture}, px: {value: new THREE.Vector2(1 / w, 1 / h)}, exp_: {value: 1}, bl: {value: 0}, vin: {value: 0}, frio: {value: 0}, sat: {value: 1}, con: {value: 1}, neg: {value: 0}},
		);
		this.cielo.castShadow = true;
		this.cielo.shadow.bias = -0.002;
		this.cielo.shadow.normalBias = 0.03;
		this.cielo.shadow.radius = 2;
	}

	pinta(e: Escena, t: number, n = 8) {
		const {r, cam, w, h} = this;
		n = e.muestras ? Math.max(1, Math.round((e.muestras * n) / 8)) : n;
		e.porCuadro?.(t);
		const ob = (e.obturador ?? 0.5) / 30;
		const c = e.cielo;
		if (!e.escena.userData.lista) {
			// suelos, muros y fondos solo reciben sombra: proyectarla cuesta y no se ve
			e.escena.userData.lista = true;
			e.escena.traverse((o) => {
				const m = o as THREE.Mesh;
				if (m.isMesh && m.geometry.type === 'PlaneGeometry' && !m.userData.proyecta) m.castShadow = false;
			});
		}
		if (c) {
			if (this.cielo.parent !== e.escena) {
				e.escena.add(this.cielo, this.cielo.target);
				const s = this.cielo.shadow;
				s.mapSize.set(c.tam ?? 1024, c.tam ?? 1024);
				s.map?.dispose();
				s.map = null;
				Object.assign(s.camera, {left: -c.radio, right: c.radio, top: c.radio, bottom: -c.radio, near: 0.1, far: c.radio * 6});
				s.camera.updateProjectionMatrix();
			}
			this.cielo.target.position.set(...c.centro);
		}
		const solBase = e.sol ? e.sol.luz.position.clone() : null;
		r.setRenderTarget(this.s);
		r.setClearColor(0x000000, 1);
		r.clear();
		const c1 = c ? new THREE.Color(c.arriba) : null;
		const c0 = c ? new THREE.Color(c.abajo) : null;
		for (let i = 0; i < n; i++) {
			// la última muestra pasa por el centro de la lente: su profundidad guía el relleno
			const j = n - 1 - i;
			const ti = t + ((((j * 5) % n) + 0.5) / n - 0.5) * ob;
			e.actualiza?.(ti);
			const k = e.camara(ti);
			cam.fov = k.fov;
			cam.aspect = w / h;
			cam.position.set(...k.p);
			cam.up.set(0, 1, 0);
			cam.lookAt(...k.m);
			if (k.rol) cam.rotateZ(k.rol);
			cam.updateProjectionMatrix();
			const foco = k.foco ?? Math.hypot(k.p[0] - k.m[0], k.p[1] - k.m[1], k.p[2] - k.m[2]);
			LENTE.foco.value = foco;
			LENTE.ap.value = ((k.ap ?? 0) / foco) * 0.5 * this.a.height * 1.25 / Math.sqrt(n);
			const a = j * 2.39996;
			const rr = n > 1 ? Math.sqrt(j / (n - 1)) : 0;
			const dx = Math.cos(a) * rr * (k.ap ?? 0);
			const dy = Math.sin(a) * rr * (k.ap ?? 0);
			const P = cam.projectionMatrix.elements;
			const jx = n > 1 ? (halton(j + 1, 2) - 0.5) / this.a.width : 0;
			const jy = n > 1 ? (halton(j + 1, 3) - 0.5) / this.a.height : 0;
			P[8] += (-dx / foco) * P[0] + jx * 2;
			P[9] += (-dy / foco) * P[5] + jy * 2;
			cam.translateX(dx);
			cam.translateY(dy);
			cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
			cam.updateMatrixWorld();
			if (e.sol && solBase) {
				const L = e.sol.luz;
				const d = new THREE.Vector3().subVectors(L.target.position, solBase).normalize();
				const u = new THREE.Vector3(0, 1, 0).cross(d).normalize();
				const v = new THREE.Vector3().crossVectors(d, u);
				const b = (((j * 3) % n) + 0.5) * 2.39996;
				const q = Math.sqrt((((j * 3) % n) + 0.5) / n) * e.sol.radio * (n > 1 ? 1 : 0);
				L.position.copy(solBase).addScaledVector(u, Math.cos(b) * q).addScaledVector(v, Math.sin(b) * q);
				L.shadow.radius = 2 + j * 0.073;
				L.updateMatrixWorld();
			}
			if (c && c0 && c1) {
				const m = (j * 7 + 3) % n;
				const y = Math.max(c.minY ?? 0.18, 1 - (m + 0.5) / n);
				const az = m * 2.39996 + 0.7;
				const q = Math.sqrt(1 - y * y);
				this.cielo.position.set(c.centro[0] + Math.cos(az) * q * c.radio * 3, c.centro[1] + y * c.radio * 3, c.centro[2] + Math.sin(az) * q * c.radio * 3);
				this.cielo.color.copy(c0).lerp(c1, y);
				this.cielo.intensity = c.int;
				this.cielo.shadow.radius = 2 + j * 0.091;
				this.cielo.updateMatrixWorld();
				this.cielo.target.updateMatrixWorld();
			}
			r.setRenderTarget(this.a);
			r.setClearColor(0x000000, 1);
			r.clear();
			r.render(e.escena, cam);
			const us = (this.qSuma.material as THREE.ShaderMaterial).uniforms;
			us.k.value = 1 / n;
			us.o.value.set(-jx, -jy);
			us.fase.value = j * 0.618;
			us.n.value = n;
			us.par.value.set(cam.near, cam.far, foco, ((k.ap ?? 0) / foco) * P[5] * 0.5 * this.a.height);
			r.autoClear = false;
			r.setRenderTarget(this.s);
			this.qSuma.render(r);
			r.autoClear = true;
		}
		if (e.sol && solBase) e.sol.luz.position.copy(solBase);
		const g = {...GRADO, ...(typeof e.grado === 'function' ? e.grado(t) : e.grado)};
		r.setRenderTarget(this.f);
		this.qFoco.render(r);
		const pasa = (q: FullScreenQuad, dst: THREE.WebGLRenderTarget) => {
			r.setRenderTarget(dst);
			q.render(r);
		};
		(this.qBrillo.material as THREE.ShaderMaterial).uniforms.u.value = g.umbral;
		pasa(this.qBrillo, this.b[0]);
		const ub = (this.qBlur.material as THREE.ShaderMaterial).uniforms;
		const blur = (x: THREE.WebGLRenderTarget, y: THREE.WebGLRenderTarget, src: THREE.Texture, esc: number) => {
			ub.t.value = src;
			ub.d.value.set(esc / x.width, 0);
			pasa(this.qBlur, y);
			ub.t.value = y.texture;
			ub.d.value.set(0, esc / x.height);
			pasa(this.qBlur, x);
		};
		blur(this.b[0], this.b[1], this.b[0].texture, 1);
		blur(this.b[2], this.b[3], this.b[0].texture, 1);
		blur(this.b[2], this.b[3], this.b[2].texture, 2.2);
		const u = (this.qFin.material as THREE.ShaderMaterial).uniforms;
		u.exp_.value = g.exp;
		u.bl.value = g.bloom;
		u.vin.value = g.vin;
		u.frio.value = g.frio;
		u.sat.value = g.sat;
		u.con.value = g.contraste;
		u.neg.value = g.negro;
		pasa(this.qFin, null as unknown as THREE.WebGLRenderTarget);
	}

	cierra() {
		this.r.dispose();
		this.r.forceContextLoss();
	}
}

/** Proyecta un punto del mundo a píxeles del cuadro con la misma cámara que usa la toma. */
export const proyecta = (k: Camara, q: V3, w = 1080, h = 1920): {x: number; y: number; z: number} => {
	const cam = new THREE.PerspectiveCamera(k.fov, w / h, 0.05, 400);
	cam.position.set(...k.p);
	cam.lookAt(...k.m);
	if (k.rol) cam.rotateZ(k.rol);
	cam.updateMatrixWorld();
	cam.updateProjectionMatrix();
	const v = new THREE.Vector3(...q).project(cam);
	return {x: (v.x * 0.5 + 0.5) * w, y: (0.5 - v.y * 0.5) * h, z: v.z};
};
