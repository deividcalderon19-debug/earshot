// Utilería: instrumentos y muebles construidos por código, sin marcas comerciales.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { azar } from "../lib/tiempo";
import { pieza, textura } from "./recursos";
import { COL, V, haz } from "./util";

export const malla = (g: THREE.BufferGeometry, m: THREE.Material, sombra = true) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = sombra; return o; };
const est = (color: number, r = 0.8, me = 0, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: r, metalness: me, ...o });
const lienzo = (w: number, h: number, f: (x: CanvasRenderingContext2D) => void, dato = false) => { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d") as CanvasRenderingContext2D); const t = new THREE.CanvasTexture(c); t.colorSpace = dato ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
export { lienzo };

// Perfil medido sobre la fotografía del tlalpanhuéhuetl de Malinalco (tools/huehuetl.py): [radio, altura]
const PERFIL: [number, number][] = [[0.684, 0], [0.783, 0.118], [0.871, 0.289], [0.928, 0.479], [0.964, 0.688], [0.981, 0.954], [0.979, 1.259], [0.966, 1.544], [0.949, 1.772], [0.932, 1.962], [0.913, 2.086]];
/** Tlalpanhuéhuetl de Malinalco: volumen a partir de una foto, con un parche añadido como hipótesis. */
export const huehuetl = async (alto = 1.6) => {
  const [m, n] = await Promise.all([textura("tex/huehuetl.jpg"), textura("tex/huehuetl_n.jpg", true)]); for (const t of [m, n]) { t.wrapS = THREE.RepeatWrapping; }
  const en = (y: number) => { let i = 0; while (i < PERFIL.length - 2 && y > PERFIL[i + 1][1]) i++; const [a, b] = [PERFIL[i], PERFIL[i + 1]]; return a[0] + ((b[0] - a[0]) * (y - a[1])) / (b[1] - a[1]); };
  const pts = Array.from({ length: 60 }, (_, i) => new THREE.Vector2(en((2.086 * i) / 59), (2.086 * i) / 59)); const g = new THREE.Group();
  const c = malla(new THREE.LatheGeometry(pts, 96).rotateY(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: m, normalMap: n, normalScale: new THREE.Vector2(1.3, 1.3), roughness: 0.52, metalness: 0.05, side: THREE.DoubleSide }));
  const cuero = lienzo(512, 512, (x) => { x.fillStyle = "#c9a777"; x.fillRect(0, 0, 512, 512); const r = azar(4); for (let i = 0; i < 130; i++) { const X = r() * 512, Y = r() * 512, q = 9 + r() * 13; x.fillStyle = "rgba(70,40,18,.75)"; x.beginPath(); x.ellipse(X, Y, q, q * 0.75, r() * 3, 0, 7); x.fill(); x.fillStyle = "#b98a52"; x.beginPath(); x.ellipse(X, Y, q * 0.5, q * 0.36, r() * 3, 0, 7); x.fill(); } });
  const p = malla(new THREE.CylinderGeometry(0.925, 0.935, 0.03, 72), est(0xffffff, 0.7, 0, { map: cuero })); p.position.y = 2.095; const aro = malla(new THREE.CylinderGeometry(0.955, 0.965, 0.13, 72, 1, true), est(0xffffff, 0.75, 0, { map: cuero, side: THREE.DoubleSide })); aro.position.y = 2.04;
  g.add(c, p, aro); g.scale.setScalar(alto / 2.11); const f = new THREE.Group(); f.add(g); f.userData.alto = alto; return f;
};

