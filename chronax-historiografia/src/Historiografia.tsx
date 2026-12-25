import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Soundtrack} from './Soundtrack';
import {Grain} from './components/Atmosphere';
import {Subtitles} from './components/Subtitles';
import {loadFonts} from './fonts';
import {Escena} from './lib/scene';
import {TL, sceneSpan} from './lib/timeline';
import {S1} from './scenes/S1';
import {S2} from './scenes/S2';
import {S3} from './scenes/S3';
import {S4} from './scenes/S4';
import {S5} from './scenes/S5';
import {S6} from './scenes/S6';
import {S7} from './scenes/S7';
import {INTEGRAS} from './data/integras';

loadFonts();
const ESCENAS: Record<string, React.FC> = {s1: S1, s2: S2, s3: S3, s4: S4, s5: S5, s6: S6, s7: S7};

export const Historiografia: React.FC<{sonido?: boolean}> = ({sonido = true}) => {
	const s = useCurrentFrame() / TL.fps;
	// las reproducciones del INAH (CC BY-NC-ND) se muestran sin grano encima
	const limpio = INTEGRAS.some(([e, a, b]) => s >= sceneSpan(e).from + a && s < sceneSpan(e).from + b);
	return (
		<AbsoluteFill style={{background: '#070504'}}>
			{TL.scenes.map((e) => {
				const S = ESCENAS[e.id];
				// cada escena sigue montada mientras dura la transición con la siguiente
				return s >= e.from - 0.5 && s < e.to + 0.5 ? (
					<Escena key={e.id} id={e.id}>
						<S />
					</Escena>
				) : null;
			})}
			{limpio ? null : <Grain opacity={0.1} />}
			<Subtitles />
			{sonido ? <Soundtrack /> : null}
		</AbsoluteFill>
	);
};
