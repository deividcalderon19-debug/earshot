import * as THREE from "three";

export type Rotulo = {
  pos: THREE.Vector3; txt: string; sub?: string; alfa: number; lado?: "izq" | "der" | "centro"; dx?: number; dy?: number; tam?: number; color?: string;
};
export type Ventana = { scene: THREE.Scene; camera: THREE.PerspectiveCamera; y0: number; y1: number; sube?: number };
/** Una vista es un espacio 3D con cámara propia. `actualiza` recibe segundos absolutos de la pieza. */
export type Vista = {
  scene: THREE.Scene; camera: THREE.PerspectiveCamera; actualiza: (t: number) => void;
  /** Distancia de enfoque y apertura del desenfoque de profundidad. */
  foco: number; dof: number; bloom: number; expo: number; rotulos: Rotulo[]; ventanas?: Ventana[];
  /** Desplaza el encuadre hacia arriba (fracción del alto) para dejar libre la zona de subtítulos. */
  sube?: number;
};

const VERT = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;
const BAJA = `varying vec2 vUv; uniform sampler2D t; uniform vec2 px;
void main(){ gl_FragColor = (texture2D(t, vUv + px*vec2(-1.,-1.)) + texture2D(t, vUv + px*vec2(1.,-1.)) + texture2D(t, vUv + px*vec2(-1.,1.)) + texture2D(t, vUv + px*vec2(1.,1.)))*.25; }`;
const BAJA0 = `varying vec2 vUv; uniform sampler2D t, tD; uniform vec2 px; uniform float cerca, lejos, foco, dof;
float coc(vec2 u){ float d=texture2D(tD,u).r; if(d>.99999) return 0.; float z=cerca*lejos/(lejos-d*(lejos-cerca)); return min(dof*abs(1.-foco/z),1.6); }
void main(){ vec3 c=vec3(0.); float k=0.; for(int i=0;i<4;i++){ vec2 u=vUv+px*(vec2(float(i-(i/2)*2),float(i/2))*2.-1.); c+=min(texture2D(t,u).rgb,vec3(6.)); k+=coc(u); } gl_FragColor=vec4(c*.25,k*.25); }`;
const GAUSS = `varying vec2 vUv; uniform sampler2D t; uniform vec2 px;
void main(){ gl_FragColor = texture2D(t, vUv)*.2270270 + (texture2D(t, vUv+px*1.3846154) + texture2D(t, vUv-px*1.3846154))*.3162162 + (texture2D(t, vUv+px*3.2307692) + texture2D(t, vUv-px*3.2307692))*.0702703; }`;
const REVELA = `varying vec2 vUv; uniform sampler2D tC, tD, tQ, tO; uniform float cerca, lejos, foco, dof, bloom, expo, sem; uniform vec2 res;
float h12(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 hombro(vec3 c){ vec3 e = max(c-.62, 0.); return min(c, .62) + e/(1.+e/.40); }
void main(){
  vec3 c = texture2D(tC, vUv).rgb; float d = texture2D(tD, vUv).r; float z = cerca*lejos/(lejos - d*(lejos-cerca));
  vec4 q4 = texture2D(tQ, vUv), o4 = texture2D(tO, vUv); vec3 q = q4.rgb, o = o4.rgb;
  float vecino = max(q4.a*1.5, o4.a*1.7);                                  // el borde de lo desenfocado se derrama sobre el fondo
  float coc = d > .99999 ? vecino : max(dof*abs(1.-foco/z), min(vecino, dof*abs(1.-foco/z)+.25)*.8);
  c = mix(c, q, smoothstep(.06, .5, coc)); c = mix(c, o, smoothstep(.5, 1.5, coc));
  c += max(o-.30, 0.)*bloom*.9 + max(q-.65, 0.)*bloom*.5;
  c = hombro(max(c*expo, 0.));
  c = pow(c, vec3(1./2.2));
  float l = dot(c, vec3(.299,.587,.114));
  c = mix(vec3(l), c, 1.08);
  c += (1.-smoothstep(0., .34, l))*vec3(-.006, .004, .008) + smoothstep(.45, 1., l)*vec3(.018, .006, -.02);
  vec2 v = (vUv-.5)*vec2(.92, 1.); c *= 1.-.62*smoothstep(.30, .82, length(v));
  c += (h12(gl_FragCoord.xy + sem*vec2(37.1, 17.7))-.5)*.030*(1.-.6*l);
  gl_FragColor = vec4(c, 1.); }`;
