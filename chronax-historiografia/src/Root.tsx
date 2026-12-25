import React from 'react';
import {Composition} from 'remotion';
import {Historiografia} from './Historiografia';
import {Portada} from './Portada';
import {TL} from './lib/timeline';
import {FPS, H, W} from './theme';

export const RemotionRoot: React.FC = () => (
	<>
		<Composition id="Historiografia" component={Historiografia} durationInFrames={TL.totalFrames} fps={FPS} width={W} height={H} defaultProps={{sonido: true}} />
		<Composition id="Portada" component={Portada} durationInFrames={1} fps={FPS} width={W} height={H} />
	</>
);
