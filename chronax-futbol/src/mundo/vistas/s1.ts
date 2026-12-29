// Escena 1. Estadio de noche, selecciones históricas, afición y la Piedra del Sol que se vuelve camiseta.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { foto } from "../foto";
import { camiseta, disuelve } from "../futbol";
import type { Contexto } from "../planos";
import { pieza } from "../recursos";
import { V, foco, halo, haz, polvo } from "../util";
import { base, entra, estudio, panel, rueda, telon } from "./ayuda";

/** El Estadio Azteca iluminado, en una fotografía aérea de 2026. */
export const estadioNoche = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, z = dice("s1", "Desde"); const f = await foto("aztnoche", { ancho: 7.2, rel: 1.1, difum: 0.16 }); f.userData.u.brillo.value = 0.92; f.position.set(-0.15, -0.35, 0); scene.add(f, await telon("aztnoche2", { ancho: 17, z: -5, y: 0.6, brillo: 0.30 }));
  scene.add(haz([-1.3, 3.8, 0.6], [-0.4, -0.5, 0.5], 0.06, 0.8, 0xcfe6ff, 0.09), haz([1.4, 3.9, 0.6], [0.4, -0.5, 0.5], 0.06, 0.8, 0xffe2b0, 0.09), polvo(700, [6, 7, 4], [0, 0.2, 1.4], 0xffd48a, 0.012, 0.8, 11), halo(0x12936a, 3, [0, -0.2, 0.3], 0.18));
  return rueda(v, [{ t: -0.4, p: [0.9, 1.7, 7.6], m: [0.05, 0.10, 0], fov: 40 }, { t: 1.8, p: [0.25, 0.75, 5.9], m: [0, 0.12, 0], fov: 38 }, { t: z + 0.5, p: [-0.35, 0.1, 3.6], m: [-0.12, -0.05, 0], fov: 38 }], { dof: 0.10, bloom: 0.5, expo: 1.12 });
};

/** Tres épocas de la selección: la cámara avanza entre fotografías de archivo. */
export const historicas = async (c: Contexto) => {
  const v = base(c, 40), { scene } = v, a = dice("s1", "Desde") - 0.2, z = dice("s1", "hasta"); const D: [string, number, number, number, number, number, number, string, [number, number, number]][] = [["mex1930", 2.02, 1.34, 0, 1.02, 0.0, 0.05, "Selección de México, 1930", [0.5, 0.5, 1.03]], ["mex1970", 0.98, 1.40, -0.53, -0.52, 0.12, 0.12, "Mundial de 1970", [0.55, 0.62, 1.15]], ["hugo86", 0.98, 1.40, 0.53, -0.52, 0.12, -0.12, "Hugo Sánchez, 1986", [0.5, 0.62, 1.02]]];
  for (const [i, [k, w, h, x, y, zz, r, txt, enc]] of D.entries()) { const p = await panel(k, w, h, { enc, plana: k === "mex1930", rel: 0.2 }), t0 = a - 0.2 + i * 0.26; p.position.set(x, y, zz); p.rotation.y = r; scene.add(entra(p, t0, { de: i ? [x * 3.2, -0.5, 0.8] : [0, 1.3, -1.4], giro: [i ? 0 : 0.9, i ? -x * 2.4 : 0, 0], dur: 0.6 })); const ro = { pos: V(x - w / 2 + 0.07, y - h / 2 + 0.10, zz + 0.12), txt, alfa: 0, lado: "der" as const, dx: -20, tam: 1.0 }; v.rotulos.push(ro); const q = p.userData.auto as (t: number) => void; p.userData.auto = (t: number) => { q(t); ro.alfa = rampa(t, t0 + 0.35, t0 + 0.6); }; }
  estudio(scene, { clave: 60, contra: 70, rell: 0.8, sem: 12, sombra: false }); return rueda(v, [{ t: a - 0.3, p: [0.9, 0.7, 6.4], m: [0, 0.52, 0] }, { t: z + 0.4, p: [-0.45, 0.45, 5.6], m: [0, 0.42, 0] }], { dof: 0.05, bloom: 0.45, expo: 1.08 });
};

