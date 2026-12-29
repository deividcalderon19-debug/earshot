// Modelos propios del reel: camisetas con fotografía proyectada, balones, estadio, cancha mesoamericana, marcador de piedra y greca.
import * as THREE from "three";
import { azar, lim, suave } from "../lib/tiempo";
import { caja, malla as mallaP, piedra, une } from "./arquitectura";
import { hornea, persona, publico, type OpPersona, type Pose } from "./personas";
import { pieza, textura } from "./recursos";
import { V } from "./util";
import { barra, box, cil, est, junta, lienzo, malla } from "./utileria";

// ── Disolución ──────────────────────────────────────────────────────────────
/** La pieza se deshace en granos con un borde incandescente: 0 completa, 1 desaparecida. */
export const disuelve = (o: THREE.Object3D, k: { value: number }, esc = 3, sello = "") => o.traverse((x) => {
  if (!(x instanceof THREE.Mesh)) return; const m = x.material as THREE.MeshStandardMaterial, previo = m.onBeforeCompile, clave = m.customProgramCacheKey?.() ?? "";
  m.onBeforeCompile = (s, r) => { previo?.call(m, s, r); s.uniforms.kd = k; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vD;").replace("#include <project_vertex>", "#include <project_vertex>\nvD=(modelMatrix*vec4(transformed,1.)).xyz;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>\nvarying vec3 vD; uniform float kd; float hd(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));} float nd(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hd(i),hd(i+vec3(1,0,0)),f.x),mix(hd(i+vec3(0,1,0)),hd(i+vec3(1,1,0)),f.x),f.y),mix(mix(hd(i+vec3(0,0,1)),hd(i+vec3(1,0,1)),f.x),mix(hd(i+vec3(0,1,1)),hd(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
      .replace("#include <clipping_planes_fragment>", `#include <clipping_planes_fragment>\nfloat gd=nd(vD*${esc.toFixed(2)})*.6+nd(vD*${(esc * 4).toFixed(2)})*.4; float ud=kd*1.24-.12; if(gd<ud) discard;`).replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(3.2,1.7,.5)*smoothstep(.07,.0,gd-ud)*step(.001,kd);"); };
  m.customProgramCacheKey = () => `${clave}|disuelve${esc}${sello}`; m.needsUpdate = true;
});

// ── Camisetas ───────────────────────────────────────────────────────────────
export type Camiseta = THREE.Group & { userData: { k: { value: number }; barre: { value: number }; corte: { value: THREE.Vector2 } } };
/** Prenda de geometría genérica. `tex` se proyecta de frente (lado 1) o por la espalda (lado -1) en el plano canónico x ±0.55, y -0.05…1.05; el resto lleva el color base. */
export const camiseta = async (o: { tex: THREE.Texture | string; lado?: 1 | -1; color: number; borde?: number; alto?: number; brillo?: number }): Promise<Camiseta> => {
  const t = typeof o.tex === "string" ? await textura(o.tex) : o.tex, lado = o.lado ?? 1, g = (await pieza("camiseta", { alto: 1 })) as unknown as Camiseta; t.anisotropy = 8; const k = { value: 1 }, barre = { value: -1 }, corte = { value: new THREE.Vector2(0, 0) };
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.82, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { tj: { value: t }, base: { value: new THREE.Color(o.color) }, kj: k, barre, corte, bri: { value: o.brillo ?? 1 } });
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vC, vNo; varying float vX;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvC=position; vNo=normal; vX=(modelMatrix*vec4(position,1.)).x;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vC, vNo; varying float vX; uniform sampler2D tj; uniform vec3 base; uniform float kj, barre, bri; uniform vec2 corte;").replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\nif((vX-corte.x)*corte.y>0.) discard;")
      .replace("#include <color_fragment>", `#include <color_fragment>
        vec2 uj=vec2((vC.x*${lado.toFixed(1)}+.55)/1.1,(vC.y+.05)/1.1); vec3 no=normalize(vNo); float cara=smoothstep(.02,.32,no.z*${lado.toFixed(1)}); float tr=.93+.07*sin(vC.y*900.)*sin(vC.x*900.);
        vec3 bj=base*tr; vec3 cj=mix(bj,texture2D(tj,uj).rgb*bri,cara*kj); if(!gl_FrontFacing) cj=bj*.35; diffuseColor.rgb=cj;`)
      .replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\nfloat lb=exp(-pow((vC.y+vC.x*.25-barre)*9.,2.)); totalEmissiveRadiance+=diffuseColor.rgb*lb*1.6+vec3(.5,.34,.1)*lb*.25;");
  };
  m.customProgramCacheKey = () => `camiseta${lado}`;
  g.traverse((x) => { if (x instanceof THREE.Mesh) { x.material = m; x.castShadow = x.receiveShadow = true; } }); g.scale.setScalar(o.alto ?? 1); g.userData.k = k; g.userData.barre = barre; g.userData.corte = corte; return g;
};
/** Punto del plano canónico (px de 0 a 900, como en tools/camiseta.py) en coordenadas de la prenda de altura 1. */
export const enCamiseta = (x: number, y: number, z = 0.2, lado: 1 | -1 = 1) => V(lado * ((x / 900) * 1.1 - 0.55), 1.05 - (y / 900) * 1.1, lado * z);

