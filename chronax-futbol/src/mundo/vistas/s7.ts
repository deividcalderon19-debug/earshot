// Escena 7. Nacionalismo, mercado y diversidad cultural.
import * as THREE from "three";
import { dice, esc, mezcla, rampa } from "../../lib/tiempo";
import { foto } from "../foto";
import { balon, camiseta, disuelve, marcador } from "../futbol";
import { SITIOS, enMapa, vistaMapa } from "../mapa";
import type { Contexto } from "../planos";
import { pieza } from "../recursos";
import { V, foco, haz, piso, polvo } from "../util";
import { barra, cil, est, junta, lienzo, malla } from "../utileria";
import { base, entra, estudio, panel, rueda, telon, trazo } from "./ayuda";
import { F } from "../../theme";
import { fuentes } from "../../fuentes";

/** Celebración en el Ángel de la Independencia, junio de 2026. */
export const aficion = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, a = esc("s7").ini, z = dice("s7", "cómo"); const f = await foto("bandera", { ancho: 4.3, rel: 1.0 }); f.userData.u.brillo.value = 1.05; scene.add(f, polvo(420, [5, 6, 3], [0, 0, 1.4], 0xffc0b0, 0.013, 0.7, 71));
  return rueda(v, [{ t: a - 0.4, p: [0.8, -0.7, 6.6], m: [0.1, 0.0, 0] }, { t: z + 0.4, p: [-0.3, 0.35, 5.2], m: [0, 0.18, 0] }], { dof: 0.08, bloom: 0.4, expo: 1.05 });
};

/** Escudos en camisetas originales expuestas en 2026. */
export const escudos = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, a = dice("s7", "cómo") - 0.15, z = dice("s7", "también"); const D: [string, [number, number, number], string, string, string][] = [["j1953", [0.583, 0.645, 3.6], "1953", "José Luis Lamadrid", "cómo"], ["j80", [0.585, 0.585, 3.0], "Adidas", "Sin fecha en la ficha", "patrimonio"], ["j98", [0.668, 0.652, 3.0], "1998", "Mundial de Francia", "convierte"], ["q22j", [0.708, 0.672, 3.1], "2022", "Mundial de Qatar", "símbolo"]]; const W = 1.24, H = 1.30;
  for (const [i, [k, enc, txt, sub, w]] of D.entries()) { const p = await panel(k, W, H, { enc, rel: 0.12 }), x = (i % 2 ? 1 : -1) * 0.66, y = i < 2 ? 0.86 : -0.56, t0 = Math.max(a - 0.1, dice("s7", w) - 0.12); p.position.set(x, y, i % 3 ? 0.05 : 0.25); p.rotation.y = -x * 0.10; scene.add(entra(p, t0, { de: [x * 1.8, 0, 0.8], giro: [0, x > 0 ? -1.3 : 1.3, 0], dur: 0.6 })); const ro = { pos: V(x - W / 2 + 0.08, i < 2 ? y - H / 2 + 0.16 : y + H / 2 - 0.12, p.position.z + 0.1), txt, sub, alfa: 0, lado: "der" as const, dx: -20, tam: 1.2 }; v.rotulos.push(ro); const q = p.userData.auto as (t: number) => void; p.userData.auto = (t: number) => { q(t); ro.alfa = rampa(t, t0 + 0.4, t0 + 0.7); }; }
  scene.add(await telon("angel12", { brillo: 0.32, z: -4, ancho: 14 })); estudio(scene, { clave: 40, contra: 50, rell: 0.95, sem: 72, sombra: false, tono: 0x12936a });
  return rueda(v, [{ t: a - 0.3, p: [-0.9, 0.7, 6.2], m: [-0.1, 0.35, 0] }, { t: z + 0.4, p: [0.5, 0.2, 5.6], m: [0.02, 0.15, 0] }], { lejos: 1.1, dof: 0.05, bloom: 0.4, expo: 1.08 });
};

