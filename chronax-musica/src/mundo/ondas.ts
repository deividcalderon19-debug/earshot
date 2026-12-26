// Representaciones del sonido: anillos en relieve, cintas de forma de onda, espectros y partículas que cambian de forma.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { MeshSurfaceSampler } from "three/examples/jsm/math/MeshSurfaceSampler.js";
import { azar } from "../lib/tiempo";
import { COL, ESCALA_PX } from "./util";

const RUIDO = `float h1(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float ru(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z); }`;

export type OpOndas = { r0?: number; r1?: number; n?: number; color?: number; color2?: number; alto?: number; k?: number; vel?: number; grueso?: number; irregular?: number; ang?: [number, number] };
/** Anillos concéntricos que ondulan en vertical alrededor de una fuente. `golpes` son los instantes en que la fuente suena. */
export const ondas3D = (golpes: number[], o: OpOndas = {}) => {
  const r0 = o.r0 ?? 0.6, r1 = o.r1 ?? 4.2, n = o.n ?? 30, gr = o.grueso ?? 0.011, [a0, a1] = o.ang ?? [0, Math.PI * 2]; const gs: THREE.BufferGeometry[] = [];
  for (let i = 0; i < n; i++) { const r = r0 + ((r1 - r0) * i) / (n - 1); gs.push(new THREE.RingGeometry(r - gr, r + gr, 200, 1, a0, a1 - a0).rotateX(-Math.PI / 2)); }
  const G = golpes.slice(0, 8); while (G.length < 8) G.push(1e6);
  const u = { t: { value: 0 }, g: { value: G }, r0: { value: r0 }, r1: { value: r1 }, c: { value: new THREE.Color(o.color ?? COL.dorado) }, c2: { value: new THREE.Color(o.color2 ?? COL.ocre) }, alto: { value: o.alto ?? 0.16 }, k: { value: o.k ?? 7 }, vel: { value: o.vel ?? 2.1 }, op: { value: 1 }, irr: { value: o.irregular ?? 0.25 } };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: `${RUIDO} uniform float t,g[8],r0,r1,alto,k,vel,irr; varying float a,e; void main(){ vec3 p=position; float r=length(p.xz), th=atan(p.z,p.x); float y=0.; e=0.;
      for(int i=0;i<8;i++){ float d=t-g[i]; if(d<=0.||d>6.) continue; float f=r0+d*vel; float z=(f-r); float en=exp(-z*z*1.1)*step(0.,d)*exp(-d*.55)*smoothstep(0.,.25,d); y+=sin(z*k)*en; e+=en; }
      y*=1.+irr*(ru(vec3(cos(th)*2.,sin(th)*2.,t*.35))*2.-1.); p.y+=y*alto; a=(.16+1.7*e)*smoothstep(r0,r0+.25,r)*(1.-smoothstep(r1*.62,r1,r)); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: `uniform vec3 c,c2; uniform float op; varying float a,e; void main(){ gl_FragColor=vec4(mix(c2,c,clamp(e,0.,1.))*a*op,1.); }` });
  const g = new THREE.Mesh(mergeGeometries(gs), m); g.frustumCulled = false; g.renderOrder = 4; g.userData.t = u.t; g.userData.u = u; return g as unknown as THREE.Mesh & { userData: { t: THREE.IUniform<number>; u: typeof u } };
};

export type OpCinta = { largo?: number; alto?: number; grueso?: number; capas?: number; color?: number; color2?: number; tipo?: number; separa?: number };
/** Forma de onda en el espacio. tipo 0: soplo de una flauta; 1: señal electrónica; 2: guitarra saturada. */
export const cinta = (o: OpCinta = {}) => {
  const L = o.largo ?? 6, n = o.capas ?? 5; const u = { t: { value: 0 }, L: { value: L }, alto: { value: o.alto ?? 0.5 }, gr: { value: o.grueso ?? 0.012 }, c: { value: new THREE.Color(o.color ?? COL.dorado) }, c2: { value: new THREE.Color(o.color2 ?? COL.terracota) }, tipo: { value: o.tipo ?? 0 }, op: { value: 1 }, traza: { value: 1 }, mezcla: { value: 0 } };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: `${RUIDO} attribute float capa; uniform float t,L,alto,gr,tipo,mezcla; varying float a,x,q;
      float on(float s, float c){ float en=sin(3.14159*clamp(s,0.,1.)); en=pow(en,.8); float w0=sin(s*46.-t*5.+c*.35)*(.55+.45*sin(s*9.+t*.9+c)) + .35*sin(s*93.-t*8.+c);
        float w1=(sin(s*30.-t*3.6+c*.5)>0.?1.:-1.)*.5*(.6+.4*sin(s*5.+t))+.5*(fract(s*14.-t*1.1+c*.12)*2.-1.); float w2=clamp(3.2*sin(s*40.-t*7.+c*.3)+1.8*sin(s*61.-t*9.),-1.,1.)*(.7+.5*ru(vec3(s*22.,t*2.,c)));
        float w=tipo<.5?mix(w0,w1,mezcla):tipo<1.5?mix(w1,w2,mezcla):w2; return w*en*(1.-.13*c); }
      void main(){ vec3 p=position; float s=p.x/L+.5; float y=on(s,capa), y1=on(s+.0015,capa); float dx=.0015*L, dy=(y1-y)*alto; vec2 nn=normalize(vec2(-dy,dx)); p.y=y*alto+nn.y*uv.y*gr*2.-nn.y*gr; p.x+=nn.x*(uv.y*2.-1.)*gr; p.z+=capa*.055-.1; x=s; q=capa; a=1.-.15*capa; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: `uniform vec3 c,c2; uniform float op,traza; varying float a,x,q; void main(){ if(x>traza) discard; float e=smoothstep(0.,.06,x)*smoothstep(1.,.94,x); gl_FragColor=vec4(mix(c,c2,q/5.)*a*e*op*(1.+2.*smoothstep(traza-.03,traza,x)*step(traza,.999)),1.); }` });
  const gs = Array.from({ length: n }, (_, i) => { const g = new THREE.PlaneGeometry(L, 1, 900, 1); const k = new Float32Array(g.attributes.position.count).fill(i); g.setAttribute("capa", new THREE.BufferAttribute(k, 1)); const p = g.attributes.position as THREE.BufferAttribute; for (let j = 0; j < p.count; j++) p.setY(j, 0); return g; });
  const g = new THREE.Mesh(mergeGeometries(gs), m); g.frustumCulled = false; g.renderOrder = 5; g.userData.t = u.t; g.userData.u = u; return g as unknown as THREE.Mesh & { userData: { t: THREE.IUniform<number>; u: typeof u } };
};

