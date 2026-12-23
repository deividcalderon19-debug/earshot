// Escena 5. Cacaxtla, Xochicalco, Chichén Itzá y Tula.
import * as THREE from "three";
import { dice, esc, rampa, suave } from "../../lib/tiempo";
import { pieza, textura } from "../recursos";
import { cadaCuadro, camino, foco, halo, haz, lamina, nuevaVista, piso, polvo } from "../util";
import { caja, cuerpo, malla, piedra, taludTablero, une, escalera } from "../arquitectura";

export const cacaxtla = async () => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s5", "Cacaxtla"); const m = lamina(await textura("tex/cacaxtla_ave.jpg"), { ancho: 4.4, encuadre: [0.14, 0.02, 1, 0.99], brillo: 0.8 }); m.rotation.y = 0.2; scene.add(m, polvo(240, [5, 6, 2], [0, 0, 1.5], 0xf0d0a0, 0.008, 0.5, 6), halo(0x2b594d, 4, [0, 0, -4], 0.2));
  const cam = camino([{ t: t0 - 0.5, p: [0.6, 0.6, 7.0], m: [0.1, 1.12, 0], fov: 38 }, { t: t0 + 1.4, p: [-0.3, 0.4, 5.9], m: [0.12, 1.08, 0], fov: 38 }]); v.dof = 1.2; v.bloom = 0.3; v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; return v;
};
export const xochicalco = async () => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s5", "Xochicalco"); const [a, n, h] = await Promise.all([textura("tex/xochi_serpiente.jpg"), textura("tex/xochi_serpiente_n.jpg", true), textura("tex/xochi_serpiente_h.jpg", true)]);
  const m = lamina(a, { ancho: 5.4, normal: n, altura: h, rel: 0.2, brillo: 0.92 }); m.rotation.set(-0.16, -0.24, 0); m.userData.u.luz.value.set(0, 0.7, 0.5, 1); m.userData.u.noche.value = 0.14; scene.add(m, polvo(240, [5, 6, 2], [0, 0, 1.5], 0xf0d0a0, 0.008, 0.5, 8));
  const cam = camino([{ t: t0 - 0.4, p: [0.0, 0.3, 5.9], m: [0.35, 0.3, 0], fov: 38 }, { t: t0 + 1.9, p: [1.1, 0.3, 5.3], m: [1.4, 0.45, 0], fov: 38 }]); v.dof = 1.2;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); const k = suave((t - t0 + 0.3) / 2); m.userData.u.luz.value.x = 0.05 + 0.95 * k; m.userData.u.luz.value.y = 0.85 - 0.3 * k; }; return v;
};
export const chacmool = async () => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s5", "combinaron"); const c = await pieza("chacmool", { alto: 1.75 }); c.traverse((o) => { if (o instanceof THREE.Mesh) { const p = piedra(0xc8b791, { grano: 5, mancha: 0.75 }); p.vertexColors = true; o.material = p; } }); c.position.y = 0.42;
  const b = malla(cuerpo(3.3, 1.8, [[0.1, 0], [0, 0.42]]), piedra(0x9c8c6c, { grano: 3, hiladas: 0.21 })); scene.add(c, b, piso(14, 0x1e1a15, 0.85));
  const col = piedra(0xa39474, { grano: 3, hiladas: 0.42 }); for (const x of [-2.7, 2.9]) for (const z of [-2.2, -4.6, -7]) { const p = malla(une([caja(0.62, 4.6, 0.62, x, 0, z), caja(0.86, 0.3, 0.86, x, 4.6, z)]), col); scene.add(p); }
  scene.add(foco(0xffca92, 40, [4.6, 5.4, 4.2], [0, 0.9, 0], 0.5, true), foco(0x7fe0c8, 30, [-4.6, 3.6, -3], [0, 1, 0], 0.7), foco(0xff9a55, 5, [-3.2, 0.5, 3], [0, 1, 0], 0.7), new THREE.HemisphereLight(0x9cc0b8, 0x2a190c, 0.22), halo(0x7a4a22, 6, [0, 2.4, -9], 0.24), haz([2.6, 7.6, 0.6], [0, 0, 0], 0.2, 2, 0xffcf95, 0.1), polvo(480, [7, 5, 7], [0, 2, 0.6], 0xf0d0a0, 0.011, 0.6, 14));
  const cam = camino([{ t: t0 - 0.4, p: [-3.6, 1.5, 5.2], m: [0, 1.12, 0], fov: 38 }, { t: t0 + 1.6, p: [0.2, 1.75, 5.9], m: [0.05, 1.15, 0], fov: 38 }, { t: t0 + 3.6, p: [3.0, 2.0, 4.6], m: [0.2, 1.25, 0], fov: 37 }]); v.dof = 1.3; v.sube = -0.045;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; return v;
};
export const atlantes = async () => {
  const v = nuevaVista(40), { scene } = v, t0 = dice("s5", "reflejando"), t1 = esc("s5").fin; scene.fog = new THREE.Fog(0x4b3a30, 22, 90); const m0 = piedra(0xa08c74, { grano: 2.4, mancha: 0.8 }); m0.vertexColors = true;
  for (const [x, z] of [[-3.3, 0], [-1.1, 0], [1.1, 0], [3.3, 0]]) { const a = await pieza("atlante", { alto: 4.6 }); a.traverse((o) => { if (o instanceof THREE.Mesh) o.material = m0; }); a.position.set(x, 0, z); a.rotation.y = 0.0; scene.add(a); }
  const p2 = piedra(0x94826a, { grano: 1.6, hiladas: 0.55, mancha: 0.8 }); for (const x of [-3.3, -1.1, 1.1, 3.3]) scene.add(malla(caja(0.85, 4.4, 0.85, x, 0, -3.4), p2));
  const pl = taludTablero(30, 24, 2.2, 1, -2.2, 0); pl.g.translate(0, 0, -7); scene.add(malla(pl.g, p2), malla(new THREE.PlaneGeometry(29, 23).rotateX(-Math.PI / 2).translate(0, 0.01, -7), piedra(0x8b7860, { grano: 0.8 }))); void escalera;
  const domo = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: `varying vec3 p; void main(){ p=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `varying vec3 p; float h(vec2 q){return fract(sin(dot(q,vec2(12.98,78.23)))*43758.5);} float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} void main(){ float y=max(p.y,0.); vec3 c=mix(vec3(.46,.24,.12),vec3(.035,.075,.085),smoothstep(0.,.55,y)); c+=vec3(.30,.13,.04)*exp(-y*7.); float k=n(vec2(p.x*4.+p.z*2.,y*14.))*.6+n(vec2(p.x*11.,y*36.))*.4; c+=vec3(.16,.08,.04)*smoothstep(.5,.9,k)*smoothstep(.03,.14,y)*(1.-smoothstep(.4,.7,y)); gl_FragColor=vec4(c*.8,1.); }` })); domo.renderOrder = -10; scene.add(domo);
  const sun = new THREE.DirectionalLight(0xffbe80, 4.2); sun.position.set(9, 6.5, 8); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; const rim = new THREE.DirectionalLight(0x7fd6c0, 1.5); rim.position.set(-8, 5, -7); scene.add(sun, rim, new THREE.HemisphereLight(0x86a8a8, 0x5a3a20, 0.55), polvo(420, [12, 7, 9], [0, 2.4, 2], 0xffd6a0, 0.013, 0.5, 15));
  const cam = camino([{ t: t0 - 0.5, p: [3.4, 0.75, 7.6], m: [0.9, 3.25, 0], fov: 42 }, { t: t0 + 1.8, p: [0.8, 1.0, 9.4], m: [0.15, 3.0, 0], fov: 42 }, { t: t1 + 0.4, p: [-2.4, 1.8, 10.6], m: [-0.2, 2.95, 0], fov: 42 }]); v.dof = 0.7; v.expo = 1.0;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; void rampa; return v;
};