/** Cascabel de cobre fundido: cuerpo abierto por una ranura y argolla de suspensión. */
export const cascabel = (alto = 0.4, color = 0xb0713a) => {
  const m = est(color, 0.38, 0.85, { envMapIntensity: 0.9, side: THREE.DoubleSide }); const g = new THREE.Group(); const cuerpo = malla(new THREE.LatheGeometry([[0, -0.5], [0.16, -0.49], [0.3, -0.42], [0.37, -0.28], [0.37, -0.1], [0.32, 0.08], [0.22, 0.2], [0.12, 0.27], [0.06, 0.3], [0, 0.31]].map(([x, y]) => new THREE.Vector2(x, y)), 40), m);
  const ran = malla(new THREE.BoxGeometry(0.075, 0.42, 0.8).translate(0, -0.33, 0), est(0x0b0705, 1), false); ran.scale.set(1, 1, 0.94); const hilo = (y: number, r: number) => { const t = malla(new THREE.TorusGeometry(r, 0.02, 8, 40).rotateX(Math.PI / 2), m); t.position.y = y; return t; };
  const arg = malla(new THREE.TorusGeometry(0.1, 0.035, 10, 28), m); arg.position.y = 0.39; g.add(cuerpo, ran, hilo(0.1, 0.31), hilo(0.15, 0.27), hilo(0.2, 0.22), arg); g.scale.setScalar(alto); const f = new THREE.Group(); f.add(g); return f;
};
export const sartal = (n = 5, alto = 0.34) => { const g = new THREE.Group(), r = azar(9); for (let i = 0; i < n; i++) { const s = alto * (1 - 0.14 * Math.abs(i - (n - 1) / 2)); const c = cascabel(s, [0xb0713a, 0xc08a45, 0x9c5f35][i % 3]); const p = new THREE.Group(); p.add(c); c.position.y = -0.55 * s; p.position.set((i - (n - 1) / 2) * alto * 0.92, -0.06 * Math.abs(i - (n - 1) / 2) ** 1.5 * -1, 0); c.rotation.y = r() * 1.2 - 0.6; p.userData.i = i; g.add(p); }
  const cu = malla(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(-n * alto * 0.52, 0.12, 0), V(0, -0.1, 0), V(n * alto * 0.52, 0.12, 0)), 30, 0.012, 6), est(0x6d5134, 0.95)); g.add(cu); g.userData.mueve = (t: number, f = 1) => g.children.forEach((c) => { if (c.userData.i !== undefined) { c.rotation.z = 0.2 * f * Math.sin(t * 9 + (c.userData.i as number) * 1.3); c.rotation.x = 0.12 * f * Math.sin(t * 7.3 + (c.userData.i as number) * 2.1); } }); return g; };

const tela = () => lienzo(256, 256, (x) => { x.fillStyle = "#17140f"; x.fillRect(0, 0, 256, 256); for (let i = 0; i < 256; i += 8) for (let j = 0; j < 256; j += 8) { x.fillStyle = (i + j) % 16 ? "#241e16" : "#0d0b08"; x.fillRect(i, j, 6, 6); } x.fillStyle = "rgba(210,160,70,.22)"; for (let i = 0; i < 256; i += 32) x.fillRect(i, 0, 2, 256); });
/** Amplificador de dos cuerpos con cabezal; el frente lleva una greca escalonada en lugar de marca. */
export const ampli = (w = 1.1, cuerpos = 2) => {
  const g = new THREE.Group(), t = tela(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); const neg = est(0x121314, 0.62, 0.05), dor = est(0xc79a45, 0.35, 0.8), h = w * 0.98; let y = 0;
  for (let i = 0; i < cuerpos; i++) { const c = malla(new RoundedBoxGeometry(w, h, w * 0.46, 3, 0.03), neg); c.position.y = y + h / 2; const f = malla(new THREE.PlaneGeometry(w * 0.9, h * 0.88), est(0xffffff, 0.95, 0, { map: t })); f.position.set(0, y + h / 2, w * 0.232); g.add(c, f);
    for (const a of [-1, 1]) for (const b of [-1, 1]) { const k = malla(new THREE.TorusGeometry(w * 0.19, 0.008, 6, 40), est(0x3a3126, 0.7)); k.position.set(a * w * 0.215, y + h / 2 + b * h * 0.21, w * 0.236); g.add(k); }
    for (const [sx, sy, px, py] of [[w * 0.93, 0.014, 0, h * 0.455], [w * 0.93, 0.014, 0, -h * 0.455], [0.014, h * 0.92, w * 0.458, 0], [0.014, h * 0.92, -w * 0.458, 0]]) { const l = malla(new THREE.BoxGeometry(sx, sy, 0.012), dor); l.position.set(px, y + h / 2 + py, w * 0.235); g.add(l); } y += h + 0.02; }
  const hc = w * 0.36, c = malla(new RoundedBoxGeometry(w, hc, w * 0.36, 3, 0.03), neg); c.position.y = y + hc / 2; const pan = malla(new THREE.PlaneGeometry(w * 0.9, hc * 0.36), dor); pan.position.set(0, y + hc * 0.28, w * 0.182); g.add(c, pan);
  const greca = lienzo(512, 96, (x) => { x.clearRect(0, 0, 512, 96); x.strokeStyle = "#d9ab52"; x.lineWidth = 7; for (let i = 0; i < 5; i++) { const X = 20 + i * 98; x.beginPath(); x.moveTo(X, 84); x.lineTo(X, 60); x.lineTo(X + 18, 60); x.lineTo(X + 18, 36); x.lineTo(X + 36, 36); x.lineTo(X + 36, 12); x.lineTo(X + 78, 12); x.lineTo(X + 78, 60); x.lineTo(X + 54, 60); x.lineTo(X + 54, 38); x.stroke(); } });
  const gm = malla(new THREE.PlaneGeometry(w * 0.62, w * 0.116), est(0xffffff, 0.4, 0.4, { map: greca, transparent: true })); gm.position.set(0, y + hc * 0.72, w * 0.183); g.add(gm);
  for (let i = 0; i < 8; i++) { const p = malla(new THREE.CylinderGeometry(0.022 * w, 0.026 * w, 0.03, 14).rotateX(Math.PI / 2), est(0x1a1a1a, 0.4, 0.3)); p.position.set((i - 3.5) * w * 0.093, y + hc * 0.28, w * 0.195); g.add(p); }
  const foco = new THREE.Mesh(new THREE.SphereGeometry(0.014 * w, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xff4a22).multiplyScalar(5) })); foco.position.set(w * 0.42, y + hc * 0.28, w * 0.19); g.add(foco); g.userData.alto = y + hc; return g;
};

