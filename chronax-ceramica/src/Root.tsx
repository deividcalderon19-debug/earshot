import React from 'react';
import {Composition} from 'remotion';
import {CeramicaPrehispanica} from './CeramicaPrehispanica';
import {Portada} from './Portada';
import {TL} from './lib/timeline';
import {FPS, H, W} from './theme';

export const RemotionRoot: React.FC = () => (
	<>
		<Composition id="CeramicaPrehispanica" component={CeramicaPrehispanica} durationInFrames={TL.totalFrames} fps={FPS} width={W} height={H} defaultProps={{sonido: true}} />
		<Composition id="Portada" component={Portada} durationInFrames={1} fps={FPS} width={W} height={H} />
	</>
);
