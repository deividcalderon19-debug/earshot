import React, {createContext, useContext} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {cuadroEscena} from '../three/plan';
import fractura from '../data/fractura.json';
import {C} from '../theme';
import {ease, prog} from './animframe';

/** Todo el reel usa un solo reloj: el tiempo de cada escena se mide desde su inicio nominal. */
const Ctx = createContext<string>('s1');
export const Escena: React.FC<{id: string; children: React.ReactNode}> = ({id, children}) => <Ctx.Provider value={id}>{children}</Ctx.Provider>;
export const useEscena = () => useContext(Ctx);
export const useT = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	return (f - cuadroEscena(useContext(Ctx))) / fps;
};

type Celda = {c: number[]; p: number[][]};
const CEL = fractura as Celda[];
/** tepalcates que crecen desde su centro hasta cubrir el cuadro */
const trazo = (p: number, [ox, oy]: [number, number]) =>
	CEL.map(({c, p: q}) => {
		const d = Math.hypot(c[0] - ox, c[1] - oy) / 1500;
		const k = ease.cine(Math.min(1, Math.max(0, (p * 1.55 - d * 0.55) / 1)));
		if (k <= 0.001) return '';
		const e = k * 1.012;
		return `M${q.map(([x, y]) => `${(c[0] + (x - c[0]) * e).toFixed(1)},${(c[1] + (y - c[1]) * e).toFixed(1)}`).join('L')}Z`;
	}).join('');

export type Entrada = 'corte' | 'fundido' | 'fractura';

/** Un plano del montaje. Se pinta sobre el anterior y entra por corte, fundido o fractura. */
export const Plano: React.FC<{de: number; a: number; entra?: Entrada; d?: number; origen?: [number, number]; children: React.ReactNode}> = ({de, a, entra = 'corte', d = 0.4, origen = [540, 900], children}) => {
	const t = useT();
	if (t < de - 1e-4 || t >= a) return null;
	const p = prog(t, de, de + d, (x) => x);
	if (entra === 'corte' || p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
	if (entra === 'fundido') return <AbsoluteFill style={{opacity: ease.inOut(p)}}>{children}</AbsoluteFill>;
	const tr = trazo(p, origen);
	return (
		<>
			<AbsoluteFill style={{background: 'rgba(8,5,3,0.55)', opacity: Math.min(1, p * 4)}} />
			<AbsoluteFill style={{clipPath: tr ? `path('${tr}')` : 'inset(50%)'}}>{children}</AbsoluteFill>
			<svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
				<path d={tr} fill="none" stroke={C.ocreClaro} strokeWidth={2.5} opacity={(1 - p) * 0.75} />
			</svg>
		</>
	);
};
