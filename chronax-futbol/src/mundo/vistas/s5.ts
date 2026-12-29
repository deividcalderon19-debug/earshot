// Escena 5. El Estadio Azteca se levanta en 3D; el Estadio Olímpico Universitario y el mural de Rivera.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { foto } from "../foto";
import { estadioAzteca } from "../futbol";
import type { Contexto } from "../planos";
import { V, polvo } from "../util";
import { aro, base, cielo, entra, estudio, panel, rueda, telon } from "./ayuda";
import { est } from "../utileria";

/** Obra en maqueta: trazo, marcos de concreto, gradas y cubierta. */
export const obra = async (c: Contexto) => {
  const v = base(c, 40, 0.5), { scene } = v, a = esc("s5").ini, z = dice("s5", "evoca"); const e = estadioAzteca(); scene.add(e, cielo(0x2f6fa6, 0xb9c4c4, [-0.7, 0.3, -1], 0.35)); scene.fog = new THREE.FogExp2(0xa9b0ac, 0.0065);
  const su = new THREE.Mesh(new THREE.CircleGeometry(70, 64).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x4c4038, roughness: 1 })); su.position.y = -0.02; su.receiveShadow = true; const ex = new THREE.Mesh(new THREE.RingGeometry(14.4, 26, 80).rotateX(-Math.PI / 2), est(0x6b5f52, 1)); ex.position.y = -0.01; ex.receiveShadow = true; scene.add(su, ex);
  const sol = new THREE.DirectionalLight(0xffe6c4, 3.4); sol.position.set(-18, 16, 12); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0006; sol.shadow.normalBias = 0.05; const S = sol.shadow.camera; S.left = S.bottom = -17; S.right = S.top = 17; S.far = 60; scene.add(sol, new THREE.HemisphereLight(0xcfe0f0, 0x5a4634, 0.9), polvo(900, [30, 10, 30], [0, 4, 4], 0xffe0b0, 0.05, 0.5, 51));
  return rueda(v, [{ t: a - 0.4, p: [7, 26, 30], m: [0, 0, 0], fov: 38 }, { t: a + 1.6, p: [22, 13, 31], m: [0, 1.6, 0], fov: 42 }, { t: z - 0.4, p: [31, 15, 26], m: [0, 1.4, 0], fov: 44 }, { t: z + 0.6, p: [26, 21, 25], m: [0, 1.0, 0], fov: 44 }], { dof: 0.02, bloom: 0.35, expo: 0.98 }, (t) => { const k = rampa(t, a - 0.1, z - 0.7); e.userData.pon(0.02 + 0.98 * mezcla((t - a) / (z - 0.7 - a), k, 0.4)); e.userData.gente.value = rampa(t, z - 1.1, z - 0.2); });
};

/** El estadio durante el Mundial de 1986, y su placa. */
export const azteca86 = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, a = dice("s5", "evoca") - 0.15, z = dice("s5", "mientras"); const f = await panel("azt86", 2.6, 1.72, { enc: [0.55, 0.52, 1.2], rel: 0.5 }), p = await panel("placa", 1.32, 1.05, { enc: [0.52, 0.5, 1.35], rel: 0.12 }), q = await panel("cer86", 1.22, 1.16, { enc: [0.5, 0.5, 1.05], rel: 0.25 }); f.position.set(0, 0.98, 0); p.position.set(-0.62, -0.62, 0.3); q.position.set(0.68, -0.68, 0.1); p.rotation.y = 0.12; q.rotation.y = -0.12;
  scene.add(await telon("azt86", { brillo: 0.3 }), entra(f, a - 0.15, { de: [0, 1.2, -1.6] }), entra(p, a + 0.05, { de: [-2, 0, 0], giro: [0, 1, 0], dur: 0.55 }), entra(q, a + 0.2, { de: [2, 0, 0], giro: [0, -1, 0], dur: 0.55 })); estudio(scene, { clave: 46, contra: 50, rell: 0.9, sem: 52, sombra: false });
  return rueda(v, [{ t: a - 0.3, p: [0.6, 0.6, 6.6], m: [0, 0.18, 0] }, { t: z + 0.4, p: [-0.4, 0.25, 5.6], m: [0, 0.16, 0] }], { lejos: 1.16, dof: 0.05, bloom: 0.4, expo: 1.08 });
};

