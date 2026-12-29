// Mapa físico en relieve. Los sitios se marcan con luz difusa: no se dibujan fronteras culturales.
import * as THREE from "three";
import M from "../data/mapa.json";
import { lim, rampa } from "../lib/tiempo";
import type { Rotulo, Vista } from "./motor";
import { cargaAlturas, textura } from "./recursos";
import { COL, camino, nuevaVista, polvo, type Clave } from "./util";

export const SITIOS: Record<string, { lon: number; lat: number; n: string }> = {
  paquime: { lon: -107.948, lat: 30.366, n: "Paquimé" }, teotihuacan: { lon: -98.844, lat: 19.692, n: "Teotihuacan" }, tenochtitlan: { lon: -99.131, lat: 19.435, n: "Tenochtitlan" }, tzintzuntzan: { lon: -101.574, lat: 19.624, n: "Tzintzuntzan" },
  montealban: { lon: -96.768, lat: 17.044, n: "Monte Albán" }, palenque: { lon: -92.046, lat: 17.484, n: "Palenque" }, chichen: { lon: -88.568, lat: 20.683, n: "Chichén Itzá" },
  mitla: { lon: -96.361, lat: 16.927, n: "Mitla" }, tajin: { lon: -97.378, lat: 20.448, n: "El Tajín" },
};
const ANCHO = 22, ALTO = (22 * M.h) / M.w, REL = 0.95;
let alturas: Awaited<ReturnType<typeof cargaAlturas>> | null = null;
const altura = (u: number, v: number) => { const a = alturas; if (!a) return 0; const x = lim(Math.round(u * (a.w - 1)), 0, a.w - 1), y = lim(Math.round(v * (a.h - 1)), 0, a.h - 1); return (a.d[(y * a.w + x) * 4] / 255) * REL; };
const uv = (lon: number, lat: number): [number, number] => {
  const px = ((lon + 180) / 360) * M.n, f = (lat * Math.PI) / 180, py = ((1 - Math.log(Math.tan(f) + 1 / Math.cos(f)) / Math.PI) / 2) * M.n; return [(px - M.x0) / M.w, (py - M.y0) / M.h];
};
/** Longitud y latitud a coordenadas del mundo, con altura extra opcional. */
export const enMapa = (lon: number, lat: number, y = 0): [number, number, number] => { const [u, v] = uv(lon, lat); return [(u - 0.5) * ANCHO, altura(u, v) + y, (v - 0.5) * ALTO]; };

export type Punto = { id: string; t: number; lado?: Rotulo["lado"]; dx?: number; dy?: number; sub?: string; apaga?: number; color?: number; tam?: number; mudo?: boolean; rot?: number };
export type Arco = { a: string; b: string; t: number; dur?: number; alto?: number; color?: number };
/** Área cultural aproximada: elipse de luz sin borde definido. */
export type Zona = { n: string; lon: number; lat: number; rx: number; ry: number; t: number; color: number; lado?: Rotulo["lado"]; dx?: number; dy?: number; en?: [number, number] };
export type ClaveGeo = { t: number; en: [number, number]; dist: number; incl: number; azim?: number; fov?: number };

