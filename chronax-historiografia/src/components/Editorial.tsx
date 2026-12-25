import React from 'react';
import {C, FONT, SAFE, SOMBRA} from '../theme';
import {useT} from '../lib/scene';
import {ease, lerp} from '../lib/animframe';

const vida = (t: number, at: number, until: number, a = 0.4, b = 0.3) => Math.min(lerp(t, [at, at + a], [0, 1], ease.out), lerp(t, [until - b, until], [1, 0], ease.inOut));

/** Marca de capítulo, bajo la etiqueta de imagen. */
export const ChapterMark: React.FC<{n: string; label: string; hold?: number}> = ({n, label, hold = 3.4}) => {
	const t = useT();
	const o = vida(t, 0.15, hold, 0.6, 0.6);
	if (o <= 0) return null;
	return (
		<div style={{position: 'absolute', left: SAFE.left, top: 284, opacity: o, display: 'flex', alignItems: 'center', gap: 18, textShadow: SOMBRA}}>
			<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 46, color: C.ocre}}>{n}</div>
			<div style={{width: 64 * lerp(t, [0.15, 0.9], [0, 1], ease.out), height: 2, background: C.ocre}} />
			<div style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: 25, letterSpacing: 4, color: C.crema, textTransform: 'uppercase'}}>{label}</div>
		</div>
	);
};

export type Tipo = 'foto' | 'digital' | 'doc';
/** Etiqueta discreta que separa fotografías y documentos originales de las recreaciones digitales. */
export const Etiqueta: React.FC<{tipo: Tipo; texto: string; de: number; a: number}> = ({tipo, texto, de, a}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const o = vida(t, de, a, 0.18, 0.1);
	const col = tipo === 'digital' ? C.crema : C.ocreClaro;
	return (
		<div style={{position: 'absolute', left: SAFE.left, top: 236, display: 'flex', alignItems: 'center', gap: 12, opacity: 0.92 * o, textShadow: SOMBRA}}>
			<svg width={24} height={24} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={1.8} style={{filter: 'drop-shadow(0 1px 2px rgba(0,0,0,.8))'}}>
				{tipo === 'foto' ? (
					<>
						<rect x={2} y={5.500} width={20} height={14.500} rx={2} />
						<circle cx={12} cy={12.700} r={4.200} />
						<path d="M8,5.500 L9.500,3 L14.500,3 L16,5.500" />
					</>
				) : tipo === 'doc' ? (
					<path d="M5,2.500 L15,2.500 L19.500,7 L19.500,21.500 L5,21.500 Z M15,2.500 L15,7 L19.500,7 M8,11.500 L16.500,11.500 M8,14.500 L16.500,14.500 M8,17.500 L14,17.500" strokeLinejoin="round" />
				) : (
					<path d="M12,2.500 L21,7.500 L21,16.500 L12,21.500 L3,16.500 L3,7.500 Z M12,12 L21,7.500 M12,12 L3,7.500 M12,12 L12,21.500" strokeLinejoin="round" />
				)}
			</svg>
			<span style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: 21, letterSpacing: 2.2, color: col, textTransform: 'uppercase'}}>{texto}</span>
		</div>
	);
};

/** Ficha de pieza: nombre, cultura y fecha, y crédito. */
export const Ficha: React.FC<{titulo: string; meta?: string; credito?: string; de: number; a: number; x?: number; y?: number; ancho?: number; derecha?: boolean; tam?: number}> = ({titulo, meta, credito, de, a, x = SAFE.left, y = 1190, ancho = 780, derecha = false, tam = 46}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const o = vida(t, de, a, 0.35, 0.18);
	const k = lerp(t, [de, de + 0.5], [0, 1], ease.out);
	return (
		<div style={{position: 'absolute', left: x, top: y, width: ancho, opacity: o, transform: `translateY(${(1 - k) * 14}px)`, textAlign: derecha ? 'right' : 'left', textShadow: SOMBRA}}>
			{titulo ? (
				<>
					<div style={{display: 'inline-block', width: 54 * k, height: 3, background: C.ocre, marginBottom: 8}} />
					<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: tam, lineHeight: 1.02, color: C.crema, whiteSpace: 'pre-line'}}>{titulo}</div>
				</>
			) : null}
			{meta ? <div style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 26, lineHeight: 1.3, marginTop: 7, color: C.crema, opacity: 0.92, whiteSpace: 'pre-line'}}>{meta}</div> : null}
			{credito ? <div style={{fontFamily: FONT.mono, fontSize: 21, lineHeight: 1.35, letterSpacing: 0.2, marginTop: 7, color: C.crema, opacity: 0.92, whiteSpace: 'pre-line'}}>{credito}</div> : null}
		</div>
	);
};