/** Torre y puente de celosía para el escenario. */
export const celosia = (L: number, e = 0.28) => {
  const m = est(0x5c6063, 0.42, 0.8), gs: THREE.BufferGeometry[] = []; for (const y of [-e / 2, e / 2]) for (const z of [-e / 2, e / 2]) gs.push(new THREE.CylinderGeometry(0.018, 0.018, L, 6).rotateZ(Math.PI / 2).translate(0, y, z));
  const n = Math.round(L / e), dx = L / n, dia = Math.hypot(dx, e); for (let i = 0; i < n; i++) for (const s of [-1, 1]) { const x = -L / 2 + dx * (i + 0.5), a = Math.atan2(e, dx) * (i % 2 ? 1 : -1); gs.push(new THREE.CylinderGeometry(0.009, 0.009, dia, 5).rotateZ(Math.PI / 2 + a).translate(x, 0, (s * e) / 2)); gs.push(new THREE.CylinderGeometry(0.009, 0.009, dia, 5).rotateZ(Math.PI / 2 + a).translate(x, 0, 0).applyMatrix4(new THREE.Matrix4().makeRotationX(Math.PI / 2)).translate(0, (s * e) / 2, 0)); }
  return malla(mergeGeometries(gs), m);
};

export type Escena3 = { g: THREE.Group; anima: (t: number, k?: number) => void };
/** Escenario de concierto: tarima, puente de luces, amplificadores, batería y haces móviles. */
export const escenario = async (o: { colores?: number[]; bateria?: boolean; amplis?: boolean; haces?: number; ancho?: number } = {}): Promise<Escena3> => {
  const g = new THREE.Group(), A = o.ancho ?? 9, cs = o.colores ?? [0xff3a1c, 0xffb04a, 0xd8260f, 0xffa030]; const piso = malla(new THREE.BoxGeometry(A, 0.5, 6), est(0x17171a, 0.32, 0.35)); piso.position.set(0, -0.25, -0.6); const canto = malla(new THREE.BoxGeometry(A, 0.05, 0.05), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xb4532f).multiplyScalar(1.6) }), false); canto.position.set(0, -0.02, 2.42); g.add(piso, canto);
  const pu = celosia(A); pu.position.set(0, 5.1, -1.6); g.add(pu); const pu2 = celosia(A); pu2.position.set(0, 4.5, -3.2); g.add(pu2); for (const s of [-1, 1]) { const t = celosia(5.6); t.rotation.z = Math.PI / 2; t.position.set((s * A) / 2, 2.4, -1.6); g.add(t); }
  if (o.amplis !== false) for (const [x, z, r] of [[-2.55, -1.9, 0.12], [-1.4, -2.15, 0.05], [1.4, -2.15, -0.05], [2.55, -1.9, -0.12]]) { const a = ampli(1.08); a.position.set(x, 0, z); a.rotation.y = r; g.add(a); }
  if (o.bateria !== false) { const b = await pieza("drumkit", { ancho: 2.3, original: true }); b.position.set(0, 0.42, -1.7); g.add(b); g.updateMatrixWorld(true); const rc = new THREE.Raycaster(new THREE.Vector3(-0.06, 0.9, 6), new THREE.Vector3(0, 0, -1)), hit = rc.intersectObject(b, true)[0]; if (hit) { const pa = lienzo(512, 512, (x) => { x.fillStyle = "#d8c7a0"; x.beginPath(); x.arc(256, 256, 256, 0, 7); x.fill(); x.strokeStyle = "#8c2f1a"; x.lineWidth = 12; x.beginPath(); x.arc(256, 256, 226, 0, 7); x.stroke(); x.lineWidth = 26; x.lineCap = "round"; x.beginPath(); for (let i = 0; i <= 90; i++) { const q = i / 90, an = q * 11, r = 18 + q * 150; const X = 256 + Math.cos(an) * r, Y = 256 + Math.sin(an) * r; if (i) x.lineTo(X, Y); else x.moveTo(X, Y); } x.stroke(); }); const d = malla(new THREE.CircleGeometry(0.36, 48), est(0xffffff, 0.6, 0, { map: pa, transparent: true })); d.position.set(-0.06, 0.88, hit.point.z + 0.02); g.add(d); } const t = malla(new THREE.BoxGeometry(2.9, 0.42, 2.2), est(0x101012, 0.5, 0.2)); t.position.set(0, 0.21, -1.75); g.add(t); }
  const n = o.haces ?? 6, hs: { h: THREE.Mesh; b: THREE.Group; i: number }[] = []; for (let i = 0; i < n; i++) { const x = (i / (n - 1) - 0.5) * (A - 1.6), b = new THREE.Group(); b.position.set(x, i % 2 ? 4.95 : 4.35, i % 2 ? -1.6 : -3.2); const h = haz([0, 0, 0], [0, -7.2, 0], 0.05, 0.95, cs[i % cs.length], 0.2); const c = malla(new THREE.CylinderGeometry(0.11, 0.14, 0.3, 14), est(0x0d0d0f, 0.5, 0.4)); const l = new THREE.Mesh(new THREE.CircleGeometry(0.1, 18).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(cs[i % cs.length]).multiplyScalar(6), side: THREE.DoubleSide })); l.position.y = -0.152; b.add(h, c, l); g.add(b); hs.push({ h, b, i }); }
  return { g, anima: (t, k = 1) => { for (const { h, b, i } of hs) { b.rotation.z = 0.42 * Math.sin(t * 1.15 + i * 1.7); b.rotation.x = -0.32 + 0.28 * Math.sin(t * 0.8 + i * 2.3); (h.userData.op as THREE.IUniform<number>).value = 0.2 * k * (0.72 + 0.28 * Math.sin(t * 6.1 + i * 2)); } } };
};

