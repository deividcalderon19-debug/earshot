// Escena 1. Del teponaztli a la guitarra: partículas que cambian de forma, y un montaje breve de los géneros mencionados.
import * as THREE from "three";
import { dice, lim, mezcla, rampa } from "../../lib/tiempo";
import { cinta, disuelve, morfo, muestras, ondas3D } from "../ondas";
import type { Contexto } from "../planos";
import { pieza } from "../recursos";
import { COL, cadaCuadro, camino, foco, halo, haz, nuevaVista, piso, polvo } from "../util";
import { escenario } from "../utileria";

export const obertura = async (c: Contexto) => {
  const v = nuevaVista(34), { scene } = v; scene.environment = c.entorno; scene.environmentIntensity = 0.35;
  const [tep, gui] = await Promise.all([pieza("teponaztli", { ancho: 1.72, giro: [0, Math.PI / 2, 0], rugosidad: 0.7 }), pieza("sg", { alto: 2.35, original: true, env: 1.2 })]);
  tep.position.y = -0.3; gui.position.y = -1.17; const gg = new THREE.Group(); gg.add(gui); gg.rotation.z = -1.02; gg.position.y = 0.3; const a = muestras(tep, 24000, 3), b = muestras(gg, 24000, 4); const nube = morfo(a, b, { c0: 0xe3bd6a, c1: 0xd8402a, tam: 0.015 });
  const kT = disuelve(tep, 0xffc060, 5), kG = disuelve(gui, 0xff7a40, 5); const eje = new THREE.Group(); eje.add(tep, gg, nube); eje.position.y = 1.35; scene.add(eje);
  const g1 = [0.1, 1.05, 2.0, 2.7], on = ondas3D(g1, { r0: 0.75, r1: 4.6, n: 34, alto: 0.2, vel: 2.5, k: 6.2 }); on.position.y = 1.02; scene.add(on, piso(16));
  scene.add(foco(0xffcf95, 26, [3.6, 5.2, 4.0], [0, 1.3, 0], 0.5, true), foco(0x6fd8c4, 30, [-4.2, 3.6, -3.6], [0, 1.4, 0], 0.6), foco(0xff9b50, 16, [-3.4, 0.6, 3.2], [0, 1.3, 0], 0.7), foco(0xffe6c8, 15, [0.6, 3.2, 5.4], [0, 1.3, 0], 0.4), new THREE.HemisphereLight(0x9fc0b8, 0x2a170c, 0.22));
  const h = halo(0x7a3f1c, 5, [0, 1.6, -5], 0.26); scene.add(h, haz([1.4, 6.6, 0.2], [0, 0, 0], 0.16, 1.9, 0xffcf92, 0.09), polvo(620, [8, 5, 8], [0, 1.8, 1], 0xf2d3a0, 0.011, 0.6));
  const cam = camino([{ t: 0, p: [-1.6, 1.75, 3.5], m: [-0.1, 1.55, 0], fov: 34 }, { t: 1.4, p: [0.25, 2.25, 5.6], m: [0, 1.86, 0], fov: 34 }, { t: 2.7, p: [0.9, 2.0, 6.5], m: [0, 1.95, 0], fov: 35 }, { t: 4.4, p: [0.2, 1.6, 5.9], m: [0, 1.72, 0], fov: 35 }]);
  v.bloom = 1.05; v.dof = 0.9; v.sube = -0.02;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); v.expo = 1.25 * rampa(t, -0.35, 0.3); eje.rotation.y = -0.5 + 0.3 * t - 0.75 * rampa(t, 2.4, 3.9); eje.position.y = 1.35 + 0.05 * Math.sin(t * 1.7);
    kT.value = 1 - rampa(t, 2.25, 2.85); kG.value = rampa(t, 3.1, 3.75); nube.userData.u.k.value = rampa(t, 2.4, 3.5); nube.userData.u.op.value = Math.min(rampa(t, 2.2, 2.5), 1 - rampa(t, 3.5, 4.0)); tep.visible = kT.value > 0.01; gg.visible = kG.value > 0.01; h.userData.a.value = 0.26 + 0.25 * rampa(t, 2.6, 3.6); };
  return v;
};

