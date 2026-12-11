import React from 'react';
import {C} from '../theme';

/** Emblema de CHRONAX: anillo cronológico con marcas y un grano al centro. */
export const Emblem: React.FC<{size?: number; draw?: number; color?: string}> = ({size = 120, draw = 1, color = C.maiz}) => {
	const ticks = 36;
	return (
		<svg width={size} height={size} viewBox="0 0 120 120">
			<circle cx={60} cy={60} r={54} fill="none" stroke={color} strokeWidth={2.4} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - draw} transform="rotate(-90 60 60)" />
			{Array.from({length: ticks}, (_, i) => {
				const a = (i / ticks) * Math.PI * 2 - Math.PI / 2;
				const long = i % 9 === 0;
				const r1 = long ? 40 : 45;
				const vis = draw * ticks > i ? 1 : 0;
				return <line key={i} x1={60 + Math.cos(a) * r1} y1={60 + Math.sin(a) * r1} x2={60 + Math.cos(a) * 49} y2={60 + Math.sin(a) * 49} stroke={color} strokeWidth={long ? 2.4 : 1.2} opacity={vis} />;
			})}
			<path d="M60,34 C72,34 79,45 77,58 C75,72 68,84 60,86 C52,84 45,72 43,58 C41,45 48,34 60,34 Z" fill={color} opacity={draw} />
			<path d="M60,48 C64,50 66,58 64,68 C63,73 61,76 60,77 C59,76 57,73 56,68 C54,58 56,50 60,48 Z" fill={C.obsidiana} opacity={0.55 * draw} />
		</svg>
	);
};