// ── Balones ─────────────────────────────────────────────────────────────────
export type Balon = "azteca" | "loxus" | "clasico";
export const balon = async (tipo: Balon, r = 1, brillo = 1) => {
  const [t, b] = await Promise.all([textura(`tex/balon_${tipo}.jpg`), textura("tex/balon_r.jpg", true)]); t.anisotropy = 8; const m = new THREE.MeshStandardMaterial({ map: t, bumpMap: b, bumpScale: 2.2, roughness: tipo === "clasico" ? 0.48 : 0.34, envMapIntensity: 0.9 }); m.color.setScalar(brillo);
  const g = malla(new THREE.SphereGeometry(r, 96, 64), m); return g as THREE.Mesh<THREE.SphereGeometry, THREE.MeshStandardMaterial>;
};
/** Orientación en la que el balón Azteca muestra la cara que aparece en la fotografía original. */
export const FRENTE_AZTECA = new THREE.Quaternion(0.9353, 0.2848, -0.1498, -0.1475);

// ── Marcador de piedra ──────────────────────────────────────────────────────
/** Anillo de juego de pelota: la cara lleva la fotografía frontal de un marcador de Chichén Itzá; el canto, piedra. */
export const marcador = async (r = 1) => {
  const t = await textura("img/anillo.jpg"); const g = new THREE.LatheGeometry([[0.45, -0.13], [0.93, -0.13], [1, -0.08], [1, 0.08], [0.93, 0.13], [0.45, 0.13], [0.42, 0.06], [0.42, -0.06], [0.45, -0.13]].map(([x, y]) => new THREE.Vector2(x, y)), 120).rotateX(Math.PI / 2); g.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95 });
  m.onBeforeCompile = (s) => {
    s.uniforms.tj = { value: t }; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vC, vNo;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvC=position; vNo=normal;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vC, vNo; uniform sampler2D tj;").replace("#include <color_fragment>", `#include <color_fragment>
      vec2 q=vC.xy*vec2(sign(vC.z),1.)*vec2(.408,.412)+vec2(.462,.510); vec3 f=texture2D(tj,q).rgb; f=mix(vec3(dot(f,vec3(.34,.5,.16))),f,.35)*vec3(1.30,1.12,.92)*1.5; vec3 b=vec3(.23,.19,.15)*(.8+.4*fract(sin(dot(floor(vC.xy*40.),vec2(12.9,78.2)))*43758.5)); diffuseColor.rgb=mix(b,f,smoothstep(.45,.85,abs(vNo.z)));`);
  };
  m.customProgramCacheKey = () => "marcador"; const o = malla(g, m); o.scale.setScalar(r); return o;
};

// ── Greca escalonada ────────────────────────────────────────────────────────
const GRECA = ["....XXXXX.", "....X...X.", "...XX.X.X.", "..XXX.XXX.", ".XXXX.....", "XXXXXXXXXX"];
/** Celdas de la greca escalonada (xicalcoliuhqui): escalera y gancho. */
export const celdasGreca = () => GRECA.flatMap((f, j) => [...f].flatMap((c, i) => (c === "X" ? [[i, GRECA.length - 1 - j] as [number, number]] : [])));
export const ANCHO_GRECA = 10, ALTO_GRECA = 6;
/** Franja de grecas en relieve. Cada celda es un bloque de piedra que puede encajarse por separado. */
export const franjaGreca = (n: number, l = 0.1, fondo = 0.09, mat: THREE.Material = piedra(0xc9b28a, { grano: 7 })) => {
  const cs = celdasGreca(), im = new THREE.InstancedMesh(new THREE.BoxGeometry(l * 0.965, l * 0.965, fondo), mat, cs.length * n), M = new THREE.Matrix4(), q = new THREE.Quaternion(), P: [number, number, number][] = []; for (let k = 0; k < n; k++) for (const [i, j] of cs) P.push([(k * ANCHO_GRECA + i - (n * ANCHO_GRECA - 1) / 2) * l, (j - (ALTO_GRECA - 1) / 2) * l, k + (i + j) / 16]);
  im.castShadow = im.receiveShadow = true; im.frustumCulled = false; const pon = (k: number) => P.forEach(([x, y, o], i) => { const u = suave(lim(k * (n + 1.6) - o)); M.compose(V(x * (1 + 0.5 * (1 - u)), y * (1 + 0.8 * (1 - u)), (1 - u) * 1.6), q.setFromEuler(new THREE.Euler((1 - u) * 2.2, (1 - u) * -1.7, 0)), V(u + 0.0001, u + 0.0001, u + 0.0001)); im.setMatrixAt(i, M); }); pon(1); return { m: im, pon: (k: number) => { pon(k); im.instanceMatrix.needsUpdate = true; } };
};
/** Dibuja una franja de grecas en un lienzo 2D. */
export const pintaGreca = (x: CanvasRenderingContext2D, x0: number, y0: number, l: number, n: number, color: string, espejo = false) => { x.fillStyle = color; for (let k = 0; k < n; k++) for (const [i, j] of celdasGreca()) { const X = x0 + (k * ANCHO_GRECA + (espejo ? ANCHO_GRECA - 1 - i : i)) * l; x.fillRect(X, y0 + (ALTO_GRECA - 1 - j) * l, l + 0.6, l + 0.6); } };

// ── Césped ──────────────────────────────────────────────────────────────────
/** Campo de juego reglamentario visto desde arriba (105 × 68 m), con franjas de corte. */
export const texturaCampo = (tierra = false) => lienzo(2100, 1360, (x) => {
  const r = azar(5); for (let i = 0; i < 14; i++) { x.fillStyle = tierra ? (i % 2 ? "#a4784a" : "#9b7044") : i % 2 ? "#2f7d36" : "#256b2d"; x.fillRect(i * 150, 0, 150, 1360); } for (let i = 0; i < 26000; i++) { x.fillStyle = `rgba(${r() > 0.5 ? "255,255,200" : "0,20,0"},${0.05 * r()})`; x.fillRect(r() * 2100, r() * 1360, 3, 5); }
  if (tierra) return; x.strokeStyle = "rgba(245,248,240,.95)"; x.lineWidth = 5; const m = 20; x.strokeRect(6, 6, 2088, 1348); x.beginPath(); x.moveTo(1050, 0); x.lineTo(1050, 1360); x.stroke(); x.beginPath(); x.arc(1050, 680, 9.15 * m, 0, 7); x.stroke(); x.fillStyle = "#f3f6ee"; x.beginPath(); x.arc(1050, 680, 8, 0, 7); x.fill();
  for (const s of [0, 1]) { const X = (d: number) => (s ? 2100 - d * m : d * m); x.strokeRect(Math.min(X(0), X(16.5)), 680 - 20.15 * m, 16.5 * m, 40.3 * m); x.strokeRect(Math.min(X(0), X(5.5)), 680 - 9.16 * m, 5.5 * m, 18.32 * m); x.beginPath(); x.arc(X(11), 680, 7, 0, 7); x.fill(); x.beginPath(); const a = 0.925; if (s) x.arc(X(11), 680, 9.15 * m, Math.PI - a, Math.PI + a); else x.arc(X(11), 680, 9.15 * m, -a, a); x.stroke(); }
});

// ── Estadio Azteca ──────────────────────────────────────────────────────────
const A0 = 6.3, B0 = 4.7, AN = 6.9;
const elipse = (th: number, ro: number, y: number) => V(Math.cos(th) * (A0 + ro * AN), y, Math.sin(th) * (B0 + ro * AN));
const tramo = (r0: number, h0: number, r1: number, h1: number, n = 220, m = 1) => { const g = new THREE.PlaneGeometry(1, 1, n, m), p = g.attributes.position as THREE.BufferAttribute, u = g.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const k = 1 - u.getY(i), v = elipse(u.getX(i) * Math.PI * 2, r0 + (r1 - r0) * k, h0 + (h1 - h0) * k); p.setXYZ(i, v.x, v.y, v.z); u.setY(i, k); } g.computeVertexNormals(); return g; };
export type Estadio = THREE.Group & { userData: { pon: (k: number) => void; gente: { value: number } } };
/** Maqueta interpretativa del Estadio Azteca (1 unidad = 10 m). `pon(k)` lo levanta de 0 a 1: trazo, marcos de concreto, gradas y cubierta. */
export const estadioAzteca = (): Estadio => {
  const g = new THREE.Group() as Estadio, gente = { value: 0 }, partes: { u: { value: number }; a: number; b: number }[] = [];
  const barrido = (m: THREE.MeshStandardMaterial, a: number, b: number, asientos = 0) => { const u = { value: 1 }; partes.push({ u, a, b }); m.side = THREE.DoubleSide; m.onBeforeCompile = (s) => {
    s.uniforms.ka = u; s.uniforms.gen = gente; s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vA;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvA=uv;");
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec2 vA; uniform float ka, gen; float ha(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }").replace("#include <clipping_planes_fragment>", "#include <clipping_planes_fragment>\n{ float an=abs(vA.x-.5)*2.; if(1.-an>ka*1.04) discard; }")
      .replace("#include <color_fragment>", asientos ? `#include <color_fragment>\n vec2 c=vec2(vA.x*${(asientos * 26).toFixed(1)},vA.y*${(asientos * 0.11).toFixed(1)}); float pas=smoothstep(.035,.06,abs(fract(vA.x*44.)-.5)); vec2 id=floor(c); float h1=ha(id), h2=ha(id+7.3); vec3 as=mix(vec3(.30,.29,.27),vec3(.42,.40,.36),step(.5,fract(c.y))); vec3 ge=h1<.55?vec3(.03,.36,.17):h1<.74?vec3(.82,.82,.78):h1<.87?vec3(.62,.05,.05):vec3(.12,.10,.09); ge*=.55+.7*h2; diffuseColor.rgb=mix(vec3(.50,.48,.44),mix(as,ge,gen*step(h2,.93)),pas);` : "#include <color_fragment>"); }; m.customProgramCacheKey = () => `barrido${asientos}`; return m; };
  const con = (c = 0xb3ada2) => est(c, 0.92); const T: [number, number, number, number, number, number, number][] = [[0.05, 0.12, 0.37, 1.10, 0.34, 0.56, 90], [0.36, 1.50, 0.66, 2.70, 0.44, 0.68, 90], [0.60, 3.05, 0.95, 4.65, 0.54, 0.80, 110]];
  for (const [r0, h0, r1, h1, a, b, n] of T) { g.add(malla(tramo(r0, h0, r1, h1, 260, 2), barrido(con(), a, b, n))); g.add(malla(tramo(r0, h0 - 0.42, r0, h0 + 0.06), barrido(con(0xd8d2c4), a, b))); g.add(malla(tramo(r0, h0 - 0.18, r1, h1 - 0.24), barrido(con(0x5b564f), a, b))); }
  g.add(malla(tramo(0.50, 5.42, 1.05, 5.02), barrido(con(0xd9d5cb), 0.74, 1)), malla(tramo(0.50, 5.30, 1.05, 4.86), barrido(con(0x6a655c), 0.74, 1)), malla(tramo(0.50, 5.28, 0.50, 5.46), barrido(con(0xf2eee2), 0.74, 1)), malla(tramo(1.05, 4.84, 1.05, 5.06), barrido(con(0xf2eee2), 0.74, 1)));
  g.add(malla(tramo(0.99, 1.45, 1.13, 1.45), barrido(con(0x9a958a), 0.4, 0.62)), malla(tramo(0.99, 2.95, 1.12, 2.95), barrido(con(0x9a958a), 0.46, 0.66)));
  // marcos de concreto: columna exterior inclinada, travesaños bajo cada grada y ménsula de la cubierta
  const N = 84, columna = une([caja(0.13, 4.95, 0.52, 0, 2.47, 0)]), viga = new THREE.BoxGeometry(0.12, 0.20, 1), mc = con(0xc2bcb0), col = new THREE.InstancedMesh(columna, mc, N), vig = new THREE.InstancedMesh(viga, con(0x8d877c), N * 4); for (const i of [col, vig]) { i.castShadow = i.receiveShadow = true; i.frustumCulled = false; g.add(i); }
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), cero = V(1e-4, 1e-4, 1e-4), Z = V(0, 0, 1), TR: [number, number, number, number][] = [[0.14, 0.0, 1.02, 1.42], [0.40, 1.05, 1.02, 2.92], [0.62, 2.62, 1.02, 4.4], [0.52, 5.24, 1.05, 4.78]];
  const trazo = new THREE.Group(), or = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xe3bd6a).multiplyScalar(1.8), transparent: true }); for (const ro of [0.03, 0.36, 0.6, 1.04]) { const c = new THREE.CatmullRomCurve3(Array.from({ length: 90 }, (_, i) => elipse((i / 90) * Math.PI * 2, ro, 0.03)), true); trazo.add(new THREE.Mesh(new THREE.TubeGeometry(c, 240, 0.02, 5, true), or)); } g.add(trazo);
  const cam = new THREE.Mesh(new THREE.PlaneGeometry(10.5, 6.8).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ map: texturaCampo(), roughness: 0.95 })); cam.position.y = 0.02; cam.receiveShadow = true; const orilla = malla(tramo(-0.2, 0.0, 0.06, 0.0), est(0x2d5a2c, 0.95)); g.add(cam, orilla);
  // grúas de pluma
  const gruas = [0.9, 2.6, 4.3].map((th) => { const h = new THREE.Group(), p = elipse(th, 1.25, 0); h.add(malla(junta([barra([-0.12, 0, 0], [-0.12, 7, 0], 0.03), barra([0.12, 0, 0], [0.12, 7, 0], 0.03), ...Array.from({ length: 14 }, (_, i) => barra([i % 2 ? -0.12 : 0.12, i * 0.5, 0], [i % 2 ? 0.12 : -0.12, i * 0.5 + 0.5, 0], 0.018))]), est(0xb4532f, 0.6, 0.3))); const br = new THREE.Group(); br.position.y = 6.6; br.add(malla(junta([barra([0, 0, 0], [0, 1.6, 4.2], 0.035), barra([0, 0.4, 0], [0, 1.75, 4.2], 0.025), barra([0, 1.6, 4.2], [0, -1.2, 4.2], 0.010), box(0.4, 0.3, 0.3, 0, -1.3, 4.2)]), est(0xb4532f, 0.6, 0.3))); h.add(br); h.position.copy(p); h.lookAt(0, 0, 0); h.userData.br = br; g.add(h); return h; });
  g.userData = { gente, pon: (k) => {
    for (const p of partes) p.u.value = lim((k - p.a) / (p.b - p.a)); or.opacity = lim(k / 0.08) * (1 - 0.92 * lim((k - 0.8) / 0.2)); trazo.scale.setScalar(0.6 + 0.4 * suave(k / 0.12)); (cam.material as THREE.MeshStandardMaterial).color.setScalar(0.25 + 0.75 * lim((k - 0.85) / 0.15));
    for (let i = 0; i < N; i++) { const th = ((i + 0.5) / N) * Math.PI * 2, an = 1 - Math.abs((i + 0.5) / N - 0.5) * 2, u = suave((k - 0.10 - an * 0.26) / 0.12), p = elipse(th, 1.03, 0), dir = V(-p.x, 0, -p.z).normalize(); q.setFromUnitVectors(Z, dir); const inc = new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), -0.045); M.compose(p, q.clone().multiply(inc), u > 0 ? V(1, u, 1) : cero); col.setMatrixAt(i, M);
      TR.forEach(([r0, h0, r1, h1], j) => { const w = suave((k - (j === 3 ? 0.62 : 0.20 + j * 0.06) - an * 0.24) / 0.1), a = elipse(th, r0, h0), b = elipse(th, r1, h1), L = a.distanceTo(b); M.compose(b.clone().lerp(a, w * 0.5), new THREE.Quaternion().setFromUnitVectors(Z, a.clone().sub(b).normalize()), w > 0 ? V(1, 1, L * w) : cero); vig.setMatrixAt(i * 4 + j, M); }); }
    col.instanceMatrix.needsUpdate = vig.instanceMatrix.needsUpdate = true; gruas.forEach((h, i) => { const s = lim(k / 0.15) * (1 - suave((k - 0.93) / 0.07)); h.scale.setScalar(Math.max(s, 1e-4)); (h.userData.br as THREE.Group).rotation.y = Math.sin(k * 9 + i * 2) * 0.7; });
  } }; g.userData.pon(1); return g;
};

