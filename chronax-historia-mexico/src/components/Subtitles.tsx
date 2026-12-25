import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT, SAFE} from '../theme';
import {TL} from '../lib/timeline';
import {ease, lerp} from '../lib/animframe';

/** Subtítulos sincronizados con las marcas de palabra de la narración: dos líneas como máximo. */
export const Subtitles: React.FC<{desde?: number}> = ({desde = 0}) => {
	const f = useCurrentFrame() + desde;
	const {fps} = useVideoConfig();
	const t = f / fps;
	const cue = TL.cues.find((c) => t >= c.t0 - 0.12 && t < c.t1);
	if (!cue) return null;
	const sale = lerp(t, [cue.t0 - 0.12, cue.t0 + 0.08], [0, 1], ease.out);
	const va = lerp(t, [cue.t1 - 0.12, cue.t1], [1, 0], ease.inOut);
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: SAFE.bottom - 90, height: 330, background: 'radial-gradient(58% 50% at 50% 50%, rgba(6,5,4,0.62), rgba(6,5,4,0.30) 60%, transparent)', opacity: Math.min(sale, va)}} />
			<div style={{position: 'absolute', left: 64, right: 64, bottom: SAFE.bottom + 6, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, opacity: Math.min(sale, va), transform: `translateY(${(1 - sale) * 12}px)`}}>
				{cue.lines.map((line, li) => (
					<div key={li} style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 48, lineHeight: 1.22, textAlign: 'center', whiteSpace: 'nowrap', textShadow: '0 2px 3px rgba(0,0,0,0.95), 0 0 14px rgba(0,0,0,0.8), 0 0 34px rgba(0,0,0,0.6)'}}>
						{line.map((w, wi) => (
							<span key={wi} style={{color: w.hl ? C.ocreClaro : '#FBF5E6', opacity: lerp(t, [w.t0 - 0.05, w.t0 + 0.12], [0.64, 1])}}>{w.text}{wi < line.length - 1 ? ' ' : ''}</span>
						))}
					</div>
				))}
			</div>
		</AbsoluteFill>
	);
};
