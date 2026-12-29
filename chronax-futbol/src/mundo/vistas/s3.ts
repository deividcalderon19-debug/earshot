// Escena 3. Uniformes de la Selección: 1998, Qatar 2022 y 2026, junto a la Piedra del Sol y Quetzalcóatl.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { foto } from "../foto";
import { camiseta, enCamiseta } from "../futbol";
import type { Contexto } from "../planos";
import { pieza } from "../recursos";
import { V, foco, haz, piso, polvo } from "../util";
import { aro, base, entra, estudio, panel, rueda, telon, trazo } from "./ayuda";

/** La prenda original, fotografiada en el Museo Franz Mayer. */
export const foto98 = async (c: Contexto) => {
  const v = base(c, 36), { scene } = v, a = esc("s3").ini, z = dice("s3", "es"); const f = await foto("j98", { ancho: 3.3, rel: 0.7 }); f.userData.u.brillo.value = 1.15; scene.add(f, polvo(400, [4, 5, 3], [0, 0, 1.4], 0xffe2b0, 0.012, 0.7, 31));
  return rueda(v, [{ t: a - 0.4, p: [-0.9, 0.3, 5.6], m: [0.05, 0.0, 0] }, { t: z + 0.4, p: [0.5, 0.15, 3.9], m: [0.10, 0.18, 0] }], { dof: 0.12, bloom: 0.5, expo: 1.1 });
};

/** Modelo tridimensional con la fotografía proyectada. */
export const jersey98 = async (c: Contexto) => {
  const v = base(c, 34, 0.4), { scene } = v, a = dice("s3", "es") - 0.2, z = dice("s3", "inspirado"); const j = await camiseta({ tex: "tex/j98.jpg", color: 0x1f6b47, alto: 2.5, brillo: 1.05 }), g = new THREE.Group(); j.position.y = -1.25; g.add(j); g.position.y = 0.18; scene.add(g);
  const pi = piso(9, 0x16201c, 0.35); pi.position.y = -1.22; scene.add(pi, haz([0, 4.6, 0.6], [0, -1, 0], 0.2, 1.4, 0xfff0d0, 0.10)); estudio(scene, { clave: 60, contra: 80, rell: 0.4, sem: 32, tono: 0x12936a }); const e = aro(0.30); e.m.position.copy(enCamiseta(586, 270, 0.27).multiplyScalar(2.5)); e.m.position.y -= 1.25; g.add(e.m); const ro = { pos: V(0, 0, 0), txt: "Francia 1998", sub: "Escudo y leyenda bordados", alfa: 0, lado: "der" as const, dy: -120, tam: 1.05 }; v.rotulos.push(ro); void ro;
  return rueda(v, [{ t: a - 0.3, p: [-1.6, 0.6, 6.6], m: [0, -0.02, 0] }, { t: (a + z) / 2, p: [0.3, 0.35, 5.9], m: [0, 0.0, 0] }, { t: z + 0.4, p: [1.0, 0.2, 6.1], m: [0, 0.0, 0] }], { lejos: 1.1, dof: 0.14, bloom: 0.45, expo: 1.1 }, (t) => { g.rotation.y = mezcla(-0.75, 0.55, rampa(t, a - 0.3, z + 0.4)); j.userData.barre.value = mezcla(-0.4, 1.6, (t - a) / 1.6); e.pon(0); });
};

