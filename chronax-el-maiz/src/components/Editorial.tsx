import React from 'react';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {ease, lerp} from '../lib/animframe';
import {rng} from '../lib/random';

const ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII'];

/** Marca de capítulo discreta (arriba, dentro de la zona segura). */
export const ChapterMark: React.FC<{n: number; label: string; hold?: number; dark?: boolean}> = ({n, label, hold = 3.6, dark = false}) => {
	const t = useT();
	const a = lerp(t, [0.05, 0.6], [0, 1], ease.out);
	const b = lerp(t, [hold, hold + 0.7], [1, 0], ease.inOut);
	const o = Math.min(a, b);
	const ink = dark ? C.tinta : C.crema;
	return (
		<div style={{position: 'absolute', left: 84, top: 250, opacity: o, display: 'flex', alignItems: 'center', gap: 18}}>
			<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 40, color: C.maiz, minWidth: 54}}>{ROMAN[n - 1]}</div>
			<div style={{width: 70 * a, height: 1.5, background: C.maiz, opacity: 0.9}} />
			<div style={{fontFamily: FONT.mono, fontSize: 21, letterSpacing: 4.5, color: ink, opacity: 0.86, textTransform: 'uppercase'}}>{label}</div>
		</div>
	);
};

/** Ficha de catálogo para objetos y documentos. */
export const CatalogLabel: React.FC<{
	fig?: string;
	title: string;
	meta?: string;
	source?: string;
	at: number;
	until?: number;
	align?: 'left' | 'right';
	dark?: boolean;
	style?: React.CSSProperties;
	width?: number;
}> = ({fig, title, meta, source, at, until = 999, align = 'left', dark = false, style, width = 430}) => {
	const t = useT();
	const a = lerp(t, [at, at + 0.55], [0, 1], ease.out);
	const b = lerp(t, [until, until + 0.45], [1, 0], ease.inOut);
	const o = Math.min(a, b);
	const ink = dark ? C.tinta : C.crema;
	return (
		<div
			style={{
				position: 'absolute',
				width,
				opacity: o,
				transform: `translateY(${(1 - a) * 12}px)`,
				textAlign: align,
				...style,
			}}
		>
			<div style={{display: 'flex', justifyContent: align === 'left' ? 'flex-start' : 'flex-end', alignItems: 'center', gap: 12, marginBottom: 8}}>
				{fig ? <span style={{fontFamily: FONT.mono, fontSize: 18, letterSpacing: 3, color: C.maiz}}>{fig}</span> : null}
				<span style={{display: 'inline-block', width: 46 * a, height: 1.5, background: C.maiz}} />
			</div>
			<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 34, lineHeight: 1.08, color: ink}}>{title}</div>
			{meta ? <div style={{fontFamily: FONT.sans, fontSize: 20, lineHeight: 1.35, marginTop: 6, color: ink, opacity: 0.78}}>{meta}</div> : null}
			{source ? (
				<div style={{fontFamily: FONT.mono, fontSize: 15, letterSpacing: 1.2, marginTop: 8, color: ink, opacity: 0.55, textTransform: 'uppercase'}}>{source}</div>
			) : null}
		</div>
	);
};

/** Título editorial: cada línea sube desde una máscara. */
export const MaskTitle: React.FC<{
	lines: Array<{text: string; size: number; font?: 'serif' | 'sans' | 'mono'; italic?: boolean; weight?: number; color?: string; tracking?: number}>;
	at: number;
	until?: number;
	stagger?: number;
	align?: 'center' | 'left' | 'right';
	style?: React.CSSProperties;
	gap?: number;
}> = ({lines, at, until = 999, stagger = 0.16, align = 'center', style, gap = 0}) => {
	const t = useT();
	const out = lerp(t, [until, until + 0.6], [0, 1], ease.inOut);
	return (
		<div style={{position: 'absolute', display: 'flex', flexDirection: 'column', alignItems: align === 'center' ? 'center' : align === 'left' ? 'flex-start' : 'flex-end', gap, ...style}}>
			{lines.map((l, i) => {
				const p = lerp(t, [at + i * stagger, at + i * stagger + 0.9], [0, 1], ease.out);
				const fam = l.font === 'sans' ? FONT.sans : l.font === 'mono' ? FONT.mono : FONT.serif;
				return (
					<div key={i} style={{overflow: 'hidden', paddingBottom: l.size * 0.12, marginBottom: -l.size * 0.12}}>
						<div
							style={{
								fontFamily: fam,
								fontStyle: l.italic ? 'italic' : 'normal',
								fontWeight: l.weight ?? (l.font === 'serif' || !l.font ? 600 : 500),
								fontSize: l.size,
								lineHeight: 1.02,
								letterSpacing: (l.tracking ?? 0) + (1 - p) * 6,
								color: l.color ?? C.crema,
								transform: `translateY(${(1 - p) * 105 + out * -40}%)`,
								opacity: Math.min(1, p * 1.6) * (1 - out),
								whiteSpace: 'nowrap',
							}}
						>
							{l.text}
						</div>
					</div>
				);
			})}
		</div>
	);
};

/** Polígono de borde rasgado (porcentajes), determinista por semilla. */
export const tornPolygon = (seed: number, amp = 1.2, steps = 28, edges: Array<'top' | 'right' | 'bottom' | 'left'> = ['top', 'right', 'bottom', 'left']) => {
	const r = rng(seed);
	const pts: string[] = [];
	const j = () => (r() - 0.5) * amp;
	const has = (e: string) => edges.includes(e as 'top');
	for (let i = 0; i <= steps; i++) pts.push(`${(i / steps) * 100}% ${has('top') ? Math.max(0, amp / 2 + j()) : 0}%`);
	for (let i = 1; i <= steps; i++) pts.push(`${has('right') ? 100 - Math.max(0, amp / 2 + j()) : 100}% ${(i / steps) * 100}%`);
	for (let i = steps - 1; i >= 0; i--) pts.push(`${(i / steps) * 100}% ${has('bottom') ? 100 - Math.max(0, amp / 2 + j()) : 100}%`);
	for (let i = steps - 1; i > 0; i--) pts.push(`${has('left') ? Math.max(0, amp / 2 + j()) : 0}% ${(i / steps) * 100}%`);
	return `polygon(${pts.join(',')})`;
};
