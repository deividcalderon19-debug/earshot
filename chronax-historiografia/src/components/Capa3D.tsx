import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Motor, type Escena as Escena3D} from '../three/motor';
import {cuadroEscena, toma} from '../three/plan';
import {TOMAS} from '../three/tomas';

/** Con REMOTION_CACHE3D=1 se usan los cuadros de `npm run tomas`; sin ella, Three.js pinta en vivo dentro de Remotion. */
const CACHE = process.env.REMOTION_CACHE3D === '1';
/** muestras por cuadro y resolución interna del modo en vivo; «1,0.3» sirve para revisar rápido */
const [MUESTRAS, ESCALA] = (process.env.REMOTION_CALIDAD3D ?? '5,0.74').split(',').map(Number);

export const Capa3D: React.FC<{id: string; t?: number}> = ({id, t}) => (CACHE && t === undefined ? <Guardada id={id} /> : <Viva id={id} fijo={t} />);

const Guardada: React.FC<{id: string}> = ({id}) => {
	const {fps} = useVideoConfig();
	const {escena, a} = toma(id);
	// al terminar la toma se sostiene su último cuadro mientras entra el plano siguiente
	const f = Math.min(useCurrentFrame(), cuadroEscena(escena) + Math.ceil(a * fps));
	return (
		<AbsoluteFill>
			<Img src={staticFile(`cache3d/${id}/${String(f).padStart(5, '0')}.jpg`)} style={{width: '100%', height: '100%'}} />
		</AbsoluteFill>
	);
};

const Viva: React.FC<{id: string; fijo?: number}> = ({id, fijo}) => {
	const f = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	const cv = useRef<HTMLCanvasElement>(null);
	const [m, setM] = useState<{motor: Motor; e: Escena3D} | null>(null);
	const [espera] = useState(() => delayRender(`toma ${id}`, {timeoutInMilliseconds: 120000}));
	useEffect(() => {
		if (!cv.current) return;
		const motor = new Motor(cv.current, width, height, ESCALA);
		let vivo = true;
		TOMAS[id]({url: (r) => staticFile(r), motor}).then((e) => vivo && setM({motor, e}));
		return () => {
			vivo = false;
			motor.cierra();
		};
	}, [id, width, height]);
	useLayoutEffect(() => {
		if (!m) return;
		m.motor.pinta(m.e, fijo ?? (f - cuadroEscena(toma(id).escena)) / fps, MUESTRAS);
		continueRender(espera);
	}, [m, f, fps, id, fijo, espera]);
	return (
		<AbsoluteFill>
			<canvas ref={cv} style={{width: '100%', height: '100%'}} />
		</AbsoluteFill>
	);
};
