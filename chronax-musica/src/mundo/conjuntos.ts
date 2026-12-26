// Conjuntos que se usan en varias escenas: orquesta sin músicos y simulación de ondas en una plaza.
import * as THREE from "three";
import { azar } from "../lib/tiempo";
import { pieza } from "./recursos";
import { malla } from "./utileria";

const PIE: [number, number, number] = [Math.PI / 2, 0, Math.PI / 2];   // modelos tumbados a lo largo de X: mástil hacia arriba, frente a +Z
export const parado = PIE;
/** Orquesta sinfónica: los instrumentos ocupan el lugar de sus intérpretes y se mueven con la música. */
export const orquesta = async () => {
  const [vi, ce, co, tr, tp, ar, ti] = await Promise.all([pieza("violin", { alto: 0.62, giro: PIE, original: true, env: 0.7 }), pieza("cello", { alto: 1.24, giro: PIE, original: true, env: 0.7 }), pieza("contrabajo", { alto: 1.85, original: true, env: 0.7 }), pieza("corno", { ancho: 0.62, original: true, env: 1.1 }), pieza("trompeta", { ancho: 0.56, original: true, env: 1.1 }), pieza("arpa", { alto: 1.9, giro: [0, -Math.PI / 2, 0], original: true, env: 0.6 }), pieza("timbal", { alto: 0.95, original: true, env: 0.8 })]);
  const g = new THREE.Group(), r = azar(12), ms: { o: THREE.Object3D; f: number; y: number; z: number; k: number }[] = [];
  const N = [0, 0.3, 0.62, 1.0], R = [2.0, 3.0, 4.05, 5.2];   // gradas curvas en torno al podio
  const pon = (m: THREE.Object3D, f: number, a: number, y: number, z: number, k: number) => { const e = new THREE.Group(), i = m.clone(true); e.position.set(Math.sin(a) * R[f], N[f], -Math.cos(a) * R[f]); e.rotation.y = -a; i.position.y = y; i.rotation.z = z; e.add(i); g.add(e); ms.push({ o: i, f: r() * 6.28, y, z, k }); };
  for (let i = 0; i < 4; i++) pon(vi, 0, -0.98 + i * 0.27, 0.78, -0.42, 0.13); for (let i = 0; i < 3; i++) pon(ce, 0, 0.12 + i * 0.36, 0.08, 0.14, 0.05);
  for (let i = 0; i < 6; i++) pon(vi, 1, -0.98 + i * 0.18, 0.82, -0.42, 0.13); for (let i = 0; i < 3; i++) pon(ce, 1, 0.24 + i * 0.25, 0.08, 0.14, 0.05);
  for (let i = 0; i < 4; i++) pon(tr, 2, -0.62 + i * 0.17, 0.72, 0.12, 0.06); for (let i = 0; i < 4; i++) pon(tp, 2, 0.1 + i * 0.16, 0.8, 0.14, 0.05);
  pon(ar, 3, -0.6, 0, 0, 0); for (const x of [-0.42, -0.28]) pon(co, 3, x, 0.03, 0.05, 0.03); for (const x of [-0.09, 0.1]) pon(ti, 3, x, 0.02, 0, 0); for (const x of [0.28, 0.42]) pon(co, 3, x, 0.03, 0.05, 0.03);
  const pal = new THREE.MeshStandardMaterial({ color: 0x2f1c11, roughness: 0.42, side: THREE.DoubleSide }), oro = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xe3a24a).multiplyScalar(0.85) }); const pr: THREE.Vector2[] = [new THREE.Vector2(0.01, 0)]; for (let i = 1; i < 4; i++) { const q = (R[i] + R[i - 1]) / 2 + 0.06; pr.push(new THREE.Vector2(q, N[i - 1]), new THREE.Vector2(q, N[i])); } pr.push(new THREE.Vector2(6.3, N[3]), new THREE.Vector2(6.3, 0));
  const gr = malla(new THREE.LatheGeometry(pr, 120, Math.PI - 1.35, 2.7).toNonIndexed(), pal); gr.geometry.computeVertexNormals(); g.add(gr); for (let i = 1; i < 4; i++) { const q = (R[i] + R[i - 1]) / 2 + 0.06; const l = malla(new THREE.TorusGeometry(q, 0.009, 5, 120, 2.7).rotateX(-Math.PI / 2).rotateY(Math.PI / 2 - 1.35), oro, false); l.position.y = N[i]; g.add(l); }
  return { g, anima: (t: number, fuerza = 1) => { for (const m of ms) { m.o.rotation.z = m.z + m.k * fuerza * Math.sin(t * 3.1 + m.f * 0.35); if (m.k) m.o.position.y = m.y + 0.018 * fuerza * Math.sin(t * 2.3 + m.f); } } };
};

