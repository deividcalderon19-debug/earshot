// Escena 2. Los juegos de pelota mesoamericanos: figurillas, canchas, reconstrucción, relieve y ulama.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { recorte, foto } from "../foto";
import { cancha } from "../futbol";
import type { Contexto } from "../planos";
import { V, foco, haz, piso, polvo } from "../util";
import { base, cielo, entra, estudio, panel, rueda, telon } from "./ayuda";
import { cil, est, malla } from "../utileria";

/** Cuatro representaciones de jugadores, recortadas de fotografías de museo. */
export const figurillas = async (c: Contexto) => {
  const v = base(c, 36), { scene } = v, a = esc("s2").ini, z = dice("s2", "las"); const D: [string, number, number, number, string, string][] = [["jug_xoch", 1.55, -0.62, 0.55, "Xochipala", "1200–900 a. C."], ["jug_colima", 1.5, 0.62, 0.25, "Colima", "200 a. C.–200 d. C."], ["jug_met", 1.35, -0.36, -1.35, "", ""], ["jug_lacma", 1.65, 0.17, -1.55, "", ""]];
  for (const [i, [k, h, x, zz, txt, sub]] of D.entries()) { const r = await recorte(k, { alto: h }), g = new THREE.Group(); r.position.y = h / 2 - 0.02; r.userData.u.brillo.value = i < 2 ? 1.05 : 0.8; g.add(r, malla(cil(0.44, 0.48, 0.5, 56, 0, -0.26, 0), est(0x1c1a19, 0.5, 0.2))); g.position.set(x, i < 2 ? -0.75 : -0.10, zz); scene.add(entra(g, a - 0.15 + i * 0.16, { de: [0, -1.4, 0], giro: [0, i % 2 ? -1.2 : 1.2, 0], dur: 0.7 })); if (txt) { const ro = { pos: V(x + (i ? 0.40 : -0.04), -0.75 + h - 0.02, zz), txt, sub, alfa: 0, lado: "centro" as const, dy: -58, tam: 1.0 }; v.rotulos.push(ro); const q = g.userData.auto as (t: number) => void; g.userData.auto = (t: number) => { q(t); ro.alfa = rampa(t, a + 0.5 + i * 0.15, a + 0.9 + i * 0.15); }; } }
  const pi = piso(9, 0x201c1a, 0.45); pi.position.y = -1.27; scene.add(pi, haz([1.6, 4.2, 1.5], [0.2, -1, 0.2], 0.15, 1.5, 0xffd9a0, 0.14)); estudio(scene, { clave: 58, contra: 45, rell: 0.5, sem: 21, tono: 0x9a4326 });
  return rueda(v, [{ t: a - 0.4, p: [1.3, 0.6, 8.6], m: [0, -0.22, 0] }, { t: z + 0.5, p: [-0.8, 0.25, 7.3], m: [0, -0.24, -0.2] }], { dof: 0.22, bloom: 0.6, expo: 1.15, sube: 0.0 });
};

/** Tres canchas arqueológicas fotografiadas. */
export const canchas = async (c: Contexto) => {
  const v = base(c, 40), { scene } = v, a = dice("s2", "las") - 0.2, z = dice("s2", "del"), T = [a, a + 0.80, a + 1.62]; const D: [string, number, number, number, string, string, [number, number, number]][] = [["chichen", 0, 1.30, 0.07, "Chichén Itzá", "Yucatán", [0.72, 0.5, 1.15]], ["tajin", 0, 0.0, -0.06, "El Tajín", "Veracruz", [0.60, 0.46, 1.1]], ["montealban", 0, -1.30, 0.05, "Monte Albán", "Oaxaca", [0.45, 0.45, 1.05]]];
  for (const [i, [k, x, y, r, txt, sub, enc]] of D.entries()) { const p = await panel(k, 2.3, 1.22, { enc, rel: 0.45 }); p.position.set(x, y, 0); p.rotation.y = r; scene.add(entra(p, T[i] - 0.05, { de: [i % 2 ? 2.4 : -2.4, 0, -1.2], giro: [0, i % 2 ? 1 : -1, 0], dur: 0.6 })); const ro = { pos: V(x - 1.05, y - 0.40, 0.35), txt, sub, alfa: 0, lado: "der" as const, dx: -20, tam: 1.12 }; v.rotulos.push(ro); const q = p.userData.auto as (t: number) => void; p.userData.auto = (t: number) => { q(t); ro.alfa = rampa(t, T[i] + 0.25, T[i] + 0.55); }; }
  estudio(scene, { clave: 50, contra: 60, rell: 0.8, sem: 22, sombra: false }); return rueda(v, [{ t: a - 0.3, p: [0.6, 1.05, 5.6], m: [0, 1.05, 0] }, { t: T[1] + 0.05, p: [0.25, 0.92, 5.3], m: [0, 0.98, 0] }, { t: T[1] + 0.5, p: [0.0, -0.25, 5.3], m: [0, -0.24, 0] }, { t: T[2] + 0.05, p: [-0.15, -0.35, 5.3], m: [0, -0.32, 0] }, { t: T[2] + 0.5, p: [-0.3, -1.45, 5.3], m: [0, -1.52, 0] }, { t: z + 0.5, p: [-0.5, -1.5, 5.6], m: [0, -1.58, 0] }], { lejos: 1.08, dof: 0.04, bloom: 0.4, expo: 1.05 });
};

