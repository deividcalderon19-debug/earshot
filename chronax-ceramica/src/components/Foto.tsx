import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {useT} from '../lib/scene';
import {ease, lerp} from '../lib/animframe';

/** Fondo de sala: muro cálido en penumbra, igual al de las tomas 3D. */
export const Sala: React.FC<{luz?: [number, number]}> = ({luz = [46, 44]}) => (
	<AbsoluteFill style={{background: '#0b0806'}}>
		<AbsoluteFill style={{background: `radial-gradient(ellipse 62% 40% at ${luz[0]}% ${luz[1]}%, #6b4527 0%, #42291700 100%), radial-gradient(ellipse 95% 62% at ${luz[0]}% ${luz[1]}%, #3a2415 0%, #150d08 70%, #0b0806 100%)`}} />
		<Img src={staticFile('tex/adobe-color.jpg')} style={{position: 'absolute', left: -300, top: -100, width: 2100, height: 2100, opacity: 0.32, mixBlendMode: 'overlay', filter: 'blur(5px) contrast(1.500)'}} />
	</AbsoluteFill>
);

type Mov = {x: number; y: number; s: number; r?: number};
/** Pieza recortada sobre la sala, con sombra de contacto y luz lateral. `alto` en píxeles; `base` es la línea de apoyo. */
export const Pieza: React.FC<{src: string; prop: number; alto: number; base: number; de: number; a: number; m0?: Partial<Mov>; m1?: Partial<Mov>; luz?: 'izq' | 'der'; plano?: boolean}> = ({src, prop, alto, base, de, a, m0 = {}, m1 = {}, luz = 'izq', plano = false}) => {
	const t = useT();
	const k = lerp(t, [de, a], [0, 1]);
	// entrada con inercia: el objeto llega rápido y sigue avanzando despacio
	const g = 1 - lerp(t, [de, de + 0.35], [0, 1], ease.out);
	const v = (n: keyof Mov, d: number) => (m0[n] ?? d) + ((m1[n] ?? d) - (m0[n] ?? d)) * k;
	const ancho = alto * prop;
	const u = staticFile(`img/${src}.png`);
	const barrido = lerp(t, [de, a], [-30, 60]);
	return (
		<div style={{position: 'absolute', left: 540 - ancho / 2, top: base - alto, width: ancho, height: alto, transformOrigin: '50% 100%', transform: `translate(${v('x', 0)}px, ${v('y', 0)}px) scale(${v('s', 1) * (1 + g * 0.09)}) rotate(${v('r', 0)}deg)`}}>
			{plano ? null : <div style={{position: 'absolute', left: '-6%', bottom: -alto * 0.045, width: '112%', height: alto * 0.13, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.45) 45%, rgba(0,0,0,0) 72%)', filter: 'blur(6px)'}} />}
			<Img src={u} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', filter: 'contrast(1.060) brightness(0.970) drop-shadow(22px 14px 26px rgba(0,0,0,0.55))'}} />
			<div style={{position: 'absolute', inset: 0, WebkitMaskImage: `url(${u})`, WebkitMaskSize: '100% 100%', background: `linear-gradient(${luz === 'izq' ? 100 : 260}deg, rgba(255,214,160,0.10) 0%, rgba(0,0,0,0) 38%, rgba(12,6,3,0.62) 100%)`}} />
			<div style={{position: 'absolute', inset: 0, WebkitMaskImage: `url(${u})`, WebkitMaskSize: '100% 100%', mixBlendMode: 'soft-light', background: `linear-gradient(105deg, rgba(255,255,255,0) ${barrido}%, rgba(255,240,214,0.55) ${barrido + 14}%, rgba(255,255,255,0) ${barrido + 30}%)`}} />
		</div>
	);
};

/** Acercamiento sobre la propia fotografía. Los encuadres se dan en píxeles de la imagen: centro y ancho visible. */
export const Macro: React.FC<{src: string; w: number; h: number; de: number; a: number; e0: [number, number, number]; e1: [number, number, number]; suave?: (x: number) => number}> = ({src, w, h, de, a, e0, e1, suave = ease.soft}) => {
	const t = useT();
	const k = lerp(t, [de, a], [0, 1], suave);
	const [cx, cy, an] = e0.map((x, i) => x + (e1[i] - x) * k);
	const s = 1080 / an;
	return (
		<AbsoluteFill style={{background: '#0b0806', overflow: 'hidden'}}>
			<Img src={staticFile(`img/${src}.jpg`)} style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0', transform: `translate(${540 - cx * s}px, ${860 - cy * s}px) scale(${s})`, filter: 'contrast(1.080) brightness(0.920) saturate(1.050)'}} />
			<AbsoluteFill style={{background: 'radial-gradient(ellipse 75% 52% at 44% 44%, rgba(255,205,140,0.07) 0%, rgba(8,5,3,0.15) 55%, rgba(8,5,3,0.8) 100%)'}} />
			<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(8,5,3,0) 54%, rgba(8,5,3,0.62) 66%, rgba(8,5,3,0.72) 100%)'}} />
		</AbsoluteFill>
	);
};
