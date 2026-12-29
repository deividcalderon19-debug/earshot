// Piezas arquitectónicas paramétricas para las reconstrucciones interpretativas.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { azar } from "../lib/tiempo";

type P2 = [number, number];
/** Cuerpo de planta rectangular cuyo contorno sigue un perfil [saliente, altura] en las cuatro caras. */
export const cuerpo = (w: number, d: number, perfil: P2[], y0 = 0, tapa = true): THREE.BufferGeometry => {
  const pos: number[] = [], uv: number[] = []; const esq = (s: number): P2[] => [[-w / 2 - s, d / 2 + s], [w / 2 + s, d / 2 + s], [w / 2 + s, -d / 2 - s], [-w / 2 - s, -d / 2 - s]];
  let v = 0;
  for (let i = 0; i < perfil.length - 1; i++) {
    const [s0, a] = perfil[i], [s1, b] = perfil[i + 1], A = esq(s0), B = esq(s1), dv = Math.hypot(s1 - s0, b - a);
    for (let k = 0; k < 4; k++) {
      const l = (k + 1) % 4, p = [A[k], A[l], B[l], B[k]], ys = [a, a, b, b], L = Math.hypot(A[l][0] - A[k][0], A[l][1] - A[k][1]);
      for (const j of [0, 1, 2, 0, 2, 3]) { pos.push(p[j][0], ys[j] + y0, p[j][1]); uv.push((j === 1 || j === 2 ? L : 0) * 0.5, (v + (j > 1 ? dv : 0)) * 0.5); }
    }
    v += dv;
  }
  if (tapa) { const [s, y] = perfil[perfil.length - 1], E = esq(s); for (const j of [0, 1, 2, 0, 2, 3]) { pos.push(E[j][0], y + y0, E[j][1]); uv.push(E[j][0] * 0.5, E[j][1] * 0.5); } }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.computeVertexNormals(); return g;
};
export const caja = (w: number, h: number, d: number, x: number, y: number, z: number, ry = 0): THREE.BufferGeometry => { const g = new THREE.BoxGeometry(w, h, d).toNonIndexed(); const u = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * Math.max(w, d) * 0.5, u.getY(i) * h * 0.5); if (ry) g.rotateY(ry); g.translate(x, y + h / 2, z); return g; };
/** Escalinata en la cara +z con alfardas: sube `h` y avanza `f`. */
export const escalera = (w: number, h: number, f: number, n: number, x: number, y: number, z: number, alf = 0.12): THREE.BufferGeometry[] => {
  const g: THREE.BufferGeometry[] = []; for (let i = 0; i < n; i++) { const a = (h * (i + 1)) / n, prof = f * (1 - i / n); g.push(caja(w, h / n, prof, x, y + a - h / n, z + prof / 2)); }
  if (alf) for (const s of [-1, 1]) { const q = new THREE.Shape(); const e = 0.05 * h; q.moveTo(0, 0); q.lineTo(f + e, 0); q.lineTo(f + e, e * 1.2); q.lineTo(0, h + e); q.closePath(); const b = new THREE.ExtrudeGeometry(q, { depth: alf, bevelEnabled: false }); b.rotateY(-Math.PI / 2); b.translate(x + s * (w / 2 + alf / 2) + alf / 2, y, z); g.push(b); }
  return g;
};
export const une = (gs: THREE.BufferGeometry[]) => { const l = gs.map((g) => { const x = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(x.attributes)) if (!["position", "normal", "uv"].includes(k)) x.deleteAttribute(k); return x; }); const m = mergeGeometries(l); if (!m) throw new Error("geometrías incompatibles"); return m; };

