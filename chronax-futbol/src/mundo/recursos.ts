import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";

let url = (ruta: string) => ruta;
export const fijaRutas = (f: (ruta: string) => string) => { url = f; };
export const ruta = (r: string) => url(r);

const tex = new Map<string, Promise<THREE.Texture>>();
/** Textura compartida entre vistas. `dato` evita la conversión de color (normales y alturas). */
export const textura = (r: string, dato = false): Promise<THREE.Texture> => {
  const k = r + dato;
  if (!tex.has(k)) tex.set(k, new THREE.TextureLoader().loadAsync(url(r)).then((t) => {
    t.colorSpace = dato ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t;
  }));
  return tex.get(k) as Promise<THREE.Texture>;
};

const gltf = new Map<string, Promise<THREE.Group>>();
const cargaGlb = (n: string) => {
  if (!gltf.has(n)) gltf.set(n, new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url(`modelos/${n}.glb`)).then((g) => g.scene));
  return gltf.get(n) as Promise<THREE.Group>;
};

export type OpcionesPieza = { alto?: number; ancho?: number; giro?: [number, number, number]; tinte?: number; rugosidad?: number; brillo?: number; hundir?: number; metal?: number; dosCaras?: boolean; /** Conserva el material del modelo (metal, barniz, plástico) y refleja el entorno. */ original?: boolean; env?: number };
/** Carga un modelo, lo orienta, lo apoya en y = 0 y lo escala a la altura (o anchura) pedida. */
export const pieza = async (n: string, o: OpcionesPieza = {}): Promise<THREE.Group> => {
  const base = (await cargaGlb(n)).clone(true); const eje = new THREE.Group(); eje.add(base); eje.rotation.set(...(o.giro ?? [0, 0, 0]), "ZYX");
  base.traverse((m) => {
    if (!(m instanceof THREE.Mesh)) return;
    if (o.original) { if (!m.geometry.attributes.normal) m.geometry.computeVertexNormals(); for (const x of Array.isArray(m.material) ? m.material : [m.material]) { const y = x as THREE.MeshStandardMaterial; if (y.map) y.map.anisotropy = 4; y.envMapIntensity = o.env ?? 0.7; if (o.tinte) y.color.set(o.tinte); } m.castShadow = m.receiveShadow = true; return; }
    const a = m.material as THREE.MeshStandardMaterial; const mapa = a.map ?? a.emissiveMap ?? null; if (mapa) { mapa.colorSpace = THREE.SRGBColorSpace; mapa.anisotropy = 4; }
    if (!m.geometry.attributes.normal) m.geometry.computeVertexNormals();
    m.material = new THREE.MeshStandardMaterial({ map: mapa, vertexColors: !!m.geometry.attributes.color, color: o.tinte ?? (n === "piedrasol" ? 0xa9bbd0 : 0xffffff), roughness: o.rugosidad ?? 0.86, metalness: o.metal ?? 0, side: o.dosCaras === false ? THREE.FrontSide : THREE.DoubleSide, normalMap: a.normalMap ?? null });
    m.castShadow = m.receiveShadow = true;
  });
  const caja = new THREE.Box3().setFromObject(eje), c = caja.getCenter(new THREE.Vector3()), s = caja.getSize(new THREE.Vector3());
  const k = o.alto ? o.alto / s.y : o.ancho ? o.ancho / s.x : 1; const g = new THREE.Group(); const m = new THREE.Group();
  eje.position.set(-c.x, -caja.min.y - (o.hundir ?? 0) * s.y, -c.z); m.add(eje); m.scale.setScalar(k); g.add(m);
  g.userData.alto = s.y * k * (1 - (o.hundir ?? 0)); return g;
};

export const cargaAlturas = async (r: string): Promise<{ w: number; h: number; d: Uint8ClampedArray }> => {
  const img = new Image(); img.src = url(r); await img.decode(); const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
  const x = c.getContext("2d", { willReadFrequently: true }) as CanvasRenderingContext2D; x.drawImage(img, 0, 0); return { w: c.width, h: c.height, d: x.getImageData(0, 0, c.width, c.height).data };
};
