// Escena 3. Diversidad regional del Clásico: edificios, relieves, pintura y perfiles arquitectónicos.
import * as THREE from "three";
import { dice, esc, lim, rampa, suave } from "../../lib/tiempo";
import { textura } from "../recursos";
import { COL, V, cadaCuadro, camino, foco, halo, haz, lamina, nuevaVista, piso, polvo } from "../util";
import { caja, cuerpo, delantal, dobleEscapulario, escalera, malla, perfilDelantal, perfilTalud, piedra, taludTablero, une } from "../arquitectura";

export const galeria = async () => {
  const v = nuevaVista(40), { scene } = v, t0 = dice("s3", "desarrollaron") - 0.15; const n = ["tajin", "palenque", "montealban", "tikal"];
  const ts = await Promise.all(n.map((k) => textura(`tex/${k}.jpg`))); const enc: [number, number, number, number][] = [[0.1, 0.14, 0.92, 0.96], [0.04, 0, 0.96, 0.88], [0.05, 0.12, 0.95, 0.98], [0.04, 0.1, 0.96, 0.98]];
  const pos: [number, number, number, number][] = [[-0.05, 0.98, 0, 0.1], [0.05, -0.92, -0.9, -0.1], [0.05, 1.02, -5.6, -0.1], [-0.02, -1.0, -6.6, 0.1]];
  const ls = ts.map((t, i) => { const m = lamina(t, { ancho: [2.05, 2.3, 2.15, 1.95][i], encuadre: enc[i], canto: true, brillo: 0.9 }); m.position.set(...(pos[i].slice(0, 3) as [number, number, number])); m.rotation.set(i % 2 ? -0.05 : 0.05, pos[i][3], 0); scene.add(m); return m; });
  scene.add(halo(0x2f6356, 6, [0, 0.5, -16], 0.24), polvo(700, [6, 6, 20], [0, 0, -4], 0xe9cf9f, 0.012, 0.6, 9));
  const cam = camino([{ t: t0 - 0.4, p: [0.35, 0.1, 6.1], m: [0, 0.12, 0], fov: 40 }, { t: t0 + 1.2, p: [-0.12, 0.05, 4.5], m: [0, 0.05, -1], fov: 40 }, { t: t0 + 1.95, p: [0, 0.02, 0.6], m: [0, 0.04, -5], fov: 42 }, { t: t0 + 2.4, p: [0.1, 0.03, -0.55], m: [0, 0.02, -6], fov: 41 }, { t: t0 + 3.6, p: [-0.2, 0.05, -1.4], m: [0, 0.02, -6.4], fov: 40 }]);
  v.dof = 1.1; v.bloom = 0.25; v.expo = 1.05; v.sube = 0.05;
  v.actualiza = (t) => { cam(v.camera, t); cadaCuadro(v, t); const z = v.camera.position.z; v.foco = z > 1.4 ? z + 0.5 : z + 6.1;
    ls.forEach((m, i) => { const d = z - pos[i][2], e = enc[i], k = (t - t0) * 0.008 * (i % 2 ? 1 : -1); m.userData.u.op.value = lim((d - 0.25) / 0.6); m.userData.u.brillo.value = i > 1 ? 0.25 + 0.7 * rampa(t, t0 + 1.0, t0 + 2.2) : 0.95; m.userData.u.enc.value.set(lim(e[0] + k), e[1], lim(e[2] + k), e[3]); m.visible = d > 0.25; }); };
  return v;
};

export const relieve = async () => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s3", "Sus") - 0.1; const [a, n, h] = await Promise.all([textura("tex/glifos_muro.jpg"), textura("tex/glifos_muro_n.jpg", true), textura("tex/glifos_muro_h.jpg", true)]);
  const m = lamina(a, { ancho: 4, normal: n, altura: h, rel: 0.22 }); m.rotation.set(-0.12, 0.34, 0); scene.add(m, polvo(220, [4, 6, 2], [0, 0, 1.2], 0xf0d0a0, 0.007, 0.5, 4)); m.userData.u.luz.value.set(0, 0.6, 0.5, 1); m.userData.u.noche.value = 0.1;
  const cam = camino([{ t: t0 - 0.4, p: [-0.7, 0.9, 5.6], m: [-0.2, 0.7, 0], fov: 38 }, { t: t0 + 1.9, p: [0.8, 0.1, 4.3], m: [0.2, 0.25, 0], fov: 38 }]);
  v.dof = 1.6; v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); const k = suave((t - t0 + 0.3) / 2); m.userData.u.luz.value.x = -0.15 + 1.25 * k; m.userData.u.luz.value.y = 0.85 - 0.45 * k; }; return v;
};

export const mural = async () => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s3", "la", 2) - 0.15; const a = await textura("tex/tepantitla_sacerdote.jpg"); const m = lamina(a, { alto: 3.7, brillo: 1.0 }); scene.add(m, polvo(180, [4, 6, 2], [0, 0, 1.4], 0xf0d0a0, 0.007, 0.5, 4)); m.rotation.y = -0.16;
  const cam = camino([{ t: t0 - 0.4, p: [-0.3, -0.1, 6.4], m: [-0.25, -0.05, 0], fov: 38 }, { t: t0 + 1.7, p: [0.55, 0.05, 5.2], m: [0.15, 0.0, 0], fov: 38 }]); v.dof = 1.2; v.bloom = 0.4; v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; return v;
};