/** Partido en una cancha de planta en I, reconstrucción genérica. */
export const reconstruccion = async (c: Contexto) => {
  const v = base(c, 42, 0.5), { scene } = v, a = dice("s2", "del") - 0.2, z = dice("s2", "representan"); const q = await cancha(); scene.add(q); scene.add(cielo(0x2f5a78, 0xc98a52, [0.4, 0.28, -1], 0.7)); scene.fog = new THREE.FogExp2(0xa8784c, 0.014);
  const sol = new THREE.DirectionalLight(0xffc88a, 3.2); sol.position.set(9, 9, 7); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.bias = -0.0008; sol.shadow.normalBias = 0.03; const S = sol.shadow.camera; S.left = S.bottom = -13; S.right = S.top = 13; S.far = 40; scene.add(sol, new THREE.HemisphereLight(0xffd8b0, 0x5a3a22, 0.95), polvo(700, [10, 6, 14], [0, 2.5, 0], 0xffd9a0, 0.016, 0.6, 23));
  return rueda(v, [{ t: a - 0.3, p: [5.2, 11.5, 13.5], m: [0, 1.2, -1.5], fov: 40 }, { t: a + 1.6, p: [1.5, 4.4, 9.6], m: [0, 1.5, -0.8], fov: 44 }, { t: z + 0.4, p: [-0.2, 1.7, 7.4], m: [0.55, 1.95, -1.0], fov: 46 }], { dof: 0.05, bloom: 0.45, expo: 1.0 }, (t) => q.userData.mueve(t));
};

/** Tablero del Juego de Pelota Sur de El Tajín con luz rasante. */
export const relieve = async (c: Contexto) => {
  const v = base(c, 36), { scene } = v, a = dice("s2", "representan") - 0.15, z = dice("s2", "tradición"); const f = await foto("tajinrel", { ancho: 4.3, rel: 0.5 }); f.userData.u.brillo.value = 1.05; scene.add(f, polvo(400, [4, 5, 3], [0, 0, 1], 0xf0d3a0, 0.012, 0.7, 24)); void foco;
  return rueda(v, [{ t: a - 0.3, p: [-1.4, 0.5, 4.0], m: [-0.5, 0.15, 0] }, { t: z + 0.4, p: [0.9, 0.1, 3.5], m: [0.5, 0.0, 0] }], { dof: 0.12, bloom: 0.4, expo: 1.1 });
};

/** Jugadores de ulama en Sinaloa, 2004. */
export const ulama = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, a = dice("s2", "tradición") - 0.15, z = esc("s2").fin; const p = await panel("ulama1", 2.5, 2.05, { enc: [0.40, 0.54, 1.35], rel: 0.35 }), q = await panel("ulama2", 2.5, 1.5, { enc: [0.33, 0.55, 1.5], rel: 0.3 }); p.position.set(0, 0.92, 0); q.position.set(0, -0.98, 0.15); q.rotation.y = -0.05; scene.add(await telon("ulama1", { brillo: 0.25 }), entra(p, a - 0.1, { de: [0, 1.2, -1.5] }), entra(q, a + 0.45, { de: [2, 0, -1], giro: [0, 0.9, 0] })); estudio(scene, { clave: 50, contra: 60, rell: 0.9, sem: 25, sombra: false, tono: 0xb4532f });
  return rueda(v, [{ t: a - 0.3, p: [0.6, 0.4, 6.4], m: [0, 0.12, 0] }, { t: z + 0.4, p: [-0.4, 0.2, 5.5], m: [0, 0.10, 0] }], { dof: 0.05, bloom: 0.4, expo: 1.08 }); void mezcla;
};
