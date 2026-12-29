// Escena 4. Clubes: mosaico, Xolos, Pumas, América y Alebrijes.
import * as THREE from "three";
import { dice, esc, lim, mezcla, rampa } from "../../lib/tiempo";
import { foto, recorte } from "../foto";
import { ALTO_GRECA, ANCHO_GRECA, camiseta, enCamiseta, franjaGreca, pintaGreca } from "../futbol";
import type { Contexto } from "../planos";
import { pieza, textura } from "../recursos";
import { V, foco, haz, piso, polvo } from "../util";
import { base, entra, estudio, panel, rueda, telon, trazo } from "./ayuda";
import { cil, est, lienzo, malla } from "../utileria";

/** Mosaico curvo de fotografías que la cámara recorre. */
export const mosaico = async (c: Contexto) => {
  const v = base(c, 42), { scene } = v, a = esc("s4").ini, z = dice("s4", "Los", 2); const D: [string, number, number, number, number, [number, number, number]?][] = [["xcorona", 1.12, 1.45, -1.18, 1.55, [0.5, 0.56, 1.1]], ["bc", 1.62, 1.18, 0.30, 1.68, [0.5, 0.5, 1.2]], ["sosa", 1.0, 1.36, -0.05, 0.32, [0.5, 0.60, 1.15]], ["mitlag", 1.15, 0.86, -1.22, 0.24], ["ochoa", 1.0, 1.42, 1.12, 0.30, [0.5, 0.62, 1.5]], ["xstadio", 1.9, 1.25, -0.72, -1.06], ["fidel", 0.95, 1.32, 0.80, -1.12, [0.5, 0.64, 1.2]], ["mitla4", 1.6, 1.0, 1.85, 1.75], ["cortes", 0.95, 1.30, 1.95, -1.05, [0.5, 0.62, 1.2]], ["xgalindo", 0.9, 1.12, -2.1, 1.55, [0.5, 0.6, 1.1]], ["bc58", 1.3, 1.1, -2.15, -0.95], ["fuentes16", 0.95, 1.3, 2.15, 0.35, [0.5, 0.62, 1.2]]];
  for (const [i, [k, w, h, x, y, enc]] of D.entries()) { const p = await panel(k, w, h, { enc, rel: 0.2 }); p.position.set(x, y * 0.98, -0.22 * x * x + (i % 3) * 0.12); p.rotation.y = -x * 0.20; scene.add(entra(p, a - 0.35 + (i * 7 % 12) * 0.10, { de: [x * 0.6, y * 0.5, 2.2], giro: [i % 2 ? 1.4 : -1.4, 0, 0], dur: 0.75 })); }
  estudio(scene, { clave: 60, contra: 60, rell: 0.9, sem: 41, sombra: false, tono: 0xd8262c }); return rueda(v, [{ t: a - 0.3, p: [-1.3, 0.9, 6.2], m: [-0.4, 0.5, 0] }, { t: (a + z) / 2 + 0.4, p: [0.3, 0.25, 5.0], m: [0.05, 0.28, 0] }, { t: z + 0.4, p: [0.6, 0.1, 6.0], m: [0.1, 0.05, 0] }], { lejos: 1.25, dof: 0.05, bloom: 0.4, expo: 1.08 });
};

/** Estadio Caliente y una playera del club en uso. */
export const xolos = async (c: Contexto) => {
  const v = base(c, 38), { scene } = v, a = dice("s4", "Los", 2) - 0.2, z = dice("s4", "elementos"); const f = await foto("xstadio", { ancho: 5.4, rel: 0.9, difum: 0.12 }); f.position.set(0.7, 0.75, -0.8); const p = await panel("xcorona", 1.02, 1.36, { enc: [0.5, 0.56, 1.05], rel: 0.22 }); p.position.set(0.60, -0.60, 0.3); p.rotation.y = -0.16; const xv = await panel("xolovivo", 1.04, 1.25, { enc: [0.40, 0.56, 1.12], rel: 0.25 }); xv.position.set(-0.50, -0.66, 0.35); xv.rotation.y = 0.16; scene.add(f, entra(p, a + 0.42, { de: [2.2, 0, 0.4], giro: [0, -1.2, 0] }), entra(xv, a + 0.12, { de: [-2.2, 0, 0.4], giro: [0, 1.2, 0] }), await telon("xstadio", { brillo: 0.35 }));
  estudio(scene, { clave: 40, contra: 60, rell: 0.9, sem: 42, sombra: false, tono: 0xd8262c }); return rueda(v, [{ t: a - 0.3, p: [-0.8, 0.8, 6.4], m: [-0.2, 0.4, 0] }, { t: z + 0.4, p: [0.3, 0.3, 5.0], m: [0.05, 0.22, 0] }], { lejos: 1.12, dof: 0.08, bloom: 0.45, expo: 1.08 });
};