/** Perchero de tienda y dos piezas arqueológicas que se vuelven mercancía. */
export const comercio = async (c: Contexto) => {
  await fuentes; const v = base(c, 38, 0.45), { scene } = v, a = dice("s7", "también") - 0.15, z = dice("s7", "Sin"), kd = { value: 0 };
  const tira = junta([barra([-3.2, 0, 0], [3.2, 0, 0], 0.028, 12)]), riel = malla(tira, est(0xb8892f, 0.3, 0.9)); riel.position.set(0, 1.62, -0.9); scene.add(riel);
  const et = lienzo(256, 420, (x) => { x.fillStyle = "#efe5d0"; x.fillRect(0, 0, 256, 420); x.fillStyle = "#0b0e10"; x.beginPath(); x.arc(128, 48, 16, 0, 7); x.fill(); x.fillStyle = "#b4532f"; x.font = `700 210px ${F.sans}`; x.textAlign = "center"; x.fillText("$", 128, 290); x.fillStyle = "#d8262c"; x.fillRect(40, 340, 176, 14); });
  const G: [string, 1 | -1, number][] = [["tex/j26.jpg", -1, 0x0b5a44], ["tex/j98.jpg", 1, 0x1f6b47], ["tex/j26.jpg", -1, 0x0b5a44], ["tex/j98.jpg", 1, 0x1f6b47], ["tex/j26.jpg", -1, 0x0b5a44]];
  for (const [i, [tex, lado, color]] of G.entries()) { const j = await camiseta({ tex, lado, color, alto: 1.5, brillo: 1.15 }), g = new THREE.Group(), x = (i - 2) * 0.92; j.position.y = -1.56; if (lado < 0) j.rotation.y = Math.PI; const gan = malla(junta([barra([0, 0.0, 0], [0, -0.14, 0], 0.012), barra([-0.28, -0.26, 0], [0, -0.12, 0], 0.016), barra([0.28, -0.26, 0], [0, -0.12, 0], 0.016)]), est(0x2a2320, 0.5, 0.4)); const e = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.28), new THREE.MeshStandardMaterial({ map: et, side: THREE.DoubleSide, roughness: 0.9 })); e.position.set(0.36, -0.86, 0.34); g.add(j, gan, e); g.position.set(x, 1.6, -0.9); scene.add(g); g.userData.auto = (t: number) => { g.rotation.y = 0.50 + 0.16 * Math.sin(t * 2.0 + i * 0.9); e.rotation.z = 0.22 * Math.sin(t * 3.1 + i); }; }
  const ped = (x: number) => { const p = malla(cil(0.46, 0.50, 0.42, 56, 0, -0.21, 0), est(0x18120f, 0.4, 0.3)); p.position.set(x, -0.78, 0.7); scene.add(p); }; ped(-0.56); ped(0.56);
  const m = await marcador(0.46), b = await balon("azteca", 0.42, 1.2), pc = await pieza("perrocolima", { alto: 0.72, rugosidad: 0.7 }), b2 = await balon("loxus", 0.42, 1.1); m.position.set(0.56, -0.32, 0.7); b.position.set(0.56, -0.36, 0.7); pc.position.set(-0.56, -0.78, 0.7); b2.position.set(-0.56, -0.36, 0.7); scene.add(m, b, pc, b2); disuelve(m, kd, 5, "com"); disuelve(pc, kd, 5, "com");
  const pi = piso(9, 0x201614, 0.3); pi.position.y = -1.2; scene.add(pi); estudio(scene, { clave: 62, contra: 80, rell: 0.7, sem: 73, tono: 0xd8262c });
  return rueda(v, [{ t: a - 0.3, p: [-1.7, 0.6, 5.6], m: [-0.2, 0.22, 0] }, { t: z + 0.4, p: [0.9, 0.4, 5.9], m: [0.05, 0.2, 0] }], { lejos: 1.24, dof: 0.10, bloom: 0.45, expo: 1.1 }, (t) => { const k = rampa(t, a + 0.55, a + 1.45); kd.value = k; b.visible = b2.visible = k > 0.04; m.visible = pc.visible = k < 0.99; const s = mezcla(0.55, 1, k); b.scale.setScalar(s); b2.scale.setScalar(s); b.rotation.set(t * 0.6, t * 1.6, 0); b2.rotation.set(0.3, -t * 1.6, 0); m.rotation.y = 0.6 * Math.sin(t * 1.1); pc.rotation.y = 0.7 + 0.4 * (t - a); });
};