/** Vista aérea del Estadio Olímpico Universitario: la cámara desciende hacia el mural. */
export const cuAire = async (c: Contexto) => {
  const v = base(c, 40), { scene } = v, a = dice("s5", "mientras") - 0.15, z = dice("s5", "de") ; const f = await foto("cu", { ancho: 8.6, rel: 1.3, difum: 0.10 }), g = await foto("cu11", { ancho: 6.0, rel: 0.6 }), m = dice("s5", "conserva") - 0.2; f.position.set(0, 0.1, 0); g.position.set(0, 0.15, -1.6); scene.add(f, g, await telon("cu", { brillo: 0.35, z: -7, ancho: 34 }), polvo(300, [5, 5, 3], [0, 0, 1.6], 0xfff0d0, 0.010, 0.5, 53));
  return rueda(v, [{ t: a - 0.3, p: [0.7, 1.7, 12.4], m: [0.05, 0.35, 0] }, { t: a + 0.9, p: [0.5, 1.2, 9.4], m: [0.05, 0.25, 0] }, { t: m, p: [0.1, 0.4, 4.4], m: [0, -0.05, 0] }, { t: z + 0.4, p: [0, 0.2, 2.3], m: [0, 0.1, -1.6] }], { dof: 0.06, bloom: 0.35, expo: 1.05 }, (t) => { const k = rampa(t, m - 0.05, m + 0.4); f.userData.u.op.value = 1 - k; f.visible = k < 0.99; });
};

/** Mural de Diego Rivera: recorrido lateral y dos acercamientos señalados. */
export const mural = async (c: Contexto) => {
  const v = base(c, 36), { scene } = v, a = dice("s5", "de") - 0.2, z = dice("s5", "la", 2); const f = await foto("rivera7", { ancho: 9.0, rel: 0.8 }); f.position.set(0.95, -1.62, 0); f.userData.u.brillo.value = 1.08; scene.add(f, polvo(260, [5, 5, 3], [0, 0, 1.4], 0xfff0d0, 0.010, 0.5, 54)); return rueda(v, [{ t: a - 0.3, p: [-1.4, 0.4, 4.6], m: [-0.75, 0.05, 0] }, { t: z + 0.4, p: [0.7, 0.2, 4.9], m: [0.35, 0.0, 0] }], { lejos: 1.2, dof: 0.08, bloom: 0.35, expo: 1.08 });
};
export const serpiente = async (c: Contexto) => {
  const v = base(c, 36), { scene } = v, a = dice("s5", "la", 2) - 0.15, z = dice("s5", "y"); const f = await foto("rivera8", { ancho: 7.6, rel: 0.8 }), W = 7.6, h = f.userData.h as number, P = (u: number, w: number, zz = 0.35) => V((u - 0.5) * W, (0.5 - w) * h, zz); f.userData.u.brillo.value = 1.1; const C = P(0.70, 0.53); f.position.set(0, 0, 0); scene.add(f, polvo(260, [5, 5, 3], [C.x, C.y, 1.4], 0xffd9a0, 0.011, 0.6, 55));
  return rueda(v, [{ t: a - 0.3, p: [C.x - 0.9, C.y + 0.3, 6.8], m: [C.x - 0.15, C.y - 0.05, 0] }, { t: z + 0.4, p: [C.x + 0.75, C.y + 0.1, 5.7], m: [C.x + 0.62, C.y + 0.0, 0] }], { lejos: 1.15, dof: 0.08, bloom: 0.35, expo: 1.08 });
};
export const maiz = async (c: Contexto) => {
  const v = base(c, 36), { scene } = v, a = dice("s5", "y") - 0.15, z = esc("s5").fin; const W = 9.4, f = await foto("rivera7", { ancho: W, rel: 0.8 }), h = f.userData.h as number, C = V((0.655 - 0.5) * W, (0.5 - 0.80) * h, 0); f.userData.u.brillo.value = 1.12; scene.add(f, polvo(320, [5, 5, 3], [C.x, C.y, 1.4], 0xffd9a0, 0.011, 0.6, 56)); void aro;
  return rueda(v, [{ t: a - 0.3, p: [C.x + 0.6, C.y + 0.6, 3.6], m: [C.x, C.y + 0.10, 0] }, { t: z + 0.4, p: [C.x - 1.0, C.y + 0.5, 5.4], m: [C.x - 0.65, C.y + 0.60, 0] }], { lejos: 1.1, dof: 0.08, bloom: 0.35, expo: 1.08 });
};
