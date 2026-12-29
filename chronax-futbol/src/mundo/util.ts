import * as THREE from "three";
import { azar, lim } from "../lib/tiempo";
import type { Vista } from "./motor";
import { CERCA, LEJOS } from "./motor";

export const COL = { fondo: 0x0a0d0f, turquesa: 0x2fb3c2, jade: 0x3f8f7a, jadeClaro: 0x7fc4ab, ocre: 0xd29a3f, terracota: 0xb4532f, dorado: 0xe3bd6a, hueso: 0xefe5d0, esmeralda: 0x12936a, rojo: 0xd8262c };
export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** Tamaño de las partículas relativo a una salida de 1920 px de alto. */
export const ESCALA_PX = { value: 1 };

export const nuevaVista = (fov = 32): Vista => {
  const scene = new THREE.Scene(); scene.background = new THREE.Color(COL.fondo).convertSRGBToLinear();
  return { scene, camera: new THREE.PerspectiveCamera(fov, 9 / 16, CERCA, LEJOS), actualiza: () => {}, foco: 5, dof: 1.1, bloom: 0.9, expo: 1.15, rotulos: [] };
};

export type Clave = { t: number; p: [number, number, number]; m: [number, number, number]; fov?: number };
/** Trayectoria continua (Hermite con tangentes de diferencias finitas): la cámara no se detiene en las claves. */
export const camino = (ks: Clave[]) => {
  const canal = (f: (k: Clave) => number) => (t: number) => {
    const n = ks.length; if (n === 1) return f(ks[0]); const T = lim(t, ks[0].t, ks[n - 1].t);
    let i = 0; while (i < n - 2 && T > ks[i + 1].t) i++;
    const v = (j: number) => f(ks[j]), pend = (j: number) => (j <= 0 ? (v(1) - v(0)) / (ks[1].t - ks[0].t) : j >= n - 1 ? (v(n - 1) - v(n - 2)) / (ks[n - 1].t - ks[n - 2].t) : (v(j + 1) - v(j - 1)) / (ks[j + 1].t - ks[j - 1].t));
    const h = ks[i + 1].t - ks[i].t, u = (T - ks[i].t) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * v(i) + (u3 - 2 * u2 + u) * h * pend(i) + (3 * u2 - 2 * u3) * v(i + 1) + (u3 - u2) * h * pend(i + 1);
  };
  const c = [0, 1, 2].map((j) => canal((k) => k.p[j])), m = [0, 1, 2].map((j) => canal((k) => k.m[j])), fov = canal((k) => k.fov ?? 32);
  const mira = new THREE.Vector3();
  return (cam: THREE.PerspectiveCamera, t: number) => { cam.position.set(c[0](t), c[1](t), c[2](t)); cam.fov = fov(t); cam.lookAt(mira.set(m[0](t), m[1](t), m[2](t))); return cam.position.distanceTo(mira); };
};

export const foco = (color: number, pot: number, pos: [number, number, number], mira: [number, number, number], ang = 0.5, sombra = false, pen = 0.7) => {
  const l = new THREE.SpotLight(color, pot, 0, ang, pen, 1.4); l.position.set(...pos); l.target.position.set(...mira);
  if (sombra) { l.castShadow = true; l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -0.0006; l.shadow.normalBias = 0.02; l.shadow.radius = 5; l.shadow.camera.near = 0.5; }
  const g = new THREE.Group(); g.add(l, l.target); g.userData.luz = l; return g as THREE.Group & { userData: { luz: THREE.SpotLight } };
};

/** Suelo de obsidiana que se pierde en la oscuridad. */
export const piso = (r = 14, color = 0x15191b, rug = 0.62) => {
  const m = new THREE.MeshStandardMaterial({ color, roughness: rug, metalness: 0.15, transparent: true, depthWrite: false });
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vPiso;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvPiso = position;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vPiso;\nfloat hp(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\nfloat np(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hp(i),hp(i+vec2(1,0)),f.x),mix(hp(i+vec2(0,1)),hp(i+vec2(1,1)),f.x),f.y);}`)
      .replace("#include <color_fragment>", `#include <color_fragment>\nfloat rr=np(vPiso.xy*1.3)*.5+np(vPiso.xy*5.)*.3+np(vPiso.xy*19.)*.2; diffuseColor.rgb*=.55+.9*rr; diffuseColor.a*=1.-smoothstep(${(r * 0.45).toFixed(2)},${r.toFixed(2)},length(vPiso.xy));`);
  };
  const g = new THREE.Mesh(new THREE.CircleGeometry(r, 48), m); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; return g;
};

