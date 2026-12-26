// Escena 2. Regiones, imágenes de músicos y los seis instrumentos que nombra la narración.
import * as THREE from "three";
import { dice, esc, lim, rampa, suave } from "../../lib/tiempo";
import { foto, recorte, soporte } from "../foto";
import { vistaMapa } from "../mapa";
import { ondas3D } from "../ondas";
import type { Contexto } from "../planos";
import { pieza } from "../recursos";
import { COL, cadaCuadro, camino, foco, halo, haz, nuevaVista, piso, polvo } from "../util";
import { basalto, huehuetl, malla, sartal } from "../utileria";

export const mapaRegiones = async () => {
  const t = esc("s2").ini, d = dice("s2", "mesoamericanas") - 0.35;
  const v = await vistaMapa({ puntos: [], luz: 0.42, zonas: [
    { n: "Occidente", lon: -103.4, lat: 19.9, rx: 2.3, ry: 1.7, t: d, color: 0xd2743f, dy: 0 }, { n: "Altiplano Central", lon: -98.7, lat: 19.4, rx: 1.5, ry: 1.25, t: d + 0.45, color: 0xe3bd6a, dy: -10, en: [-98.8, 19.9] },
    { n: "Área oaxaqueña", lon: -96.7, lat: 16.9, rx: 1.7, ry: 1.1, t: d + 0.9, color: 0x2fb3c2, dy: 10 }, { n: "Área maya", lon: -90.2, lat: 17.7, rx: 3.0, ry: 3.1, t: d + 1.35, color: 0x5fc49a, dy: 0 }],
    camara: [{ t: t - 0.5, en: [-100.8, 19.6], dist: 13, incl: 32, azim: -80, fov: 38 }, { t: t + 2.2, en: [-97.6, 18.7], dist: 24, incl: 50, azim: -58, fov: 38 }, { t: t + 5.6, en: [-97.0, 18.4], dist: 26, incl: 56, azim: -48, fov: 38 }] }); v.sube = 0.03; return v;
};

/** Músicos en un mural, un códice y objetos de barro: tres clases de evidencia. */
export const imagenes = async (c: Contexto) => {
  const v = nuevaVista(34), { scene } = v, t0 = dice("s2", "instrumentos") - 0.1; scene.environment = c.entorno; scene.environmentIntensity = 0.3;
  const [bon, flo, col, son, pla, ver] = await Promise.all([foto("bonampak", { ancho: 6.6, plana: true, encuadre: [0, 0.06, 1, 0.95] }), foto("florentino", { alto: 2.75, plana: true }), recorte("fig_colima", { alto: 1.75, brillo: 0.92 }), recorte("sonaja_jal", { alto: 1.7, brillo: 0.92 }), recorte("plato_tromp", { alto: 2.1, brillo: 0.9 }), recorte("flauta_ver", { alto: 2.2, brillo: 0.95 })]);
  bon.position.set(-0.2, 1.9, -1.2); flo.position.set(5.2, 2.0, -0.4); flo.rotation.y = -0.16; const mar = soporte(flo, 0.09, 0x6d5130); flo.add(mar); scene.add(bon, flo);
  pla.position.set(8.65, 2.35, -1.5); ver.position.set(10.1, 1.95, -1.1); col.position.set(8.6, 0.92 + 0.35, 0.3); son.position.set(9.85, 0.9 + 0.35, 0.45); const mb = basalto(0x46423e, 1.2); for (const [x, z, w] of [[8.6, 0.2, 1.3], [9.85, 0.35, 1.0]]) { const b = malla(new THREE.BoxGeometry(w, 0.38, 0.8), mb); b.position.set(x, 0.19, z); scene.add(b); }
  scene.add(pla, ver, col, son, piso(24, 0x17191a, 0.5)); for (const x of [-1, 5.2, 9.1]) scene.add(foco(0xffcf95, 22, [x + 1.8, 5, 3.4], [x, 1.2, -0.4], 0.6), halo(0x6b3a1c, 3.6, [x, 1.9, -4], 0.24)); scene.add(new THREE.HemisphereLight(0xa8c4bc, 0x2a170c, 0.5), haz([5.2, 6, 1.2], [5.8, 0, 0], 0.15, 1.7, 0xffcf95, 0.06), haz([8.8, 6, 1], [9.2, 0, 0.2], 0.15, 1.8, 0xffcf95, 0.07), polvo(700, [18, 5, 6], [5, 2, 0.8], 0xf2d3a0, 0.010, 0.55, 12));
  const f = dice("s2", "celebraciones") - 0.15, q = dice("s2", "prácticas") - 0.35;
  const cam = camino([{ t: t0 - 0.5, p: [-2.5, 1.95, 3.7], m: [-1.9, 1.95, -1.2], fov: 34 }, { t: t0 + 2.3, p: [0.9, 1.95, 4.3], m: [0.6, 1.9, -1.2], fov: 34 }, { t: f + 0.35, p: [4.9, 1.9, 5.3], m: [5.05, 1.95, -0.4], fov: 35 }, { t: q - 0.25, p: [5.6, 1.95, 4.9], m: [5.35, 1.98, -0.4], fov: 35 }, { t: q + 0.45, p: [8.9, 1.75, 7.0], m: [9.1, 1.7, -0.2], fov: 35 }, { t: q + 2.4, p: [9.7, 1.85, 6.5], m: [9.3, 1.7, -0.2], fov: 35 }]); v.dof = 0.55; v.bloom = 0.65; v.expo = 1.15; v.sube = 0.035;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); [pla, ver, col, son].forEach((o, i) => { o.rotation.y = 0.16 * Math.sin(t * 0.9 + i); }); }; return v;
};