// ── Cancha mesoamericana ────────────────────────────────────────────────────
const JUEGO: Pose[] = [
  { torso: [16, 26, -14], bi: [52, 44, 60], bd: [24, 52, 70], pi: [48, 8, 62], pd: [-14, 14, 26], baja: 0.09 }, { torso: [22, -18, 10], bi: [20, 58, 40], bd: [64, 30, 50], pi: [20, 16, 44], pd: [36, 14, 60], baja: 0.12 },
  { torso: [10, 12, 0], bi: [40, 30, 70], bd: [40, 30, 70], pi: [30, 14, 50], pd: [30, 14, 50], baja: 0.08 }, { torso: [30, 0, 18], bi: [70, 40, 20], bd: [10, 60, 30], pi: [70, 10, 88], pd: [6, 20, 50], baja: 0.2 },
];
/** Jugador genérico con faldellín, faja gruesa de cadera y rodilleras. */
export const jugador = (i: number, color: number) => {
  const p = persona({ prenda: "maxtlatl", abajo: color, pose: JUEGO[i % 4], alto: 1.66, piel: 0x7d4c30, peinado: "largo" }); const faja = malla(new THREE.TorusGeometry(0.168, 0.046, 10, 26).rotateX(Math.PI / 2), est(0x6b4a2a, 0.8)); faja.scale.set(1, 1.5, 0.76); faja.position.y = 0.05; p.userData.tronco.add(faja); const pen = malla(junta([box(0.012, 0.30, 0.10, 0, 0.30, -0.08), box(0.012, 0.24, 0.10, 0.05, 0.28, -0.08), box(0.012, 0.24, 0.10, -0.05, 0.28, -0.08)]), est(i % 2 ? 0x2f9a6a : 0xb03a24, 0.8)); p.userData.cuello.add(pen); return hornea(p);
};
export type Cancha = THREE.Group & { userData: { bola: THREE.Mesh; mueve: (t: number) => void; aros: THREE.Object3D[] } };
/** Reconstrucción genérica de una cancha en forma de I: banquetas, taludes, muros con marcador, cabezales y templos. No corresponde a un sitio concreto. */
export const cancha = async (o: { gente?: boolean } = {}): Promise<Cancha> => {
  const g = new THREE.Group() as Cancha, cal = piedra(0xcdb893, { grano: 2, hiladas: 0.34 }), roja = piedra(0x9c3b26, { grano: 2 }), pisoM = piedra(0xb89c72, { grano: 1.2, mancha: 0.7 }), L = 13, B = 2.1, ps: THREE.BufferGeometry[] = [], rs: THREE.BufferGeometry[] = [];
  const talud = (s: number) => { const f = new THREE.Shape([[B, 0], [B, 0.42], [B + 0.75, 0.46], [B + 2.0, 1.35], [B + 2.0, 3.05], [B + 2.15, 3.05], [B + 2.15, 3.35], [B + 5.6, 3.35], [B + 6.2, 0]].map(([x, y]) => new THREE.Vector2(x, y))); const q = new THREE.ExtrudeGeometry(f, { depth: L, bevelEnabled: false }).translate(0, 0, -L / 2); if (s < 0) q.rotateY(Math.PI); return q; };
  ps.push(talud(1), talud(-1)); for (const s of [-1, 1]) { rs.push(caja(0.06, 0.26, L, s * (B + 1.99), 2.86, 0), caja(0.05, 0.12, L, s * (B - 0.01), 0.30, 0)); for (const z of [-1, 1]) { ps.push(caja(7.4, 1.5, 0.7, s * 4.1, 0.75, z * (L / 2 + 4.0)), caja(0.7, 1.5, 3.8, s * 7.8, 0.75, z * (L / 2 + 2.1))); rs.push(caja(7.4, 0.16, 0.74, s * 4.1, 1.42, z * (L / 2 + 4.0))); } }
  // templos
  const templo = (x: number, z: number, ry: number, w = 3.6) => { const t = new THREE.Group(); t.add(mallaP(une([caja(w, 0.35, 2.4, 0, 0.18, 0), caja(w * 0.9, 1.5, 0.3, 0, 1.1, -0.9), caja(0.3, 1.5, 2.0, -w * 0.43, 1.1, 0), caja(0.3, 1.5, 2.0, w * 0.43, 1.1, 0), ...[-0.22, 0.22].map((k) => caja(0.34, 1.5, 0.34, k * w, 1.1, 0.85))]), cal), mallaP(une([caja(w * 1.02, 0.55, 2.4, 0, 2.12, 0), caja(w * 0.9, 0.4, 1.9, 0, 2.6, 0)]), roja)); t.position.set(x, 3.35, z); t.rotation.y = ry; return t; };
  g.add(mallaP(une(ps), cal), mallaP(une(rs), roja), templo(B + 4.0, 0, -Math.PI / 2, 4.6), templo(-B - 4.0, 0, Math.PI / 2, 4.6)); const tn = templo(0, -L / 2 - 6.4, 0, 5.4); tn.position.y = 1.7; g.add(tn, mallaP(une([caja(7.4, 1.7, 4.6, 0, 0.85, -L / 2 - 6.6), ...Array.from({ length: 6 }, (_, i) => caja(2.4, 0.28 * (6 - i), 0.32, 0, 0.14 * (6 - i), -L / 2 - 4.2 + i * 0.3))]), cal));
  const su = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), pisoM); su.receiveShadow = true; g.add(su); const linea = malla(junta([box(2 * B, 0.012, 0.10, 0, 0.008, 0), box(0.10, 0.012, L, 0, 0.008, 0)]), est(0xe9ddc2, 0.95)); linea.castShadow = false; g.add(linea); const discos = [-L / 2 + 1, 0, L / 2 - 1].map((z) => { const d = malla(new THREE.CylinderGeometry(0.34, 0.34, 0.03, 32).translate(0, 0.015, z), est(0xd9c9a4, 0.9)); return d; }); g.add(...discos);
  const aros = await Promise.all([-1, 1].map(async (s) => { const m = await marcador(0.52); m.rotation.y = 0; m.position.set(s * (B + 1.52), 2.42, 0); g.add(m); return m; }));
  const JU: [number, number, number, number, number][] = [[-0.9, 2.3, 0, 0x2f7a5a, Math.PI + 0.3], [1.0, 3.7, 1, 0x2f7a5a, Math.PI - 0.5], [-0.2, 5.0, 2, 0x2f7a5a, Math.PI], [0.8, -2.0, 3, 0xb03a24, 0.2], [-1.0, -3.4, 0, 0xb03a24, -0.4], [0.3, -4.8, 2, 0xb03a24, 0]]; const js = JU.map(([x, z, i, c, r]) => { const m = jugador(i, c); m.position.set(x, 0.01, z); m.rotation.y = r; g.add(m); return m; });
  if (o.gente ?? true) { const r = azar(17), V0: OpPersona[] = [{ prenda: "huipil", ropa: 0xe6dcc4, abajo: 0xb4532f, peinado: "trenza", alto: 1.55, piel: 0x7d4c30 }, { prenda: "maxtlatl", abajo: 0xe6dcc4, peinado: "largo", alto: 1.65, piel: 0x74452b }, { prenda: "huipil", ropa: 0x2f7a6a, abajo: 0xe6dcc4, peinado: "largo", alto: 1.52, piel: 0x7d4c30 }, { prenda: "maxtlatl", abajo: 0xc99a3e, peinado: "corto", alto: 1.62, piel: 0x7d4c30 }]; g.add(publico(130, V0, (i) => { const s = i % 2 ? 1 : -1; return [s * (B + 2.45 + r() * 0.75), 3.36, (r() - 0.5) * L * 0.95, -s * Math.PI / 2]; })); }
  const bola = malla(new THREE.SphereGeometry(0.15, 24, 18), est(0x1d1613, 0.7)); g.add(bola); const PA = [V(-0.75, 0.95, 2.1), V(0.72, 0.9, -1.8), V(-1.0, 0.95, -3.2), V(0.9, 0.95, 3.5)];
  g.userData = { bola, aros, mueve: (t) => { const u = t / 0.95, i = ((Math.floor(u) % 4) + 4) % 4, f = u - Math.floor(u), a = PA[i], b = PA[(i + 1) % 4]; bola.position.lerpVectors(a, b, f); bola.position.y += 4 * f * (1 - f) * 1.15; js.forEach((m, k) => { m.position.y = 0.01 + 0.05 * Math.max(0, Math.sin(t * 3.2 + k * 1.7)); m.rotation.y = JU[k][4] + 0.22 * Math.sin(t * 1.9 + k * 2.1); m.position.x = JU[k][0] + 0.14 * Math.sin(t * 1.3 + k); }); } };
  return g;
};
void cil;
