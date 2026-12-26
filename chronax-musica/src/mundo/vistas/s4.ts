// Escena 4. Nacionalismo musical: línea del tiempo, imágenes del pasado, orquesta y Bellas Artes.
import * as THREE from "three";
import { dice, esc, lim, rampa } from "../../lib/tiempo";
import { orquesta } from "../conjuntos";
import { foto, soporte } from "../foto";
import { letrero } from "../letrero";
import { cinta, ondas3D } from "../ondas";
import type { Contexto } from "../planos";
import { pieza, textura } from "../recursos";
import { COL, cadaCuadro, camino, foco, halo, haz, lamina, nuevaVista, piso, polvo } from "../util";
import { malla } from "../utileria";

const X = (a: number) => (a - 1920) * 0.5;   // años a posición sobre la línea del tiempo
export const compositores = async (c: Contexto) => {
  const v = nuevaVista(34), { scene } = v, t0 = esc("s4").ini, ch = dice("s4", "Carlos"), re = dice("s4", "Silvestre"), fin = dice("s4", "representaciones"); scene.environment = c.entorno; scene.environmentIntensity = 0.3;
  const [va, cz, rv, d20, d30] = await Promise.all([foto("vasconcelos", { alto: 2.6, plana: true, brillo: 0.9 }), foto("chavez", { alto: 2.75, rel: 0.45, brillo: 0.95 }), foto("revueltas", { alto: 2.75, rel: 0.55, brillo: 1.12, encuadre: [0.0, 0.12, 0.86, 1] }), letrero("1920", { alto: 2.6, color: "#d29a3f", op: 0.34 }), letrero("1930", { alto: 2.6, color: "#d29a3f", op: 0.34 })]);
  for (const [f, x, z, ry] of [[va, 0.9, -0.3, 0.1], [cz, 4.0, 0, 0.08], [rv, 7.5, 0.05, -0.08]] as const) { f.position.set(x, 2.2, z); f.rotation.y = ry; const q = soporte(f, 0.05, 0x5c4327); q.position.z = -0.34; f.add(q); scene.add(f); } d20.position.set(-1.6, 2.4, -1.6); d30.position.set(5.75, 2.4, -1.8); scene.add(d20, d30);
  const bar = new THREE.Mesh(new THREE.BoxGeometry(18, 0.018, 0.018), new THREE.MeshBasicMaterial({ color: new THREE.Color(COL.dorado).multiplyScalar(1.5) })); bar.position.set(7.5, 1.3, 0.75); scene.add(bar); for (let a = 1918; a <= 1942; a++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.014, a % 5 ? 0.08 : 0.2, 0.014), bar.material); m.position.set(X(a), 1.3 + (a % 5 ? 0.05 : 0.11), 0.75); scene.add(m); }
  const an = await Promise.all([1920, 1925, 1930, 1935].map((a) => letrero(String(a), { alto: 0.2, fuente: "sans", color: "#efe5d0" }))); an.forEach((o, i) => { o.position.set(X(1920 + i * 5), 1.14, 0.78); scene.add(o); });
  scene.add(piso(26, 0x17191a, 0.42), new THREE.HemisphereLight(0xa8c4bc, 0x2a170c, 0.6)); for (const x of [1, 5, 8.6]) scene.add(foco(0xffcf95, 24, [x + 1.6, 5, 3.4], [x, 1.2, -0.4], 0.6), halo(0x6b3a1c, 3.4, [x, 2, -3.4], 0.24), haz([x + 0.5, 6.4, 0.2], [x, 0, -0.2], 0.15, 1.6, 0xffcf95, 0.05)); scene.add(polvo(700, [16, 5, 6], [5, 2.2, 1], 0xf2d3a0, 0.010, 0.6, 40));
  const cam = camino([{ t: t0 - 0.5, p: [-1.0, 2.2, 7.3], m: [0.3, 2.4, -0.3], fov: 34 }, { t: ch - 1.05, p: [1.2, 2.3, 6.7], m: [1.05, 2.4, -0.3], fov: 34 }, { t: ch - 0.05, p: [3.75, 2.35, 6.4], m: [3.95, 2.6, 0], fov: 34 }, { t: re - 0.1, p: [4.4, 2.35, 6.1], m: [4.15, 2.6, 0], fov: 34 }, { t: re + 0.55, p: [7.0, 2.35, 6.3], m: [7.4, 2.58, 0], fov: 34 }, { t: fin + 0.5, p: [8.0, 2.4, 5.7], m: [7.45, 2.58, 0], fov: 34 }]); v.dof = 0.5; v.bloom = 0.7; v.expo = 1.2; v.sube = 0.02;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; return v;
};