/** Halo de color detrás de las piezas, sin bordes. */
export const halo = (color: number, r: number, pos: [number, number, number], a = 0.35) => {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(color) }, a: { value: a } },
    vertexShader: `varying vec2 v; void main(){ v=uv-.5; vec4 p=modelViewMatrix*vec4(0.,0.,0.,1.); p.xy+=position.xy; gl_Position=projectionMatrix*p; }`,
    fragmentShader: `varying vec2 v; uniform vec3 c; uniform float a; void main(){ float d=1.-smoothstep(0.,.5,length(v)); gl_FragColor=vec4(c*a*d*d,1.); }` });
  const g = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), m); g.position.set(...pos); g.renderOrder = -5; g.userData.a = m.uniforms.a; return g;
};

/** Cono de luz con polvo en suspensión: aproximación aditiva a la luz volumétrica. */
export const haz = (de: [number, number, number], a: [number, number, number], r0: number, r1: number, color = 0xffd9a0, op = 0.16) => {
  const A = V(...de), B = V(...a), L = A.distanceTo(B); const geo = new THREE.CylinderGeometry(r0, r1, L, 40, 1, true); geo.translate(0, -L / 2, 0);
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(color) }, op: { value: op }, t: { value: 0 } },
    vertexShader: `varying vec3 n, e; varying float y; varying vec3 w; void main(){ y=uv.y; n=normalize(normalMatrix*normal); vec4 p=modelViewMatrix*vec4(position,1.); e=normalize(-p.xyz); w=position; gl_Position=projectionMatrix*p; }`,
    fragmentShader: `varying vec3 n, e; varying float y; varying vec3 w; uniform vec3 c; uniform float op, t;
      float h(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
      float ns(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
      void main(){ float b=pow(clamp(abs(dot(normalize(n),normalize(e))),1e-4,1.),2.2); float k=smoothstep(0.,.35,y)*mix(.35,1.,y); float g=.6+.8*ns(w*.8+vec3(0.,t*.25,t*.1)); gl_FragColor=vec4(c*op*b*k*g,1.); }` });
  const g = new THREE.Mesh(geo, m); g.position.copy(A); g.quaternion.setFromUnitVectors(V(0, -1, 0), B.clone().sub(A).normalize()); g.renderOrder = 5; g.userData.t = m.uniforms.t; g.userData.op = m.uniforms.op; return g;
};

/** Partículas de polvo con deriva determinista. */
export const polvo = (n: number, caja: [number, number, number], centro: [number, number, number], color = 0xf0d3a0, tam = 0.02, op = 0.8, sem = 7) => {
  const r = azar(sem), p = new Float32Array(n * 3), s = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) { p.set([(r() - 0.5) * caja[0] + centro[0], (r() - 0.5) * caja[1] + centro[1], (r() - 0.5) * caja[2] + centro[2]], i * 3); s.set([r(), r()], i * 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("s", new THREE.BufferAttribute(s, 2));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, c: { value: new THREE.Color(color) }, tam: { value: tam }, op: { value: op }, esc: ESCALA_PX },
    vertexShader: `attribute vec2 s; uniform float t, tam, esc; varying float a; void main(){ vec3 p=position; float f=s.x*6.283; p+=vec3(sin(t*.31+f)*.22, sin(t*.23+f*2.)*.16+mod(t*.02*(s.y+.3),1.)*.2, cos(t*.27+f*3.)*.22);
      vec4 q=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*q; float k=tam*(.4+1.3*s.y*s.y)*2600./max(-q.z,.3); gl_PointSize=min(k,34.)*esc; a=(.25+.75*s.x)*(.65+.35*sin(t*1.3+f*5.))*min(1.,14./max(k,1.)); }`,
    fragmentShader: `uniform vec3 c; uniform float op; varying float a; void main(){ float d=1.-smoothstep(0.,.5,length(gl_PointCoord-.5)); gl_FragColor=vec4(c*d*d*a*op,1.); }` });
  const o = new THREE.Points(g, m); o.frustumCulled = false; o.renderOrder = 6; o.userData.t = m.uniforms.t; o.userData.op = m.uniforms.op; return o;
};

