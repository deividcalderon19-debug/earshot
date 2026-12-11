import React from 'react';
import {interpolateColors} from 'remotion';
import {C} from '../theme';

const mix = (a: number, b: number, t: number) => a + (b - a) * t;

/**
 * Reconstrucción esquemática: de una espiga de teocintle (m=0: frutos duros en dos hileras alternas)
 * a una mazorca (m=1: muchas hileras de granos expuestos). No es una reconstrucción botánica exacta.
 * Origen en la base de la espiga; crece hacia arriba.
 */
export const EarMorph: React.FC<{m: number; scale?: number; reveal?: number}> = ({m, scale = 1, reveal = 1}) => {
	const L = mix(170, 400, Math.pow(m, 0.85)) * scale;
	const Wd = mix(30, 112, m) * scale;
	const R = Math.round(mix(2, 9, m));
	const N = Math.round(mix(7, 28, m));
	const caseColor = '#7A6648';
	const kcol = interpolateColors(m, [0, 0.55, 1], [caseColor, '#B58A3E', C.maiz]);
	const edge = interpolateColors(m, [0, 1], ['#2E2418', '#6E4C1C']);
	const prof = (u: number) => Math.pow(Math.sin(Math.PI * (0.1 + 0.86 * u)), mix(0.25, 0.55, m)) * mix(1, 0.92, u);
	const kernels: React.ReactNode[] = [];
	const shown = Math.floor(N * reveal + 0.0001);
	for (let i = 0; i < shown; i++) {
		const u0 = i / N;
		const u1 = (i + 1) / N;
		const u = (u0 + u1) / 2;
		const y = -u * L;
		const kh = (L / N) * mix(1.05, 0.96, m);
		const w = Wd * prof(u);
		for (let j = 0; j < R; j++) {
			// filas alternas desplazadas (en el teocintle forman el zigzag)
			const zig = j % 2 === 0 ? 0 : 0.5;
			const yy = y - zig * (L / N) * mix(1, 0.15, m);
			if (-yy > L) continue;
			const th = -Math.PI / 2 + ((j + 0.5) / R) * Math.PI;
			const x = Math.sin(th) * (w / 2);
			const kw = Math.max(2, Math.cos(th) * ((Math.PI * w) / 2 / R) * mix(1.25, 0.94, m));
			const shade = 0.55 + 0.45 * Math.cos(th);
			const rx = mix(1.5, kw * 0.32, m);
			// en el teocintle, cada fruto es un trapecio inclinado
			if (m < 0.35) {
				const k = 1 - m / 0.35;
				const tilt = (j % 2 === 0 ? 1 : -1) * 10 * k;
				kernels.push(
					<g key={`${i}-${j}`} transform={`translate(${x},${yy}) rotate(${tilt})`}>
						<path
							d={`M${-kw / 2},${kh / 2} L${kw / 2},${kh / 2} L${kw * 0.32},${-kh / 2} L${-kw * 0.32},${-kh / 2} Z`}
							fill={kcol}
							fillOpacity={shade}
							stroke={edge}
							strokeWidth={1.1 * scale}
							strokeLinejoin="round"
						/>
						<path d={`M${-kw * 0.2},${kh * 0.2} L${kw * 0.2},${-kh * 0.25}`} stroke="#E9DFC6" strokeOpacity={0.25 * k} strokeWidth={1} />
					</g>,
				);
			} else {
				kernels.push(
					<rect
						key={`${i}-${j}`}
						x={x - kw / 2}
						y={yy - kh / 2}
						width={kw}
						height={kh * 0.94}
						rx={rx}
						fill={kcol}
						fillOpacity={0.45 + 0.55 * shade}
						stroke={edge}
						strokeOpacity={0.6}
						strokeWidth={0.8 * scale}
					/>,
				);
			}
		}
	}
	// silueta de fondo del raquis/olote
	const outline: string[] = [];
	for (let k = 0; k <= 30; k++) {
		const u = k / 30;
		outline.push(`${((Wd * prof(u)) / 2 + 1).toFixed(1)},${(-u * L).toFixed(1)}`);
	}
	const left = outline.map((p) => {
		const [x, y] = p.split(',').map(Number);
		return `${-x},${y}`;
	});
	const body = `M${outline.join(' L')} L${left.reverse().join(' L')} Z`;
	return (
		<g>
			<path d={body} fill={interpolateColors(m, [0, 1], ['#3B2F22', '#8C6A2E'])} opacity={reveal > 0 ? 0.85 : 0} />
			{kernels}
		</g>
	);
};