/** Vitrina de museo: basa, vidrio con reflejos y luz superior. `vidrio` controla la opacidad de los cristales. */
export const vitrina = (w: number, h: number, d: number, alto = 0.9) => {
  const g = new THREE.Group(), base = malla(new RoundedBoxGeometry(w + 0.12, alto, d + 0.12, 2, 0.02), est(0x23201c, 0.75)); base.position.y = alto / 2; const tapa = malla(new THREE.BoxGeometry(w, 0.02, d), est(0xcbbd9c, 0.95)); tapa.position.y = alto + 0.012; g.add(base, tapa); const op = { value: 1 };
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { op }, vertexShader: `varying vec2 v; varying vec3 n,e; void main(){ v=uv; vec4 p=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); e=normalize(-p.xyz); gl_Position=projectionMatrix*p; }`,
    fragmentShader: `varying vec2 v; varying vec3 n,e; uniform float op; void main(){ float f=pow(1.-abs(dot(normalize(n),normalize(e))),3.); float r=smoothstep(.0,.05,sin((v.x*1.4+v.y*.9+e.x*1.8)*3.2)-.72)*.05; vec2 b=min(v,1.-v); float bo=1.-smoothstep(.0,.012,min(b.x,b.y)); gl_FragColor=vec4(vec3(.75,.92,.95)*(.012+.18*f+r+bo*.35)*op,1.); }` });
  const y = alto + h / 2; for (const [a, b, x, z, r] of [[w, h, 0, d / 2, 0], [w, h, 0, -d / 2, 0], [d, h, w / 2, 0, Math.PI / 2], [d, h, -w / 2, 0, Math.PI / 2]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(a, b), m); p.position.set(x, y, z); p.rotation.y = r; p.renderOrder = 8; g.add(p); }
  const te = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); te.rotation.x = -Math.PI / 2; te.position.y = alto + h; te.renderOrder = 8; g.add(te); g.userData = { vidrio: op, piso: alto + 0.022 }; return g as THREE.Group & { userData: { vidrio: THREE.IUniform<number>; piso: number } };
};

