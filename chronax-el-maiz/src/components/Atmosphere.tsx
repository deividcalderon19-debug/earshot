import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {rng} from '../lib/random';

/** Grano de película: 8 cuadros de ruido que se alternan con desplazamiento aleatorio determinista. */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.14}) => {
	const f = useCurrentFrame();
	const r = rng(f * 7919 + 13);
	const dx = Math.floor(r() * 200) - 100;
	const dy = Math.floor(r() * 200) - 100;
	return (
		<AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity, overflow: 'hidden'}}>
			<Img
				src={staticFile(`tex/grano-${f % 8}.png`)}
				style={{position: 'absolute', left: -120 + dx, top: -120 + dy, width: 1320, height: 2160, imageRendering: 'auto'}}
			/>
		</AbsoluteFill>
	);
};

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.62}) => (
	<AbsoluteFill
		style={{
			pointerEvents: 'none',
			background: `radial-gradient(ellipse 78% 62% at 50% 46%, rgba(0,0,0,0) 52%, rgba(34,23,14,${strength}) 100%)`,
		}}
	/>
);

/** Luz cálida que respira muy despacio (fugas de luz suaves, sin destellos exagerados). */
export const WarmLight: React.FC<{opacity?: number; x?: number; y?: number}> = ({opacity = 0.18, x = 30, y = 12}) => {
	const f = useCurrentFrame();
	const k = Math.sin(f / 70) * 0.5 + 0.5;
	return (
		<AbsoluteFill
			style={{
				pointerEvents: 'none',
				mixBlendMode: 'screen',
				opacity: opacity * (0.75 + k * 0.25),
				background: `radial-gradient(circle at ${x + Math.sin(f / 110) * 6}% ${y + Math.cos(f / 130) * 4}%, rgba(240,200,120,0.85) 0%, rgba(217,171,69,0.25) 28%, rgba(0,0,0,0) 60%)`,
			}}
		/>
	);
};