export type OpLamina = { ancho?: number; alto?: number; normal?: THREE.Texture; altura?: THREE.Texture; rel?: number; brillo?: number; alfa?: boolean; encuadre?: [number, number, number, number]; canto?: boolean; /** Desvanece los bordes en esa fracción del ancho y del alto. */ difum?: number };
/** Fotografía en el espacio. `encuadre` recorta en UV (u0, v0, u1, v1) y puede animarse; `luz` mueve una luz rasante sobre el relieve. */
export const lamina = (t: THREE.Texture, o: OpLamina = {}) => {
  const im = t.image as { width: number; height: number }; const e = o.encuadre ?? [0, 0, 1, 1]; const asp = (im.width * (e[2] - e[0])) / (im.height * (e[3] - e[1]));
  const w = o.ancho ?? (o.alto as number) * asp, h = o.alto ?? w / asp; const seg = o.altura ? 230 : 1;
  const u = { m: { value: t }, n: { value: o.normal ?? null }, hh: { value: o.altura ?? null }, rel: { value: o.rel ?? 0 }, enc: { value: new THREE.Vector4(...e) }, luz: { value: new THREE.Vector4(0.3, 0.7, 0.6, 0) }, brillo: { value: o.brillo ?? 1 }, op: { value: 1 }, lam: { value: new THREE.Vector2(w, h) }, gris: { value: 0 }, noche: { value: 0.16 }, rad: { value: 0.62 }, corte: { value: new THREE.Vector2(0, 0) } };
  const m = new THREE.ShaderMaterial({ uniforms: u, transparent: true, side: THREE.DoubleSide, defines: { ...(o.normal ? { NORMAL: 1 } : {}), ...(o.altura ? { ALTURA: 1 } : {}), ...(o.alfa ? { ALFA: 1 } : {}), ...(o.canto ? { CANTO: 1 } : {}), ...(o.difum ? { DIFUM: o.difum.toFixed(3) } : {}) },
    vertexShader: `varying vec2 v; varying float vX; uniform sampler2D hh; uniform float rel; uniform vec4 enc; void main(){ v=uv; vec3 p=position; vX=(modelMatrix*vec4(position,1.)).x;
      #ifdef ALTURA
      vec2 b=min(uv,1.-uv); p.z+=(texture2D(hh,mix(enc.xy,enc.zw,uv)).r-.5)*rel*smoothstep(0.,.03,min(b.x,b.y));
      #endif
      gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: `varying vec2 v; varying float vX; uniform sampler2D m, n; uniform vec4 enc, luz; uniform float brillo, op, gris, noche, rad; uniform vec2 lam, corte;
      void main(){ if((vX-corte.x)*corte.y>0.) discard; vec2 uvx=mix(enc.xy,enc.zw,v); vec4 c=texture2D(m,uvx); vec3 col=c.rgb; float a=op;
      #ifdef ALFA
      a*=c.a; if(a<.02) discard;
      #endif
      #ifdef NORMAL
      vec3 nn=normalize(texture2D(n,uvx).xyz*2.-1.); vec2 d=(luz.xy-v)*lam/max(lam.x,lam.y); vec3 L=normalize(vec3(d,luz.z*.55)); float at=1.-smoothstep(0.,rad*1.6,length(d)); float dif=max(dot(nn,L),0.);
      float esp=pow(max(dot(reflect(-L,nn),vec3(0.,0.,1.)),0.),14.);
      col=mix(col, col*(noche+dif*at*1.45)*vec3(1.05,.98,.88)+vec3(1.,.78,.45)*esp*at*.05, luz.w);
      #endif
      col=mix(col,vec3(dot(col,vec3(.299,.587,.114))),gris);
      #ifdef CANTO
      vec2 bb=min(v,1.-v)*lam; float ed=1.-smoothstep(.010,.016,min(bb.x,bb.y)); col=mix(col,vec3(.62,.44,.18),ed*.85);
      #endif
      #ifdef DIFUM
      vec2 df=smoothstep(vec2(0.),vec2(DIFUM),min(v,1.-v)); a*=df.x*df.y;
      #endif
      gl_FragColor=vec4(col*brillo,a); }` });
  const g = new THREE.Mesh(new THREE.PlaneGeometry(w, h, seg, Math.max(1, Math.round((seg * h) / w))), m);
  g.userData.u = u; g.userData.w = w; g.userData.h = h; return g as THREE.Mesh<THREE.PlaneGeometry, THREE.ShaderMaterial> & { userData: { u: typeof u; w: number; h: number } };
};

/** Entorno sencillo para reflejos en metal y piedra pulida. */
export const entorno = (r: THREE.WebGLRenderer) => {
  const s = new THREE.Scene(); const caja = (c: number, i: number, x: number, y: number, z: number, w: number, h: number) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.background = new THREE.Color(0x0c0f10); caja(0xffe2b0, 9, 4, 5, 3, 3, 3); caja(0xffc070, 3, -5, 1, 3, 2, 5); caja(0x6fc7b0, 2.2, 0, 1, -6, 8, 3); caja(0x553018, 1.2, 0, -5, 0, 9, 9);
  const g = new THREE.PMREMGenerator(r); const t = g.fromScene(s, 0.04).texture; g.dispose(); return t;
};
export const cadaCuadro = (v: Vista, t: number) => v.scene.traverse((o) => { if (o.userData.t) o.userData.t.value = t; if (o.userData.auto) (o.userData.auto as (t: number) => void)(t); });
