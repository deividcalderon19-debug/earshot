import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, FONT} from './theme';
import {loadFonts} from './fonts';
import {Grain, Vignette} from './components/Atmosphere';
import {Cob, GRANOS} from './components/Mazorca';
import {Emblem} from './components/Marca';

loadFonts();

/** Portada vertical (1080 × 1920). Lo esencial queda dentro del recorte 4:5 / 3:4 de la cuadrícula del perfil. */
export const Portada: React.FC = () => (
	<AbsoluteFill style={{background: '#0B0908', overflow: 'hidden'}}>
		<div
			style={{
				position: 'absolute',
				left: 0,
				right: 0,
				top: 0,
				height: 1180,
				clipPath: 'polygon(40% 0, 60% 0, 82% 100%, 18% 100%)',
				background: 'linear-gradient(to bottom, rgba(255,228,170,0.02) 0%, rgba(255,228,170,0.13) 55%, rgba(255,220,150,0.22) 100%)',
				filter: 'blur(18px)',
			}}
		/>
		<div style={{position: 'absolute', left: 190, top: 1000, width: 700, height: 200, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(255,214,140,0.30) 0%, rgba(0,0,0,0) 70%)'}} />
		{[
			{g: GRANOS[3], x: 360, rot: -17, s: 0.9, id: 'p-azul'},
			{g: GRANOS[0], x: 720, rot: 15, s: 0.9, id: 'p-blanco'},
			{g: GRANOS[2], x: 455, rot: -7, s: 0.97, id: 'p-rojo'},
			{g: GRANOS[4], x: 625, rot: 7, s: 0.97, id: 'p-morado'},
			{g: GRANOS[1], x: 540, rot: 0, s: 1.12, id: 'p-amarillo'},
		].map((c) => (
			<div
				key={c.id}
				style={{
					position: 'absolute',
					left: c.x - 90,
					top: 520,
					width: 180,
					height: 500,
					transform: `rotate(${c.rot}deg) scale(${c.s})`,
					transformOrigin: '50% 100%',
					filter: 'drop-shadow(0 24px 26px rgba(0,0,0,0.75))',
				}}
			>
				<Cob g={c.g} id={c.id} />
			</div>
		))}
		<div style={{position: 'absolute', left: 0, right: 0, top: 330, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16}}>
			<Emblem size={58} />
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 50, letterSpacing: 12, color: C.crema}}>CHRONAX</div>
		</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 1110, textAlign: 'center', fontFamily: FONT.serif, fontWeight: 700, fontSize: 196, letterSpacing: 20, lineHeight: 1, color: C.crema}}>EL MAÍZ</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 1330, textAlign: 'center', fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 500, fontSize: 60, color: C.maizClaro}}>El origen de una civilización</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 1440, textAlign: 'center', fontFamily: FONT.mono, fontSize: 22, letterSpacing: 6, color: C.maiz, opacity: 0.85}}>HISTORIA Y ARQUEOLOGÍA DE MÉXICO</div>
		<Vignette strength={0.5} />
		<Grain opacity={0.1} />
	</AbsoluteFill>
);