export const perfiles = async () => {
  const v = nuevaVista(34), { scene } = v, t0 = dice("s3", "arquitectura"); const W = 4.1, D = 1.9, Hc = 1.0;
  const luzL = (pts: THREE.Vector3[], y: number) => { const c = new THREE.CurvePath<THREE.Vector3>(); for (let i = 0; i < pts.length - 1; i++) c.add(new THREE.LineCurve3(pts[i], pts[i + 1])); const g = new THREE.TubeGeometry(c as unknown as THREE.Curve<THREE.Vector3>, 220, 0.014, 6); const m = new THREE.ShaderMaterial({ uniforms: { k: { value: 0 } }, transparent: true, vertexShader: `varying float x; void main(){ x=uv.x; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `varying float x; uniform float k; void main(){ if(x>k) discard; gl_FragColor=vec4(vec3(2.1,1.45,.58),1.); }` }); const o = new THREE.Mesh(g, m); o.position.y = y; scene.add(o); return m.uniforms.k; };
  const silueta = (perfil: [number, number][], n: number, h: number, ret: number, w: number, d: number) => { const p: THREE.Vector3[] = []; for (let i = 0; i < n; i++) for (const [s, y] of perfil) p.push(V(w / 2 + s - i * h * ret + 0.012, y + i * h, d / 2 + s - i * h * ret + 0.012)); return p; };
  const Y = [1.95, 0, -1.95]; const sitio = (g: THREE.BufferGeometry[], m: THREE.Material, y: number) => { const o = malla(une(g), m); o.position.y = y; const z = malla(new THREE.BoxGeometry(W + 0.5, 0.09, D + 0.6).translate(0, -0.05, 0), new THREE.MeshStandardMaterial({ color: 0x1a2023, roughness: 0.4, metalness: 0.2 })); z.position.y = y; scene.add(o, z); return o; };
  const tt = taludTablero(W, D, Hc * 1.15, 1, 0, 0.42); sitio([tt.g, ...escalera(0.9, 1.15, 0.8, 10, 0, 0, D / 2 - 0.42)], piedra(0xa35c46, { grano: 4, mancha: 0.8 }), Y[0]);
  sitio([dobleEscapulario(W, D, Hc * 1.2, 0, 1.3), ...escalera(0.96, 1.2, 0.85, 10, 0, 0, D / 2 - 0.42, 0.17)], piedra(0xa99a7b, { grano: 4, hiladas: 0.105, mancha: 0.8 }), Y[1]);
  const dl = delantal(W * 0.96, D, Hc * 0.62, 2, 0, 0.3); sitio([dl.g, ...escalera(0.9, 1.24, 0.8, 11, 0, 0, D / 2 - 0.42, 0)], piedra(0xc9bfa4, { grano: 4, hiladas: 0.1, mancha: 0.9 }), Y[2]);
  const T = Hc * 1.15, k1 = luzL(silueta(perfilTalud(T), 1, T, 0.42, W, D), Y[0]);
  const he = Hc * 1.2, t = he * 0.42, e = he * 0.17, al = he - t; const pe: [number, number][] = [[0, 0], [-e, t], [-e, t + al * 0.1], [-e + he * 0.045, t + al * 0.1], [-e + he * 0.045, t + al * 0.3], [-e + he * 0.1, t + al * 0.3], [-e + he * 0.1, he]];
  const k2 = luzL(silueta(pe, 1, he, 0, W, D), Y[1]); const H3 = Hc * 0.62, k3 = luzL(silueta(perfilDelantal(H3), 2, H3, 0.3, W * 0.96, D), Y[2]);
  void caja; void cuerpo;
  scene.add(foco(0xffd2a2, 60, [5.5, 6.5, 7], [0, 0, 0], 0.62, true), foco(0x80dcc6, 34, [-6, 4, -2], [0, 0, 0], 0.8), foco(0xffa765, 14, [-5, -4, 6], [0, -1.5, 0], 0.7), new THREE.HemisphereLight(0x9ec5bd, 0x2a190e, 0.4), halo(0x234b43, 7, [0, 0, -6], 0.25), haz([3, 7, 1], [0, -3, 0], 0.3, 2.6, 0xffcf95, 0.06), polvo(380, [7, 9, 6], [0, 0, 1], 0xf0d3a5, 0.010, 0.5, 12));
  const cam = camino([{ t: t0 - 0.3, p: [7.4, 3.0, 15.6], m: [0.1, 0.3, 0], fov: 36 }, { t: t0 + 3.2, p: [4.0, 2.2, 16.4], m: [0.1, 0.3, 0], fov: 36 }]); v.sube = 0.02;
  const nombres: [string, string, number][] = [["Teotihuacán", "talud y tablero", 0], ["Monte Albán", "tablero de doble escapulario", 1], ["Área maya", "moldura de delantal", 2]];
  v.rotulos = nombres.map(([txt, sub, i]) => ({ pos: V(-W / 2 - 0.2, Y[i] + 1.6, D / 2), txt, sub, alfa: 0, lado: "der" as const, dx: -6, tam: 1 })); v.dof = 0.35; v.bloom = 0.7;
  v.actualiza = (x) => { v.foco = cam(v.camera, x); cadaCuadro(v, x); [k1, k2, k3].forEach((k, i) => { k.value = suave((x - t0 - 0.1 - i * 0.32) / 1.15); v.rotulos[i].alfa = rampa(x, t0 + i * 0.32, t0 + 0.4 + i * 0.32); }); };
  void COL; void esc; void piso; return v;
};