/** Perros cerámicos del Occidente y dos figuras del inframundo mexica, en escaneos 3D. */
export const inframundo = async (c: Contexto) => {
  const v = base(c, 36, 0.3), { scene } = v, a = dice("s4", "elementos") - 0.15, z = dice("s4", "Pumas"); const pz: [string, number, number, number, number, number, string, string, number, number][] = [["perrocolima", 0.95, -0.48, 0.9, -0.95, 0.7, "Perro, Colima", "100–300 d. C.", 62, 0], ["mictlan", 1.55, 0.72, -0.9, -0.95, -0.75, "Mictlantecuhtli", "Museo Británico", -10, 0], ["quetzal", 1.9, -0.72, -1.7, -0.95, 0.25, "¿Quetzalcóatl o Xólotl?", "Vaciado, Världskulturmuseerna", -30, 0]];
  for (const [i, [k, h, x, zz, y, r, txt, sub, dy]] of pz.entries()) { const p = await pieza(k, { alto: h, rugosidad: 0.7, hundir: k === "mictlan" ? 0.15 : k === "quetzal" ? 0.01 : 0 }), g = new THREE.Group(); g.add(p, malla(cil(0.52, 0.56, 0.4, 56, 0, -0.2, 0), est(0x18120f, 0.5, 0.2))); g.position.set(x, y, zz); g.rotation.y = r; g.userData.auto = (t: number) => { g.rotation.y = r + 0.28 * (t - a - 1) * (i % 2 ? -1 : 1); }; scene.add(g); const ro = { pos: V(x, i ? y + h + 0.16 : y - 0.12, zz + (i ? 0 : 0.5)), txt, sub, alfa: 0, lado: "centro" as const, dy: i ? -30 : dy - 62, tam: 1.02 }; v.rotulos.push(ro); p.userData.auto = (t: number) => { ro.alfa = rampa(t, a + 0.15 + i * 0.3, a + 0.5 + i * 0.3); }; }
  const pi = piso(9, 0x2a1410, 0.35); pi.position.y = -1.35; scene.add(pi, haz([0.4, 4.4, -1.5], [0, -1, -0.6], 0.3, 2.2, 0xff6a3a, 0.16), foco(0xffc78a, 70, [2.6, 3.4, 4.4], [0, -0.2, 0], 0.7, true), foco(0xd8262c, 120, [-3.8, 1.8, -3.4], [0, 0, 0], 0.9), foco(0xd8262c, 70, [3.8, 1.2, -3.2], [0, 0, 0], 0.9), new THREE.HemisphereLight(0x8a6a5a, 0x3a120a, 0.5), polvo(900, [6, 6, 6], [0, 0.4, 0], 0xff8a4a, 0.016, 0.9, 43));
  return rueda(v, [{ t: a - 0.3, p: [-1.0, 0.5, 6.6], m: [0, 0.0, -0.3] }, { t: z + 0.4, p: [0.8, 0.3, 5.9], m: [0, 0.02, -0.3] }], { lejos: 1.12, dof: 0.10, bloom: 0.6, expo: 1.15 });
};

/** Mural de la Biblioteca Central proyectado sobre una prenda dorada esquemática, sin escudo ni marcas. */
export const pumas = async (c: Contexto) => {
  const v = base(c, 38, 0.4), { scene } = v, a = dice("s4", "Pumas") - 0.15, z = dice("s4", "el"), m = dice("s4", "iconografía") - 0.1; const mu = await foto("bc58", { ancho: 7.6, rel: 0.35 }); mu.position.set(0.1, 0.25, -2.4); scene.add(mu);
  const im = (await textura("img/bc58.jpg")).image as HTMLImageElement; const tx = lienzo(1024, 1024, (x) => { x.fillStyle = "#b98f3a"; x.fillRect(0, 0, 1024, 1024); const l = Math.min(im.width, im.height), W = 1024; x.globalAlpha = 0.95; x.globalCompositeOperation = "luminosity"; x.filter = "contrast(1.5) brightness(1.25)"; x.drawImage(im, (im.width - l) / 2, (im.height - l) / 2, l, l, (1024 - W) / 2, 30, W, W); x.filter = "none"; x.globalCompositeOperation = "source-over"; x.globalAlpha = 1; });
  const j = await camiseta({ tex: tx, color: 0xb98f3a, alto: 2.35, brillo: 1.25 }), g = new THREE.Group(); j.position.y = -1.18; g.add(j); g.position.set(0, 0.1, 0.4); scene.add(g); estudio(scene, { clave: 62, contra: 60, rell: 0.6, sem: 44, tono: 0xd29a3f });
  return rueda(v, [{ t: a - 0.3, p: [1.3, 0.5, 5.4], m: [0, 0.25, -1] }, { t: m, p: [0.4, 0.35, 6.2], m: [0, 0.12, 0] }, { t: z + 0.4, p: [-0.7, 0.25, 6.6], m: [0, 0.05, 0] }], { dof: 0.10, bloom: 0.4, expo: 1.08 }, (t) => { const e = rampa(t, a - 0.05, a + 0.85); g.visible = e > 0.001; g.position.set(0, 0.1 + mezcla(-3.6, 0, e), 0.4); g.rotation.y = mezcla(-1.1, 0.42, rampa(t, a, z + 0.4)); j.userData.k.value = rampa(t, m, m + 0.8); j.userData.barre.value = mezcla(-0.4, 1.6, (t - m) / 1.3); mu.userData.u.brillo.value = mezcla(1.1, 0.8, e); });
};