const FUNDE = `varying vec2 vUv; uniform sampler2D tA, tB; uniform float k, sem; uniform float destello;
float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
void main(){ vec2 p = vUv*vec2(9.,16.); float r = n(p*.5+sem)*.55 + n(p*1.7-sem)*.3 + n(p*6.)*.15;
  float m = smoothstep(r-.28, r+.28, k*1.56-.28);
  vec3 c = mix(texture2D(tA, vUv).rgb, texture2D(tB, vUv).rgb, m);
  float b = 1.-abs(m*2.-1.); c += vec3(.92,.66,.30)*b*destello*(.35+.65*n(p*4.+sem*3.));
  gl_FragColor = vec4(c, 1.); }`;

const pase = (frag: string, u: Record<string, THREE.IUniform>) =>
  new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false });

export const CERCA = 0.1, LEJOS = 400;

export class Motor {
  readonly r: THREE.WebGLRenderer;
  private rt: THREE.WebGLRenderTarget; private q: THREE.WebGLRenderTarget[]; private o: THREE.WebGLRenderTarget[]; private f: THREE.WebGLRenderTarget[];
  private mBaja = pase(BAJA, { t: { value: null }, px: { value: new THREE.Vector2() } });
  private mBaja0 = pase(BAJA0, { t: { value: null }, tD: { value: null }, px: { value: new THREE.Vector2() }, cerca: { value: CERCA }, lejos: { value: LEJOS }, foco: { value: 5 }, dof: { value: 1 } });
  private mGauss = pase(GAUSS, { t: { value: null }, px: { value: new THREE.Vector2() } });
  private mRev: THREE.ShaderMaterial; private mFun: THREE.ShaderMaterial;
  private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private tri: THREE.Mesh; private esc = new THREE.Scene();