/** Frentes de onda en un recinto rectangular. Los rebotes se calculan con fuentes imagen de primer orden: esquema visual, no medición acústica. */
export const ondaPlaza = (w: number, d: number, fuente: [number, number], golpes: number[], o: { vel?: number; directo?: number; rebote?: number; ancho?: number; alcance?: number } = {}) => {
  const G = golpes.slice(0, 6); while (G.length < 6) G.push(1e6);
  const u = { t: { value: 0 }, g: { value: G }, s: { value: new THREE.Vector2(...fuente) }, m: { value: new THREE.Vector2(w / 2, d / 2) }, vel: { value: o.vel ?? 3.4 }, c: { value: new THREE.Color(o.directo ?? 0xf0b954) }, c2: { value: new THREE.Color(o.rebote ?? 0x2fb3c2) }, op: { value: 1 }, an: { value: o.ancho ?? 0.09 }, al: { value: o.alcance ?? 1.2 } };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: `varying vec2 p; void main(){ p=position.xz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec2 p; uniform float t,g[6],vel,op,an,al; uniform vec2 s,m; uniform vec3 c,c2;
      float fr(vec2 q,float d){ if(d<=0.) return 0.; float r=length(p-q), f=d*vel; float z=r-f; float o=0.; for(int k=0;k<4;k++){ float y=(z+float(k)*an*4.2)/an; o+=exp(-y*y)*(1.-.22*float(k)); } return o*exp(-f*.13/al)*smoothstep(0.,.4,f)+.10*exp(-max(-z,0.)*1.1)*step(z,0.)*exp(-f*.2); }
      void main(){ vec3 col=vec3(0.); for(int i=0;i<6;i++){ float d=t-g[i]; if(d<=0.||d>7.) continue; col+=c*fr(s,d); vec2 a=vec2(2.*m.x-s.x,s.y), b=vec2(-2.*m.x-s.x,s.y), e=vec2(s.x,2.*m.y-s.y), h=vec2(s.x,-2.*m.y-s.y); col+=c2*.62*(fr(a,d)+fr(b,d)+fr(e,d)+fr(h,d)); }
        vec2 q=abs(p)/m; if(max(q.x,q.y)>1.) discard; gl_FragColor=vec4(col*op*.85,1.); }` });
  const g = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), m); g.renderOrder = 4; g.userData.t = u.t; g.userData.u = u; return g as unknown as THREE.Mesh & { userData: { t: THREE.IUniform<number>; u: typeof u } };
};

/** Cúpulas de presión que se expanden desde un punto: el mismo frente, visto en volumen. */
export const cupulas = (golpes: number[], vel: number, color = 0xf0b954, rMax = 9) => {
  const G = golpes.slice(0, 5), g = new THREE.Group(), ms = G.map(() => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(color) }, a: { value: 0 } }, vertexShader: `varying vec3 n,e; varying float y; void main(){ y=position.y; vec4 p=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); e=normalize(-p.xyz); gl_Position=projectionMatrix*p; }`, fragmentShader: `varying vec3 n,e; varying float y; uniform vec3 c; uniform float a; void main(){ float f=pow(1.-abs(dot(normalize(n),normalize(e))),2.6); float l=smoothstep(.93,1.,sin(y*62.))*.10; gl_FragColor=vec4(c*(f*.55+l*f*2.)*a*smoothstep(0.,.12,y),1.); }` }); const s = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 26, 0, Math.PI * 2, 0, Math.PI / 2), m); s.renderOrder = 6; g.add(s); return { s, m }; });
  g.userData.mueve = (t: number, op = 1) => ms.forEach(({ s, m }, i) => { const r = Math.max(0.001, (t - G[i]) * vel); s.visible = r > 0.02 && r < rMax; s.scale.setScalar(r); m.uniforms.a.value = op * Math.max(0, 1 - r / rMax) * Math.min(1, r * 2); }); return g as THREE.Group & { userData: { mueve: (t: number, op?: number) => void } };
};
