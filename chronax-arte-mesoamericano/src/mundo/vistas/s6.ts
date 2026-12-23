// Escena 6. Códice Nuttall, cerámica policroma, mosaico de turquesa y orfebrería.
import * as THREE from "three";
import { dice, esc, rampa, suave } from "../../lib/tiempo";
import { textura } from "../recursos";
import { cadaCuadro, camino, foco, halo, haz, lamina, nuevaVista, piso, polvo } from "../util";
import { malla } from "../arquitectura";
import type { Contexto } from "../planos";

export const codice = async () => {
  const v = nuevaVista(36), { scene } = v, t0 = esc("s6").ini, t1 = dice("s6", "cerámica"); const ts = await Promise.all([1, 2, 3, 4].map((i) => textura(`tex/nuttall_${i}.jpg`))); const w = 2.05, h = 1.6;
  const rev = new THREE.MeshStandardMaterial({ color: 0xcbb68c, roughness: 0.95 }); const hojas = Array.from({ length: 8 }, (_, i) => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h).translate(w / 2, h / 2, 0.004), new THREE.MeshStandardMaterial({ map: ts[i % 4], roughness: 0.92 })); const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.012).translate(w / 2, h / 2, -0.006), rev); for (const o of [m, b]) { o.castShadow = o.receiveShadow = true; g.add(o); } scene.add(g); return g; });
  scene.add(piso(13, 0x241c15, 0.9), foco(0xffe2bd, 26, [3.6, 5.6, 5], [0.4, 0.6, 0], 0.7, true), foco(0xffd2a0, 9, [-4.6, 3, 4], [-1, 0.8, 0], 0.7), new THREE.HemisphereLight(0xe8e4da, 0x5a4028, 0.42), halo(0x7a3f1c, 5, [0, 1.6, -5], 0.2), haz([2.4, 6.4, 0.4], [0, 0, 0], 0.2, 1.8, 0xffcf95, 0.07), polvo(360, [7, 4, 6], [0, 1.6, 0.8], 0xf0d0a0, 0.010, 0.55, 17));
  const cam = camino([{ t: t0 - 0.5, p: [-2.2, 2.6, 6.0], m: [-0.9, 0.75, 0], fov: 38 }, { t: t0 + 1.6, p: [-0.2, 2.0, 5.7], m: [-0.05, 0.8, 0], fov: 38 }, { t: t1 + 0.5, p: [1.7, 1.3, 4.3], m: [0.95, 0.85, 0], fov: 37 }]); v.dof = 0.55; v.bloom = 0.2; v.sube = -0.035;
  v.actualiza = (t) => { v.foco = cam(v.camera, t) * 0.98; cadaCuadro(v, t); const k = suave((t - t0 + 0.3) / 2.6); const a = 1.4 - 0.72 * k; let x = -hojas.length / 2 * w * Math.cos(a) + 0.3, z = -0.45; hojas.forEach((g, i) => { const s = i % 2 ? 1 : -1; g.position.set(x, 0, z); g.rotation.y = -s * a * 1; x += Math.cos(a) * w; z += s * Math.sin(a) * w * 1; }); };
  return v;
};

