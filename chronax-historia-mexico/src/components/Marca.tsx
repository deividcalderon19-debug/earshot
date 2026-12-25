import React from 'react';
import {Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';

/** Emblema de CHRONAX: anillo cronológico con marcas; al centro, un basamento escalonado. */
export const Emblem: React.FC<{size?: number; draw?: number; color?: string}> = ({size = 120, draw = 1, color = C.ocre}) => (
	<svg width={size} height={size} viewBox="0 0 120 120">
		<circle cx={60} cy={60} r={54} fill="none" stroke={color} strokeWidth={2.4} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - draw} transform="rotate(-90 60 60)" />
		{Array.from({length: 36}, (_, i) => {
			const a = (i / 36) * Math.PI * 2 - Math.PI / 2;
			const largo = i % 9 === 0;
			const r1 = largo ? 40 : 45;
			return <line key={i} x1={60 + Math.cos(a) * r1} y1={60 + Math.sin(a) * r1} x2={60 + Math.cos(a) * 49} y2={60 + Math.sin(a) * 49} stroke={color} strokeWidth={largo ? 2.4 : 1.2} opacity={draw * 36 > i ? 1 : 0} />;
		})}
		<g fill={color}>
			{[0, 1, 2, 3].map((k) => <rect key={k} x={33 + k * 6} y={72 - k * 9} width={54 - k * 12} height={7.4} opacity={Math.min(1, Math.max(0, draw * 5 - k))} />)}
			<rect x={54} y={36.5} width={12} height={7} opacity={Math.min(1, Math.max(0, draw * 5 - 4))} />
		</g>
	</svg>
);
/** Rótulo provisional. Para usar el logotipo definitivo, guardarlo como public/marca/logotipo.svg y poner LOGO en true. */
export const LOGO = false;
export const Rotulo: React.FC<{p?: number; tam?: number}> = ({p = 1, tam = 104}) =>
	LOGO ? <Img src={staticFile('marca/logotipo.svg')} style={{width: tam * 7.4, opacity: p}} /> : (
		<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: tam, lineHeight: 1, letterSpacing: `${0.34 - 0.14 * p}em`, marginRight: '-0.2em', whiteSpace: 'nowrap', opacity: p, backgroundImage: `linear-gradient(100deg, #8E6424 0%, ${C.ocre} 22%, #FBE7B4 ${20 + 40 * p}%, ${C.ocre} ${50 + 30 * p}%, #96692A 100%)`, WebkitBackgroundClip: 'text', color: 'transparent'}}>CHRONAX</div>
	);