/** Barras de espectro dispuestas en arco. */
export const espectro = (n: number, r: number, o: { arco?: number; alto?: number; color?: number; color2?: number; ancho?: number } = {}) => {
  const arco = o.arco ?? 2.2, g = new THREE.BoxGeometry(o.ancho ?? 0.035, 1, 0.035).translate(0, 0.5, 0); const u = { t: { value: 0 }, op: { value: 1 }, c: { value: new THREE.Color(o.color ?? COL.jadeClaro) }, c2: { value: new THREE.Color(o.color2 ?? COL.dorado) }, alto: { value: o.alto ?? 0.9 } };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `${RUIDO} attribute float id; uniform float t,alto; varying float y,f; void main(){ f=id; float arm=0.; for(int k=1;k<7;k++){ float c=float(k)*.135-.02; arm+=exp(-pow((id-c)*62.,2.))/pow(float(k),.55); } float h=alto*(.05+.95*arm*(.75+.35*sin(t*9.+id*30.))+.10*ru(vec3(id*40.,t*5.,1.))); vec3 p=position; y=p.y; p.y*=h; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(p,1.); }`,
    fragmentShader: `uniform vec3 c,c2; uniform float op; varying float y,f; void main(){ gl_FragColor=vec4(mix(c,c2,y)*(.35+.9*y)*op,1.); }` });
  const ids = new Float32Array(n), me = new THREE.InstancedMesh(g, m, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Vector3(1, 1, 1);
  for (let i = 0; i < n; i++) { const f = i / (n - 1), a = (f - 0.5) * arco; ids[i] = f; q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), a); M.compose(new THREE.Vector3(Math.sin(a) * r, 0, Math.cos(a) * r - r), q, e); me.setMatrixAt(i, M); }
  g.setAttribute("id", new THREE.InstancedBufferAttribute(ids, 1)); me.frustumCulled = false; me.renderOrder = 5; me.userData.t = u.t; me.userData.u = u; return me as unknown as THREE.Object3D & { userData: { t: THREE.IUniform<number>; u: typeof u } };
};