/** Greca escalonada, plumas y volutas para la vasija reconstruida. */
const decoracion = () => {
  const c = document.createElement("canvas"); c.width = 2048; c.height = 1024; const x = c.getContext("2d") as CanvasRenderingContext2D; const oc = "#c8803a", ne = "#2a1712", ro = "#9b3421", cr = "#e6cda0", gr = "#7f8f8c";
  x.fillStyle = oc; x.fillRect(0, 0, 2048, 1024); const banda = (y: number, h: number, f: string) => { x.fillStyle = f; x.fillRect(0, y, 2048, h); };
  banda(0, 34, ro); banda(34, 10, ne); banda(44, 70, cr); banda(114, 10, ne); banda(560, 10, ne); banda(570, 60, ro); banda(630, 10, ne); banda(640, 384, oc); banda(900, 14, ne); banda(914, 110, ro);
  for (let i = 0; i < 32; i++) { x.fillStyle = i % 2 ? ro : ne; x.beginPath(); x.arc(i * 64 + 32, 79, 20, 0, 7); x.fill(); x.fillStyle = cr; x.beginPath(); x.arc(i * 64 + 32, 79, 9, 0, 7); x.fill(); }
  const N = 8, p = 2048 / N; for (let i = 0; i < N; i++) { const X = i * p, q = 26, Y = 540; x.fillStyle = i % 2 ? ne : ro;                                       // xicalcoliuhqui
    x.beginPath(); x.moveTo(X, Y); for (let k = 0; k < 6; k++) { x.lineTo(X + k * q, Y - k * 48 - 48); x.lineTo(X + (k + 1) * q, Y - k * 48 - 48); } x.lineTo(X + 6 * q, Y); x.closePath(); x.fill();
    x.lineWidth = 24; x.strokeStyle = i % 2 ? ne : ro; x.lineJoin = "miter"; x.beginPath(); const a = X + 6 * q - 12, b = Y - 288; x.moveTo(a, b + 12); x.lineTo(a, b - 78); x.lineTo(a + 84, b - 78); x.lineTo(a + 84, b + 60); x.lineTo(a + 34, b + 60); x.lineTo(a + 34, b - 14); x.stroke();
    x.fillStyle = cr; x.beginPath(); x.arc(X + 214, 480, 26, 0, 7); x.fill(); x.fillStyle = gr; x.beginPath(); x.arc(X + 214, 480, 13, 0, 7); x.fill(); }
  for (let i = 0; i < 24; i++) { const X = i * (2048 / 24); x.fillStyle = [cr, ro, gr][i % 3]; x.beginPath(); x.moveTo(X + 8, 884); x.lineTo(X + 8, 700); x.arc(X + 42, 700, 34, Math.PI, 0); x.lineTo(X + 76, 884); x.fill(); x.fillStyle = ne; x.fillRect(X + 38, 700, 8, 180); }
  x.globalAlpha = 0.12; for (let i = 0; i < 2600; i++) { x.fillStyle = i % 2 ? "#000" : "#fff"; x.fillRect((i * 7919) % 2048, (i * 104729) % 1024, 2 + (i % 5), 1 + (i % 3)); } x.globalAlpha = 1;
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 4; return t;
};
export const vasija = (env: THREE.Texture) => {
  const pf: [number, number][] = [[0.0, 0.0], [0.36, 0.0], [0.38, 0.03], [0.33, 0.1], [0.24, 0.2], [0.21, 0.3], [0.25, 0.38], [0.42, 0.47], [0.55, 0.6], [0.6, 0.76], [0.57, 0.92], [0.5, 1.04], [0.47, 1.14], [0.5, 1.24], [0.58, 1.34], [0.6, 1.38], [0.57, 1.385], [0.47, 1.25], [0.43, 1.14], [0.46, 1.0], [0.5, 0.8], [0.4, 0.56], [0.0, 0.5]];
  const cu = new THREE.SplineCurve(pf.map(([x, y]) => new THREE.Vector2(x, y))); const g = new THREE.LatheGeometry(cu.getPoints(120), 96); const u = g.attributes.uv as THREE.BufferAttribute, P = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) u.setY(i, Math.min(1, P.getY(i) / 1.385));
  return malla(g, new THREE.MeshStandardMaterial({ map: decoracion(), roughness: 0.34, metalness: 0, envMap: env, envMapIntensity: 0.55, side: THREE.DoubleSide }));
};

