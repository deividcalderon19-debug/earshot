// Escena 8 y cierre. De la Piedra del Sol al balón, la tribuna, la cancha y el logotipo.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { foto } from "../foto";
import { balon, cancha, disuelve, estadioAzteca } from "../futbol";
import type { Contexto } from "../planos";
import { pieza } from "../recursos";
import { V, foco, haz, piso, polvo } from "../util";
import { est } from "../utileria";
import { base, cielo, estudio, rueda } from "./ayuda";

/** La piedra gira, se deshace en granos y deja un balón. */
export const solBalon = async (c: Contexto) => {
  const v = base(c, 34, 0.4), { scene } = v, a = esc("s8").ini, z = dice("s8", "para"), m = dice("s8", "también") - 0.1, kd = { value: 0 }; const p = await pieza("piedrasol", { alto: 2.7, rugosidad: 0.95 }), g = new THREE.Group(); p.position.y = -1.35; g.add(p); g.position.y = 0.2; disuelve(p, kd, 2.6, "s8"); const b = await balon("clasico", 0.98); b.position.y = 0.2; scene.add(g, b); const l = foco(0xffc886, 34, [-3.6, 1.0, 1.6], [0, 0.2, 0], 0.8, true); const i0 = (l.userData.luz as THREE.SpotLight).intensity; scene.add(l, haz([0.2, 4.8, 0.2], [0, 0, 0], 0.15, 1.5, 0xffd09a, 0.14)); estudio(scene, { clave: 46, contra: 34, rell: 0.40, sem: 81, tono: 0x12936a, polvo: 700 }); const pi = piso(9, 0x181412, 0.3); pi.position.y = -1.25; scene.add(pi);
  return rueda(v, [{ t: a - 0.4, p: [-1.9, 0.6, 5.9], m: [0, 0.10, 0] }, { t: m, p: [0.5, 0.35, 5.4], m: [0, 0.14, 0] }, { t: z + 0.4, p: [0.9, 0.3, 4.7], m: [0, 0.14, 0] }], { lejos: 1.36, dof: 0.12, bloom: 0.55, expo: 1.12 }, (t) => { const k = rampa(t, m, m + 1.15); kd.value = k; g.visible = k < 0.995; g.rotation.y = mezcla(-0.55, 0.3, rampa(t, a - 0.4, m)) + 1.2 * k; b.visible = k > 0.03; b.scale.setScalar(mezcla(0.06, 1, rampa(t, m + 0.05, m + 0.95))); (l.userData.luz as THREE.SpotLight).intensity = i0 * (1 - 0.55 * k); b.rotation.set(0.35 + 0.35 * (t - m), 1.5 * (t - m), 0); (l.userData.luz as THREE.SpotLight).position.x = mezcla(-4.2, -1.8, rampa(t, a, m)); });
};

/** Tribuna del partido inaugural del Mundial de 2026. */
export const tribuna = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, a = dice("s8", "para") - 0.15, z = dice("s8", "Y"); const f = await foto("tribuna", { ancho: 4.6, rel: 0.7 }); f.userData.u.brillo.value = 1.08; f.position.y = 0.7; const r = new THREE.Group(); r.add(f); r.rotation.x = -0.32; scene.add(r, polvo(600, [5, 7, 4], [0, 0, 1.8], 0x9fe0b0, 0.018, 0.9, 82), polvo(300, [5, 7, 4], [0, 0, 1.8], 0xff7a6a, 0.018, 0.9, 83)); return rueda(v, [{ t: a - 0.3, p: [-0.7, -1.4, 4.4], m: [0, -0.6, 0] }, { t: z + 0.4, p: [0.4, 0.5, 5.6], m: [0, 0.5, 0] }], { dof: 0.10, bloom: 0.4, expo: 1.05 });
};

