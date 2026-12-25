import React from 'react';
import {C} from '../theme';

/** Emblema de CHRONAX: anillo cronológico con marcas; al centro, el libro abierto de este reel. */
export const Emblem: React.FC<{size?: number; draw?: number; color?: string}> = ({size = 120, draw = 1, color = C.ocre}) => (
	<svg width={size} height={size} viewBox="0 0 120 120">
		<circle cx={60} cy={60} r={54} fill="none" stroke={color} strokeWidth={2.4} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - draw} transform="rotate(-90 60 60)" />
		{Array.from({length: 36}, (_, i) => {
			const a = (i / 36) * Math.PI * 2 - Math.PI / 2;
			const largo = i % 9 === 0;
			const r1 = largo ? 40 : 45;
			return <line key={i} x1={60 + Math.cos(a) * r1} y1={60 + Math.sin(a) * r1} x2={60 + Math.cos(a) * 49} y2={60 + Math.sin(a) * 49} stroke={color} strokeWidth={largo ? 2.4 : 1.2} opacity={draw * 36 > i ? 1 : 0} />;
		})}
		<g opacity={draw} fill={color}>
			<path d="M58.8,48 C52,42.500 43,41 34,42.500 L34,73 C43,71.500 52,73 58.8,78.500 Z" />
			<path d="M61.2,48 C68,42.500 77,41 86,42.500 L86,73 C77,71.500 68,73 61.2,78.500 Z" />
			<path d="M34,76.500 C43,75 52,76.500 60,82 C68,76.500 77,75 86,76.500 L86,79 C77,77.500 68,79 60,84.500 C52,79 43,77.500 34,79 Z" />
		</g>
		<g opacity={0.75 * draw} fill="none" stroke={C.obsidiana} strokeWidth={1.7}>
			<path d="M39,50 C44.500,49.500 50,50.700 54.500,53.500 M39,56.500 C44.500,56 50,57.200 54.500,60 M39,63 C44.500,62.500 50,63.700 54.500,66.500" />
			<path d="M81,50 C75.500,49.500 70,50.700 65.500,53.500 M81,56.500 C75.500,56 70,57.200 65.500,60 M81,63 C75.500,62.500 70,63.700 65.500,66.500" />
		</g>
	</svg>
);