/** Mismo encuadre para la piedra y la prenda: una línea vertical pasa de una a la otra. */
export const comparacion = async (c: Contexto) => {
  const v = base(c, 36, 0.4), { scene } = v, a = dice("s3", "inspirado") - 0.2, z = dice("s3", "los", 2), A = 2.6, W = 5.9; const j = await camiseta({ tex: "tex/j98.jpg", color: 0x1f6b47, alto: A, brillo: 1.15 }); const cara = enCamiseta(455, 372).multiplyScalar(A); j.position.set(-cara.x, -cara.y, -0.55); scene.add(j);
  const p = await foto("piedra", { ancho: W, rel: 0.75 }), h = p.userData.h as number; p.position.set(-(0.556 - 0.5) * W, -(0.562 - 0.5) * h, -0.45); p.userData.u.brillo.value = 1.25; scene.add(p); const li = new THREE.Mesh(new THREE.PlaneGeometry(0.014, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffd27a).multiplyScalar(3), transparent: true, depthTest: false })); li.renderOrder = 8; scene.add(li);
  const R: [string, string, number, number, number, string, number][] = [["Rostro central", "", 0, -0.02, 0.62, "Piedra", 0], ["4 Viento", "", -0.60, 0.545, 0.33, "Piedra", 0.35], ["4 Jaguar", "", 0.59, 0.545, 0.33, "del", 0.6]]; const T0 = dice("s3", "Piedra") - 0.1; const as = R.map(([txt, sub, x, y, r, , d]) => { const q = aro(r, 0xf0c25a, 0.010); q.m.position.set(x, y, 0.05); scene.add(q.m); const ro = { pos: V(x, y + (r > 0.5 ? -r - 0.06 : r + 0.09), 0.05), txt, sub, alfa: 0, lado: "centro" as const, tam: 1.12 }; v.rotulos.push(ro); return { q, ro, d }; });
  scene.add(foco(0xffdcae, 48, [2.4, 3, 5], [0, 0, 0], 0.7), new THREE.HemisphereLight(0x9aa8b2, 0x3a2a1a, 1.0), polvo(420, [4, 5, 3], [0, 0, 1], 0xffc070, 0.012, 0.7, 33));
  return rueda(v, [{ t: a - 0.3, p: [0.5, 0.05, 6.4], m: [0, -0.34, 0] }, { t: z + 0.4, p: [-0.35, -0.15, 5.1], m: [0, -0.36, 0] }], { lejos: 1.18, dof: 0.03, bloom: 0.5, expo: 1.08 }, (t) => { const k = rampa(t, a + 0.1, a + 1.15), k2 = rampa(t, z - 0.95, z + 0.0); const x = mezcla(-1.6, 1.6, k) - 1.6 * k2; p.userData.u.corte.value.set(x, 1); j.userData.corte.value.set(x, -1); li.position.set(x, 0, 0.3); (li.material as THREE.MeshBasicMaterial).opacity = Math.max(Math.min(1, 8 * k * (1 - k)), rampa(t, z - 0.95, z - 0.7)); as.forEach(({ q, ro, d }) => { const u = rampa(t, T0 + d, T0 + d + 0.35); q.pon(u); ro.alfa = u; }); });
};

/** Partido Argentina-México y prenda de 2022, en fotografías. */
export const qatar = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, a = dice("s3", "los", 2) - 0.2, z = dice("s3", "entre"), m = dice("s3", "retomaron") - 0.1; const g = await panel("q22j", 2.1, 2.75, { enc: [0.60, 0.50, 1.22], rel: 0.45 }), p1 = await panel("q22b", 1.32, 0.92, { enc: [0.6, 0.5, 1.02], rel: 0.18 }), p2 = await panel("q22c", 1.32, 0.92, { enc: [0.45, 0.5, 1.02], rel: 0.18 }), d = await panel("q22d", 2.5, 2.3, { enc: [0.565, 0.475, 1.35], rel: 0.3 });
  g.position.set(0.12, 0.42, -0.35); p1.position.set(-0.60, 1.30, 0.35); p2.position.set(0.62, -0.62, 0.45); p1.rotation.y = 0.12; p2.rotation.y = -0.12; d.position.set(0, 0.25, 0.9); scene.add(entra(g, a - 0.15), entra(p1, a + 0.25, { de: [-1.8, 0.4, 0], giro: [0, 1, 0] }), entra(p2, a + 0.5, { de: [1.8, -0.3, 0], giro: [0, -1, 0] }), entra(d, m, { de: [0, -3.2, 0.2], giro: [0.7, 0, 0], dur: 0.75 }), await telon("q22d", { brillo: 0.3 })); estudio(scene, { clave: 46, contra: 60, rell: 0.9, sem: 34, sombra: false, tono: 0x12936a });
  return rueda(v, [{ t: a - 0.3, p: [0.7, 0.6, 6.4], m: [0, 0.30, 0] }, { t: m, p: [0, 0.35, 5.9], m: [0, 0.25, 0] }, { t: z + 0.4, p: [-0.5, 0.2, 5.2], m: [0, 0.18, 0.6] }], { lejos: 1.28, dof: 0.05, bloom: 0.4, expo: 1.05 });
};