/** La Piedra del Sol acapara la luz; después se encienden piezas de otras tradiciones. */
export const predominio = async (c: Contexto) => {
  const v = base(c, 38, 0.12), { scene } = v, a = dice("s7", "Sin") - 0.15, z = dice("s7", "la"), m = dice("s7", "dejando") - 0.1; const p = await pieza("piedrasol", { alto: 2.5, rugosidad: 0.95 }), g = new THREE.Group(); p.position.y = -1.25; g.add(p); g.position.set(0, 1.05, -1.6); scene.add(g); const ls = foco(0xffc886, 64, [2.8, 3.8, 2.6], [0, 1.0, -1.6], 0.5, true); scene.add(ls);
  const D: [string, number, number, number, number, string, number, THREE.Material?][] = [["olmeca", 0.92, -0.86, 1.0, 0.35, "Olmeca", 0], ["urnazapoteca", 1.05, 0.0, 1.25, 0.0, "Zapoteca", 1], ["nayarit", 1.05, 0.86, 1.0, -0.35, "Nayarit", 2], ["huasteca", 1.05, -1.04, -0.8, 0.4, "Huasteca", 3], ["vaso_maya", 0.80, 1.04, -0.8, -0.2, "Maya", 4]]; const T = dice("s7", "frecuentemente") - 0.25;
  const luces = await Promise.all(D.map(async ([k, h, x, zz, r, txt, i]) => { const q = await pieza(k, { alto: h, rugosidad: 0.8 }), pg = new THREE.Group(), y = i < 3 ? -1.12 : -0.78; pg.add(q, malla(cil(0.42, 0.46, 0.5, 48, 0, -0.25, 0), est(0x16110f, 0.5, 0.2))); pg.position.set(x, y, zz); pg.rotation.y = r; pg.userData.auto = (t: number) => { pg.rotation.y = r + 0.18 * Math.sin(t * 0.7 + i); }; const l = foco(0xffd9ac, 0, [x * 0.6 + 0.5, y + 2.6, zz + 2.6], [x, y + h * 0.5, zz], 0.26); scene.add(pg, l); const ro = { pos: V(x, y - 0.22, zz + 0.45), txt, alfa: 0, lado: "centro" as const, tam: 1.0 }; if (i < 3) v.rotulos.push(ro); else { ro.pos.set(x * 0.92, y + h + 0.14, zz); v.rotulos.push(ro); } return { l, ro, i }; }));
  const pi = piso(10, 0x1a1412, 0.35); pi.position.y = -1.62; scene.add(pi, haz([0.6, 5.2, 0.2], [0, 0.8, -1.6], 0.2, 1.5, 0xffd09a, 0.15), new THREE.HemisphereLight(0x6a7a88, 0x1a100a, 0.35), foco(0x12936a, 40, [-4.5, 1.6, -4], [0, 0.6, -1.4], 0.9), polvo(500, [6, 6, 6], [0, 0.4, 0], 0xffd9a0, 0.013, 0.7, 74));
  return rueda(v, [{ t: a - 0.3, p: [-0.7, 1.4, 4.4], m: [0, 1.0, -1.6] }, { t: m, p: [0.3, 1.25, 4.9], m: [0, 0.95, -1.6] }, { t: m + 0.95, p: [-0.25, 0.10, 9.2], m: [0, -0.84, 0] }, { t: z + 0.5, p: [0.1, 0.15, 9.4], m: [0, -0.84, 0] }], { dof: 0.07, bloom: 0.5, expo: 1.15 }, (t) => { const k = rampa(t, m, m + 0.9); g.rotation.y = 0.32 - 0.11 * (t - a); (ls.userData.luz as THREE.SpotLight).intensity = mezcla(64, 20, k); luces.forEach(({ l, ro, i }) => { const e = rampa(t, T + i * 0.16, T + 0.45 + i * 0.16); (l.userData.luz as THREE.SpotLight).intensity = (i ? 46 : 28) * e; ro.alfa = e; }); });
};

