import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Grain} from './components/Atmosphere';
import {Emblem} from './components/Marca';
import {loadFonts} from './fonts';
import {C, FONT, SOMBRA} from './theme';

loadFonts();

/** Portada: lo esencial queda dentro del recorte 3:4 de la cuadrícula del perfil (de y=240 a y=1680). */
export const Portada: React.FC = () => (
	<AbsoluteFill style={{background: '#080503'}}>
		<Img src={staticFile('blender/e1c/0066.jpg')} style={{width: '100%', height: '100%', transform: 'translateY(150px) scale(1.06)', transformOrigin: '50% 0%'}} />
		<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(8,5,3,1) 0%, rgba(8,5,3,1) 8.5%, rgba(8,5,3,.86) 20%, rgba(8,5,3,.7) 32%, rgba(8,5,3,0) 44%, rgba(8,5,3,0) 78%, rgba(8,5,3,.75) 100%)'}} />
		<div style={{position: 'absolute', left: 0, right: 0, top: 250, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18}}>
			<Emblem size={64} />
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 46, letterSpacing: 10, color: C.crema}}>CHRONAX</div>
		</div>
		<div style={{position: 'absolute', left: 40, right: 40, top: 338, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: FONT.serif, fontWeight: 700, fontSize: 104, lineHeight: 1.05, color: C.crema, textShadow: SOMBRA}}>
			¿Cómo ha cambiado
			<br />
			la forma de escribir
			<br />
			<span style={{color: C.ocreClaro}}>la historia de México?</span>
		</div>
		<Grain opacity={0.08} />
	</AbsoluteFill>
);
