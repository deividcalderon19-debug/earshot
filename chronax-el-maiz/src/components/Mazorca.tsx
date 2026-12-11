import React from 'react';
import {C} from '../theme';

export type Grano = {name: string; fill: string; edge: string; hi: string};
export const GRANOS: Grano[] = [
	{name: 'Blanco', fill: '#E9E1C8', edge: '#A89D7C', hi: '#FFFBEF'},
	{name: 'Amarillo', fill: '#D9AB45', edge: '#8A6420', hi: '#F3D27E'},
	{name: 'Rojo', fill: '#A44932', edge: '#5E2418', hi: '#D27A5C'},
	{name: 'Azul', fill: '#3F4C70', edge: '#1F2740', hi: '#7383AE'},
	{name: 'Morado', fill: '#5E2F52', edge: '#311530', hi: '#94618A'},
];

/** Mazorca ilustrada: hileras de granos con volumen y hojas secas. */
export const Cob: React.FC<{g: Grano; id: string}> = ({g, id}) => {
	const rows = 27;
	const cols = 9;
	const top = 20;
	const bottom = 424;
	// radio de la mazorca a lo largo del eje (v = 0 punta, v = 1 base)
	const half = (v: number) => {
		const tip = v < 0.24 ? Math.sin((v / 0.24) * Math.PI * 0.5) : 1;
		const base = v > 0.93 ? Math.cos(((v - 0.93) / 0.07) * Math.PI * 0.42) : 1;
		return 56 * (0.86 + 0.14 * v) * (0.22 + 0.78 * tip) * base;
	};
	const ks: React.ReactNode[] = [];
	const step = (bottom - top) / rows;
	for (let i = 0; i < rows; i++) {
		const v = (i + 0.5) / rows;
		const y = top + (i + 0.5) * step;
		const h = half(v);
		for (let j = 0; j < cols; j++) {
			const a0 = (j / cols) * Math.PI;
			const a1 = ((j + 1) / cols) * Math.PI;
			const x0 = 90 - Math.cos(a0) * h;
			const x1 = 90 - Math.cos(a1) * h;
			const w = x1 - x0;
			if (w < 3) continue;
			const shade = Math.sin((a0 + a1) / 2);
			ks.push(
				<g key={`${i}-${j}`}>
					<rect x={x0 + 0.8} y={y - step / 2 + 0.8} width={w - 1.6} height={step - 1.6} rx={Math.min(4, w / 3)} fill={g.fill} stroke={g.edge} strokeWidth={0.8} opacity={0.55 + 0.45 * shade} />
					{w > 8 ? <ellipse cx={x0 + w * 0.42} cy={y - step * 0.12} rx={w * 0.18} ry={step * 0.16} fill={g.hi} opacity={0.5 * shade} /> : null}
				</g>,
			);
		}
	}
	const outline = Array.from({length: 41}, (_, k) => {
		const v = k / 40;
		return [90 + half(v), top + v * (bottom - top)];
	});
	const body = `M90,${top} ${outline.map(([x, y]) => `L${x.toFixed(1)},${y.toFixed(1)}`).join(' ')} ${outline
		.slice()
		.reverse()
		.map(([x, y]) => `L${(180 - x).toFixed(1)},${y.toFixed(1)}`)
		.join(' ')} Z`;
	return (
		<svg viewBox="0 0 180 500" width={180} height={500}>
			<defs>
				<linearGradient id={`${id}-sh`} x1="0" x2="1" y1="0" y2="0">
					<stop offset="0%" stopColor="#000" stopOpacity={0.45} />
					<stop offset="32%" stopColor="#fff" stopOpacity={0.14} />
					<stop offset="58%" stopColor="#000" stopOpacity={0} />
					<stop offset="100%" stopColor="#000" stopOpacity={0.5} />
				</linearGradient>
			</defs>
			<path d={`M78,${bottom - 8} C79,${bottom + 8} 82,${bottom + 18} 84,${bottom + 22} L96,${bottom + 22} C98,${bottom + 18} 101,${bottom + 8} 102,${bottom - 8} Z`} fill="#6E5534" stroke={C.tinta} strokeWidth={1} />
			<path d={body} fill={g.edge} />
			{ks}
			<path d={body} fill={`url(#${id}-sh)`} stroke={C.tinta} strokeWidth={1.1} />
		</svg>
	);
};