/** Atril con partitura; el papel lleva pentagramas vacíos. */
export const atril = () => { const g = new THREE.Group(), m = est(0x14100c, 0.5, 0.3); const p = malla(new THREE.CylinderGeometry(0.012, 0.016, 1.02, 8), m); p.position.y = 0.51; g.add(p); for (let i = 0; i < 3; i++) { const q = malla(new THREE.CylinderGeometry(0.01, 0.01, 0.42, 6).rotateZ(1.25).translate(0.19, 0.06, 0), m); q.rotation.y = (i * Math.PI * 2) / 3; g.add(q); }
  const t = lienzo(256, 176, (x) => { x.fillStyle = "#eee1c2"; x.fillRect(0, 0, 256, 176); x.strokeStyle = "rgba(60,40,25,.75)"; x.lineWidth = 1; for (let k = 0; k < 5; k++) for (let j = 0; j < 5; j++) for (const X of [10, 134]) { x.beginPath(); x.moveTo(X, 18 + k * 32 + j * 4); x.lineTo(X + 112, 18 + k * 32 + j * 4); x.stroke(); } x.fillStyle = "rgba(0,0,0,.25)"; x.fillRect(126, 0, 4, 176); });
  const ta = malla(new THREE.BoxGeometry(0.52, 0.36, 0.015), m), h = new THREE.Mesh(new THREE.PlaneGeometry(0.48, 0.33), new THREE.MeshStandardMaterial({ map: t, roughness: 0.95, emissive: 0xffd9a0, emissiveMap: t, emissiveIntensity: 0.05 })); h.position.z = 0.0085; const c = new THREE.Group(); c.add(ta, h); c.position.y = 1.12; c.rotation.x = -0.42; g.add(c); return g; };

/** Libro cerrado con cubierta dibujada en lienzo. */
export const libro = (portada: THREE.Texture, lomo: THREE.Texture, w = 1.5, h = 2.25, d = 0.2) => { const g = new THREE.Group(), pap = est(0xe6d9bb, 0.95), cub = est(0x120d0b, 0.6); const bl = malla(new THREE.BoxGeometry(w - 0.06, h - 0.07, d - 0.03), pap); bl.position.x = 0.02;
  const f = malla(new THREE.BoxGeometry(w, h, 0.018), [cub, cub, cub, cub, est(0xffffff, 0.48, 0, { map: portada }), cub] as unknown as THREE.Material), at = malla(new THREE.BoxGeometry(w, h, 0.018), cub), lo = malla(new THREE.BoxGeometry(0.02, h, d), [cub, est(0xffffff, 0.5, 0, { map: lomo }), cub, cub, cub, cub] as unknown as THREE.Material); f.position.z = d / 2; at.position.z = -d / 2; lo.position.x = -w / 2; g.add(bl, f, at, lo); return g; };

/** Piedra volcánica: basalto con vesículas, para muros y pedestales. */
export const basalto = (color = 0x3a3a3b, esc = 1) => { const m = new THREE.MeshStandardMaterial({ color, roughness: 0.92 });
  m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vB;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvB=(modelMatrix*vec4(position,1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vB; float hB(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));} float nB(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hB(i),hB(i+vec3(1,0,0)),f.x),mix(hB(i+vec3(0,1,0)),hB(i+vec3(1,1,0)),f.x),f.y),mix(mix(hB(i+vec3(0,0,1)),hB(i+vec3(1,0,1)),f.x),mix(hB(i+vec3(0,1,1)),hB(i+vec3(1,1,1)),f.x),f.y),f.z);}
      float porB(vec3 p){ mat3 M=mat3(.36,.48,-.8,-.8,.6,0.,.48,.64,.6); vec3 q=M*p, r=M*q*1.7; float a=.5*nB(q*${(11 * esc).toFixed(1)})+.3*nB(r*${(13 * esc).toFixed(1)})+.2*nB(M*r*${(19 * esc).toFixed(1)}), b=.6*nB(r*${(17 * esc).toFixed(1)}+5.)+.4*nB(M*r*${(23 * esc).toFixed(1)}); return .5*smoothstep(.60,.74,b)+.5*smoothstep(.58,.70,a); }`)
      .replace("#include <color_fragment>", `#include <color_fragment>\n{ float g=nB(vB*${(1.6 * esc).toFixed(2)})*.5+nB(vB*${(6 * esc).toFixed(2)})*.3+nB(vB*${(40 * esc).toFixed(1)})*.2; diffuseColor.rgb*=.5+.95*g; diffuseColor.rgb*=1.-.72*porB(vB); }`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n{ float e=.012; float b0=porB(vB); vec3 gr=vec3(porB(vB+vec3(e,0,0))-b0,porB(vB+vec3(0,e,0))-b0,porB(vB+vec3(0,0,e))-b0); normal=normalize(normal+(viewMatrix*vec4(gr,0.)).xyz*.9); }`); }; return m; };
export const COLES = COL;
