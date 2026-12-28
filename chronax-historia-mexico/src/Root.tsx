import React from 'react';
import {Composition, Still} from 'remotion';
import {Documental, EP_FIN, EP_INI, Portadilla, Salida} from './Documental';
import {AV, Avance, CORTES_AVANCE} from './Avance';
import {Miniatura} from './Miniatura';
import {Portada} from './Portada';
import {TL} from './lib/timeline';
import {loadFonts} from './fonts';

loadFonts();
const V = {fps: 30, width: 1080, height: 1920} as const;
export const Root: React.FC = () => (
	<>
		<Composition id="Documental" component={Documental} durationInFrames={TL.totalFrames} {...V} defaultProps={{sonido: true}} />
		<Composition id="Portadilla" component={Portadilla} durationInFrames={EP_INI} {...V} defaultProps={{acto: 1}} />
		<Composition id="Salida" component={Salida} durationInFrames={EP_FIN} {...V} />
		<Composition id="Avance" component={Avance} durationInFrames={AV.total} {...V} defaultProps={{cortes: CORTES_AVANCE}} />
		<Still id="Portada" component={Portada} width={1080} height={1920} />
		<Still id="Miniatura" component={Miniatura} width={1280} height={720} />
	</>
);