/** El pasado prehispánico en la plástica del siglo XX. */
export const plastica = async (c: Contexto) => {
  const v = nuevaVista(34), { scene } = v, a = dice("s4", "representaciones"), b = dice("s4", "Obras"); scene.environment = c.entorno; scene.environmentIntensity = 0.3; const [he, cu, te] = await Promise.all([foto("herran", { alto: 3.1, plana: true, brillo: 1.1 }), foto("cu", { alto: 2.7, plana: true, encuadre: [0.1, 0.28, 0.72, 0.9], brillo: 0.85 }), pieza("teponaztli", { ancho: 1.2, giro: [0, Math.PI / 2, 0], rugosidad: 0.7 })]);
  he.position.set(0, 2.1, 0); he.add(soporte(he, 0.07, 0x5c4327)); cu.position.set(2.85, 2.15, -0.4); cu.rotation.y = -0.2; cu.add(soporte(cu, 0.07, 0x5c4327)); te.position.set(1.75, 0.42, 1.1); te.rotation.y = 0.5; const ba = malla(new THREE.BoxGeometry(1.35, 0.42, 0.7), new THREE.MeshStandardMaterial({ color: 0x24201c, roughness: 0.6 })); ba.position.set(1.75, 0.21, 1.1); ba.rotation.y = 0.5; scene.add(he, cu, te, ba);
  scene.add(piso(18, 0x17191a, 0.42), foco(0xffcf95, 26, [2.6, 5.2, 3.6], [0.8, 1, 0], 0.7, true), foco(0x6fd8c4, 16, [5.5, 3, -2.5], [2, 1.4, 0], 0.7), new THREE.HemisphereLight(0xa8c4bc, 0x2a170c, 0.45), halo(0x7a3f1c, 4.4, [1, 2.2, -4], 0.3), haz([1.6, 6.4, 0.6], [0.2, 0, 0], 0.15, 1.9, 0xffcf95, 0.07), polvo(480, [8, 5, 6], [1.5, 2.2, 1], 0xf2d3a0, 0.010, 0.6, 41));
  const cam = camino([{ t: a - 0.5, p: [-1.0, 2.4, 6.0], m: [-0.1, 2.5, 0], fov: 34 }, { t: a + 1.15, p: [0.3, 2.3, 6.8], m: [0.15, 2.5, 0], fov: 34 }, { t: a + 1.9, p: [2.4, 2.2, 6.7], m: [2.65, 2.45, -0.4], fov: 34 }, { t: b + 0.4, p: [3.2, 2.2, 6.2], m: [2.8, 2.45, -0.4], fov: 34 }]); v.dof = 0.5; v.bloom = 0.65; v.expo = 1.2; v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); }; return v;
};

const sala = async (c: Contexto, v: ReturnType<typeof nuevaVista>) => { const { scene } = v; scene.environment = c.entorno; scene.environmentIntensity = 0.55; const o = await orquesta(); scene.add(o.g, piso(20, 0x120d0b, 0.5), foco(0xffd2a0, 70, [3.2, 7.5, 3.6], [0, 0.6, -2.4], 0.62, true), foco(0xffa860, 40, [-4.6, 6, -1], [0, 0.8, -2.6], 0.75), foco(0x7a9fe0, 26, [4.5, 4.5, -7.5], [0, 1, -2.6], 0.8), new THREE.HemisphereLight(0xc0b0a0, 0x2a150a, 0.35), halo(0x7a3516, 7, [0, 3, -9], 0.35)); for (const x of [-2.6, 0, 2.6]) scene.add(haz([x * 0.7, 8, -1.5], [x, 0, -3], 0.18, 1.7, 0xffcf92, 0.08)); scene.add(polvo(700, [10, 5, 10], [0, 2.2, -2], 0xf2d3a0, 0.012, 0.6, 42)); return o; };
export const orquestaBreve = async (c: Contexto) => {
  const v = nuevaVista(38), t0 = dice("s1", "sinfónica"); const o = await sala(c, v); const cam = camino([{ t: t0 - 0.5, p: [-1.4, 2.2, 2.9], m: [0, 1.15, -3.0], fov: 40 }, { t: t0 + 1.1, p: [0.5, 2.9, 3.6], m: [0, 1.15, -3.0], fov: 40 }]); v.dof = 0.5; v.bloom = 0.9; v.expo = 1.3; v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); o.anima(t, 1.4); }; return v;
};
export const obras = async (c: Contexto) => {
  const v = nuevaVista(38), a = dice("s4", "Obras"), n = dice("s4", "La"), b = dice("s4", "México"); const o = await sala(c, v); const w = cinta({ largo: 9, alto: 0.7, color: 0xf0b954, color2: COL.terracota, capas: 6, tipo: 0, grueso: 0.014 }); w.position.set(0, 3.0, -3.4); w.userData.u.op.value = 0.8; v.scene.add(w); const on = ondas3D([a + 0.4, a + 1.6, a + 2.8, a + 3.8], { r0: 0.7, r1: 2.6, n: 16, alto: 0.05, vel: 1.6 }); on.position.set(0, 0.02, 0.2); v.scene.add(on);
  const cam = camino([{ t: a - 0.5, p: [-3.2, 1.5, 0.6], m: [-0.7, 1.1, -2.8], fov: 40 }, { t: n - 0.2, p: [-0.8, 1.9, 2.4], m: [-0.1, 1.3, -3.0], fov: 40 }, { t: b - 1.2, p: [1.9, 2.5, 3.1], m: [0.25, 1.3, -3.0], fov: 41 }, { t: b + 0.5, p: [2.3, 3.4, 3.9], m: [0.1, 1.3, -3.0], fov: 42 }]); v.dof = 0.6; v.bloom = 0.9; v.expo = 1.25; v.sube = 0.03;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); o.anima(t, 1.2); w.userData.u.traza.value = lim((t - a) / 1.6); }; return v;
};

