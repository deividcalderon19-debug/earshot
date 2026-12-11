import React from 'react';
import mapa from '../data/mapa.json';
import {C, FONT} from '../theme';

type MapData = {width: number; height: number; paises: Record<string, string>; estados: Record<string, string>; rios: Record<string, string[]>; sitios: Record<string, [number, number]>};
const M = mapa as unknown as MapData;

/** Mapa de México (Natural Earth, dominio público) con trazo animado. Coordenadas internas 1000×H. */
export const MexicoMap: React.FC<{
	draw: number; // 0..1 dibujo de la costa
	states: number; // 0..1 opacidad de divisiones estatales
	guerrero: number; // 0..1 resalte de Guerrero
	river: number; // 0..1 trazo del Balsas
	glow: number; // 0..1 halo de la cuenca
	sites: number; // 0..1 sitios arqueológicos
	ink?: string;
	paper?: string;
	labelScale?: number;
}> = ({draw, states, guerrero, river, glow, sites, ink = C.tinta, labelScale = 1}) => {
	const dash = (p: number) => ({strokeDasharray: 1, strokeDashoffset: 1 - p});
	const [gx, gy] = M.sitios['Guerrero (rótulo)'];
	const site = (name: string, label: string, dx: number, dy: number, k: number) => {
		const [x, y] = M.sitios[name];
		const p = Math.max(0, Math.min(1, sites * 2 - k));
		return (
			<g opacity={p}>
				<circle cx={x} cy={y} r={4 + (1 - p) * 10} fill="none" stroke={C.terracota} strokeWidth={1.6} opacity={1 - p * 0.3} />
				<circle cx={x} cy={y} r={3.4} fill={C.terracota} />
				<line x1={x} y1={y} x2={x + dx * 0.8} y2={y + dy * 0.8} stroke={C.terracota} strokeWidth={1.1} />
				<text x={x + dx} y={y + dy} fontFamily={FONT.mono} fontSize={11.5 * labelScale} fill={ink} letterSpacing={0.6} textAnchor={dx < 0 ? 'end' : 'start'}>
					{label}
				</text>
			</g>
		);
	};
	return (
		<svg viewBox={`0 0 ${M.width} ${M.height}`} width="100%" height="100%" style={{overflow: 'visible'}}>
			<defs>
				<filter id="rio-glow" x="-20%" y="-20%" width="140%" height="140%">
					<feGaussianBlur stdDeviation="9" />
				</filter>
				<pattern id="reticula" width="40" height="40" patternUnits="userSpaceOnUse">
					<path d="M40,0 L0,0 0,40" fill="none" stroke={ink} strokeOpacity={0.07} strokeWidth={0.8} />
				</pattern>
			</defs>
			<rect x={-400} y={-400} width={M.width + 800} height={M.height + 800} fill="url(#reticula)" opacity={draw} />
			{Object.entries(M.paises)
				.filter(([k]) => k !== 'Mexico')
				.map(([k, d]) => (
					<path key={k} d={d} fill={ink} fillOpacity={0.05 * draw} stroke={ink} strokeOpacity={0.25} strokeWidth={0.8} pathLength={1} style={dash(draw)} />
				))}
			<path d={M.paises['Mexico']} fill={C.cremaOscuro} fillOpacity={0.35 * draw} stroke="none" />
			{Object.entries(M.estados).map(([k, d]) => (
				<path key={k} d={d} fill="none" stroke={ink} strokeOpacity={0.28 * states} strokeWidth={0.6} />
			))}
			<path d={M.estados['Guerrero']} fill={C.maiz} fillOpacity={0.28 * guerrero} stroke={C.tierra} strokeOpacity={guerrero} strokeWidth={1.4} />
			<path d={M.paises['Mexico']} fill="none" stroke={ink} strokeWidth={1.5} pathLength={1} style={dash(draw)} />
			{M.rios['Balsas'].map((d, i) => (
				<g key={i}>
					<path d={d} fill="none" stroke={C.maiz} strokeWidth={16} strokeOpacity={0.55 * glow} filter="url(#rio-glow)" strokeLinecap="round" />
					<path d={d} fill="none" stroke={C.milpa} strokeWidth={3.2} pathLength={1} style={dash(river)} strokeLinecap="round" />
				</g>
			))}
			<g opacity={guerrero}>
				<text x={gx} y={gy + 26} fontFamily={FONT.mono} fontSize={12 * labelScale} letterSpacing={3} fill={C.tierra} textAnchor="middle">
					GUERRERO
				</text>
			</g>
			{site('Valle de Tehuacán, Puebla', 'Valle de Tehuacán', 26, -22, 0)}
			{site('Guilá Naquitz, Oaxaca', 'Guilá Naquitz', 30, 20, 0.6)}
		</svg>
	);
};

export const MAP_W = M.width;
export const MAP_H = M.height;
export const mapPoint = (name: string) => M.sitios[name];
export const balsasCenter = (): [number, number] => {
	// centro aproximado del trazo del Balsas a partir de sus coordenadas
	const nums = M.rios['Balsas'].join(' ').match(/-?\d+\.?\d*/g)?.map(Number) ?? [];
	let sx = 0;
	let sy = 0;
	let n = 0;
	for (let i = 0; i + 1 < nums.length; i += 2) {
		sx += nums[i];
		sy += nums[i + 1];
		n++;
	}
	return [sx / n, sy / n];
};
