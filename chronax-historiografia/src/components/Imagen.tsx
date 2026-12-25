import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile} from 'remotion';
import {ease, lerp} from '../lib/animframe';
import {COLA, useT} from '../lib/scene';

/** Encuadre: centro (x, y) y ancho visible, en fracciones de la imagen. */
export type Enc = [number, number, number];
const SEPIA = 'sepia(0.5) contrast(1.1) brightness(0.93)';
const mezcla = (a: Enc, b: Enc, k: number): Enc => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

/** Ajusta el encuadre para que la ventana vertical no se salga del área útil de la imagen. */
type Area = [number, number, number, number];
const ajusta = ([x, y, an]: Enc, w: number, h: number, cy: number, [x0, y0, x1, y1]: Area): Enc => {
	const a = Math.min(an, x1 - x0, ((y1 - y0) * h) / (w * (1920 / 1080)));
	const alto = (a * w * (1920 / 1080)) / h;
	const v = cy / 1920;
	return [Math.min(x1 - a / 2, Math.max(x0 + a / 2, x)), Math.min(y1 - alto, Math.max(y0, y - v * alto)) + v * alto, a];
};

/** Fotografía a cuadro completo con movimiento de cámara sobre el original. `cy` es la altura del cuadro donde cae el centro. */
export const Foto: React.FC<{src: string; w: number; h: number; de: number; a: number; e0: Enc; e1: Enc; cy?: number; filtro?: string; curva?: (x: number) => number; area?: Area; /** la imagen no llena el cuadro: sus bordes se funden con el fondo */ funde?: boolean}> = ({src, w, h, de, a, e0, e1, cy = 860, filtro = SEPIA, curva = (x) => x, area = [0.005, 0.005, 0.995, 0.995], funde = false}) => {
	const t = useT();
	const e = mezcla(e0, e1, lerp(t, [de, a], [0, 1], curva));
	const [x, y, an] = funde ? e : ajusta(e, w, h, cy, area);
	const s = 1080 / (an * w);
	return (
		<AbsoluteFill style={{background: '#0b0705', overflow: 'hidden'}}>
			<Img src={staticFile(src)} style={{position: 'absolute', left: 0, top: 0, width: w, height: h, maxWidth: 'none', transformOrigin: '0 0', transform: `translate(${540 - x * w * s}px, ${cy - y * h * s}px) scale(${s})`, filter: filtro, ...(funde ? {WebkitMaskImage: 'linear-gradient(to bottom, transparent 0.8%, #000 16%, #000 84%, transparent 99%)'} : {})}} />
		</AbsoluteFill>
	);
};

const FS = `precision highp float;
varying vec2 v; uniform sampler2D c, d; uniform vec2 cen, tam, mov; uniform float dol, d0, cy;
void main(){
	vec2 q = vec2(v.x - .5, v.y - cy);
	vec2 p = cen; float ant = 1.;
	for (int i = 0; i <= 30; i++) {
		float z = 1. - float(i) / 30.;
		p = cen + q * tam * (1. - dol * (z - d0)) + mov * (z - d0);
		float r = texture2D(d, p).r;
		if (r >= z) {
			// afina entre los dos últimos pasos
			float m = clamp((r - z) * 30., 0., 1.);
			float zz = mix(z, z + 1. / 30., m);
			p = cen + q * tam * (1. - dol * (zz - d0)) + mov * (zz - d0);
			break;
		}
	}
	p = 1. - abs(1. - abs(p)); // fuera del borde, la imagen se refleja
	vec3 k = texture2D(c, p).rgb;
	float g = dot(k, vec3(.299, .587, .114));
	gl_FragColor = vec4(k, 1.);
}`;

const carga = (u: string) =>
	new Promise<HTMLImageElement>((ok, no) => {
		const i = new Image();
		i.onload = () => ok(i);
		i.onerror = no;
		i.src = staticFile(u);
	});

/**
 * Parallax con mapa de profundidad (public/prof): los planos cercanos se desplazan y crecen más que los lejanos.
 * `mov` es la amplitud lateral y `dolly` el avance, en fracciones de la imagen.
 */