/** Palabra o frase grande: cada línea sube desde una máscara. */
export const Rotulo: React.FC<{
	lineas: {texto: string; tam: number; cursiva?: boolean; peso?: number; color?: string; tracking?: number; fuente?: string}[];
	de: number;
	a?: number;
	paso?: number;
	alinea?: 'center' | 'left' | 'right';
	style?: React.CSSProperties;
}> = ({lineas, de, a = 999, paso = 0.12, alinea = 'left', style}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const out = lerp(t, [a - 0.22, a], [0, 1], ease.in);
	return (
		<div style={{position: 'absolute', left: SAFE.left, display: 'flex', flexDirection: 'column', alignItems: alinea === 'center' ? 'center' : alinea === 'left' ? 'flex-start' : 'flex-end', ...style}}>
			{lineas.map((l, i) => {
				const p = lerp(t, [de + i * paso, de + i * paso + 0.6], [0, 1], ease.out);
				return (
					<div key={i} style={{overflow: 'hidden', padding: `${l.tam * 0.1}px 30px ${l.tam * 0.2}px`, margin: `${-l.tam * 0.1}px -30px ${-l.tam * 0.2}px`}}>
						<div
							style={{
								fontFamily: l.fuente ?? FONT.serif,
								fontStyle: l.cursiva ? 'italic' : 'normal',
								fontWeight: l.peso ?? 700,
								fontSize: l.tam,
								lineHeight: 1.02,
								letterSpacing: (l.tracking ?? 0) + (1 - p) * 5,
								color: l.color ?? C.crema,
								transform: `translateY(${(1 - p) * 110 - out * 30}%)`,
								opacity: Math.min(1, p * 1.7) * (1 - out),
								whiteSpace: 'nowrap',
								textShadow: SOMBRA,
							}}
						>
							{l.texto}
						</div>
					</div>
				);
			})}
		</div>
	);
};

/** Línea guía con punto: une un detalle de la imagen con su rótulo. */
export const Guia: React.FC<{desde: [number, number]; hasta: [number, number]; texto: string; sub?: string; de: number; a: number; lado?: 'der' | 'izq'; color?: string; tam?: number}> = ({desde, hasta, texto, sub, de, a, lado = 'der', color = C.ocreClaro, tam = 30}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const o = vida(t, de, a, 0.12, 0.15);
	const k = lerp(t, [de, de + 0.4], [0, 1], ease.out);
	const q = lerp(t, [de + 0.18, de + 0.5], [0, 1], ease.out);
	const x = desde[0] + (hasta[0] - desde[0]) * k;
	const y = desde[1] + (hasta[1] - desde[1]) * k;
	return (
		<div style={{position: 'absolute', inset: 0, opacity: o}}>
			<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 1px 3px rgba(0,0,0,.9))'}}>
				<line x1={desde[0]} y1={desde[1]} x2={x} y2={y} stroke={color} strokeWidth={2.4} />
				<circle cx={desde[0]} cy={desde[1]} r={6.500} fill={color} />
			</svg>
			<div style={{position: 'absolute', top: hasta[1] - tam * 0.64, ...(lado === 'der' ? {left: hasta[0] + 14} : {right: 1080 - hasta[0] + 14, textAlign: 'right'}), opacity: q, textShadow: SOMBRA}}>
				<div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: tam, lineHeight: 1.2, color: C.crema, whiteSpace: 'pre'}}>{texto}</div>
				{sub ? <div style={{fontFamily: FONT.sans, fontWeight: 400, fontSize: tam * 0.8, lineHeight: 1.25, color: C.crema, opacity: 0.85, whiteSpace: 'pre'}}>{sub}</div> : null}
			</div>
		</div>
	);
};

/** Cita textual o lectura del autor, separada de los hechos documentados. */
export const Lectura: React.FC<{texto: string; fuente: string; de: number; a: number; y?: number; ancho?: number}> = ({texto, fuente, de, a, y = 400, ancho = 830}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const o = vida(t, de, a, 0.4, 0.25);
	const k = lerp(t, [de, de + 0.6], [0, 1], ease.out);
	return (
		<div style={{position: 'absolute', left: SAFE.left, top: y, width: ancho, opacity: o, padding: '20px 24px 22px 32px', background: 'rgba(14,8,5,0.74)', textShadow: SOMBRA}}>
			<div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 5, background: C.rojoClaro, transformOrigin: '50% 0', transform: `scaleY(${k})`}} />
			<div style={{fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 600, fontSize: 45, lineHeight: 1.12, color: C.crema}}>{texto}</div>
			<div style={{fontFamily: FONT.mono, fontSize: 21, lineHeight: 1.35, marginTop: 12, color: C.ocreClaro}}>{fuente}</div>
		</div>
	);
};
