import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, SAFE} from '../theme';
import {TL} from '../lib/timeline';
import {lerp, ease} from '../lib/animframe';

/** Subtítulos sincronizados: máximo dos líneas, palabras clave en amarillo maíz. */
export const Subtitles: React.FC<{hideFrom?: number}> = ({hideFrom = Infinity}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = f / fps;
	const cue = TL.cues.find((c) => t >= c.t0 - 0.12 && t < c.t1);
	if (!cue || cue.t0 >= hideFrom) return null; // el título final repite la última frase
	const appear = lerp(t, [cue.t0 - 0.12, cue.t0 + 0.1], [0, 1], ease.out);
	const vanish = lerp(t, [cue.t1 - 0.14, cue.t1], [1, 0], ease.inOut);
	const o = Math.min(appear, vanish);
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<div
				style={{
					position: 'absolute',
					left: 70,
					right: 70,
					bottom: SAFE.bottom + 6,
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					gap: 6,
					opacity: o,
					transform: `translateY(${(1 - appear) * 14}px)`,
				}}
			>
				{cue.lines.map((line, li) => (
					<div
						key={li}
						style={{
							fontFamily: FONT.sans,
							fontWeight: 500,
							fontSize: 45,
							lineHeight: 1.22,
							letterSpacing: 0.2,
							color: C.crema,
							textAlign: 'center',
							whiteSpace: 'nowrap',
							textShadow: '0 2px 3px rgba(0,0,0,0.85), 0 0 18px rgba(0,0,0,0.55)',
						}}
					>
						{line.map((w, wi) => {
							const said = lerp(t, [w.t0 - 0.05, w.t0 + 0.12], [0.62, 1]);
							return (
								<span
									key={wi}
									style={{
										color: w.hl ? C.maiz : C.crema,
										fontWeight: w.hl ? 600 : 500,
										opacity: said,
									}}
								>
									{w.text}
									{wi < line.length - 1 ? ' ' : ''}
								</span>
							);
						})}
					</div>
				))}
			</div>
		</AbsoluteFill>
	);
};

/** Banda oscura muy suave tras los subtítulos para legibilidad sobre imágenes claras. */
export const SubtitleBed: React.FC = () => (
	<AbsoluteFill
		style={{
			pointerEvents: 'none',
			background: `linear-gradient(to bottom, rgba(36,25,16,0) 60%, rgba(36,25,16,0.5) 70%, rgba(36,25,16,0.6) 78%, rgba(36,25,16,0.42) 88%, rgba(36,25,16,0.3) 100%)`,
		}}
	/>
);
