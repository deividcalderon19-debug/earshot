// Pantallas: el cristal de un cinescopio (barrido, grano, interferencia, encendido) o un panel digital. Es el hilo visual de la pieza.
import * as THREE from "three";
import { lim, mezcla, rampa } from "../lib/tiempo";
import { textura } from "./recursos";

/** Encuadre: centro (u, v) y acercamiento de la imagen dentro de la pantalla. */
export type Enc = [number, number, number];
export type Toma = { t: number; img: string | THREE.Texture; de?: Enc; a?: Enc; /** 1 = blanco y negro para esta toma */ gris?: number };
export type OpPantalla = {
  w: number; h: number; tomas: Toma[]; gris?: number; prende?: number; apaga?: number; bulto?: number; esquina?: number; lineas?: number; /** Panel digital: sin barrido ni curvatura */ digital?: boolean;
  brillo?: number; ruido?: (t: number) => number; fin?: number; dura?: number; grisEn?: (t: number) => number; corte?: boolean;
};
export type Pantalla = THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial> & { userData: { auto: (t: number) => void; u: Record<string, THREE.IUniform>; luz: (t: number) => number } };

const FRAG = `varying vec2 v; uniform sampler2D a, b; uniform float asp, ia, ib, k, on, gris, ruido, t, brillo, lineas, digital, esq; uniform vec3 fa, fb;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 im(sampler2D s, vec2 u, float r, vec3 f){ vec2 p=u-.5; if(r>asp) p.x*=asp/r; else p.y*=r/asp; p/=f.z; return texture2D(s,clamp(p+f.xy,.001,.999)).rgb; }
void main(){
  vec2 p=v*2.-1.; float r=pow(abs(p.x),esq)+pow(abs(p.y),esq); if(r>1.) discard;
  float cu=floor(t*30.), sx=smoothstep(0.,.3,on), sy=max(smoothstep(.22,.75,on),.012);
  vec2 u=vec2(p.x/max(sx,.02),p.y/sy)*.5+.5; float fuera=step(1.,abs(p.x)/max(sx,.02))+step(1.,abs(p.y)/sy);
  float fl=floor(v.y*lineas), rr=ruido*(1.-digital);
  u.x+=rr*((h(vec2(fl,cu))-.5)*.10+.05*sin(v.y*7.+t*11.)); u.y=mix(u.y,fract(u.y+rr*.6*sin(t*5.)),step(.35,rr));
  vec3 c=mix(im(a,u,ia,fa),im(b,u,ib,fb),k); float l=dot(c,vec3(.299,.587,.114)); c=mix(c,vec3(l)*vec3(.90,1.,1.05),gris);
  float n=h(vec2(floor(v.x*lineas*asp*.8),fl)+cu*vec2(17.,31.)), n2=h(vec2(floor(v.x*40.),fl)+cu*7.);
  c=mix(c,vec3(mix(n,n2,.35)*.75),rr*.72)+(n-.5)*(.006+.07*l)*(1.-digital);
  float w=fwidth(v.y*lineas); c*=1.-(.26*(1.-smoothstep(.25,.6,w)))*(.5+.5*cos(v.y*lineas*6.2832))*(1.-digital);
  c*=1.+(1.-digital)*.10*smoothstep(.16,0.,abs(fract(v.y+t*.13)-.5));
  c*=mix(1.-.55*smoothstep(.35,1.35,length(p)),1.,digital*.85);
  c*=1.+5.*(1.-smoothstep(.45,1.,on))*step(.001,on); if(fuera>.5||on<=0.) c=vec3(0.);
  vec3 vidrio=vec3(.010,.0125,.0125)*(1.-digital*.6)+vec3(.05,.05,.045)*smoothstep(.55,0.,length((p-vec2(-.42,.55))*vec2(1.,1.7)))*.35*(1.-digital*.7);
  gl_FragColor=vec4(c*brillo+vidrio,1.); }`;