/** Rueda de seis pedestales: cada instrumento llega al frente cuando se le nombra y gira sobre sí. */
export const rueda = async (c: Contexto) => {
  const v = nuevaVista(33), { scene } = v; scene.environment = c.entorno; scene.environmentIntensity = 0.45; const d = (p: string) => dice("s2", p);
  const R = 3.5, ts = [d("huéhuetls"), d("teponaztlis"), d("ocarinas"), d("flautas"), d("cascabeles"), d("trompetas") + 0.25];
  const [hu, te, oc, fl, ca] = await Promise.all([huehuetl(1.12), pieza("teponaztli", { ancho: 1.3, giro: [0, Math.PI / 2, 0], rugosidad: 0.7 }), pieza("silbato_figurilla", { alto: 1.15 }), pieza("flauta6", { alto: 1.3 }), pieza("caracol_horse", { ancho: 1.3, giro: [0, 0, 0.35], rugosidad: 0.45 })]); const sa = sartal(5, 0.42); const saG = new THREE.Group(); sa.position.y = 1.0; saG.add(sa);
  const ob = [hu, te, oc, fl, saG, ca], eje = new THREE.Group(); scene.add(eje); const mb = basalto(0x4a4744, 1.4), aro = new THREE.MeshBasicMaterial({ color: new THREE.Color(COL.dorado).multiplyScalar(0.9) });
  const hs = ob.map((o, i) => { const a = (i / 6) * Math.PI * 2, g = new THREE.Group(); g.position.set(Math.sin(a) * R, 0, Math.cos(a) * R); g.rotation.y = a; const b = malla(new THREE.CylinderGeometry(0.62, 0.7, 0.42, 48), mb); b.position.y = 0.21; const r = new THREE.Mesh(new THREE.TorusGeometry(0.63, 0.008, 6, 80).rotateX(Math.PI / 2), aro.clone()); r.position.y = 0.425; const s = new THREE.Group(); s.position.y = i === 0 ? 0.43 : 0.5; s.add(o); g.add(b, r, s); eje.add(g); return { g, s, r }; });
  const on = ts.map((t) => { const o = ondas3D([t + 0.02, t + 0.35], { r0: 0.72, r1: 2.6, n: 22, alto: 0.10, vel: 2.6, grueso: 0.006 }); o.userData.u.op.value = 0.42; o.position.set(0, 0.44, R); scene.add(o); return o; });
  scene.add(piso(18, 0x15181a, 0.45), foco(0xffd2a0, 30, [2.4, 5.2, R + 3.2], [0, 0.9, R], 0.42, true), foco(0x6fd8c4, 26, [-3.2, 3.4, R - 2.6], [0, 1.0, R], 0.6), foco(0xffa860, 9, [-2.6, 1.0, R + 2.6], [0, 1, R], 0.6), foco(0xc06a34, 16, [0, 5, 0], [0, 0, 0], 1.1), new THREE.HemisphereLight(0x9fc0b8, 0x2a170c, 0.3), halo(0x7a3f1c, 5, [0, 1.6, -5], 0.3), haz([0.8, 6.5, R + 0.3], [0, 0, R], 0.14, 1.15, 0xffcf92, 0.12), polvo(600, [9, 5, 10], [0, 1.8, 2], 0xf2d3a0, 0.010, 0.6, 14));
  const paso = (t: number) => { let k = 0; for (let i = 1; i < 6; i++) k += suave((t - (ts[i] - 0.34)) / 0.42); return k; };
  const cam = camino([{ t: ts[0] - 1.6, p: [1.8, 3.3, R + 6.6], m: [0, 1.0, R - 1.2], fov: 34 }, { t: ts[0] + 0.1, p: [0.5, 1.8, R + 5.3], m: [0, 1.08, R], fov: 33 }, { t: ts[3], p: [-0.4, 1.6, R + 5.0], m: [0, 1.08, R], fov: 33 }, { t: ts[5] + 1.4, p: [0.35, 1.75, R + 4.7], m: [0, 1.08, R], fov: 33 }]); v.dof = 0.85; v.bloom = 0.95; v.expo = 1.25; v.sube = 0.05;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); const k = paso(t), ent = 1 - rampa(t, ts[0] - 1.7, ts[0] - 0.1); eje.rotation.y = -((k - ent * 1.6) / 6) * Math.PI * 2;
    hs.forEach((h, i) => { const f = 1 - lim(Math.abs(k - i)); h.s.rotation.y = -0.6 + (t - ts[i]) * (i === 1 || i === 5 ? 2.6 : 2.2) - (i === 0 ? 0 : 0.2); (h.r.material as THREE.MeshBasicMaterial).color.set(COL.dorado).multiplyScalar(0.25 + 2.2 * f); });
    (sa.userData.mueve as (t: number, f: number) => void)(t, 1); on.forEach((o) => { o.visible = t > 0; }); }; return v;
};
