import React from 'react';
import {AbsoluteFill} from 'remotion';
import {useT} from '../lib/scene';
import {ease, prog} from '../lib/animframe';
import {rng} from '../lib/random';

export type EnterKind = 'hoja' | 'iris' | 'rasgado' | 'fundido' | 'cortina';

/** Polígono con borde superior rasgado que sube desde abajo: y (0..1) es la altura del borde. */
const tornTop = (y: number, seed: number) => {
	const r = rng(seed);
	const pts: string[] = [];
	const n = 26;
	for (let i = 0; i <= n; i++) {
		const jitter = (r() - 0.5) * 2.4 + Math.sin(i * 1.3 + seed) * 0.8;
		pts.push(`${(i / n) * 100}% ${Math.max(-5, y * 100 + jitter)}%`);
	}
	return `polygon(${pts.join(',')}, 100% 105%, 0% 105%)`;
};

/**
 * Entrada de escena: la nueva escena se descubre sobre la anterior.
 * Durante el tiempo negativo (lead) la escena previa sigue debajo.
 */
export const Enter: React.FC<{kind: EnterKind; dur?: number; seed?: number; origin?: [number, number]; children: React.ReactNode}> = ({
	kind,
	dur = 0.75,
	seed = 3,
	origin = [50, 50],
	children,
}) => {
	const t = useT();
	const p = prog(t, -dur, 0.05, ease.cine);
	if (p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
	let style: React.CSSProperties = {};
	let shadowStyle: React.CSSProperties | null = null;
	if (kind === 'hoja' || kind === 'rasgado') {
		const y = 1.04 - p * 1.12;
		style = {clipPath: tornTop(y, seed)};
		shadowStyle = {clipPath: tornTop(y - 0.006, seed), background: 'rgba(0,0,0,0.35)'};
		if (kind === 'hoja') style.transform = `translateY(${(1 - p) * 4}%)`;
	} else if (kind === 'iris') {
		style = {clipPath: `circle(${p * 125}% at ${origin[0]}% ${origin[1]}%)`};
	} else if (kind === 'cortina') {
		style = {clipPath: `inset(0 ${(1 - p) * 50}% 0 ${(1 - p) * 50}%)`};
	} else {
		style = {opacity: p};
	}
	return (
		<>
			{shadowStyle ? <AbsoluteFill style={{...shadowStyle, filter: 'blur(6px)'}} /> : null}
			<AbsoluteFill style={style}>{children}</AbsoluteFill>
		</>
	);
};
