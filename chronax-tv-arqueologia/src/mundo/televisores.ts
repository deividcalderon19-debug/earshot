// Televisores por década, con la pantalla viva colocada sobre el cristal de cada modelo. Medidas en múltiplos de la altura del aparato.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { pantalla, type OpPantalla, type Pantalla } from "./pantalla";
import { pieza } from "./recursos";

export type Epoca = "60" | "70" | "90" | "plana" | "movil";
type Ficha = { x: number; y: number; w: number; h: number; z: number; bulto: number; esquina: number; lineas: number };
const F: Record<"60" | "70" | "90", Ficha> = {
  "60": { x: 0.007, y: 0.592, w: 0.752, h: 0.556, z: 0.497, bulto: 0.040, esquina: 5.2, lineas: 130 },
  "70": { x: -0.104, y: 0.425, w: 0.925, h: 0.645, z: 0.452, bulto: 0.056, esquina: 6.5, lineas: 140 },
  "90": { x: 0, y: 0.545, w: 0.838, h: 0.716, z: 0.415, bulto: 0.030, esquina: 16, lineas: 170 },
};
export type Tele = THREE.Group & { userData: { pantalla: Pantalla; centro: THREE.Vector3; ancho: number; alto: number } };
export const mate = (color: number, r = 0.8, m = 0, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: r, metalness: m, ...o });
const sombra = <T extends THREE.Object3D>(g: T) => { g.traverse((o) => { if (o instanceof THREE.Mesh && !(o.material instanceof THREE.ShaderMaterial)) o.castShadow = o.receiveShadow = true; }); return g; };

/** Quita los triángulos que sobresalen del mueble (el modelo trae una pieza suelta a un costado). */
const poda = (m: THREE.Group, tope: number) => { m.updateMatrixWorld(true); const a = new THREE.Vector3(); m.traverse((o) => { if (!(o instanceof THREE.Mesh) || !o.geometry.index) return; const g = o.geometry.clone(), P = g.attributes.position as THREE.BufferAttribute, I = g.index as THREE.BufferAttribute, q: number[] = []; for (let i = 0; i < I.count; i += 3) { let x = 0; for (let k = 0; k < 3; k++) { a.fromBufferAttribute(P, I.getX(i + k)).applyMatrix4(o.matrixWorld); x += a.x / 3; } if (Math.abs(x) < tope) q.push(I.getX(i), I.getX(i + 1), I.getX(i + 2)); } g.setIndex(q); o.geometry = g; }); };
/** `alto` es la altura del aparato; la pantalla recibe las tomas. */
export const tele = async (e: Epoca, alto: number, p: Omit<OpPantalla, "w" | "h">): Promise<Tele> => {
  const g = new THREE.Group() as Tele; let f: Ficha;
  if (e === "plana") {
    f = { x: 0, y: 0.58, w: 1.46, h: 0.82, z: 0.031, bulto: 0, esquina: 60, lineas: 200 }; const neg = mate(0x0b0c0e, 0.35, 0.4);
    const m = new THREE.Mesh(new RoundedBoxGeometry(1.5, 0.87, 0.055, 3, 0.012), neg); m.position.y = 0.58; const c = new THREE.Mesh(new RoundedBoxGeometry(0.09, 0.2, 0.04, 2, 0.01), neg); c.position.set(0, 0.09, -0.02); const b = new THREE.Mesh(new RoundedBoxGeometry(0.62, 0.022, 0.26, 3, 0.01), neg); b.position.y = 0.011; g.add(m, c, b);
  } else if (e === "movil") {
    f = { x: 0, y: 0.5, w: 0.455, h: 0.965, z: 0.0232, bulto: 0, esquina: 22, lineas: 300 }; const s = new THREE.Shape(), W = 0.245, H = 0.5, R = 0.062; s.moveTo(-W + R, -H); s.lineTo(W - R, -H); s.absarc(W - R, -H + R, R, -Math.PI / 2, 0, false); s.lineTo(W, H - R); s.absarc(W - R, H - R, R, 0, Math.PI / 2, false); s.lineTo(-W + R, H); s.absarc(-W + R, H - R, R, Math.PI / 2, Math.PI, false); s.lineTo(-W, -H + R); s.absarc(-W + R, -H + R, R, Math.PI, Math.PI * 1.5, false);
    const x = new THREE.ExtrudeGeometry(s, { depth: 0.03, bevelEnabled: true, bevelSize: 0.006, bevelThickness: 0.006, bevelSegments: 3, curveSegments: 14 }); x.translate(0, 0.5, -0.015); g.add(new THREE.Mesh(x, mate(0x24282b, 0.28, 0.85)));
    const cam = new THREE.Mesh(new THREE.CircleGeometry(0.0095, 20), new THREE.MeshBasicMaterial({ color: 0x020303 })); cam.position.set(0, 0.957, 0.0246); g.add(cam); for (const [y, h] of [[0.72, 0.07], [0.62, 0.045]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.008, h, 0.012), mate(0x2f3437, 0.3, 0.8)); b.position.set(0.253, y, 0); g.add(b); }
  } else {
    f = F[e]; const m = await pieza(e === "60" ? "tv60" : e === "70" ? "tv70" : "tv90", { alto: 1, giro: [0, e === "60" ? Math.PI : 0, 0], original: true, env: 0.55 }); if (e === "60") { m.position.x = -0.171; poda(m, 0.60); } g.add(m);
    if (e === "70") { const t = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.036, 0.02), mate(0x1b1714, 0.6)); t.position.set(-0.486, 0.045, 0.478); g.add(t); }
  }
  const s = await pantalla({ ...p, w: f.w, h: f.h, bulto: f.bulto, esquina: f.esquina, lineas: f.lineas, digital: e === "plana" || e === "movil" }); s.position.set(f.x, f.y, f.z); g.add(s); g.scale.setScalar(alto);
  sombra(g); g.userData = { pantalla: s, centro: new THREE.Vector3(f.x, f.y, f.z).multiplyScalar(alto), ancho: f.w * alto, alto: f.h * alto }; return g;
};
/** Luz que la pantalla arroja sobre el cuarto. */
export const resplandor = (s: Pantalla, pos: [number, number, number], mira: [number, number, number], pot: number, color = 0xbfd4e6, ang = 1.0) => {
  const l = new THREE.SpotLight(color, 0, 0, ang, 0.9, 1.6); l.position.set(...pos); l.target.position.set(...mira); const g = new THREE.Group(); g.add(l, l.target); g.userData.auto = (t: number) => { l.intensity = pot * s.userData.luz(t); }; g.userData.luz = l; return g;
};