/** Panorámica de la cancha mesoamericana reconstruida, al atardecer. */
export const panorama = async (c: Contexto) => {
  const v = base(c, 44, 0.5), { scene } = v, a = dice("s8", "Y") - 0.15, z = dice("s8", "una"); const q = await cancha(); scene.add(q, cielo(0x1f3f66, 0xe08a4a, [0.35, 0.16, -1], 1.0)); scene.fog = new THREE.FogExp2(0xa86a44, 0.013); const sol = new THREE.DirectionalLight(0xffb070, 3.4); sol.position.set(8, 6.5, -9); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0008; sol.shadow.normalBias = 0.03; const S = sol.shadow.camera; S.left = S.bottom = -13; S.right = S.top = 13; S.far = 40; scene.add(sol, new THREE.HemisphereLight(0xffcfa8, 0x5a3a22, 1.15), polvo(700, [12, 7, 16], [0, 3, 0], 0xffd0a0, 0.018, 0.6, 84));
  return rueda(v, [{ t: a - 0.3, p: [0.0, 2.6, 9.4], m: [0, 1.9, -2.0], fov: 46 }, { t: z + 0.4, p: [0.0, 15.5, 11.5], m: [0, 0.2, -0.2], fov: 42 }], { dof: 0.03, bloom: 0.5, expo: 1.0 }, (t) => q.userData.mueve(t));
};

/** Misma trayectoria de cámara, ahora sobre un estadio lleno, de noche. */
export const estadioFinal = async (c: Contexto) => {
  const v = base(c, 42, 0.35), { scene } = v, a = dice("s8", "una") - 0.2, z = esc("cierre").ini; const e = estadioAzteca(); e.userData.pon(1); e.userData.gente.value = 1; e.rotation.y = Math.PI / 2; scene.add(e); const su = new THREE.Mesh(new THREE.CircleGeometry(80, 64).rotateX(-Math.PI / 2), est(0x040708, 1)); su.position.y = -0.03; scene.add(su); scene.fog = new THREE.FogExp2(0x0c1a1a, 0.010); scene.background = new THREE.Color(0x07110f);
  for (const [i, [x, zz]] of ([[-7.2, -8.6], [7.2, -8.6], [-7.2, 8.6], [7.2, 8.6]] as const).entries()) scene.add(foco(0xe8f4ff, 58, [x, 5.0, zz], [-x * 0.25, 0, -zz * 0.25], 1.05, i === 0)); scene.add(new THREE.HemisphereLight(0x5a86a8, 0x123020, 0.22), polvo(500, [18, 9, 20], [0, 4, 0], 0xe8f4ff, 0.03, 0.6, 85)); void V;
  // luminarias en el borde interior de la cubierta
  const lam = new THREE.InstancedMesh(new THREE.BoxGeometry(0.34, 0.12, 0.10), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xf2f8ff).multiplyScalar(5) }), 72), M = new THREE.Matrix4(); for (let i = 0; i < 72; i++) { const th = (i / 72) * Math.PI * 2; M.lookAt(V(Math.cos(th), 0, Math.sin(th)), V(0, 0, 0), V(0, 1, 0)); M.setPosition(Math.cos(th) * 8.1, 5.22, Math.sin(th) * 9.7); lam.setMatrixAt(i, M); } scene.add(lam);
  return rueda(v, [{ t: a - 0.3, p: [0, 13.6, 11.6], m: [0, 0, -0.3], fov: 42 }, { t: z + 0.4, p: [0, 6.4, 9.0], m: [0, 1.3, -3.0], fov: 50 }], { dof: 0.02, bloom: 0.55, expo: 0.95 });
};

/** Fondo del cierre: la piedra apenas iluminada, girando muy despacio. */
export const fondo = async (c: Contexto) => {
  const v = base(c, 36, 0.1), { scene } = v, a = esc("cierre").ini, z = esc("cierre").fin; const p = await pieza("piedrasol", { alto: 5.6, rugosidad: 0.95 }), g = new THREE.Group(); p.position.y = -2.8; g.add(p); g.position.set(0, 0.1, -2.4); scene.add(g, foco(0xffc886, 16, [-5.5, 2.6, 0.4], [0, 0, -2.4], 0.9), foco(0x12936a, 16, [5.5, -1.6, 0.2], [0, 0, -2.4], 0.9), polvo(800, [6, 8, 5], [0, 0, 0.5], 0xf0c880, 0.014, 0.9, 86));
  return rueda(v, [{ t: a - 0.3, p: [0, 0.1, 6.4], m: [0, 0.05, -1] }, { t: z, p: [0, 0.05, 7.2], m: [0, 0.05, -1] }], { dof: 0.35, bloom: 0.45, expo: 0.75, foco: -2.5 }, (t) => { g.rotation.z = 0.05 * (t - a); });
};
