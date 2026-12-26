// Mapa en relieve de la Cuenca de México: Coatlinchán, el museo y el recorrido esquemático del monolito.
import * as THREE from "three";
import M from "../data/cuenca.json";
import { lim } from "../lib/tiempo";
import { cargaAlturas, textura } from "./recursos";

export const LADO = 20, REL = 2.6;
let alturas: Awaited<ReturnType<typeof cargaAlturas>> | null = null;
const uv = (lon: number, lat: number): [number, number] => { const px = ((lon + 180) / 360) * M.n, f = (lat * Math.PI) / 180, py = ((1 - Math.log(Math.tan(f) + 1 / Math.cos(f)) / Math.PI) / 2) * M.n; return [(px - M.x0) / M.w, (py - M.y0) / M.h]; };
const alt = (u: number, v: number) => { const a = alturas; if (!a) return 0; const x = lim(u, 0, 1) * (a.w - 1), y = lim(v, 0, 1) * (a.h - 1), i = Math.min(a.w - 2, Math.floor(x)), j = Math.min(a.h - 2, Math.floor(y)), fx = x - i, fy = y - j, q = (I: number, J: number) => a.d[(J * a.w + I) * 4] / 255; return (q(i, j) * (1 - fx) * (1 - fy) + q(i + 1, j) * fx * (1 - fy) + q(i, j + 1) * (1 - fx) * fy + q(i + 1, j + 1) * fx * fy) * REL; };
export const enCuenca = (lon: number, lat: number, y = 0): THREE.Vector3 => { const [u, v] = uv(lon, lat); return new THREE.Vector3((u - 0.5) * LADO, alt(u, v) + y, (v - 0.5) * LADO); };
export const LUGAR = { coatlinchan: [-98.872, 19.449], museo: [-99.186, 19.426], teotihuacan: [-98.844, 19.692], zocalo: [-99.133, 19.433] } as const;

export const mapaCuenca = async () => {
  alturas ??= await cargaAlturas("tex/cuenca_h.png"); const t = await textura("tex/cuenca.jpg"); const N = 380, g = new THREE.PlaneGeometry(LADO, LADO, N, N).rotateX(-Math.PI / 2), p = g.attributes.position as THREE.BufferAttribute, w = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setY(i, alt(w.getX(i), 1 - w.getY(i)));
  const u = { m: { value: t }, c: { value: new THREE.Vector2(0, 0) }, r: { value: 7 }, amb: { value: 0.35 }, l1: { value: new THREE.Vector4() }, l2: { value: new THREE.Vector4() }, v: { value: new THREE.Vector4() } };
  const s = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, vertexShader: "varying vec2 q; varying vec3 w; void main(){ q=uv; w=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }",
    fragmentShader: `varying vec2 q; varying vec3 w; uniform sampler2D m; uniform vec2 c; uniform float r, amb; uniform vec4 l1, l2, v; void luz(inout vec3 o, vec3 k, vec4 l, vec3 t){ float d=length(w.xz-l.xy)/l.w; o+=(k*1.7+.05)*t*l.z*exp(-d*d); }
      void main(){ vec3 k=texture2D(m,q).rgb; k=pow(k,vec3(1.25)); float d=length(w.xz-c)/r; vec3 o=k*(amb+1.3*exp(-d*d*1.2)); luz(o,k,l1,vec3(1.,.72,.36)); luz(o,k,l2,vec3(.45,.95,.75)); luz(o,k,v,vec3(1.,.86,.6)); vec2 b=min(q,1.-q); o*=smoothstep(.0,.10,min(b.x,b.y)); gl_FragColor=vec4(o+vec3(.0012,.0017,.002),1.); }` }));
  const cur = [LUGAR.coatlinchan, [-98.905, 19.425], [-98.955, 19.385], [-99.03, 19.388], [-99.09, 19.405], [-99.133, 19.430], [-99.158, 19.432], LUGAR.museo].map(([a, b]) => enCuenca(a, b, 0.05)); const ruta = new THREE.CatmullRomCurve3(cur, false, "centripetal"); const L = ruta.getLength();
  const k = { value: 0 }, tt = { value: 0 }; const tubo = new THREE.Mesh(new THREE.TubeGeometry(ruta, 200, 0.032, 8), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k, t: tt, L: { value: L } }, vertexShader: "varying float x; void main(){ x=uv.x; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }", fragmentShader: "varying float x; uniform float k,t,L; void main(){ float g=step(.42,fract(x*L*3.2)); if(x>k) { gl_FragColor=vec4(vec3(1.,.85,.6)*.13*g,1.); return; } gl_FragColor=vec4(vec3(1.,.70,.30)*(.85+1.6*exp(-(k-x)*22.)),1.); }" })); tubo.renderOrder = 4;
  const gr = new THREE.Group(); gr.add(s, tubo); return { g: gr, u, ruta, k, t: tt };
};
