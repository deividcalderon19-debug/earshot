// Escena 6. Balones: pelota mexica, Azteca de 1986 y Loxus.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { foto } from "../foto";
import { balon, FRENTE_AZTECA, franjaGreca, marcador } from "../futbol";
import type { Contexto } from "../planos";
import { V, foco, haz, piso, polvo } from "../util";
import { base, entra, estudio, panel, rueda, telon } from "./ayuda";

/** Pelota mexica del Museo Nacional de Antropología; detrás, tres balones en órbita. */
export const pelotas = async (c: Contexto) => {
  const v = base(c, 36, 0.5), { scene } = v, a = esc("s6").ini, z = dice("s6", "El"), m = dice("s6", "referencias") - 0.1; const p = await panel("hule", 2.35, 1.62, { enc: [0.47, 0.5, 1.25], rel: 0.5 }); p.position.set(0, 0.92, -0.2); scene.add(entra(p, m - 0.1, { de: [0, 1.6, -1.4] })); const bs = await Promise.all((["clasico", "azteca", "loxus"] as const).map((k) => balon(k, 0.40))); bs.forEach((b, i) => { scene.add(b); b.userData.auto = (t: number) => { const th = (t - a) * 1.5 + (i * Math.PI * 2) / 3, q = rampa(t, m - 0.2, m + 0.5); b.position.set(Math.sin(th) * 0.60, mezcla(0.32, -0.58, q) + 0.08 * Math.sin(t * 2.2 + i * 2), Math.cos(th) * 0.75); b.rotation.set(t * 1.9 + i, t * 1.2, 0); }; });
  estudio(scene, { clave: 62, contra: 80, rell: 0.6, sem: 61, tono: 0x12936a }); const pi = piso(9, 0x16201c, 0.3); pi.position.y = -1.25; scene.add(pi); return rueda(v, [{ t: a - 0.3, p: [1.2, 1.0, 5.4], m: [0, 0.2, 0] }, { t: z + 0.4, p: [-0.6, 0.35, 5.9], m: [0, 0.16, 0] }], { lejos: 1.18, dof: 0.10, bloom: 0.45, expo: 1.1 });
};

/** Balón Azteca con la textura de una fotografía real; detrás, el Mundial de 1986. */
export const azteca = async (c: Contexto) => {
  const v = base(c, 34, 0.55), { scene } = v, a = dice("s6", "El") - 0.15, z = dice("s6", "presentó"); const b = await balon("azteca", 0.98, 1.25), g = new THREE.Group(); b.quaternion.copy(FRENTE_AZTECA); g.add(b); g.position.set(0, 0.18, 0.4); scene.add(g); const t1 = await telon("azt86", { z: -3.2, ancho: 9, brillo: 0.55, y: 0.5 }), h = await panel("hugo86", 1.0, 1.35, { enc: [0.5, 0.62, 1.1], rel: 0.15 }), q = await panel("azt_ball4", 1.35, 1.1, { enc: [0.5, 0.5, 1.5], rel: 0.3 }); h.position.set(-0.72, 1.52, -1.1); h.rotation.y = 0.2; q.position.set(0.70, 1.50, -1.0); q.rotation.y = -0.2; scene.add(t1, entra(h, dice("s6", "Mundial") - 0.3, { de: [-1.6, 0.4, 0], giro: [0, 1, 0] }), entra(q, dice("s6", "Mundial"), { de: [1.6, 0.4, 0], giro: [0, -1, 0] }));
  estudio(scene, { clave: 62, contra: 90, rell: 0.55, sem: 62, tono: 0xd8262c }); const pi = piso(9, 0x201614, 0.3); pi.position.y = -0.95; scene.add(pi); return rueda(v, [{ t: a - 0.3, p: [1.2, 0.2, 4.6], m: [0, 0.22, 0] }, { t: z + 0.4, p: [-0.5, 0.45, 5.9], m: [0, 0.28, 0] }], { lejos: 1.36, dof: 0.12, bloom: 0.45, expo: 1.08 }, (t) => { g.rotation.y = mezcla(-3.6, 0.15, rampa(t, a - 0.3, a + 2.6)) + 0.12 * Math.max(0, t - a - 2.6); g.rotation.x = mezcla(0.5, 0, rampa(t, a, a + 2.2)); });
};

