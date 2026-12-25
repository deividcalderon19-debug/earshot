import React from 'react';
import datos from '../data/censos.json';
import {ease, lerp} from '../lib/animframe';
import {useT} from '../lib/scene';
import {C, FONT, SOMBRA} from '../theme';

/** Población total de México según los censos de 1895 a 1970, dibujada conforme avanza el tiempo. */
export const Grafica: React.FC<{de: number; x: number; y: number; w: number; h: number}> = ({de, x, y, w, h}) => {
	const t = useT();
	const p = lerp(t, [de + 0.1, de + 1.25], [0, 1], ease.inOut);
	const [a0, a1] = [1895, 1970];
	const X = (a: number) => ((a - a0) / (a1 - a0)) * w;
	const Y = (v: number) => h - (v / 50) * h;
	const lim = a0 + (a1 - a0) * p;
	const P = datos.serie.map(([a, v]) => [a, v] as const);
	const linea = P.map(([a, v], i) => `${i ? 'L' : 'M'}${X(a)},${Y(v)}`).join('');
	return (
		<svg width={w + 170} height={h + 130} viewBox={`-30 -70 ${w + 170} ${h + 130}`} style={{position: 'absolute', left: x - 30, top: y - 70, overflow: 'visible', filter: 'drop-shadow(0 2px 5px rgba(0,0,0,.8))', opacity: lerp(t, [de, de + 0.2], [0, 1])}}>
			{[0, 25, 50].map((v) => (
				<g key={v}>
					<line x1={0} x2={w} y1={Y(v)} y2={Y(v)} stroke={C.beige} strokeWidth={1.5} opacity={v ? 0.28 : 0.7} />
					{v ? (
						<text x={0} y={Y(v) - 10} fill={C.crema} opacity={0.8} fontFamily={FONT.sans} fontSize={24}>
							{v} millones
						</text>
					) : null}
				</g>
			))}
			<clipPath id="avance">
				<rect x={-20} y={-60} width={20 + X(lim)} height={h + 80} />
			</clipPath>
			<g clipPath="url(#avance)">
				<path d={`${linea}L${w},${h}L0,${h}Z`} fill={C.ocre} opacity={0.16} />
				<path d={linea} fill="none" stroke={C.ocre} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" />
			</g>
			{P.map(([a, v]) => (
				<circle key={a} cx={X(a)} cy={Y(v)} r={8} fill={C.ocre} stroke={C.noche} strokeWidth={3} opacity={lim >= a - 0.5 ? 1 : 0} />
			))}
			{[1895, 1921, 1950, 1970].map((a) => (
				<text key={a} x={X(a)} y={h + 40} textAnchor="middle" fill={C.crema} fontFamily={FONT.sans} fontWeight={500} fontSize={27} opacity={lim >= a - 0.5 ? 1 : 0.35}>
					{a}
				</text>
			))}
			<text x={X(1895) - 4} y={Y(12.6) - 26} fill={C.crema} fontFamily={FONT.serif} fontWeight={700} fontSize={44} opacity={lerp(p, [0, 0.1], [0, 1])}>
				12.6
			</text>
			<text x={X(1970)} y={Y(48.2) - 24} textAnchor="middle" fill={C.crema} fontFamily={FONT.serif} fontWeight={700} fontSize={56} opacity={lerp(p, [0.92, 1], [0, 1])} style={{textShadow: SOMBRA}}>
				48.2
			</text>
		</svg>
	);
};
