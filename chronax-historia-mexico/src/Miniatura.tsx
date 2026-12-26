import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Emblem} from './components/Marca';
import {cuadro} from './components/Tomas';
import {C, FONT} from './theme';

/** Miniatura 16:9 para YouTube: tres rostros de tres épocas, en orden cronológico.
 *  La esquina inferior derecha queda libre porque ahí YouTube pone la duración. */
type Panel = {src: string; w: number; h: number; k: number; cx: number; cy: number; x: number; y: number; filtro: string; tinte: string};
const PANELES: Panel[] = [
	{src: cuadro('e02_1', 62), w: 1080, h: 1920, k: 0.57, cx: 540, cy: 905, x: 226, y: 222, filtro: 'contrast(1.12) brightness(1.12) saturate(1.15)', tinte: 'rgba(60,120,95,0.20)'},
	{src: staticFile('img/sorjuana.jpg'), w: 1920, h: 2496, k: 0.52, cx: 915, cy: 700, x: 604, y: 272, filtro: 'contrast(1.1) brightness(1.2) saturate(0.95) sepia(0.22)', tinte: 'rgba(176,112,58,0.3)'},
	{src: staticFile('img/zapata.jpg'), w: 1920, h: 2743, k: 0.65, cx: 905, cy: 290, x: 1052, y: 187, filtro: 'grayscale(1) contrast(1.08) sepia(0.45) brightness(1.02)', tinte: 'rgba(200,140,50,0.12)'},
];
const D = 34; // inclinación de los cortes
const CORTES = [0, 436, 846, 1280];
const S = '0 4px 10px rgba(0,0,0,0.95), 0 0 46px rgba(0,0,0,0.75)';

export const Miniatura: React.FC = () => (
	<AbsoluteFill style={{background: '#0B0705', overflow: 'hidden'}}>
		{PANELES.map((p, i) => {
			const [a, b] = [i ? CORTES[i] : -60, i < 2 ? CORTES[i + 1] : 1340];
			return (
				<AbsoluteFill key={p.src} style={{clipPath: `polygon(${a + D}px 0, ${b + D}px 0, ${b - D}px 720px, ${a - D}px 720px)`, background: '#0B0705'}}>
					<Img src={p.src} style={{position: 'absolute', maxWidth: 'none', width: p.w * p.k, height: p.h * p.k, left: p.x - p.cx * p.k, top: p.y - p.cy * p.k, filter: p.filtro}} />
					<AbsoluteFill style={{background: p.tinte, mixBlendMode: 'color'}} />
				</AbsoluteFill>
			);
		})}
		<svg width={1280} height={720} style={{position: 'absolute'}}>{[436, 846].map((x) => <path key={x} d={`M${x + D},0 L${x - D},720`} stroke={C.ocre} strokeWidth={7} />)}</svg>
		<AbsoluteFill style={{background: 'linear-gradient(rgba(11,7,5,0.25), transparent 18%, transparent 46%, rgba(11,7,5,0.86) 70%, #0B0705 92%)'}} />
		<div style={{position: 'absolute', left: 48, top: 436, fontFamily: FONT.serif, fontWeight: 700, fontSize: 232, lineHeight: 0.9, letterSpacing: '0.012em', color: '#FFF6E0', textShadow: S}}>MÉXICO</div>
		<div style={{position: 'absolute', left: 58, top: 640, fontFamily: FONT.sans, fontWeight: 700, fontSize: 50, lineHeight: 1, color: C.ocreClaro, textShadow: S}}>Su historia en 15 minutos</div>
		<div style={{position: 'absolute', left: 742, top: 634, display: 'flex', alignItems: 'center', gap: 14}}>
			<Emblem size={58} draw={1} />
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 40, letterSpacing: '0.16em', color: C.ocre, textShadow: S}}>CHRONAX</div>
		</div>
	</AbsoluteFill>
);