/** Relieve de Tula escaneado: luz rasante y paso lateral de cámara. */
export const quetzalcoatl = async (c: Contexto) => {
  const v = base(c, 34, 0.25), { scene } = v, a = dice("s3", "entre") - 0.2, z = dice("s3", "Para"); const r = await pieza("reltula", { ancho: 5.6, rugosidad: 0.95 }); r.position.set(0.15, -0.95, 0); scene.add(r);
  const pi = piso(8, 0x241c18, 0.6); pi.position.y = -1.0; const l = foco(0xffc78a, 60, [-3.2, 1.6, 1.4], [0.2, 0.1, 0], 0.8, true); scene.add(pi, l, foco(0x2fae7c, 40, [4, 1.5, 2.2], [0.5, 0, 0], 0.7), new THREE.HemisphereLight(0x7a8c98, 0x2a1a0e, 0.55), polvo(520, [5, 4, 3], [0, 0.2, 1.2], 0xffd9a0, 0.013, 0.8, 35), haz([-2.6, 3.4, 1.8], [0.1, -0.6, 0.3], 0.1, 0.9, 0xffc78a, 0.12));
  return rueda(v, [{ t: a - 0.3, p: [-1.5, 0.75, 4.6], m: [-0.35, 0.02, 0] }, { t: z + 0.4, p: [1.1, 0.25, 3.7], m: [0.22, -0.02, 0] }], { lejos: 1.35, dof: 0.16, bloom: 0.5, expo: 1.15 }, (t) => { l.userData.luz.position.x = mezcla(-3.6, -1.8, rampa(t, a, z)); });
};

/** Aficionados con la camiseta de 2026, tras el partido México-Ecuador. */
export const calle26 = async (c: Contexto) => {
  const v = base(c, 36), { scene } = v, a = dice("s3", "Para") - 0.2, z = dice("s3", "la", 4); const f = await foto("j26", { ancho: 6.6, rel: 1.1 }); f.userData.u.brillo.value = 1.05; f.position.x = 1.15; scene.add(f, polvo(260, [4, 5, 3], [0, 0, 1.4], 0xffe2b0, 0.010, 0.5, 36)); return rueda(v, [{ t: a - 0.3, p: [0.8, 0.5, 6.6], m: [0.25, 0.35, 0] }, { t: z + 0.4, p: [-0.12, 0.05, 3.9], m: [0.02, -0.02, 0] }], { dof: 0.12, bloom: 0.35, expo: 1.05 });
};

/** Dorso de la camiseta de 2026 frente a la Piedra del Sol. */
export const sol26 = async (c: Contexto) => {
  const v = base(c, 34, 0.4), { scene } = v, a = dice("s3", "la", 4) - 0.2, z = esc("s3").fin, p = await pieza("piedrasol", { alto: 4.3, rugosidad: 0.95 }); const gp = new THREE.Group(); p.position.y = -2.15; gp.add(p); gp.position.set(0, 0.35, -2.0); scene.add(gp); const j = await camiseta({ tex: "tex/j26.jpg", lado: -1, color: 0x0b5a44, alto: 2.45, brillo: 1.3 }), g = new THREE.Group(); j.position.y = -1.22; g.add(j); g.position.y = 0.14; scene.add(g);
  const cen = enCamiseta(455, 466, 0.22, -1).multiplyScalar(2.45); cen.y -= 1.22; const as = [0.30, 0.66].map((r, i) => { const q = aro(r, 0xf0c25a, 0.008); q.m.position.copy(cen); q.m.position.z -= 0.06; g.add(q.m); return { q, t: dice("s3", i ? "destacado" : "volvió") - 0.1 }; }); const L = trazo(V(0, 0, 0), V(0, 1, 0)); void L;
  estudio(scene, { clave: 62, contra: 70, rell: 0.45, sem: 37, tono: 0x12936a }); scene.add(foco(0xffc27a, 60, [-3.2, 2.4, 0.4], [0, 0.4, -2], 0.8)); const h = dice("s3", "identidad");
  return rueda(v, [{ t: a - 0.3, p: [1.9, 0.9, 6.0], m: [0, 0.05, -0.4] }, { t: h, p: [-0.4, 0.3, 6.0], m: [0, 0.02, -0.2] }, { t: z + 0.4, p: [-1.0, 0.15, 6.6], m: [0, 0.0, -0.2] }], { lejos: 1.12, dof: 0.20, bloom: 0.45, expo: 1.1 }, (t) => { g.rotation.y = Math.PI + mezcla(-0.65, 0.35, rampa(t, a - 0.2, z + 0.4)); gp.rotation.y = mezcla(0.5, -0.25, rampa(t, a - 0.2, z + 0.4)); j.userData.barre.value = mezcla(-0.4, 1.6, (t - a - 0.2) / 1.6); as.forEach(({ q, t: u }) => q.pon(rampa(t, u, u + 0.4) * (1 - 0.65 * rampa(t, u + 1.2, u + 1.9)))); });
};
