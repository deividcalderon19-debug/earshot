import React, {createContext, useContext} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {cuadroEscena} from '../three/plan';
import {ease, prog} from './animframe';

/** Todo el reel usa un solo reloj: el tiempo de cada escena se mide desde su inicio nominal. */
const Ctx = createContext<string>('s1');
export const Escena: React.FC<{id: string; children: React.ReactNode}> = ({id, children}) => <Ctx.Provider value={id}>{children}</Ctx.Provider>;
export const useT = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	return (f - cuadroEscena(useContext(Ctx))) / fps;
};

export type Entrada = 'corte' | 'fundido' | 'pagina' | 'luz';

/**
 * Un plano del montaje. Se pinta sobre el anterior y entra por corte, fundido, vuelta de página o golpe de luz.
 * `cola`: segundos que sigue debajo del plano siguiente, para que las transiciones no pasen por negro.
 */
export const COLA = 0.45;
export const Plano: React.FC<{de: number; a: number; entra?: Entrada; d?: number; cola?: number; children: React.ReactNode}> = ({de, a, entra = 'corte', d = 0.4, cola = COLA, children}) => {
	const t = useT();
	if (t < de - 1e-4 || t >= a + cola) return null;
	const p = prog(t, de, de + d, (x) => x);
	if (entra === 'corte' || p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
	if (entra === 'fundido') return <AbsoluteFill style={{opacity: ease.inOut(p)}}>{children}</AbsoluteFill>;
	if (entra === 'luz')
		return (
			<>
				<AbsoluteFill style={{opacity: Math.min(1, p * 2.2)}}>{children}</AbsoluteFill>
				<AbsoluteFill style={{mixBlendMode: 'screen', opacity: Math.pow(Math.sin(Math.PI * Math.min(1, p)), 0.8), background: `radial-gradient(ellipse 120% 70% at ${20 + 70 * p}% 40%, #ffdf9f 0%, #d9742a 32%, #4a0f08 68%, #000 100%)`}} />
			</>
		);
	// vuelta de página: la toma nueva gira sobre el lomo izquierdo
	const k = ease.cine(p);
	return (
		<>
			<AbsoluteFill style={{background: `linear-gradient(90deg, rgba(8,5,3,0.75) ${k * 100}%, rgba(8,5,3,0.15) ${Math.min(100, k * 100 + 30)}%)`, opacity: Math.min(1, p * 3)}} />
			<AbsoluteFill style={{perspective: 2600, perspectiveOrigin: '0% 45%'}}>
				<AbsoluteFill style={{transformOrigin: '0% 50%', transform: `rotateY(${(1 - k) * 88}deg)`, boxShadow: '30px 0 90px rgba(0,0,0,0.8)', overflow: 'hidden'}}>
					{children}
					<AbsoluteFill style={{background: `linear-gradient(90deg, rgba(20,10,4,0.65), rgba(255,226,170,${0.35 * (1 - k)}) 60%, rgba(20,10,4,0.5))`, opacity: 1 - k}} />
				</AbsoluteFill>
			</AbsoluteFill>
		</>
	);
};