/** El Castillo de noche con luces de concierto: la zona arqueológica del montaje. */
export const progresivo = async (c: Contexto) => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s1", "el", 1); scene.environment = c.entorno; scene.environmentIntensity = 0.3; const [cas, gui] = await Promise.all([pieza("castillo_mirfen", { ancho: 9, rugosidad: 0.95 }), pieza("jackson", { ancho: 2.2, original: true, env: 0.9 })]);
  cas.position.set(0, 0, -7.2); cas.rotation.y = 0.5; const ge = new THREE.Group(); gui.position.y = -0.35; ge.add(gui); ge.position.set(0.05, 1.5, 0.6); scene.add(cas, ge, piso(30, 0x1b221a, 0.95));
  const hs = [0xb4532f, 0x2fb3c2, 0xe3bd6a, 0x3f8f7a, 0xb4532f, 0x2fb3c2].map((q, i) => { const g = new THREE.Group(); g.position.set((i - 2.5) * 1.5, 0.05, -5.2 - Math.abs(i - 2.5) * 0.5); g.add(haz([0, 0, 0], [0, 11, 0], 0.04, 0.85, q, 0.3)); scene.add(g); return g; });
  scene.add(foco(0xffb070, 60, [6, 5, 1], [0, 2, -7], 0.7), foco(0x3fc4d2, 55, [-7, 4, -2], [0, 2, -7], 0.7), foco(0xffe0b0, 12, [2.5, 3.4, 4], [0, 1.5, 0.6], 0.5), foco(0x2fb3c2, 10, [-3, 1.5, 2], [0, 1.5, 0.6], 0.5), new THREE.HemisphereLight(0x5a8088, 0x1a120a, 0.25), polvo(400, [9, 6, 9], [0, 2, -2], 0xd8e0d0, 0.012, 0.5, 5));
  const cam = camino([{ t: t0 - 0.4, p: [-1.4, 0.7, 5.6], m: [0, 1.75, -1], fov: 38 }, { t: t0 + 1.5, p: [0.9, 1.3, 5.0], m: [0, 1.95, -1], fov: 38 }]); v.dof = 0.35; v.bloom = 1.1; v.expo = 1.25;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); ge.rotation.set(0.1, -0.5 + (t - t0) * 0.7, 0.85 + 0.1 * (t - t0)); hs.forEach((g, i) => { g.rotation.z = (i - 2.5) * -0.13 + 0.16 * Math.sin(t * 2.2 + i); g.rotation.x = 0.12 * Math.sin(t * 1.7 + i * 2); }); }; return v;
};

export const electronica = async (c: Contexto) => {
  const v = nuevaVista(36), { scene } = v, t0 = dice("s1", "la", 3); scene.environment = c.entorno; scene.environmentIntensity = 0.45; const s = await pieza("synth_perez", { ancho: 2.9, giro: [0, -Math.PI / 2, 0], original: true, env: 0.7 }); s.position.y = 0.2; const w = cinta({ largo: 7, alto: 0.55, color: COL.turquesa, color2: 0x7fc4ab, tipo: 1, capas: 5, grueso: 0.014 }); w.position.set(0, 1.85, -0.7);
  scene.add(s, w, piso(10, 0x10181a, 0.35), foco(0x3fd0e0, 20, [-3, 3.4, 2], [0, 0.6, 0], 0.7), foco(0xffa860, 16, [3, 2.6, 2.6], [0, 0.6, 0], 0.6), halo(0x145a66, 5, [0, 1.8, -4], 0.5), new THREE.HemisphereLight(0x7fb0b8, 0x1a1210, 0.35), polvo(260, [6, 4, 5], [0, 1.6, 0], 0x9fe0e0, 0.010, 0.5, 8));
  const cam = camino([{ t: t0 - 0.4, p: [-1.5, 1.5, 3.0], m: [-0.3, 0.95, 0], fov: 36 }, { t: t0 + 1.1, p: [0.7, 1.9, 3.7], m: [0.1, 1.05, 0], fov: 36 }]); v.dof = 0.8; v.bloom = 1.1; v.expo = 1.3; v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; return v;
};

export const metalBreve = async (c: Contexto) => {
  const v = nuevaVista(42), { scene } = v, t0 = dice("s1", "hasta"); scene.environment = c.entorno; scene.environmentIntensity = 0.35; const [e, g] = await Promise.all([escenario({ haces: 7 }), pieza("explorer", { alto: 2.5, original: true, env: 1, giro: [Math.PI / 2, -Math.PI / 2, 0] })]); const ge = new THREE.Group(); g.position.y = -1.25; ge.add(g); ge.position.set(0, 1.7, 1.6); scene.add(e.g, ge);
  scene.add(foco(0xff4a22, 60, [-4, 4.6, 3], [0, 1.2, -1], 0.7), foco(0xffb050, 55, [4, 4.6, 3], [0, 1.2, -1], 0.7), foco(0xffd9a8, 9, [1.5, 3.2, 5], [0, 1.7, 1.6], 0.5), halo(0x8a2410, 7, [0, 2.4, -5], 0.55), new THREE.HemisphereLight(0xc07050, 0x200a06, 0.3), polvo(420, [9, 5, 7], [0, 2, 0], 0xffb070, 0.013, 0.6, 9));
  const cam = camino([{ t: t0 - 0.3, p: [-1.0, 1.0, 6.4], m: [0, 1.7, 0], fov: 42 }, { t: t0 + 1.4, p: [0.5, 1.4, 5.0], m: [0, 1.85, 0], fov: 42 }]); v.dof = 0.4; v.bloom = 1.2; v.expo = 1.25;
  v.actualiza = (t) => { v.foco = cam(v.camera, t) - 1.2; cadaCuadro(v, t); e.anima(t * 1.6, 1.25); ge.rotation.set(0, -0.9 + 1.1 * lim((t - t0) / 1.4), mezcla(0.5, 0.25, lim(t - t0))); }; return v;
};