/** Acercamiento a los triángulos con grecas del balón y a un muro de Mitla. */
export const greca = async (c: Contexto) => {
  const v = base(c, 32, 0.5), { scene } = v, a = dice("s6", "presentó") - 0.15, z = dice("s6", "mientras"); const b = await balon("azteca", 1.7, 1.25), g = new THREE.Group(); b.quaternion.copy(FRENTE_AZTECA); g.add(b); g.position.set(0, -0.62, -1.0); g.rotation.x = -0.50; scene.add(g); const p = await panel("mitlag", 2.5, 1.02, { enc: [0.5, 0.52, 1.25], rel: 0.5 }); p.position.set(0, 1.18, 0.55); p.rotation.x = 0.06; scene.add(entra(p, dice("s6", "inspiración") - 0.45, { de: [0, 1.4, 0.4], giro: [0.8, 0, 0], dur: 0.6 }));
  estudio(scene, { clave: 58, contra: 60, rell: 0.7, sem: 63 }); void franjaGreca; return rueda(v, [{ t: a - 0.3, p: [0.7, 0.2, 5.0], m: [0, 0.05, 0] }, { t: z + 0.4, p: [-0.5, 0.35, 5.9], m: [0, 0.30, 0] }], { lejos: 1.05, dof: 0.08, bloom: 0.4, expo: 1.08 }, (t) => { g.rotation.y = mezcla(-0.35, 0.3, (t - a) / (z - a)); });
};

/** Balón Loxus: recreación esquemática a partir de descripciones publicadas. */
export const loxus = async (c: Contexto) => {
  const v = base(c, 34, 0.55), { scene } = v, a = dice("s6", "mientras") - 0.15, z = dice("s6", "imágenes"); const b = await balon("loxus", 0.98, 1.1), g = new THREE.Group(); g.add(b); g.position.set(0, 0.15, 0.3); scene.add(g); estudio(scene, { clave: 66, contra: 100, rell: 0.5, sem: 64, tono: 0x2a6ad0 }); const pi = piso(9, 0x121820, 0.25); pi.position.y = -0.98; scene.add(pi, haz([0, 4.4, 0.4], [0, -1, 0.2], 0.2, 1.3, 0xbfe0ff, 0.12));
  return rueda(v, [{ t: a - 0.3, p: [-1.2, 0.3, 4.5], m: [0, 0.12, 0] }, { t: z + 0.4, p: [0.7, 0.4, 5.6], m: [0, 0.08, 0] }], { lejos: 1.32, dof: 0.12, bloom: 0.5, expo: 1.08 }, (t) => { g.rotation.y = 2.4 - 2.2 * rampa(t, a - 0.2, z + 0.6) + 0.3 * (t - a); g.rotation.x = 0.35; });
};

/** El balón cruza un marcador de piedra; a un lado, el marcador en su muro. */
export const aros = async (c: Contexto) => {
  const v = base(c, 36, 0.5), { scene } = v, a = dice("s6", "imágenes") - 0.15, z = esc("s6").fin, k = dice("s6", "juego") - 0.1; const m = await marcador(1.05), g = new THREE.Group(); g.add(m); g.position.set(0, 0.22, 0); scene.add(g); const b = await balon("loxus", 0.36, 1.1); scene.add(b); const f = await foto("anillo2", { ancho: 9, rel: 0.6, difum: 0.15 }); f.position.set(0.0, 0.6, -4.0); f.userData.u.brillo.value = 0.7; scene.add(f);
  estudio(scene, { clave: 70, contra: 70, rell: 0.6, sem: 65, tono: 0xb4532f }); scene.add(foco(0xffc27a, 40, [-3, 0.6, 2.2], [0, 0.2, 0], 0.7), polvo(500, [4, 4, 4], [0, 0.2, 1], 0xffc070, 0.014, 0.8, 66)); void V;
  return rueda(v, [{ t: a - 0.3, p: [-1.7, 0.5, 4.9], m: [0, 0.16, 0] }, { t: k, p: [0.3, 0.3, 5.3], m: [0, 0.14, 0] }, { t: z + 0.4, p: [1.9, 0.45, 5.0], m: [0, 0.16, 0] }], { lejos: 1.18, dof: 0.10, bloom: 0.5, expo: 1.1 }, (t) => { g.rotation.y = 0.12 * Math.sin(t * 0.9); const u = (t - k) / 1.25; b.position.set(0, 0.22 + 0.10 * Math.sin(u * 2.4), mezcla(-3.4, 3.6, u)); b.visible = u > -0.05 && u < 1.05; b.rotation.set(t * 5, t * 1.4, 0); });
};
