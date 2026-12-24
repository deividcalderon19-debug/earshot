import React from 'react';
import {C} from '../theme';

/** Emblema de CHRONAX: anillo cronológico con marcas; al centro, la vasija de este reel. */
export const Emblem: React.FC<{size?: number; draw?: number; color?: string}> = ({size = 120, draw = 1, color = C.ocre}) => (
	<svg width={size} height={size} viewBox="0 0 120 120">
		<circle cx={60} cy={60} r={54} fill="none" stroke={color} strokeWidth={2.4} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - draw} transform="rotate(-90 60 60)" />
		{Array.from({length: 36}, (_, i) => {
			const a = (i / 36) * Math.PI * 2 - Math.PI / 2;
			const largo = i % 9 === 0;
			const r1 = largo ? 40 : 45;
			return <line key={i} x1={60 + Math.cos(a) * r1} y1={60 + Math.sin(a) * r1} x2={60 + Math.cos(a) * 49} y2={60 + Math.sin(a) * 49} stroke={color} strokeWidth={largo ? 2.4 : 1.2} opacity={draw * 36 > i ? 1 : 0} />;
		})}
		<path d="M37,39 C41,43 43.5,47 44,52 L44.6,68 C45,77 51,82 60,82 C69,82 75,77 75.4,68 L76,52 C76.500,47 79,43 83,39 C70,36.500 50,36.500 37,39 Z" fill={color} opacity={draw} />
		<path d="M45.500,54 L51,54 L51,59 L56,59 L56,64 L60,64 L60,59 L64,59 L64,54 L74.500,54" fill="none" stroke={C.obsidiana} strokeWidth={2.4} opacity={0.75 * draw} />
	</svg>
);