export const objetos = async (c: Contexto) => {
  const v = nuevaVista(38), { scene } = v, t0 = dice("s6", "cerámica"), tD = dice("s6", "objetos"), tO = dice("s6", "suntuarios"), tM = dice("s6", "difusión"), tf = dice("s6", "cuyos"); const [cop, dis, bez, n3] = await Promise.all([textura("img/copa_cholula.png"), textura("img/disco_oro.png"), textura("img/bezote_oro.png"), textura("tex/nuttall_3.jpg")]);
  // recorrido en línea: copa (foto), disco y bezote (fotos), vasija (reconstrucción) con el códice detrás
  const copa = lamina(cop, { alto: 1.5, alfa: true, brillo: 0.95 }); copa.position.set(0, 0.86, 0); const pea = (x: number) => { const m = malla(new THREE.CylinderGeometry(0.62, 0.66, 0.12, 48), new THREE.MeshStandardMaterial({ color: 0x1b2224, roughness: 0.35, metalness: 0.3, envMap: c.entorno, envMapIntensity: 0.4 })); m.position.set(x, 0.05, 0); scene.add(m); };
  const discoG = new THREE.Group(), d1 = lamina(dis, { alto: 1.45, alfa: true, brillo: 0.95 }), canto = malla(new THREE.CylinderGeometry(0.665, 0.665, 0.055, 64, 1, true).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x3f5a50, roughness: 0.7, side: THREE.DoubleSide })); d1.position.z = 0.03; canto.position.z = 0; discoG.add(d1, canto); discoG.position.set(3.02, 1.6, -0.1); discoG.scale.setScalar(0.72);
  const oro = lamina(bez, { alto: 0.74, alfa: true, brillo: 1.0 }); oro.position.set(3.5, 0.98, 0.3); const vas = vasija(c.entorno); vas.scale.setScalar(1.25); vas.position.set(6.8, 0.11, 0.1);
  const pag = lamina(n3, { ancho: 4.2, brillo: 0.62 }); pag.position.set(7.1, 1.85, -2.3); pag.rotation.y = -0.12; pea(0); pea(6.8); scene.add(copa, discoG, oro, vas, pag, piso(26, 0x161311, 0.7));
  for (const x of [0, 3.1, 6.8]) scene.add(foco(0xffd2a0, 15, [x + 2.6, 4, 3], [x, 0.9, 0], 0.42, x === 6.8), halo(x === 3.1 ? 0x2b6656 : 0x7a4520, 2.6, [x, 1.1, -2.9], 0.26));
  scene.add(new THREE.HemisphereLight(0xa8c4bc, 0x3a2210, 0.45), foco(0x7fe0c8, 13, [4.0, 3, -2.6], [6.8, 0.9, 0], 0.6), polvo(700, [15, 4, 5], [4.6, 1.5, 0.8], 0xf0d0a0, 0.009, 0.55, 18));
  const cam = camino([{ t: t0 - 0.5, p: [-0.6, 1.3, 5.2], m: [0, 0.95, 0], fov: 37 }, { t: tD + 0.05, p: [0.6, 1.25, 5.0], m: [0.1, 0.98, 0], fov: 37 }, { t: tO + 0.25, p: [2.9, 1.3, 5.3], m: [3.2, 1.2, 0], fov: 38 }, { t: tM - 0.1, p: [3.4, 1.25, 4.8], m: [3.25, 1.24, 0], fov: 38 }, { t: tM + 0.8, p: [5.9, 1.4, 5.3], m: [6.45, 0.98, 0], fov: 38 }, { t: tf + 0.4, p: [7.3, 1.3, 4.9], m: [6.78, 1.0, 0], fov: 38 }]);
  v.dof = 1.3; v.bloom = 0.6; v.sube = -0.03; v.actualiza = (t) => { v.foco = cam(v.camera, t) - 0.75 * rampa(t, tM - 0.2, tM + 0.8); cadaCuadro(v, t); discoG.rotation.y = -0.45 + 0.9 * rampa(t, tD - 0.6, tO + 0.9); vas.rotation.y = 0.55 * (t - t0); copa.rotation.y = 0.15 - 0.12 * (t - t0); }; return v;
};