/** Guillermo Ochoa con el América, recortado de una fotografía de 2013, ante un relieve mexica. */
export const america = async (c: Contexto) => {
  const v = base(c, 36, 0.3), { scene } = v, a = dice("s4", "el") - 0.15, z = dice("s4", "mientras"); const o = await recorte("ochoa", { alto: 2.5 }); o.position.set(0.16, -0.30, 0.9); o.userData.u.brillo.value = 1.08; const p = await pieza("piedrasol", { alto: 3.9, rugosidad: 0.95, tinte: 0xd9b98a }); const g = new THREE.Group(); p.position.y = -1.95; g.add(p); g.position.set(0, 0.35, -1.6); const w = await panel("malacates", 1.25, 0.86, { enc: [0.5, 0.36, 1.35], rel: 0.35 }); w.position.set(-0.42, -0.80, 1.1); w.rotation.y = 0.16; scene.add(g, o, entra(w, dice("s4", "motivos") - 0.15, { de: [-2, -0.3, 0.3], giro: [0, 1.2, 0] }));
  estudio(scene, { clave: 55, contra: 70, rell: 0.4, sem: 45, tono: 0xd29a3f }); scene.add(foco(0xffc27a, 80, [-3.4, 1.4, 0.2], [0, 0.3, -1.6], 0.8)); return rueda(v, [{ t: a - 0.3, p: [-1.2, -0.1, 5.8], m: [0, 0.05, 0] }, { t: z + 0.4, p: [0.9, 0.35, 5.1], m: [0, 0.12, 0] }], { lejos: 1.2, dof: 0.14, bloom: 0.5, expo: 1.1 }, (t) => { g.rotation.z = -0.06 * (t - a); g.rotation.y = mezcla(0.35, -0.25, rampa(t, a, z)); });
};

/** De la piedra de Mitla a la tela: la greca se arma por bloques y pasa a una prenda esquemática. */
export const alebrijes = async (c: Contexto) => {
  const v = base(c, 36, 0.4), { scene } = v, a = dice("s4", "mientras") - 0.15, z = esc("s4").fin, k1 = dice("s4", "recuperó") - 0.1, k2 = dice("s4", "semejantes") - 0.15; const mu = await foto("mitla4", { ancho: 6.2, rel: 0.9 }); mu.position.set(0, 0.35, -1.3); const fr = franjaGreca(3, 0.088, 0.10); fr.m.position.set(0, 0.95, 0.3); scene.add(mu, fr.m);
  const tx = lienzo(1024, 1024, (x) => { x.fillStyle = "#2c2019"; x.fillRect(0, 0, 1024, 1024); const l = 10.2, W = ANCHO_GRECA * l; for (const [y, col, e] of [[330, "#e2a23c", false], [420, "#c9562f", true], [510, "#e2a23c", false]] as const) { pintaGreca(x, 512 - W * 5, y, l, 10, col, e); } x.fillStyle = "#e2a23c"; for (const y of [312, 402 - 6, 402 + 86 + 6, 582]) x.fillRect(0, y, 1024, 6); void ALTO_GRECA; }); const j = await camiseta({ tex: tx, color: 0x2c2019, alto: 2.35, brillo: 1.35 }), g = new THREE.Group(); j.position.y = -1.18; g.add(j); g.position.set(0, -0.12, 0.6); scene.add(g); const pc = enCamiseta(450, 330).multiplyScalar(2.35);
  estudio(scene, { clave: 62, contra: 70, rell: 0.55, sem: 46, tono: 0xc9562f }); void trazo; const y1 = pc.y - 1.18 - 0.12;
  return rueda(v, [{ t: a - 0.3, p: [-1.2, 0.8, 4.9], m: [-0.2, 0.45, -0.6] }, { t: k1 + 0.6, p: [0.4, 0.5, 5.2], m: [0, 0.4, 0] }, { t: z + 0.4, p: [0.7, 0.15, 6.1], m: [0, 0.0, 0.3] }], { lejos: 1.12, dof: 0.10, bloom: 0.45, expo: 1.1 }, (t) => { fr.pon(lim((t - k1 + 0.5) / 1.4)); const u = rampa(t, k2, k2 + 0.7); fr.m.position.set(0, mezcla(0.95, y1, u), mezcla(0.3, 1.0, u)); fr.m.scale.set(mezcla(1, 0.40, u), mezcla(1, 0.40, u), mezcla(1, 0.12, u)); fr.m.visible = u < 0.98; const e = rampa(t, k2 - 0.6, k2 + 0.4); g.visible = e > 0.001; g.position.y = mezcla(-3.5, -0.12, e); g.rotation.y = mezcla(-0.9, 0.45, rampa(t, k2 - 0.3, z + 0.5)); j.userData.k.value = rampa(t, k2 + 0.35, k2 + 0.8); j.userData.barre.value = mezcla(-0.3, 1.5, (t - k2 - 0.4) / 1.1); mu.userData.u.brillo.value = mezcla(1.05, 0.42, e); });
};