/** Mapa de la diversidad: zonas de luz sin fronteras y sitios de referencia. */
export const diversidad = async () => { const a = dice("s7", "la") - 0.15, z = esc("s7").fin; const v = await vistaMapa({ luz: 0.42,
  zonas: [{ n: "Norte", lon: -107.6, lat: 29.6, rx: 4.6, ry: 3.0, t: a + 0.2, color: 0xd29a3f, dy: -20 }, { n: "Occidente", lon: -103.6, lat: 20.4, rx: 2.5, ry: 2.1, t: a + 0.5, color: 0xb4532f, lado: "izq", en: [-104.2, 20.6] }, { n: "Centro", lon: -98.9, lat: 19.5, rx: 1.35, ry: 1.0, t: a + 0.8, color: 0xd8262c, en: [-99.3, 20.6], dy: -10 }, { n: "Oaxaca", lon: -97.0, lat: 17.2, rx: 1.5, ry: 1.1, t: a + 1.1, color: 0xe3bd6a, en: [-97.6, 16.2], dy: 34 }, { n: "Costa del Golfo", lon: -97.0, lat: 20.7, rx: 1.5, ry: 2.0, t: a + 1.35, color: 0x2fb3c2, lado: "der", en: [-95.9, 23.2], dy: 0 }, { n: "Área maya", lon: -89.9, lat: 18.9, rx: 2.8, ry: 2.6, t: a + 1.6, color: 0x12936a, en: [-89.4, 16.6], dy: 10 }],
  puntos: [["paquime", 0.4], ["tzintzuntzan", 0.7], ["tenochtitlan", 1.0], ["montealban", 1.3], ["mitla", 1.35], ["tajin", 1.55], ["palenque", 1.8], ["chichen", 1.9]].map(([id, q]) => ({ id: id as string, t: a + (q as number), mudo: true, tam: 1.1 })),
  camara: [{ t: a - 0.3, en: [-99.2, 20.4], dist: 12, incl: 48, azim: -26 }, { t: a + 1.5, en: [-100.6, 22.6], dist: 41, incl: 64, azim: -16 }, { t: z + 0.5, en: [-100.8, 22.8], dist: 46, incl: 67, azim: -11 }] });
  // tres monumentos de regiones poco citadas, unidos con una línea a su lugar en el mapa
  const L: [string, string, number, number, number, [number, number, number], string][] = [["paquime", "paquime", -101.7, 29.7, 0.55, [0.5, 0.5, 1.1], "Paquimé"], ["tzintzuntzan", "tzintzuntzan", -109.6, 18.2, 0.85, [0.5, 0.5, 1.1], "Tzintzuntzan"], ["tajin", "tajin", -93.2, 28.4, 1.45, [0.5, 0.5, 1.1], "El Tajín"]];
  const caras: THREE.Group[] = [], lineas: { pon: (k: number) => void; t: number }[] = [];
  for (const [k, sitio, lon, lat, q, enc, txt] of L) { const P = V(...enMapa(lon, lat, 0.9)), G = new THREE.Group(), p = await panel(k, 1.24, 0.84, { enc, plana: true }); G.position.copy(P); G.scale.setScalar(3.5); G.add(entra(p, a + q, { de: [0, -0.5, 0], giro: [-1.0, 0.4, 0], dur: 0.6 })); G.userData.p = p; v.scene.add(G); caras.push(G); const s = SITIOS[sitio], l = trazo(V(...enMapa(s.lon, s.lat, 0.05)), P.clone().add(V(0, -0.5, -0.2)), 0xe3bd6a, 0.03); v.scene.add(l.m); (l.m.material as THREE.MeshBasicMaterial).depthTest = true; l.m.renderOrder = 2; lineas.push({ pon: l.pon, t: a + q - 0.25 }); v.rotulos.push(k === "tzintzuntzan" ? { pos: P.clone().add(V(2.2, 0, 0.9)), txt, alfa: 0, lado: "der", tam: 1.1, dx: -4, dy: 16 } : { pos: P.clone().add(V(0, 0, 1.95)), txt, alfa: 0, lado: "centro", tam: 1.1, dy: 16 }); }
  const n = v.rotulos.length - L.length, previo = v.actualiza; v.actualiza = (t) => { previo(t); caras.forEach((g, i) => { g.quaternion.copy(v.camera.quaternion); (g.userData.p.userData.auto as (t: number) => void)(t); lineas[i].pon(rampa(t, lineas[i].t, lineas[i].t + 0.4)); v.rotulos[n + i].alfa = rampa(t, lineas[i].t + 0.6, lineas[i].t + 0.9); }); }; return v; };
void telon;
