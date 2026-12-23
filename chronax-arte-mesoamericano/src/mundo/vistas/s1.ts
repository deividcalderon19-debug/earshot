// Escena 1. Cuatro obras en un mismo espacio oscuro; la cámara pasa de una a otra sin cortes.
import * as THREE from "three";
import { dice, pulso, rampa, mezcla } from "../../lib/tiempo";
import { pieza } from "../recursos";
import { COL, cadaCuadro, camino, foco, halo, haz, nuevaVista, piso, polvo } from "../util";
import type { Contexto } from "../planos";

export const obertura = async (_: Contexto) => {
  const v = nuevaVista(32); const { scene } = v;
  const [olm, est, inc, coa] = await Promise.all([
    pieza("olmec_carrollths", { alto: 1.55, hundir: 0.02 }), pieza("tikal31", { alto: 3.05, hundir: 0.03 }),
    pieza("incensario_vk", { alto: 0.92 }), pieza("coatlicue", { alto: 2.95, hundir: 0.01 }),
  ]);
  olm.position.set(-0.92, 0, 1.15); olm.rotation.y = 0.12; est.position.set(-0.95, 0, -1.0); est.rotation.y = 0.18; coa.position.set(0.92, 0, -0.85); coa.rotation.y = -0.14;
  inc.position.set(0.95, 0.62, 1.2); inc.rotation.y = -0.1;
  const basa = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.6, 0.55), new THREE.MeshStandardMaterial({ color: 0x1c2224, roughness: 0.5, metalness: 0.1 })); basa.position.set(0.95, 0.3, 1.15); basa.castShadow = basa.receiveShadow = true;
  const nucleo = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28).scale(0.56, 0.74, 0.42).translate(0, 0.76, -0.2), new THREE.MeshStandardMaterial({ color: 0x5a3d2c, roughness: 1 })); olm.add(nucleo);   // el escaneo solo cubre el frente
  scene.add(olm, est, inc, coa, basa, piso(15));
  scene.fog = new THREE.FogExp2(new THREE.Color(COL.fondo).getHex(), 0.02);
  const clave = foco(0xffcf9a, 17, [4.6, 4.6, 3.6], [0, 1, 0], 0.62, true), contra = foco(0x7fe0c8, 26, [-4.6, 3.8, -3.6], [0, 1.4, 0], 0.7), rasante = foco(0xff9f55, 4, [-3.8, 0.7, 2.2], [-0.5, 1.0, 0], 0.8);
  scene.add(clave, contra, rasante, new THREE.HemisphereLight(0x8fb8b0, 0x24150c, 0.16));
  const h = halo(0x2a5a50, 6, [0, 2.6, -6], 0.22), h2 = halo(0x7a3f1c, 4, [1.6, 0.8, -5], 0.16); scene.add(h, h2);
  const rayo = haz([1.7, 6.8, 0.4], [0.1, 0, 0.3], 0.18, 2.0, 0xffcf92, 0.08); scene.add(rayo, polvo(520, [8, 5, 9], [0, 2.2, 1], 0xf2d3a0, 0.011, 0.55));
  const a = dice("s1", "sobre"), b = dice("s1", "historiadora"), c = dice("s1", "imágenes"), d = dice("s1", "valores");
  const cam = camino([
    { t: 0, p: [-1.95, 0.66, 5.3], m: [-0.92, 0.8, 1.2], fov: 35 }, { t: a + 0.5, p: [0.1, 0.95, 6.2], m: [-0.9, 0.82, 1.2], fov: 36 },
    { t: b + 0.2, p: [-0.2, 2.5, 3.1], m: [-0.95, 1.95, -1], fov: 40 }, { t: c + 0.25, p: [0.35, 1.25, 4.2], m: [0.95, 1.02, 1.25], fov: 33 },
    { t: d - 0.2, p: [1.9, 2.0, 3.6], m: [0.92, 1.72, -0.8], fov: 38 }, { t: 12.9, p: [0.1, 1.9, 8.8], m: [0, 1.4, 0], fov: 40 },
  ]);
  v.actualiza = (t) => {
    v.foco = cam(v.camera, t); cadaCuadro(v, t); v.dof = mezcla(1.6, 0.5, rampa(t, d, 12)); v.expo = 1.15 * rampa(t, -0.6, 0.35); v.sube = mezcla(-0.035, 0.05, rampa(t, 3.6, 5.6));
    const l = clave.userData.luz; l.position.x = 4.6 - 2.2 * Math.sin(t * 0.3) ** 2; l.intensity = 16 + 4 * pulso(t, 0, 12.8, 2);
    rasante.userData.luz.position.y = 0.5 + 1.8 * Math.sin(t * 0.45) ** 2;
  };
  return v;
};
