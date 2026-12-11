import React from 'react';
import {Composition} from 'remotion';
import {ElMaiz} from './ElMaiz';
import {Lab} from './Lab';
import {Portada} from './Portada';
import {TL} from './lib/timeline';
import {FPS, H, W} from './theme';

export const RemotionRoot: React.FC = () => (
	<>
		<Composition id="ElMaiz" component={ElMaiz} durationInFrames={TL.totalFrames} fps={FPS} width={W} height={H} />
		<Composition id="Portada" component={Portada} durationInFrames={1} fps={FPS} width={W} height={H} />
		<Composition id="Lab" component={Lab} durationInFrames={90} fps={FPS} width={W} height={H} />
	</>
);