export const Relieve: React.FC<{img: string; w: number; h: number; de: number; a: number; e0: Enc; e1: Enc; mov?: [[number, number], [number, number]]; dolly?: [number, number]; d0?: number; cy?: number; filtro?: string; area?: Area}> = ({img, w, h, de, a, e0, e1, mov = [[-0.02, 0], [0.02, 0]], dolly = [0, 0.12], d0 = 0.35, cy = 860, filtro = SEPIA, area = [0.02, 0.02, 0.98, 0.98]}) => {
	const t = useT();
	const cv = useRef<HTMLCanvasElement>(null);
	const [gl, setGl] = useState<{g: WebGLRenderingContext; u: (n: string) => WebGLUniformLocation | null} | null>(null);
	const [espera] = useState(() => delayRender(`parallax ${img}`, {timeoutInMilliseconds: 90000}));
	useEffect(() => {
		let vivo = true;
		Promise.all([carga(`img/${img}.jpg`), carga(`prof/${img}.jpg`)]).then(([c, d]) => {
			if (!vivo || !cv.current) return;
			const g = cv.current.getContext('webgl', {preserveDrawingBuffer: true, antialias: false})!;
			const pr = g.createProgram()!;
			for (const [tipo, s] of [[g.VERTEX_SHADER, 'attribute vec2 a; varying vec2 v; void main(){v=vec2(a.x*.5+.5,.5-a.y*.5); gl_Position=vec4(a,0.,1.);}'], [g.FRAGMENT_SHADER, FS]] as const) {
				const x = g.createShader(tipo)!;
				g.shaderSource(x, s);
				g.compileShader(x);
				g.attachShader(pr, x);
			}
			g.linkProgram(pr);
			g.useProgram(pr);
			g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
			g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW);
			g.enableVertexAttribArray(0);
			g.bindAttribLocation(pr, 0, 'a');
			g.vertexAttribPointer(g.getAttribLocation(pr, 'a'), 2, g.FLOAT, false, 0, 0);
			[c, d].forEach((im, i) => {
				g.activeTexture(g.TEXTURE0 + i);
				g.bindTexture(g.TEXTURE_2D, g.createTexture());
				g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, im);
				for (const [k, val] of [[g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE], [g.TEXTURE_MIN_FILTER, g.LINEAR], [g.TEXTURE_MAG_FILTER, g.LINEAR]]) g.texParameteri(g.TEXTURE_2D, k, val);
			});
			const u = (n: string) => g.getUniformLocation(pr, n);
			g.uniform1i(u('c'), 0);
			g.uniform1i(u('d'), 1);
			setGl({g, u});
		});
		return () => {
			vivo = false;
		};
	}, [img]);
	const k = lerp(t, [de, a], [0, 1]);
	useLayoutEffect(() => {
		if (!gl) return;
		const {g, u} = gl;
		const [x, y, an] = ajusta(mezcla(e0, e1, k), w, h, cy, area);
		g.viewport(0, 0, 1080, 1920);
		g.uniform2f(u('cen'), x, y);
		g.uniform2f(u('tam'), an, (an * w * (1920 / 1080)) / h);
		g.uniform2f(u('mov'), mov[0][0] + (mov[1][0] - mov[0][0]) * k, mov[0][1] + (mov[1][1] - mov[0][1]) * k);
		g.uniform1f(u('dol'), dolly[0] + (dolly[1] - dolly[0]) * k);
		g.uniform1f(u('d0'), d0);
		g.uniform1f(u('cy'), cy / 1920);
		g.drawArrays(g.TRIANGLES, 0, 3);
		g.finish();
		continueRender(espera);
	}, [gl, k, e0, e1, mov, dolly, d0, cy, w, h, area, espera]);
	return (
		<AbsoluteFill style={{background: '#0b0705'}}>
			<canvas ref={cv} width={1080} height={1920} style={{width: '100%', height: '100%', filter: filtro}} />
		</AbsoluteFill>
	);
};

/** Cuadros renderizados en Blender. */
export const Blender: React.FC<{id: string; de: number; n: number}> = ({id, de, n}) => {
	const t = useT();
	const f = Math.max(0, Math.min(n - 1, Math.round((t - de) * 30)));
	return (
		<AbsoluteFill style={{background: '#0b0705'}}>
			<Img src={staticFile(`blender/${id}/${String(f).padStart(4, '0')}.jpg`)} style={{width: '100%', height: '100%'}} />
		</AbsoluteFill>
	);
};

/** Fondo de estudio: madera y penumbra cálida. */
export const Sala: React.FC<{luz?: [number, number]; fuerza?: number}> = ({luz = [46, 40], fuerza = 1}) => (
	<AbsoluteFill style={{background: '#0b0705'}}>
		<AbsoluteFill style={{opacity: fuerza, background: `radial-gradient(ellipse 70% 42% at ${luz[0]}% ${luz[1]}%, rgba(150,98,52,0.75) 0%, rgba(90,52,26,0.42) 45%, rgba(20,11,6,0) 100%), linear-gradient(#24140b, #120a06)`}} />
	</AbsoluteFill>
);

/** Copia fotográfica con borde de papel, flotando en perspectiva. Con `integra` la imagen se muestra completa y sin tratamiento. */
export const Copia: React.FC<{src: string; ancho: number; prop: number; x: number; y: number; de: number; a: number; r?: number; ry?: number; deriva?: [number, number]; integra?: boolean; borde?: number; desde?: [number, number]; filtro?: string; dur?: number; escala?: [number, number]; /** desplazamiento de salida en los últimos 0.35 s */ sale?: [number, number]}> = ({src, ancho, prop, x, y, de, a, r = 0, ry = 0, deriva = [0, -14], integra = false, borde = 16, desde = [0, 160], filtro, dur = 0.55, escala = [1, 1.04], sale}) => {
	const t = useT();
	if (t < de || t >= a + (sale ? 0 : COLA)) return null;
	const p = lerp(t, [de, de + dur], [0, 1], ease.out);
	const k = lerp(t, [de, a], [0, 1]);
	const s = escala[0] + (escala[1] - escala[0]) * k;
	const f = sale ? lerp(t, [a - 0.35, a], [0, 1], (v) => v * v) : 0;
	const [sx, sy] = sale ?? [0, 0];
	return (
		<div
			style={{
				position: 'absolute',
				left: x - ancho / 2 - borde,
				top: y - ancho / prop / 2 - borde,
				padding: borde,
				background: 'linear-gradient(135deg, #f1e6cb, #dfcda5)',
				boxShadow: '0 30px 70px rgba(0,0,0,0.75), 0 6px 14px rgba(0,0,0,0.6)',
				opacity: Math.min(1, p * 1.8),
				transform: `perspective(2200px) translate(${desde[0] * (1 - p) + deriva[0] * k + sx * f}px, ${desde[1] * (1 - p) + deriva[1] * k + sy * f}px) rotateY(${ry * (1 - 0.35 * k)}deg) rotate(${r + (1 - p) * 4}deg) scale(${s})`,
			}}
		>
			<Img src={staticFile(src)} style={{display: 'block', width: ancho, height: ancho / prop, filter: integra ? undefined : filtro ?? SEPIA}} />
		</div>
	);
};