/** Puntos repartidos sobre la superficie de un objeto, en coordenadas del mundo. */
export const muestras = (o: THREE.Object3D, n: number, sem = 5): Float32Array => {
  o.updateMatrixWorld(true); const gs: THREE.BufferGeometry[] = []; o.traverse((m) => { if (!(m instanceof THREE.Mesh)) return; const s = m.geometry as THREE.BufferGeometry; const g = new THREE.BufferGeometry(); g.setAttribute("position", (s.index ? s.toNonIndexed() : s).attributes.position.clone()); const p = g.attributes.position as THREE.BufferAttribute; const f = new Float32Array(p.count * 3), v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); f.set([v.x, v.y, v.z], i * 3); } g.setAttribute("position", new THREE.BufferAttribute(f, 3)); gs.push(g); });
  const r = azar(sem), s = new MeshSurfaceSampler(new THREE.Mesh(mergeGeometries(gs))); (s as unknown as { randomFunction: () => number }).randomFunction = r; s.build(); const p = new Float32Array(n * 3), v = new THREE.Vector3(); for (let i = 0; i < n; i++) { s.sample(v); p.set([v.x, v.y, v.z], i * 3); } return p;
};
/** Nube de partículas que viaja de una forma a otra. `k` va de 0 a 1. */
export const morfo = (a: Float32Array, b: Float32Array, o: { c0?: number; c1?: number; tam?: number; giro?: number; abre?: number } = {}) => {
  const n = a.length / 3, r = azar(31), s = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++) s[i] = r();
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(a, 3)); g.setAttribute("b", new THREE.BufferAttribute(b, 3)); g.setAttribute("s", new THREE.BufferAttribute(s, 2));
  const u = { t: { value: 0 }, k: { value: 0 }, op: { value: 1 }, c0: { value: new THREE.Color(o.c0 ?? COL.dorado) }, c1: { value: new THREE.Color(o.c1 ?? COL.terracota) }, tam: { value: o.tam ?? 0.011 }, giro: { value: o.giro ?? 2.6 }, abre: { value: o.abre ?? 1 }, esc: ESCALA_PX };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `${RUIDO} attribute vec3 b; attribute vec2 s; uniform float t,k,tam,giro,abre,esc; varying vec3 col; varying float al; uniform vec3 c0,c1;
      void main(){ float q=clamp(k*1.45-s.x*.45,0.,1.); q=q*q*(3.-2.*q); float m=sin(3.14159*q); vec3 p=mix(position,b,q); vec3 ce=vec3(0.,p.y*.0,0.); float an=m*giro*(.5+s.y); float ca=cos(an), sa=sin(an); p.xz=mat2(ca,-sa,sa,ca)*p.xz; vec3 d=vec3(ru(p*1.3+s.xyx*4.+t*.2),ru(p*1.3+s.yxy*5.+7.-t*.15),ru(p*1.3+s.xxy*4.+13.))-.5; p+=d*m*1.9*abre; p.xz*=1.+m*.35*abre;
      vec4 v=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; gl_PointSize=min(tam*(.5+1.1*s.y)*2600./max(-v.z,.3),22.)*esc; col=mix(c0,c1,q); al=.55+.8*m; }`,
    fragmentShader: `varying vec3 col; varying float al; uniform float op; void main(){ float d=1.-smoothstep(0.,.5,length(gl_PointCoord-.5)); gl_FragColor=vec4(col*d*d*al*op,1.); }` });
  const p = new THREE.Points(g, m); p.frustumCulled = false; p.renderOrder = 7; p.userData.t = u.t; p.userData.u = u; return p as unknown as THREE.Points & { userData: { t: THREE.IUniform<number>; u: typeof u } };
};

/** Hace que un objeto aparezca o se deshaga con un borde incandescente. Devuelve el uniforme (0 = invisible, 1 = completo). */
export const disuelve = (o: THREE.Object3D, color = 0xffc060, escala = 4): THREE.IUniform<number> => {
  const k = { value: 1 }, c = { value: new THREE.Color(color) }; o.traverse((m) => { if (!(m instanceof THREE.Mesh)) return; const clon = (x: THREE.Material) => { const q = x.clone(); const antes = x.onBeforeCompile; q.onBeforeCompile = (s, r) => { antes.call(q, s, r); s.uniforms.kD = k; s.uniforms.cD = c;
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vD;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvD=(modelMatrix*vec4(position,1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vD; uniform float kD; uniform vec3 cD;\n${RUIDO}`).replace("#include <dithering_fragment>", `#include <dithering_fragment>\n{ float nD=ru(vD*${escala.toFixed(1)})*.62+ru(vD*${(escala * 4).toFixed(1)})*.38; float dD=kD*1.2-.1-nD; if(dD<0.) discard; gl_FragColor.rgb+=cD*2.2*(1.-smoothstep(0.,.07,dD))*step(kD,.999); }`); }; q.customProgramCacheKey = () => `disuelve${escala}${x.type}${x.uuid}`; return q; };
    m.material = Array.isArray(m.material) ? m.material.map(clon) : clon(m.material); }); return k;
};
export { RUIDO };