export const vistaMapa = async (o: { puntos: Punto[]; arcos?: Arco[]; camara: ClaveGeo[]; luz?: number; zonas?: Zona[] }): Promise<Vista> => {
  alturas ??= await cargaAlturas("tex/mapa_h.png"); const v = nuevaVista(36); const { scene } = v; const mapa = await textura("tex/mapa.jpg");
  const NX = 320, NZ = Math.round((NX * ALTO) / ANCHO), g = new THREE.PlaneGeometry(ANCHO, ALTO, NX, NZ); g.rotateX(-Math.PI / 2); const pos = g.attributes.position as THREE.BufferAttribute, uvs = g.attributes.uv as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) pos.setY(i, altura(uvs.getX(i), 1 - uvs.getY(i)));
  const luces = Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, 0, 0)); const u = { m: { value: mapa }, c: { value: new THREE.Vector3() }, r: { value: 4 }, amb: { value: o.luz ?? 0.3 }, ls: { value: luces }, t: { value: 0 }, ze: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 1, 1)) }, zc: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) } };
  const suelo = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u,
    vertexShader: `varying vec2 v; varying vec3 w; void main(){ v=uv; w=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec2 v; varying vec3 w; uniform sampler2D m; uniform vec3 c; uniform float r, amb, t; uniform vec4 ls[8], ze[6], zc[6];
      float hz(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float nz(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hz(i),hz(i+vec2(1,0)),f.x),mix(hz(i+vec2(0,1)),hz(i+vec2(1,1)),f.x),f.y); }
      void main(){ vec3 k=texture2D(m,v).rgb; k=mix(vec3(dot(k,vec3(.3,.59,.11))),k,.82); float d=length(w.xz-c.xz)/r; vec3 col=k*(amb*.5+1.25*exp(-d*d*1.4));
        for(int i=0;i<8;i++){ float q=length(w.xz-ls[i].xy); col+=(k*1.6+vec3(.10,.07,.03))*vec3(1.,.72,.38)*ls[i].z*exp(-q*q/(ls[i].w*ls[i].w)); }
        for(int i=0;i<6;i++){ vec2 q=(w.xz-ze[i].xy)/ze[i].zw; float r=length(q)+.34*(nz(w.xz*1.1+float(i)*7.)-.5)+.12*(nz(w.xz*4.)-.5); float dentro=1.-smoothstep(.45,1.05,r); float tierra=smoothstep(.02,.06,w.y+.03); col=mix(col,(k*2.6+.10)*zc[i].rgb*zc[i].rgb*1.25,.0)+(k*3.1+.09)*zc[i].rgb*zc[i].rgb*zc[i].a*dentro*(.35+.65*tierra)*(.9+.1*sin(t*2.+r*9.)); }
        vec2 b=min(v,1.-v); col*=smoothstep(.01,.17,min(b.x,b.y)); gl_FragColor=vec4(col+vec3(.0012,.0017,.0020),1.); }` })); scene.add(suelo);

  const chispa = (color: number) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { c: { value: new THREE.Color(color) }, k: { value: 0 }, t: { value: 0 } },
    vertexShader: `varying vec2 v; void main(){ v=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `varying vec2 v; uniform vec3 c; uniform float k,t; void main(){ float d=length(v)*2.; float an=smoothstep(.055,.0,abs(d-.42))+.55*smoothstep(.05,.0,abs(d-fract(t*.55)*.95))*(1.-fract(t*.55)); float n=exp(-d*d*60.)*1.6; gl_FragColor=vec4(c*(an+n)*k*(1.-smoothstep(.9,1.,d)),1.); }` });
  const marcas = o.puntos.map((p) => {
    const s = SITIOS[p.id], P = enMapa(s.lon, s.lat), col = p.color ?? COL.dorado, e = p.tam ?? 1; const m = chispa(col), d = new THREE.Mesh(new THREE.PlaneGeometry(0.95 * e, 0.95 * e), m); d.rotation.x = -Math.PI / 2; d.position.set(P[0], P[1] + 0.035, P[2]); d.renderOrder = 3;
    const hm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(col) }, k: { value: 0 } }, vertexShader: `varying float y; void main(){ y=uv.y; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `varying float y; uniform vec3 c; uniform float k; void main(){ gl_FragColor=vec4(c*k*pow(1.-y,1.6)*1.4,1.); }` });
    const palo = new THREE.Mesh(new THREE.CylinderGeometry(0.008 * e, 0.012 * e, 1.1 * e, 6, 1, true).translate(0, 0.55 * e, 0), hm); palo.position.set(...P); palo.renderOrder = 4; scene.add(d, palo);
    const r: Rotulo = { pos: new THREE.Vector3(P[0], P[1] + 0.06, P[2]), txt: s.n, sub: p.sub, alfa: 0, lado: p.lado ?? "der", dx: p.dx, dy: p.dy, tam: p.rot ?? 1.25 }; if (!p.mudo) v.rotulos.push(r);
    return { p, P, m, hm, palo, r, e };
  });
  const zonas = (o.zonas ?? []).map((z, i) => { const P = enMapa(z.lon, z.lat), Q = enMapa(z.lon + z.rx, z.lat), R = enMapa(z.lon, z.lat - z.ry); u.ze.value[i].set(P[0], P[2], Math.abs(Q[0] - P[0]), Math.abs(R[2] - P[2])); const c = new THREE.Color(z.color); const E = z.en ? enMapa(...z.en) : P;
    const r: Rotulo = { pos: new THREE.Vector3(E[0], E[1] + 0.2, E[2]), txt: z.n, alfa: 0, lado: z.lado ?? "centro", dx: z.dx, dy: z.dy, tam: 1.25 }; v.rotulos.push(r); return { z, c, r, i }; });
  const arcos = (o.arcos ?? []).map((a) => {
    const A = new THREE.Vector3(...enMapa(SITIOS[a.a].lon, SITIOS[a.a].lat, 0.05)), B = new THREE.Vector3(...enMapa(SITIOS[a.b].lon, SITIOS[a.b].lat, 0.05)), L = A.distanceTo(B), C1 = A.clone().lerp(B, 0.5); C1.y += (a.alto ?? 0.32) * L + 0.15;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { c: { value: new THREE.Color(a.color ?? COL.dorado) }, k: { value: 0 }, t: { value: 0 }, L: { value: L } }, vertexShader: `varying float x; void main(){ x=uv.x; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying float x; uniform vec3 c; uniform float k,t,L; void main(){ if(x>k) discard; float f=fract(x*L*.55-t*.55); float p=smoothstep(.80,.97,f)*(1.-smoothstep(.97,1.,f)); float cab=smoothstep(k-.06,k,x)*step(k,.999); gl_FragColor=vec4(c*(.30+1.9*p+1.2*cab)*smoothstep(0.,.05,x)*smoothstep(1.,.95,x),1.); }` });
    const tubo = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(A, C1, B), 70, 0.017, 6), m); tubo.renderOrder = 4; scene.add(tubo); return { a, m };
  });
  const pv = polvo(260, [ANCHO, 3, ALTO], [0, 1.6, 0], 0xcfe0d0, 0.012, 0.4, 21); scene.add(pv);
  const ks: Clave[] = o.camara.map((k) => { const m = enMapa(...k.en), az = ((k.azim ?? 0) * Math.PI) / 180, inc = (k.incl * Math.PI) / 180; m[1] = 0.25; return { t: k.t, m, p: [m[0] + Math.sin(az) * Math.cos(inc) * k.dist, m[1] + Math.sin(inc) * k.dist, m[2] + Math.cos(az) * Math.cos(inc) * k.dist], fov: k.fov ?? 36 }; });
  const cam = camino(ks); const dist = camino(o.camara.map((k) => ({ t: k.t, p: [k.dist, 0, 0], m: [0, 0, 0] }))), aux = new THREE.PerspectiveCamera(), dir = new THREE.Vector3();
  v.dof = 0.9; v.bloom = 0.8; v.expo = 1.15;
  v.actualiza = (t) => {
    v.foco = cam(v.camera, t); dist(aux, t); const D = aux.position.x; u.t.value = t; pv.userData.t.value = t; v.camera.getWorldDirection(dir);
    const k = -(v.camera.position.y - 0.25) / dir.y; u.c.value.copy(v.camera.position).addScaledVector(dir, k); u.r.value = D * 0.62;
    marcas.forEach((q, i) => {
      const a = rampa(t, q.p.t, q.p.t + 0.45) * (q.p.apaga ? 1 - 0.82 * rampa(t, q.p.apaga, q.p.apaga + 0.9) : 1); q.m.uniforms.k.value = a; q.m.uniforms.t.value = t + i * 0.37; q.hm.uniforms.k.value = a; q.palo.scale.y = 0.2 + 0.8 * rampa(t, q.p.t, q.p.t + 0.7); q.r.alfa = a;
      if (i < 8) luces[i].set(q.P[0], q.P[2], a * 0.75, 0.7 * q.e);
    });
    for (const q of zonas) { const a = rampa(t, q.z.t, q.z.t + 0.6); u.zc.value[q.i].set(q.c.r, q.c.g, q.c.b, a); q.r.alfa = a; }
    for (const q of arcos) { q.m.uniforms.k.value = lim((t - q.a.t) / (q.a.dur ?? 1.1)); q.m.uniforms.t.value = t; }
  };
  return v;
};
