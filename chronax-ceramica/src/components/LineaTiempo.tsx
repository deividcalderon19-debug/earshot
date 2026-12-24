import React from 'react';
import {C, FONT, SOMBRA} from '../theme';
import {useT} from '../lib/scene';
import {ease, lerp} from '../lib/animframe';

/** Periodos según el esquema cronológico de la fuente. Los años a. C. van en negativo. */
export const PERIODOS = [
	{n: 'Preclásico', ini: -2500, fin: 200, txt: '2500 a. C.–200 d. C.', col: '#A8623C'},
	{n: 'Clásico', ini: 200, fin: 900, txt: '200–900 d. C.', col: '#D9AB45'},
	{n: 'Posclásico', ini: 900, fin: 1521, txt: '900–1521 d. C.', col: '#C4452F'},
] as const;
const X0 = 84;
const X1 = 996;
/** posición a escala: la barra mide 4021 años */
export const xAno = (a: number) => X0 + ((a + 2500) / 4021) * (X1 - X0);
export const Y_BARRA = 486;

export const LineaTiempo: React.FC<{de: number; pasos: [number, number, number]; todos: number}> = ({de, pasos, todos}) => {
	const t = useT();
	if (t < de) return null;
	const k = lerp(t, [de, de + 0.7], [0, 1], ease.cine);
	const act = t >= pasos[2] ? 2 : t >= pasos[1] ? 1 : 0;
	const junto = lerp(t, [todos, todos + 0.5], [0, 1], ease.inOut);
	const marca = [
		{a: -2500, s: '2500 a. C.', al: 'left'},
		{a: 200, s: '200 d. C.', al: 'center'},
		{a: 900, s: '900', al: 'center'},
		{a: 1521, s: '1521', al: 'right'},
	] as const;
	return (
		<>
			{PERIODOS.map((p, i) => {
				const t0 = pasos[i];
				const t1 = i < 2 ? pasos[i + 1] : todos;
				if (t < t0 || t > t1 + 0.05) return null;
				const o = Math.min(lerp(t, [t0, t0 + 0.25], [0, 1], ease.out), lerp(t, [t1 - 0.15, t1], [1, 0]));
				return (
					<div key={p.n} style={{position: 'absolute', left: X0, top: 292, opacity: o, transform: `translateX(${(1 - lerp(t, [t0, t0 + 0.4], [0, 1], ease.out)) * 40}px)`, textShadow: SOMBRA, whiteSpace: 'nowrap'}}>
						<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 112, lineHeight: 1, color: C.crema}}>{p.n}</div>
						<div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 36, color: C.ocreClaro, marginTop: 6}}>{p.txt}</div>
					</div>
				);
			})}
			<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 2px 5px rgba(0,0,0,.8))'}}>
				<rect x={X0} y={Y_BARRA} width={(X1 - X0) * k} height={16} fill="rgba(233,223,198,0.22)" />
				{PERIODOS.map((p, i) => {
					const w = xAno(p.fin) - xAno(p.ini);
					const lleno = lerp(t, [pasos[i], pasos[i] + 0.7], [0, 1], ease.cine);
					return <rect key={p.n} x={xAno(p.ini) + 1.500} y={Y_BARRA} width={Math.max(0, (w - 3) * lleno)} height={16} fill={p.col} opacity={act === i ? 1 : 0.55 + 0.45 * junto} />;
				})}
				{marca.map((m) => (
					<line key={m.a} x1={xAno(m.a)} x2={xAno(m.a)} y1={Y_BARRA - 7} y2={Y_BARRA + 24} stroke={C.crema} strokeWidth={2.2} opacity={lerp(k, [((m.a + 2500) / 4021) * 0.9, ((m.a + 2500) / 4021) * 0.9 + 0.1], [0, 1])} />
				))}
			</svg>
			{marca.map((m) => (
				<div
					key={m.a}
					style={{
						position: 'absolute',
						top: Y_BARRA + 30,
						left: m.al === 'left' ? X0 : m.al === 'center' ? xAno(m.a) - 100 : X1 - 200,
						width: 200,
						textAlign: m.al,
						fontFamily: FONT.mono,
						fontWeight: 500,
						fontSize: 23,
						color: C.crema,
						textShadow: SOMBRA,
						opacity: lerp(k, [((m.a + 2500) / 4021) * 0.9, ((m.a + 2500) / 4021) * 0.9 + 0.1], [0, 0.95]),
					}}
				>
					{m.s}
				</div>
			))}
		</>
	);
};
