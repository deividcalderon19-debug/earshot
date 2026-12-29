// Utilería: piezas geométricas básicas, materiales y lienzos construidos por código.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

export const malla = (g: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], sombra = true) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = sombra; return o; };
export const est = (color: number, r = 0.8, me = 0, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: r, metalness: me, ...o });
/** Textura dibujada en un lienzo. */
export const lienzo = (w: number, h: number, f: (x: CanvasRenderingContext2D) => void, dato = false) => { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d") as CanvasRenderingContext2D); const t = new THREE.CanvasTexture(c); t.colorSpace = dato ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export const rbox = (w: number, h: number, d: number, r = 0.02, x = 0, y = 0, z = 0) => new RoundedBoxGeometry(w, h, d, 3, r).translate(x, y, z);
export const cil = (r0: number, r1: number, h: number, n = 20, x = 0, y = 0, z = 0) => new THREE.CylinderGeometry(r0, r1, h, n).translate(x, y, z);
/** Cilindro acostado sobre el eje z. */
export const cilz = (r0: number, r1: number, l: number, n = 24, x = 0, y = 0, z = 0) => new THREE.CylinderGeometry(r0, r1, l, n).rotateX(Math.PI / 2).translate(x, y, z);
export const cilx = (r: number, l: number, n = 20, x = 0, y = 0, z = 0) => new THREE.CylinderGeometry(r, r, l, n).rotateZ(Math.PI / 2).translate(x, y, z);
export const box = (w: number, h: number, d: number, x = 0, y = 0, z = 0) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
/** Barra entre dos puntos. */
export const barra = (a: [number, number, number], b: [number, number, number], r = 0.02, n = 8) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), L = A.distanceTo(B); const g = new THREE.CylinderGeometry(r, r, L, n); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize())); const m = A.add(B).multiplyScalar(0.5); return g.translate(m.x, m.y, m.z); };
export const junta = (gs: THREE.BufferGeometry[]) => { const l = gs.map((g) => { const x = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(x.attributes)) if (!["position", "normal", "uv"].includes(k)) x.deleteAttribute(k); return x; }); const m = mergeGeometries(l); if (!m) throw new Error("geometrías incompatibles"); return m; };

/** Piedra volcánica: basalto con vesículas, para muros y pedestales. */
export const basalto = (color = 0x3a3a3b, esc = 1) => { const m = new THREE.MeshStandardMaterial({ color, roughness: 0.92 });
  m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vB;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvB=(modelMatrix*vec4(position,1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vB; float hB(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));} float nB(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hB(i),hB(i+vec3(1,0,0)),f.x),mix(hB(i+vec3(0,1,0)),hB(i+vec3(1,1,0)),f.x),f.y),mix(mix(hB(i+vec3(0,0,1)),hB(i+vec3(1,0,1)),f.x),mix(hB(i+vec3(0,1,1)),hB(i+vec3(1,1,1)),f.x),f.y),f.z);}
      float porB(vec3 p){ mat3 M=mat3(.36,.48,-.8,-.8,.6,0.,.48,.64,.6); vec3 q=M*p, r=M*q*1.7; float a=.5*nB(q*${(11 * esc).toFixed(1)})+.3*nB(r*${(13 * esc).toFixed(1)})+.2*nB(M*r*${(19 * esc).toFixed(1)}), b=.6*nB(r*${(17 * esc).toFixed(1)}+5.)+.4*nB(M*r*${(23 * esc).toFixed(1)}); return .5*smoothstep(.60,.74,b)+.5*smoothstep(.58,.70,a); }`)
      .replace("#include <color_fragment>", `#include <color_fragment>\n{ float g=nB(vB*${(1.6 * esc).toFixed(2)})*.5+nB(vB*${(6 * esc).toFixed(2)})*.3+nB(vB*${(40 * esc).toFixed(1)})*.2; diffuseColor.rgb*=.5+.95*g; diffuseColor.rgb*=1.-.72*porB(vB); }`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n{ float e=.012; float b0=porB(vB); vec3 gr=vec3(porB(vB+vec3(e,0,0))-b0,porB(vB+vec3(0,e,0))-b0,porB(vB+vec3(0,0,e))-b0); normal=normalize(normal+(viewMatrix*vec4(gr,0.)).xyz*.9); }`); }; return m; };
