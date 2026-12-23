// Escena 2. De las figurillas de barro a la escultura monumental olmeca.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { pieza, textura } from "../recursos";
import { cadaCuadro, camino, foco, halo, haz, lamina, nuevaVista, piso, polvo } from "../util";
import { malla } from "../arquitectura";

export const figurillas = async () => {
  const v = nuevaVista(36), { scene } = v, t0 = esc("s2").ini, tb = dice("s2", "vinculadas");
  const [a, b, c, k] = await Promise.all([textura("img/fig_d1.png"), textura("img/fig_457.png"), textura("img/fig_456.png"), pieza("olmec_fig_kislak", { alto: 0.98, giro: [0, -Math.PI / 2, 0], tinte: 0xf0d8c0, hundir: 0.012 })]);
  const fs = ([[a, 1.42, -1.05, 0, 0.1], [b, 1.35, -0.2, -0.75, 0], [c, 1.42, 0.62, -0.1, -0.12]] as const).map(([t, h, x, z, ry]) => { const m = lamina(t, { alto: h, alfa: true, brillo: 0.92 }); m.position.set(x, h / 2 + 0.01, z); m.rotation.y = ry; m.renderOrder = 1; scene.add(m);
    const s = malla(new THREE.CylinderGeometry(0.34, 0.36, 0.05, 40), new THREE.MeshStandardMaterial({ color: 0x2a201a, roughness: 0.8 })); s.position.set(x, -0.012, z); scene.add(s); return m; });
  k.position.set(2.0, 0, 0.75); scene.add(k, piso(11, 0x2e2018, 0.95));
  const cl = foco(0xffc27d, 19, [4.6, 4, 3.6], [1.4, 0.4, 0.5], 0.6, true), ct = foco(0x79cfb8, 14, [-4, 3, -3], [0, 0.7, 0], 0.7); scene.add(cl, ct, new THREE.HemisphereLight(0xffd9b0, 0x2a1408, 0.3));
  scene.add(halo(0x8a4522, 5, [0.5, 1.2, -4.5], 0.2), haz([3.4, 5.4, 0.2], [1.8, 0, 0.6], 0.12, 1.3, 0xffbf80, 0.09), polvo(420, [6, 3.4, 6], [0, 1.4, 0.5], 0xf0c08a, 0.009, 0.6, 3));
  const cam = camino([{ t: t0 - 0.4, p: [-1.9, 0.95, 3.1], m: [-1.0, 0.72, 0], fov: 36 }, { t: t0 + 1.6, p: [-0.9, 1.0, 5.7], m: [-0.25, 0.68, -0.2], fov: 39 }, { t: tb - 0.9, p: [0.3, 0.95, 5.5], m: [0.15, 0.64, 0.1], fov: 39 }, { t: tb + 0.5, p: [2.1, 0.8, 3.9], m: [1.9, 0.5, 0.7], fov: 34 }, { t: tb + 2.7, p: [2.75, 0.68, 3.0], m: [2.0, 0.5, 0.75], fov: 33 }]);
  v.dof = 2.6; v.bloom = 0.7;
  v.actualiza = (t) => { cam(v.camera, t); cadaCuadro(v, t); const f = rampa(t, tb - 0.9, tb + 0.3); const z = mezcla(-0.1, 0.85, f); v.foco = Math.abs(v.camera.position.z - z) * 1.02; k.rotation.y = -0.75 + 0.17 * (t - t0); fs.forEach((m, i) => { m.userData.u.brillo.value = 0.95 - 0.3 * f * (i === 1 ? 1 : 0.6); }); };
  return v;
};

export const cabeza = async () => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s2", "esculturas"), t1 = esc("s2").fin;
  const [k, o] = await Promise.all([pieza("olmec_fig_kislak", { alto: 0.52, giro: [0, -Math.PI / 2, 0], tinte: 0xf0d8c0, hundir: 0.012 }), pieza("olmec_big2", { alto: 3.6, hundir: 0.19 })]);
  k.position.set(0.44, 0, 3.7); k.rotation.y = -0.35; o.position.set(-0.1, 0, -0.6); o.rotation.y = 0.05; scene.add(k, o, piso(16, 0x1d1a16, 0.9));
  const cl = foco(0xffc98c, 46, [5.4, 6.2, 4.6], [0, 1.2, 0], 0.5, true), ct = foco(0x7fe0c8, 40, [-5.5, 4.2, -4.4], [0, 1.8, 0], 0.7), ab = foco(0xff8f45, 7, [-3.4, 0.35, 3.4], [-0.2, 1.4, 0], 0.7), kk = foco(0xffd0a0, 3.2, [1.6, 1.5, 5.4], [0.44, 0.25, 3.7], 0.5);
  scene.add(cl, ct, ab, kk, new THREE.HemisphereLight(0x9cc0b8, 0x24150a, 0.2), halo(0x2c5b50, 6, [0, 2.6, -6], 0.22), haz([2.4, 8.5, 1.2], [-0.2, 0, -0.2], 0.2, 2.4, 0xffcf95, 0.09), polvo(560, [8, 5, 9], [0, 2.2, 1], 0xf0d0a0, 0.011, 0.6, 5));
  const cam = camino([{ t: t0 - 0.5, p: [0.75, 0.42, 5.35], m: [0.3, 0.72, 3], fov: 38 }, { t: t0 + 1.1, p: [0.35, 0.8, 5.9], m: [0.05, 1.15, 0], fov: 40 }, { t: t0 + 2.8, p: [-1.1, 1.35, 6.5], m: [-0.08, 1.45, -0.5], fov: 40 }, { t: t1 + 0.4, p: [-2.9, 1.9, 5.3], m: [-0.1, 1.55, -0.6], fov: 38 }]);
  v.sube = -0.02; v.actualiza = (t) => { const d = cam(v.camera, t); cadaCuadro(v, t); const f = rampa(t, t0 + 0.05, t0 + 0.95); v.foco = mezcla(v.camera.position.z - 3.75, d - 0.6, f); v.dof = mezcla(1.5, 0.9, f); cl.userData.luz.intensity = 46 * mezcla(0.35, 1, f); cl.userData.luz.position.x = 5.4 - 1.6 * rampa(t, t0 + 1, t1); };
  return v;
};