const negro = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); negro.needsUpdate = true;
export const pantalla = async (o: OpPantalla): Promise<Pantalla> => {
  const tx = await Promise.all(o.tomas.map((x) => (typeof x.img === "string" ? textura(`img/${x.img}.jpg`) : Promise.resolve(x.img)))); const as = tx.map((x) => { const i = x.image as { width: number; height: number }; return i.width / i.height; });
  const g = new THREE.PlaneGeometry(o.w, o.h, 28, 20), ps = g.attributes.position as THREE.BufferAttribute; const q = o.bulto ?? 0; for (let i = 0; i < ps.count; i++) { const x = ps.getX(i) / (o.w / 2), y = ps.getY(i) / (o.h / 2); ps.setZ(i, -q * (x * x + y * y) * 0.5); }
  const u: Record<string, THREE.IUniform> = { a: { value: negro }, b: { value: tx[0] ?? negro }, asp: { value: o.w / o.h }, ia: { value: 1 }, ib: { value: as[0] ?? 1 }, k: { value: 1 }, on: { value: 1 }, gris: { value: o.gris ?? 0 }, ruido: { value: 0 }, t: { value: 0 }, brillo: { value: o.brillo ?? 1.25 }, lineas: { value: o.lineas ?? 150 }, digital: { value: o.digital ? 1 : 0 }, esq: { value: o.esquina ?? 7 }, fa: { value: new THREE.Vector3(0.5, 0.5, 1) }, fb: { value: new THREE.Vector3(0.5, 0.5, 1) } };
  const m = new THREE.ShaderMaterial({ uniforms: u, side: THREE.DoubleSide, vertexShader: `varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: FRAG });
  const enc = (i: number, t: number, sal: THREE.Vector3) => { const x = o.tomas[i], sig = o.tomas[i + 1]?.t ?? o.fin ?? x.t + 6, z = lim((t - x.t) / Math.max(0.5, sig - x.t + 0.4)), a = x.de ?? [0.5, 0.5, 1.02], b = x.a ?? [0.5, 0.5, 1.1]; const e = mezcla(a[2], b[2], z), asp = o.w / o.h, mx = Math.min(0.5, (0.5 * Math.min(1, asp / as[i])) / e), my = Math.min(0.5, (0.5 * Math.min(1, as[i] / asp)) / e); /* el encuadre no sale de la foto */ sal.set(lim(mezcla(a[0], b[0], z), mx, 1 - mx), lim(mezcla(a[1], b[1], z), my, 1 - my), e); };
  const d = o.digital ? 0.45 : (o.dura ?? 0.12);
  const auto = (t: number) => {
    let i = 0; while (i < o.tomas.length - 1 && t >= o.tomas[i + 1].t) i++; const pr = Math.max(0, i - 1);
    u.a.value = tx[pr] ?? negro; u.ia.value = as[pr] ?? 1; u.b.value = tx[i] ?? negro; u.ib.value = as[i] ?? 1; u.k.value = i === 0 ? 1 : rampa(t, o.tomas[i].t, o.tomas[i].t + d); if (o.tomas.length) { enc(pr, t, u.fa.value as THREE.Vector3); enc(i, t, u.fb.value as THREE.Vector3); }
    let r = o.ruido?.(t) ?? 0.02; if (!o.digital && !o.corte) for (const x of o.tomas.slice(1)) r = Math.max(r, 0.95 * (1 - lim(Math.abs(t - x.t - 0.02) / 0.2)) ** 0.7); if (!o.digital && o.prende !== undefined) r = Math.max(r, 0.8 * (1 - rampa(t, o.prende + 0.5, o.prende + 1.2)));
    u.ruido.value = lim(r); u.t.value = t; const g1 = o.tomas[i]?.gris, g0 = o.tomas[pr]?.gris; u.gris.value = o.grisEn ? o.grisEn(t) : mezcla(g0 ?? o.gris ?? 0, g1 ?? o.gris ?? 0, u.k.value as number);
    u.on.value = o.prende !== undefined && t < o.prende + 1 ? lim((t - o.prende) / 0.85) : o.apaga !== undefined && t > o.apaga ? 1 - lim((t - o.apaga) / 0.42) : 1;
  };
  const s = new THREE.Mesh(g, m) as unknown as Pantalla; s.userData = { auto, u, luz: (t: number) => { auto(t); const on = u.on.value as number; return on * (0.82 + 0.1 * Math.sin(t * 9.1) + 0.06 * Math.sin(t * 23.7) + 0.5 * (u.ruido.value as number)); } }; return s;
};
