import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Grain} from './components/Atmosphere';
import {Emblem} from './components/Marca';
import {loadFonts} from './fonts';
import {C, FONT, SOMBRA} from './theme';

loadFonts();

/** Portada: lo esencial queda dentro del recorte 3:4 de la cuadrícula del perfil. */
export const Portada: React.FC = () => (
	<AbsoluteFill style={{background: '#070504'}}>
		<Img src={staticFile('blender/e1c/0112.jpg')} style={{width: '100%', height: '100%'}} />
		<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(8,5,3,.82) 0%, rgba(8,5,3,.66) 34%, rgba(8,5,3,.12) 52%, rgba(8,5,3,0) 74%, rgba(8,5,3,.7) 100%)'}} />
		<div style={{position: 'absolute', left: 40, right: 40, top: 310, textAlign: 'center', fontFamily: FONT.serif, fontWeight: 700, fontSize: 118, lineHeight: 0.98, color: C.crema, textShadow: SOMBRA}}>
			¿Cómo ha cambiado
			<br />
			la forma de escribir
			<br />
			<span style={{color: C.ocreClaro}}>la historia de México?</span>
		</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 1490, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 20}}>
			<Emblem size={76} />
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 62, letterSpacing: 12, color: C.crema, textShadow: SOMBRA}}>CHRONAX</div>
		</div>
		<Grain opacity={0.08} />
	</AbsoluteFill>
);