/** Banderas y afición en el Ángel de la Independencia y en la tribuna. */
export const celebran = async (c: Contexto) => {
  const v = base(c, 40), { scene } = v, a = dice("s1", "hasta") - 0.2, z = dice("s1", "el", 2); const f = await foto("bandera", { ancho: 3.5, rel: 0.9 }), t = await foto("tribuna", { alto: 6.2, rel: 0.5 }), m = (a + z) / 2 + 0.1; f.position.set(0, 0.2, 0); t.position.set(0, 0.1, -3.4); t.userData.u.brillo.value = 1.1; scene.add(t, f);
  scene.add(polvo(600, [5, 6, 4], [0, 0.4, 1.2], 0xff7a5a, 0.015, 0.7, 13)); return rueda(v, [{ t: a - 0.3, p: [0.45, 0.35, 5.2], m: [0.1, 0.5, 0] }, { t: m, p: [-0.05, 0.45, 3.5], m: [-0.05, 0.42, 0] }, { t: z + 0.4, p: [-0.15, 0.15, 1.2], m: [0, 0.1, -3.4] }], { dof: 0.16, bloom: 0.5, expo: 1.05 }, (q) => { f.userData.u.op.value = 1 - rampa(q, m - 0.15, m + 0.4); f.visible = f.userData.u.op.value > 0.01; });
};

/** La Piedra del Sol gira, se deshace en granos y deja ver la camiseta de 1998, que llevó su relieve. */
export const solCamiseta = async (c: Contexto) => {
  const v = base(c, 34, 0.35), { scene } = v, a = dice("s1", "el", 2) - 0.2, m = dice("s1", "lugares") - 0.1, z = esc("s1").fin; const p = await pieza("piedrasol", { alto: 2.7, rugosidad: 0.95 }); p.position.y = -1.35; const g = new THREE.Group(); g.add(p); scene.add(g); const kd = { value: 0 }; disuelve(p, kd, 2.6);
  const j = await camiseta({ tex: "tex/j98.jpg", color: 0x1f6b47, alto: 2.6, brillo: 1.0 }); j.position.y = -1.30; const gj = new THREE.Group(); gj.add(j); scene.add(gj); const l = estudio(scene, { clave: 62, contra: 60, rell: 0.42, sem: 14, tono: 0x12936a, pos: [3.6, 3.2, 3.6] }); const ras = foco(0xffc27a, 0, [-3.4, 0.6, 1.3], [0, 0, 0], 0.7), gr = polvo(900, [3.4, 3.6, 2.4], [0, 0, 0.8], 0xffb050, 0.020, 0, 15); scene.add(ras, gr);
  return rueda(v, [{ t: a - 0.3, p: [-1.8, 0.5, 5.0], m: [0, -0.05, 0] }, { t: m, p: [0.2, 0.15, 6.6], m: [0, -0.22, 0] }, { t: z + 0.4, p: [0.5, 0.05, 6.9], m: [0, -0.25, 0] }], { lejos: 1.12, dof: 0.16, bloom: 0.45, expo: 1.08, sube: 0.01 }, (t) => {
    const k = rampa(t, m, m + 1.0); g.rotation.y = mezcla(-1.15, 0, rampa(t, a - 0.2, m)) + 0.0; kd.value = k; g.visible = k < 0.995; g.position.z = -0.1 * k; gj.visible = t > m; gj.position.z = -1.1 + 1.1 * rampa(t, m, m + 1.1); gj.rotation.y = mezcla(-0.55, 0.42, rampa(t, m + 0.2, z + 0.6)); j.userData.barre.value = mezcla(-0.3, 1.5, (t - m - 0.5) / 1.1); ras.userData.luz.intensity = 34 * rampa(t, a + 0.1, a + 1.1) * (1 - 0.7 * k); gr.userData.op.value = 1.6 * Math.sin(Math.PI * Math.min(1, Math.max(0, (t - m) / 1.5))); void l; });
};
