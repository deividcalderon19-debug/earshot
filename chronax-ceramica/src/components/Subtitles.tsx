import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, SAFE, SOMBRA} from '../theme';
import {TL} from '../lib/timeline';
import {ease, lerp} from '../lib/animframe';

/** Subtítulos sincronizados con las marcas de palabra de la narración: dos líneas como máximo. */
export const Subtitles: React.FC = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = f / fps;
	const cue = TL.cues.find((c) => t >= c.t0 - 0.12 && t < c.t1);
	if (!cue) return null;
	const appear = lerp(t, [cue.t0 - 0.12, cue.t0 + 0.08], [0, 1], ease.out);
	const vanish = lerp(t, [cue.t1 - 0.12, cue.t1], [1, 0], ease.inOut);
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<div style={{position: 'absolute', left: 70, right: 70, bottom: SAFE.bottom + 6, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, opacity: Math.min(appear, vanish), transform: `translateY(${(1 - appear) * 12}px)`}}>
				{cue.lines.map((line, li) => (
					<div key={li} style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 47, lineHeight: 1.22, color: C.crema, textAlign: 'center', whiteSpace: 'nowrap', textShadow: SOMBRA}}>
						{line.map((w, wi) => (
							<span key={wi} style={{color: w.hl ? C.ocre : C.crema, fontWeight: w.hl ? 600 : 500, opacity: lerp(t, [w.t0 - 0.05, w.t0 + 0.12], [0.62, 1])}}>
								{w.text}
								{wi < line.length - 1 ? ' ' : ''}
							</span>
						))}
					</div>
				))}
			</div>
		</AbsoluteFill>
	);
};