  constructor(canvas: HTMLCanvasElement, readonly w: number, readonly h: number, escala = 1, muestras = 4) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
    this.r.setPixelRatio(1); this.r.setSize(w, h, false); this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.toneMapping = THREE.NoToneMapping;
    this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFSoftShadowMap; this.r.autoClear = false;
    const sw = Math.round(w * escala), sh = Math.round(h * escala);
    const medio = (d: number) => new THREE.WebGLRenderTarget(Math.round(w / d), Math.round(h / d), { type: THREE.HalfFloatType, depthBuffer: false });
    this.rt = new THREE.WebGLRenderTarget(sw, sh, { type: THREE.HalfFloatType, samples: muestras, depthTexture: new THREE.DepthTexture(sw, sh, THREE.UnsignedIntType) });
    this.q = [medio(4), medio(4)]; this.o = [medio(12), medio(12)];
    this.f = [0, 1].map(() => new THREE.WebGLRenderTarget(w, h, { type: THREE.UnsignedByteType, depthBuffer: false }));
    this.mRev = pase(REVELA, {
      tC: { value: this.rt.texture }, tD: { value: this.rt.depthTexture }, tQ: { value: this.q[0].texture }, tO: { value: this.o[0].texture }, cerca: { value: CERCA }, lejos: { value: LEJOS },
      foco: { value: 5 }, dof: { value: 1 }, bloom: { value: 1 }, expo: { value: 1 }, sem: { value: 0 }, res: { value: new THREE.Vector2(w, h) },
    });
    this.mFun = pase(FUNDE, { tA: { value: this.f[0].texture }, tB: { value: this.f[1].texture }, k: { value: 0 }, sem: { value: 0 }, destello: { value: 0 } });
    this.tri = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mBaja); this.tri.frustumCulled = false; this.esc.add(this.tri);
  }

  private pasa(m: THREE.ShaderMaterial, a: THREE.WebGLRenderTarget | null) { this.tri.material = m; this.r.setRenderTarget(a); this.r.render(this.esc, this.cam); }
  private emborrona(par: THREE.WebGLRenderTarget[], n: number) {
    for (let i = 0; i < n; i++) for (const k of [0, 1]) {
      const [a, b] = k ? [par[1], par[0]] : par; const u = this.mGauss.uniforms;
      u.t.value = a.texture; u.px.value.set(k ? 0 : (1 + i) / a.width, k ? (1 + i) / a.height : 0); this.pasa(this.mGauss, b);
    }
  }
  private sube(c: THREE.PerspectiveCamera, f: number) { c.projectionMatrix.elements[9] -= 2 * f; c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); }
  private vista(v: Vista, t: number, sem: number, destino: THREE.WebGLRenderTarget | null) {
    v.actualiza(t); const { r, rt } = this;
    r.setRenderTarget(rt); rt.scissorTest = false; rt.viewport.set(0, 0, rt.width, rt.height); r.clear();
    if (v.ventanas) for (const x of v.ventanas) {
      const y = Math.round((1 - x.y1) * rt.height), alto = Math.max(2, Math.round((x.y1 - x.y0) * rt.height));
      x.camera.aspect = rt.width / alto; x.camera.updateProjectionMatrix(); this.sube(x.camera, x.sube ?? 0);
      rt.viewport.set(0, y, rt.width, alto); rt.scissor.set(0, y, rt.width, alto); rt.scissorTest = true; r.setRenderTarget(rt); r.render(x.scene, x.camera);
    } else { v.camera.aspect = this.w / this.h; v.camera.updateProjectionMatrix(); this.sube(v.camera, v.sube ?? 0.05); r.render(v.scene, v.camera); }
    rt.scissorTest = false; rt.viewport.set(0, 0, rt.width, rt.height);
    const b0 = this.mBaja0.uniforms; b0.t.value = rt.texture; b0.tD.value = rt.depthTexture; b0.px.value.set(1 / rt.width, 1 / rt.height); b0.cerca.value = v.camera.near; b0.lejos.value = v.camera.far; b0.foco.value = v.foco; b0.dof.value = v.dof; this.pasa(this.mBaja0, this.q[0]); this.emborrona(this.q, 1);
    this.mBaja.uniforms.t.value = this.q[0].texture; this.mBaja.uniforms.px.value.set(1 / this.q[0].width, 1 / this.q[0].height); this.pasa(this.mBaja, this.o[0]); this.emborrona(this.o, 2);
    const u = this.mRev.uniforms; u.foco.value = v.foco; u.dof.value = v.dof; u.bloom.value = v.bloom; u.expo.value = v.expo; u.cerca.value = v.camera.near; u.lejos.value = v.camera.far; u.sem.value = sem % 97; this.pasa(this.mRev, destino);
  }
  /** Dibuja una vista, o la fusión de dos cuando hay transición. */
  dibuja(t: number, sem: number, a: Vista, b?: Vista, k = 0, destello = 0) {
    if (!b) this.vista(a, t, sem, null);
    else {
      this.vista(a, t, sem, this.f[0]); this.vista(b, t, sem, this.f[1]);
      const u = this.mFun.uniforms; u.k.value = k; u.destello.value = destello; u.sem.value = (sem % 13) * 0.0 + 1.7; this.pasa(this.mFun, null);
    }
  }
  libera() { this.r.dispose(); this.r.forceContextLoss(); }
}
