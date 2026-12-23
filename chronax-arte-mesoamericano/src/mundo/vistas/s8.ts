// Escena 8. Galería con las obras del recorrido y fondo del cierre.
import * as THREE from "three";
import { esc, rampa } from "../../lib/tiempo";
import { pieza, textura } from "../recursos";
import { cadaCuadro, camino, foco, halo, haz, lamina, nuevaVista, piso, polvo } from "../util";
import { malla, piedra } from "../arquitectura";
import type { Contexto } from "../planos";
import { vasija } from "./s6";

export const galeriaFinal = async (c: Contexto) => {
  const v = nuevaVista(42), { scene } = v, t0 = esc("s8").ini, t1 = esc("s8").fin; scene.fog = new THREE.FogExp2(0x0a0d0f, 0.028);
  const [olm, est, coa, inc, cha, atl, m1, m2, m3, m4, m5] = await Promise.all([pieza("olmec_big2", { alto: 2.2, hundir: 0.19 }), pieza("tikal31", { alto: 3, hundir: 0.03 }), pieza("coatlicue", { alto: 3, hundir: 0.01 }), pieza("incensario_vk", { alto: 0.95 }), pieza("chacmool", { alto: 1.25 }), pieza("atlante", { alto: 4.4 }), textura("tex/cacaxtla_ave.jpg"), textura("tex/nuttall_3.jpg"), textura("tex/tepantitla_sacerdote.jpg"), textura("tex/piedra_sol.jpg"), textura("tex/glifos_muro.jpg")]);
  for (const [o, col] of [[cha, 0xc8b791], [atl, 0xa08c74]] as const) { const p = piedra(col, { grano: 4, mancha: 0.7 }); p.vertexColors = true; o.traverse((x) => { if (x instanceof THREE.Mesh) x.material = p; }); }
  const pon = (o: THREE.Object3D, x: number, y: number, z: number, ry: number) => { o.position.set(x, y, z); o.rotation.y = ry; scene.add(o); }; const bas = (x: number, z: number, h: number, w = 0.8) => scene.add(malla(new THREE.BoxGeometry(w, h, w).translate(x, h / 2, z), new THREE.MeshStandardMaterial({ color: 0x1b2123, roughness: 0.45, metalness: 0.15 })));
  pon(olm, -1.2, 0, 0.6, 0.3); pon(inc, 1.2, 1.0, 0.9, -0.3); bas(1.2, 0.82, 0.98); pon(est, -1.45, 0, -3.2, 0.25); pon(coa, 1.45, 0, -3.6, -0.2); const vas = vasija(c.entorno); vas.scale.setScalar(0.8); pon(vas, -1.35, 1.0, -6.4, 0); bas(-1.35, -6.4, 1.0); pon(cha, 1.55, 0.35, -7.2, -0.35); bas(1.55, -7.2, 0.35, 2.0); pon(atl, 0, 0, -11.5, 0);
  const lam = (t: THREE.Texture, w: number, x: number, y: number, z: number, ry: number, enc?: [number, number, number, number]) => { const m = lamina(t, { ancho: w, canto: true, brillo: 0.66, encuadre: enc }); pon(m, x, y, z, ry); return m; };
  const ls = [lam(m5, 1.6, -2.1, 3.7, -1.2, 0.35), lam(m1, 2.0, 2.0, 4.1, -1.6, -0.35), lam(m2, 2.4, -2.6, 3.9, -6, 0.4), lam(m4, 2.2, 2.7, 4.2, -6.4, -0.4), lam(m3, 2.8, -3.4, 3.2, -10, 0.45)];
  scene.add(piso(26, 0x15191a, 0.5), foco(0xffcf9a, 62, [4.4, 7, 6], [0, 1, -1.5], 0.75, true), foco(0xffc890, 50, [-3.5, 7, -4], [0.6, 1, -8], 0.8), foco(0x7fe0c8, 24, [-5, 5, -9], [0, 1.6, -2], 0.8), foco(0x7fe0c8, 24, [5, 5, -14], [0, 2.4, -9], 0.8), new THREE.HemisphereLight(0x9cc0b8, 0x2a190c, 0.3), halo(0x2b594d, 8, [0, 3.4, -18], 0.3), haz([0.4, 10, -9], [0, 0, -11.5], 0.3, 2.6, 0xffcf95, 0.14), haz([2, 8, -1], [-0.4, 0, -0.4], 0.2, 2.2, 0xffcf95, 0.06), polvo(900, [9, 6, 20], [0, 2.4, -5], 0xf0d0a0, 0.011, 0.6, 27));
  const cam = camino([{ t: t0 - 0.5, p: [0.0, 1.5, -5.6], m: [0, 2.3, -11.5], fov: 44 }, { t: t0 + 2, p: [0.2, 1.6, -0.4], m: [0, 2.0, -11], fov: 44 }, { t: t0 + 4.4, p: [-0.15, 1.8, 6.2], m: [0, 1.95, -6], fov: 44 }, { t: t1 + 0.6, p: [0, 2.0, 10.4], m: [0, 1.95, -4], fov: 43 }]); v.dof = 0.45; v.bloom = 0.75; v.sube = 0.05;
  v.actualiza = (t) => { cam(v.camera, t); v.foco = 5.5 + 5.5 * rampa(t, t0 + 1, t1); cadaCuadro(v, t); vas.rotation.y = t * 0.4; const z = v.camera.position.z; ls.forEach((m) => { m.userData.u.brillo.value = 0.7 * rampa(z - m.position.z, 0.3, 2.4); }); }; return v;
};

export const fondoCierre = async () => {
  const v = nuevaVista(40), { scene } = v, t0 = esc("cierre").ini; const a = halo(0x2b594d, 5, [0, 0.9, -5], 0.2), b = halo(0x7a4a20, 3.4, [0, 0.9, -4.5], 0.16); scene.add(a, b, haz([0.8, 6.4, -1], [0, -3, -1], 0.2, 2.0, 0xffcf95, 0.035), polvo(700, [6, 9, 6], [0, 0, 1], 0xf0d0a0, 0.011, 0.65, 31));
  const cam = camino([{ t: t0 - 0.5, p: [0, 0, 6.4], m: [0, 0, 0], fov: 40 }, { t: t0 + 5, p: [0, 0.1, 5.6], m: [0, 0, 0], fov: 40 }]); v.dof = 0.6; v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; return v;
};
