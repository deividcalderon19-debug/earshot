import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {rng} from '../lib/random';

/** Grano de película: ocho cuadros de ruido con desplazamiento determinista. */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.12}) => {
	const f = useCurrentFrame();
	const r = rng(f * 7919 + 13);
	const dx = Math.floor(r() * 200) - 100;
	const dy = Math.floor(r() * 200) - 100;
	return (
		<AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity, overflow: 'hidden'}}>
			<Img src={staticFile(`tex/grano-${f % 8}.png`)} style={{position: 'absolute', left: -120 + dx, top: -120 + dy, width: 1320, height: 2160}} />
		</AbsoluteFill>
	);
};

/** Velo oscuro tras los subtítulos y bajo el encabezado, para que se lean sobre cualquier imagen. */
export const Velos: React.FC = () => (
	<AbsoluteFill
		style={{
			pointerEvents: 'none',
			background:
				'linear-gradient(to bottom, rgba(10,6,4,0.66) 0%, rgba(10,6,4,0.52) 13%, rgba(10,6,4,0) 27%, rgba(10,6,4,0) 54%, rgba(10,6,4,0.56) 65%, rgba(10,6,4,0.68) 76%, rgba(10,6,4,0.5) 90%, rgba(10,6,4,0.42) 100%)',
		}}
	/>
);