/** Piedra o estuco con textura procedural en espacio de objeto. */
export const piedra = (color: number, o: { rug?: number; grano?: number; hiladas?: number; mancha?: number } = {}) => {
  const m = new THREE.MeshStandardMaterial({ color, roughness: o.rug ?? 0.9, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vP; varying vec3 vN2;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvP=(modelMatrix*vec4(position,1.)).xyz; vN2=normalize(mat3(modelMatrix)*normal);");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
      varying vec3 vP; varying vec3 vN2; float hq(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
      float nq(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hq(i),hq(i+vec3(1,0,0)),f.x),mix(hq(i+vec3(0,1,0)),hq(i+vec3(1,1,0)),f.x),f.y),mix(mix(hq(i+vec3(0,0,1)),hq(i+vec3(1,0,1)),f.x),mix(hq(i+vec3(0,1,1)),hq(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
      .replace("#include <color_fragment>", `#include <color_fragment>
      float g1=nq(vP*${(o.grano ?? 3).toFixed(2)}), g2=nq(vP*${((o.grano ?? 3) * 5).toFixed(2)}), g3=nq(vP*vec3(1.6,.35,1.6)); diffuseColor.rgb*=mix(1.,.62+.55*g1+.22*g2,${(o.mancha ?? 1).toFixed(2)}); diffuseColor.rgb*=1.-.28*smoothstep(.45,.85,g3)*(1.-abs(vN2.y));
      ${o.hiladas ? `{ float H=${o.hiladas.toFixed(3)}; float u=abs(vN2.x)>abs(vN2.z)?vP.z:vP.x; float fy=floor(vP.y/H); vec2 b=vec2(u/(H*2.1)+hq(vec3(fy,1.,2.))*7.,vP.y/H); vec2 f=fract(b); float jt=min(min(f.x,1.-f.x)*2.1,min(f.y,1.-f.y)); float mm=(1.-smoothstep(.02,.09,jt))*(1.-abs(vN2.y)); diffuseColor.rgb*=1.-.45*mm; diffuseColor.rgb*=.86+.28*hq(vec3(floor(b),3.)); }` : ""}`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>\n{ float e=.012; vec3 q=vP*${((o.grano ?? 3) * 4).toFixed(2)}; float b0=nq(q); vec3 gr=vec3(nq(q+vec3(e*9.,0,0))-b0,nq(q+vec3(0,e*9.,0))-b0,nq(q+vec3(0,0,e*9.))-b0); normal=normalize(normal-(viewMatrix*vec4(gr,0.)).xyz*1.1); }`);
  };
  m.customProgramCacheKey = () => `piedra${o.grano ?? 3}|${o.hiladas ?? 0}|${o.mancha ?? 1}`;
  return m;
};
export const malla = (g: THREE.BufferGeometry, m: THREE.Material | THREE.Material[], sombra = true) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = sombra; return o; };

// ── Perfiles ────────────────────────────────────────────────────────────────
/** Talud y tablero teotihuacano: muro inclinado corto y tablero enmarcado que vuela sobre él. */
export const perfilTalud = (h: number): P2[] => { const t = h * 0.36, e = h * 0.2, v = e * 0.45, m = h * 0.095, r = h * 0.055; return [[0, 0], [-e, t], [-e + v, t], [-e + v, t + m], [-e + v - r, t + m], [-e + v - r, h - m], [-e + v, h - m], [-e + v, h]]; };
const marco = (w: number, d: number, h: number, y0: number, s: number): THREE.BufferGeometry[] => { // montantes del tablero en las esquinas
  const t = h * 0.36, e = h * 0.2, v = e * 0.45, m = h * 0.095, r = h * 0.055, W = w / 2 - e + v + s, D = d / 2 - e + v + s, a = m * 1.05, o: THREE.BufferGeometry[] = [];
  for (const x of [-1, 1]) for (const z of [-1, 1]) o.push(caja(a, h - t - 2 * m, a, x * (W - a / 2), y0 + t + m, z * (D - a / 2))); void r; return o;
};
export const taludTablero = (w: number, d: number, h: number, n: number, y0 = 0, retiro = 0.62): { g: THREE.BufferGeometry; w: number; d: number; y: number } => {
  const g: THREE.BufferGeometry[] = []; let W = w, D = d, y = y0; for (let i = 0; i < n; i++) { g.push(cuerpo(W, D, perfilTalud(h), y), ...marco(W, D, h, y, 0)); y += h; W -= h * retiro * 2; D -= h * retiro * 2; } return { g: une(g), w: W, d: D, y };
};
/** Tablero de doble escapulario (Monte Albán): dos bandas superpuestas que cuelgan sin moldura inferior. */
export const dobleEscapulario = (w: number, d: number, h: number, y0 = 0, hueco = 0): THREE.BufferGeometry => {
  const t = h * 0.42, e = h * 0.17, g = [cuerpo(w, d, [[0, 0], [-e, t], [-e, h]], y0)]; const W = w / 2 - e, D = d / 2 - e, s1 = h * 0.045, s2 = h * 0.1;
  const cara = (L: number, dist: number, ry: number, hu: number) => {
    const c = Math.cos(ry), s = Math.sin(ry); const pon = (x0: number, x1: number, y1: number, y2: number, sal: number) => { const b = caja(x1 - x0, y2 - y1, sal, (x0 + x1) / 2, y0 + y1, dist + sal / 2); void c; void s; b.rotateY(ry); g.push(b); };
    const alto = h - t, tramos: P2[] = hu ? [[-L - s2, -hu / 2], [hu / 2, L + s2]] : [[-L - s2, L + s2]];
    for (const [a, b] of tramos) {
      pon(a, b, h - alto * 0.42, h, s1); pon(a, b, h - alto * 0.24, h, s2);                                      // bandas horizontales
      const k = Math.max(1, Math.round((b - a) / (h * 1.5))), an = h * 0.3; for (let i = 0; i <= k; i++) { const x = a + ((b - a - an) * i) / k; pon(x, x + an, t + alto * 0.1, h, s1); pon(x + an * 0.16, x + an * 0.84, t + alto * 0.3, h, s2); }  // piezas colgantes
    }
  };
  cara(W, D, 0, hueco); cara(W, D, Math.PI, 0); cara(D, W, Math.PI / 2, 0); cara(D, W, -Math.PI / 2, 0); return une(g);
};
/** Moldura de delantal maya: muro remetido bajo un faldón inclinado que sobresale. */
export const perfilDelantal = (h: number): P2[] => [[0, 0], [-h * 0.07, h * 0.5], [h * 0.035, h * 0.5], [h * 0.02, h * 0.56], [-h * 0.13, h]];
export const delantal = (w: number, d: number, h: number, n: number, y0 = 0, retiro = 0.3): { g: THREE.BufferGeometry; w: number; d: number; y: number } => {
  const g: THREE.BufferGeometry[] = []; let W = w, D = d, y = y0; for (let i = 0; i < n; i++) { g.push(cuerpo(W, D, perfilDelantal(h), y), cuerpo(W - h * 0.5, D + h * 0.09, perfilDelantal(h), y)); y += h; W -= h * retiro * 2; D -= h * retiro * 2; } return { g: une(g), w: W, d: D, y };
};
/** Casas y patios menores para llenar el entorno urbano. */
export const caserio = (n: number, sem: number, sitio: (r: () => number) => [number, number, number, number] | null, m: THREE.Material) => {
  const r = azar(sem), o = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), m, n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color(); let k = 0, tope = n * 30;
  while (k < n && tope-- > 0) { const s = sitio(r); if (!s) continue; const [x, z, e, y] = s; M.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(e * (0.7 + r() * 0.9), e * (0.32 + r() * 0.3), e * (0.7 + r() * 0.9))); o.setMatrixAt(k, M); o.setColorAt(k, c.setHSL(0.07 + r() * 0.04, 0.12 + r() * 0.2, 0.55 + r() * 0.3)); k++; }
  o.count = k; o.castShadow = o.receiveShadow = true; return o;
};
