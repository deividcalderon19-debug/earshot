// Fotografías en el espacio: relieve de profundidad para los retratos y recortes con alfa para las piezas.
import * as THREE from "three";
import { textura } from "./recursos";
import { lamina, type OpLamina } from "./util";

/** Fotografía con mapa de profundidad: al mover la cámara, lo cercano se separa del fondo. */
export const foto = async (k: string, o: OpLamina & { plana?: boolean } = {}) => { const [t, h] = await Promise.all([textura(`img/${k}.jpg`), o.plana ? null : textura(`img/${k}_h.jpg`, true)]); return lamina(t, { ...o, ...(h ? { altura: h, rel: o.rel ?? 0.45 } : {}) }); };
/** Pieza fotografiada, recortada de su fondo. */
export const recorte = async (k: string, o: OpLamina = {}) => { const t = await textura(`img/${k}.png`); return lamina(t, { alfa: true, ...o }); };
/** Marco de papel amate detrás de una lámina. */
export const soporte = (l: THREE.Object3D & { userData: { w: number; h: number; u?: { rel: { value: number } } } }, m = 0.06, color = 0x9b7a4a) => { const { w, h } = l.userData; const c = new THREE.Mesh(new THREE.BoxGeometry(w + m * 2, h + m * 2, 0.05), new THREE.MeshStandardMaterial({ color, roughness: 0.95 })); c.position.z = -0.03 - 0.5 * (l.userData.u?.rel.value ?? 0); c.castShadow = true; return c; };
