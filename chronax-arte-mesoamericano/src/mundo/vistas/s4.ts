// Escena 4. Dos espacios simultáneos: Teotihuacán arriba, área maya abajo.
import * as THREE from "three";
import { azar, dice, esc, mezcla, rampa } from "../../lib/tiempo";
import type { Vista } from "../motor";
import { CERCA, LEJOS } from "../motor";
import { pieza, textura } from "../recursos";
import { COL, camino, foco, halo, haz, lamina, nuevaVista, piso, polvo } from "../util";
import { caja, caserio, cuerpo, escalera, malla, piedra, taludTablero, une } from "../arquitectura";

/** Calzada de los Muertos vista desde el sur, con la Pirámide de la Luna al fondo. */
export const teotihuacan = () => {
  const s = new THREE.Scene(); const cielo = new THREE.Color(0x3a2a22); s.background = cielo; s.fog = new THREE.Fog(0x6a4a36, 120, 520);
  const estuco = piedra(0xb58a6a, { grano: 0.35, mancha: 0.6 }), rojo = piedra(0x9a5a45, { grano: 0.35, mancha: 0.6 }), claro = piedra(0xc9b08c, { grano: 0.3, mancha: 0.7 });
  const suelo = malla(new THREE.PlaneGeometry(900, 900).rotateX(-Math.PI / 2), piedra(0x8d7752, { grano: 0.12, mancha: 0.9 })); const via = malla(new THREE.PlaneGeometry(26, 330).rotateX(-Math.PI / 2).translate(0, 0.05, 30), claro); s.add(suelo, via);
  // Pirámide de la Luna con su plataforma adosada
  const g: THREE.BufferGeometry[] = []; let w = 78, d = 70, y = 0; for (const [h, ret] of [[9, 5.2], [9, 5.2], [8, 4.6], [7, 4], [6, 3.4]]) { g.push(cuerpo(w, d, [[0, 0], [-h * 0.42, h]], y)); y += h; w -= h * 0.84 + ret; d -= h * 0.84 + ret; }
  g.push(...escalera(15, 39, 32, 36, 0, 0, 4.5, 1.6)); const lunaG = une(g); lunaG.translate(0, 0, -165); s.add(malla(lunaG, claro));
  const ad = taludTablero(44, 22, 4.4, 4, 0, 0.35); const adg = une([ad.g, ...escalera(14, 17.6, 11, 20, 0, 0, 8, 1.4)]); adg.translate(0, 0, -121); s.add(malla(adg, rojo));
  const base: THREE.BufferGeometry[] = [], esc2: THREE.BufferGeometry[] = [], templos: THREE.BufferGeometry[] = [];
  const plat = (x: number, z: number, W: number, D: number, n: number, giro: number) => { const p = taludTablero(D, W, 2.6, n, 0, 0.5); const e = une(escalera(D * 0.34, 2.6 * n, 3.4, 9, 0, 0, W / 2 - 2.4, 0.7)); const t = une([caja(p.w * 0.62, 4, p.d * 0.5, 0, p.y, -0.8), caja(p.w * 0.7, 0.8, p.d * 0.6, 0, p.y + 4, -0.8), caja(p.w * 0.5, 1.2, p.d * 0.4, 0, p.y + 4.8, -0.8)]); for (const [q, l] of [[p.g, base], [e, esc2], [t, templos]] as const) { q.rotateY(giro); q.translate(x, 0, z); l.push(q); } };
  for (let i = 0; i < 6; i++) { const z = 86 - i * 27; plat(-24, z, 15, 17, i % 3 === 1 ? 3 : 2, Math.PI / 2); plat(24, z - 3, 15, 17, i % 3 === 2 ? 3 : 2, -Math.PI / 2); }
  for (const x of [-34, 34]) for (const z of [-92, -118]) plat(x, z, 18, 19, 4, x < 0 ? Math.PI / 2 : -Math.PI / 2);
  s.add(malla(une(base), rojo), malla(une(esc2), claro), malla(une(templos), estuco));
  // Pirámide del Sol, al oriente de la calzada
  const sg: THREE.BufferGeometry[] = []; let sw = 108, sy = 0; for (const [h, ret] of [[17, 5], [14, 5], [11, 5], [10, 4]]) { sg.push(cuerpo(sw, sw, [[0, 0], [-h * 0.52, h]], sy)); sy += h; sw -= h * 1.04 + ret; } const sol = une(sg); sol.translate(118, 0, -28); s.add(malla(sol, estuco));
  s.add(caserio(620, 4, (r) => { const x = (r() - 0.5) * 420, z = 130 - r() * 330; return Math.abs(x) < 46 || (x > 58 && x < 180 && z < 34 && z > -92) || (Math.abs(x) < 70 && z < -90) ? null : [x, z, 6.5, 0]; }, piedra(0xb79a78, { grano: 0.3, mancha: 0.5 })));
  const r = azar(8), cerro = (cx: number, cz: number, R: number, H: number, c: number) => { const q = new THREE.PlaneGeometry(R * 2, R * 2, 60, 60).rotateX(-Math.PI / 2), p = q.attributes.position as THREE.BufferAttribute; const f = Array.from({ length: 9 }, () => [r() * 6, 2 + r() * 5, r() * 0.5]); for (let i = 0; i < p.count; i++) { const x = p.getX(i) / R, z = p.getZ(i) / R, e = Math.max(0, 1 - Math.hypot(x, z)); let n = 1; const a = Math.atan2(z, x); for (const [fa, k, am] of f) n += Math.sin(a * Math.round(k) + fa + e * 6) * am * 0.22 * Math.min(1, (1 - e) * 2.6); p.setY(i, H * e ** 1.25 * n - 1); } q.computeVertexNormals(); const m = malla(q, piedra(c, { grano: 0.05 }), false); m.position.set(cx, 0, cz); s.add(m); };
  cerro(-10, -330, 190, 78, 0x4c4a38); cerro(-230, -300, 150, 40, 0x4c4436); cerro(240, -330, 170, 46, 0x4c4436);
  const sun = new THREE.DirectionalLight(0xffc489, 5.2); sun.position.set(-150, 74, 60); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -130, right: 130, top: 130, bottom: -130, near: 10, far: 420 }); sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.3; sun.target.position.set(0, 0, -50); s.add(sun, sun.target, new THREE.HemisphereLight(0xa6c4c8, 0x7a5a3c, 1.25));
  const domo = new THREE.Mesh(new THREE.SphereGeometry(380, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, vertexShader: `varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `varying vec3 p; float h(vec2 q){return fract(sin(dot(q,vec2(12.98,78.23)))*43758.5);} float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} void main(){ float y=max(p.y,0.); vec3 c=mix(vec3(.55,.30,.16),vec3(.07,.13,.16),smoothstep(0.,.42,y)); c=mix(c,vec3(.78,.40,.17),exp(-y*9.)*.55*smoothstep(-.2,-1.,p.x)+.10*exp(-y*14.)); float k=n(vec2(p.x*3.+p.z,y*16.))*.6+n(vec2(p.x*9.,y*40.))*.4; c+=vec3(.20,.10,.05)*smoothstep(.55,.9,k)*smoothstep(.02,.1,y)*(1.-smoothstep(.3,.5,y)); gl_FragColor=vec4(c,1.); }` })); domo.renderOrder = -10; s.add(domo);
  return s;
};

const sala = (n: number) => { const s = new THREE.Scene(); s.background = new THREE.Color(COL.fondo); s.add(piso(12), new THREE.HemisphereLight(0x9cc0b8, 0x24150a, 0.2), halo(n ? 0x2b594d : 0x7a3d1c, 4.5, [0, 1.6, -4], 0.24), polvo(240, [5, 4, 5], [0, 1.4, 0.4], 0xf0d0a0, 0.009, 0.5, 30 + n)); return s; };

export const dosPoderes = async (): Promise<Vista> => {
  const v = nuevaVista(), ini = esc("s4").ini, fin = esc("s4").fin;
  const [inc, mas, est, pak, y11, tSer, tHum, tGl, tGn, tPk] = await Promise.all([
    pieza("incensario_vk", { alto: 1.25 }), pieza("mask_anim", { alto: 1.35, giro: [0, -Math.PI / 2, 0] }), pieza("tikal31", { alto: 3, hundir: 0.03 }), pieza("pakal_tok", { alto: 1.75, giro: [0, -Math.PI / 2, 0], tinte: 0xd9cbb0, rugosidad: 0.8 }), pieza("yax11", { alto: 3, giro: [Math.PI / 4, 0, -Math.PI / 2] }),
    textura("tex/serpiente_teo.jpg"), textura("tex/tlalocan.jpg"), textura("tex/glifos_muro.jpg"), textura("tex/glifos_muro_n.jpg", true), textura("tex/pakal_b.jpg")]);
  const cT = new THREE.PerspectiveCamera(34, 1, CERCA, LEJOS * 2.5), cM = new THREE.PerspectiveCamera(34, 1, CERCA, LEJOS);
  cT.far = cM.far = LEJOS;
  // Teotihuacán
  const ciudad = teotihuacan(), sIn = sala(0), sSer = sala(0), sHum = sala(0);
  inc.position.set(-0.62, 0.55, 0); inc.rotation.y = 0.3; mas.position.set(0.66, 0.5, -0.15); mas.rotation.y = -0.3; sIn.add(inc, mas, foco(0xffcf9a, 15, [3.6, 3.6, 3.6], [0, 1, 0], 0.6, true), foco(0x7fe0c8, 16, [-3.6, 3, -3], [0, 1, 0], 0.7), foco(0xff9f55, 3, [-3, 0.5, 2.4], [0, 1, 0], 0.7));
  const lSer = lamina(tSer, { ancho: 3.3, encuadre: [0.36, 0.0, 1, 1], brillo: 0.88 }); lSer.position.set(0, 1.6, 0); lSer.rotation.y = -0.2; sSer.add(lSer); const lHum = lamina(tHum, { ancho: 5, brillo: 0.56 }); lHum.userData.u.gris.value = 0.18; lHum.position.set(0, 1.5, 0); lHum.rotation.y = 0.18; sHum.add(lHum);
  // Área maya
  const sEst = sala(1), sYax = sala(1), sGl = sala(1), sPk = sala(1);
  est.rotation.y = 0.2; sEst.add(est, foco(0xffd2a0, 34, [4.6, 3.6, 1.3], [0, 1.6, 0], 0.55, true), foco(0x7fe0c8, 20, [-4, 3.6, -3], [0, 1.6, 0], 0.7), haz([1.8, 5.6, 0.6], [0, 0, 0], 0.15, 1.5, 0xffcf95, 0.09));
  sYax.add(y11, foco(0xffd2a0, 80, [4.6, 3.4, 1.7], [0, 1.6, 0], 0.55, true), foco(0x7fe0c8, 16, [-4, 3.6, 2], [0, 1.6, 0], 0.7)); y11.rotation.y = 0.1;
  const lGl = lamina(tGl, { ancho: 3.4, normal: tGn, brillo: 1 }); lGl.position.set(0, 1.6, 0); lGl.rotation.y = 0.25; lGl.userData.u.luz.value.set(0, 0.6, 0.5, 1); sGl.add(lGl);
  const lPk = lamina(tPk, { alto: 2.3, encuadre: [0, 0.12, 0.86, 1], canto: true, brillo: 0.6 }); lPk.position.set(-0.85, 1.5, -0.9); lPk.rotation.y = 0.25; pak.position.set(0.55, 0.5, 0.2); pak.rotation.y = -0.35; sPk.add(lPk, pak, foco(0xffd6aa, 15, [3.8, 3.8, 2.6], [0.4, 1.2, 0], 0.55, true), foco(0x7fe0c8, 16, [-3.4, 3, -2.6], [0.4, 1.4, 0], 0.7));
  const d = (p: string, n = 1) => dice("s4", p, n);
  type Toma = [t: number, s: THREE.Scene, cam: ReturnType<typeof camino>, dof: number];
  const T: Toma[] = [
    [0, ciudad, camino([{ t: ini - 0.5, p: [-15, 34, 158], m: [3, 7, -40], fov: 34 }, { t: d("arte", 2), p: [-3, 21, 104], m: [2, 11, -80], fov: 34 }]), 0.12],
    [d("arte", 2) - 0.1, sIn, camino([{ t: 46.4, p: [-1.0, 1.25, 4.6], m: [0, 1.15, 0], fov: 32 }, { t: 49.8, p: [0.9, 1.1, 4.0], m: [0, 1.12, 0], fov: 32 }]), 1.2],
    [d("deidades") - 0.2, sSer, camino([{ t: 49, p: [0.7, 1.1, 3.9], m: [0.1, 1.35, 0], fov: 33 }, { t: 51.2, p: [-0.35, 1.8, 3.4], m: [0.05, 1.75, 0], fov: 33 }]), 0.9],
    [d("figuras") - 0.05, sHum, camino([{ t: 50, p: [0.7, 1.4, 4.2], m: [0.35, 1.45, 0], fov: 33 }, { t: 53, p: [-0.7, 1.6, 3.5], m: [-0.35, 1.5, 0], fov: 33 }]), 0.9],
    [d("Pasztory") - 0.1, ciudad, camino([{ t: 52.4, p: [16, 16, 74], m: [0, 13, -90], fov: 33 }, { t: fin + 0.6, p: [9, 21, 52], m: [-1, 14, -110], fov: 33 }]), 0.12],
  ];
  const M: Toma[] = [
    [0, sEst, camino([{ t: ini - 0.5, p: [-1.5, 1.2, 5.2], m: [0, 1.5, 0], fov: 36 }, { t: 43.2, p: [0.9, 1.75, 4.3], m: [0, 1.7, 0], fov: 36 }]), 1.0],
    [d("gobernantes") - 0.5, sYax, camino([{ t: 42.8, p: [0.9, 1.4, 4.4], m: [0, 1.5, 0], fov: 36 }, { t: 45, p: [-0.5, 1.8, 3.9], m: [0, 1.65, 0], fov: 36 }]), 1.0],
    [d("acontecimientos") - 0.05, sGl, camino([{ t: 44.2, p: [-0.5, 1.9, 4.2], m: [-0.2, 1.8, 0], fov: 36 }, { t: 46.2, p: [0.5, 1.3, 3.5], m: [0.15, 1.45, 0], fov: 36 }]), 1.1],
    [d("dinastías") - 0.2, sPk, camino([{ t: 45.4, p: [-0.9, 1.4, 4.7], m: [-0.05, 1.45, 0], fov: 36 }, { t: 52.7, p: [1.1, 1.5, 4.1], m: [0.15, 1.45, 0], fov: 36 }]), 1.1],
    [d("Pasztory") - 0.1, sEst, camino([{ t: 52.4, p: [1.5, 1.9, 4.2], m: [0, 2.0, 0], fov: 34 }, { t: fin + 0.6, p: [-1.1, 1.8, 4.9], m: [0, 1.75, 0], fov: 34 }]), 1.0],
  ];
  const vT = { scene: ciudad, camera: cT, y0: 0, y1: 0.5, sube: 0 }, vM = { scene: sEst, camera: cM, y0: 0.5, y1: 1, sube: 0 }; v.ventanas = [vT, vM]; v.bloom = 0.7; v.dof = 0;
  v.actualiza = (t) => {
    const k = corteS4(t); vT.y1 = k - 0.0016; vM.y0 = k + 0.0016;
    for (const [l, w, dy] of [[T, vT, 0], [M, vM, 0.09]] as const) { let i = 0; while (i < l.length - 1 && t >= l[i + 1][0]) i++; const [, s, cam] = l[i]; w.scene = s; cam(w.camera, t); const alto = w.y1 - w.y0; w.camera.fov = 2 * Math.atan(Math.tan((w.camera.fov * Math.PI) / 360) * Math.min(1.25, alto / 0.5)) * 180 / Math.PI; w.sube = dy; s.traverse((o) => { if (o.userData.t) o.userData.t.value = t; }); }
    const q = rampa(t, 44.3, 46); lGl.userData.u.luz.value.set(-0.1 + 1.1 * q, 0.8 - 0.4 * q, 0.5, 1);
  };
  return v;
};
export const corteS4 = (t: number) => { const ini = esc("s4").ini, a = dice("s4", "arte", 2), p = dice("s4", "Pasztory"); return mezcla(mezcla(0.5, 0.365, rampa(t, ini + 0.7, ini + 1.6)), 0.572, rampa(t, a - 0.35, a + 0.55)) + (0.5 - 0.572) * rampa(t, p - 0.4, p + 0.5); };