/** De la fotografía de 1928, con la cúpula sin cubrir, al volumen escaneado del edificio terminado. */
export const bellasArtes = async (c: Contexto) => {
  const v = nuevaVista(38), { scene } = v, a = dice("s4", "México"), k0 = dice("s4", "una"), z = esc("s4").fin; scene.environment = c.entorno; scene.environmentIntensity = 0.35; const [ba, tx] = await Promise.all([pieza("bellasartes", { ancho: 11 }), textura("img/ba_1928.jpg")]);
  ba.traverse((o) => { if (o instanceof THREE.Mesh) { o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox as THREE.Box3; const m = new THREE.MeshStandardMaterial({ color: 0xe6dcc8, roughness: 0.55, side: THREE.DoubleSide }); m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vA;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvA=(modelMatrix*vec4(position,1.)).xyz;"); s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vA;").replace("#include <color_fragment>", "#include <color_fragment>\n{ float r=length((vA.xz-vec2(0.,-.4))); float cu=smoothstep(6.2,6.5,vA.y)*(1.-smoothstep(2.6,2.9,abs(vA.x))); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.78,.42,.12),cu*.75); diffuseColor.rgb*=.75+.25*smoothstep(0.,1.4,vA.y); }"); }; o.material = m; void b; } });
  ba.position.z = -3.2; scene.add(ba); const f = lamina(tx, { ancho: 6.4 }); f.position.set(0, 3.0, 3.2); scene.add(f, piso(30, 0x1a1a1c, 0.35)); f.userData.u.gris.value = 0.15;
  scene.add(foco(0xffd9ac, 26, [-7, 1.2, 7], [-1, 3.4, -2], 0.7), foco(0xffb878, 15, [7, 1.2, 7], [1, 3.4, -2], 0.7), foco(0x6f8fe0, 80, [-9, 12, -2], [0, 4, -3], 0.8), foco(0xffe0b0, 9, [0, 0.6, 5], [0, 5, -2], 0.5), new THREE.HemisphereLight(0x6f86c0, 0x2a170c, 0.4), halo(0x2b3f7a, 14, [0, 6, -16], 0.3), polvo(500, [12, 9, 10], [0, 4, 2], 0xf2d3a0, 0.014, 0.5, 43));
  const cam = camino([{ t: a - 0.5, p: [0.5, 2.8, 9.3], m: [0.1, 3.0, 3.2], fov: 38 }, { t: k0, p: [0.1, 2.7, 9.0], m: [0, 3.2, 2.0], fov: 40 }, { t: k0 + 1.3, p: [-0.8, 2.0, 11.2], m: [0, 3.9, -2.5], fov: 44 }, { t: z + 0.5, p: [-2.4, 1.6, 10.2], m: [0, 4.1, -2.5], fov: 45 }]); v.dof = 0.25; v.bloom = 0.75; v.expo = 1.15; v.sube = 0.02;
  v.actualiza = (t) => { v.foco = cam(v.camera, t); cadaCuadro(v, t); const k = rampa(t, k0 - 0.1, k0 + 0.9); f.userData.u.op.value = 1 - k; f.visible = k < 0.99; f.position.z = 3.2 + 1.2 * k; }; return v;
};
