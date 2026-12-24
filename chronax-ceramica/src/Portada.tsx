import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Grain} from './components/Atmosphere';
import {Capa3D} from './components/Capa3D';
import {Emblem} from './components/Marca';
import {loadFonts} from './fonts';
import {C, FONT, SOMBRA} from './theme';

loadFonts();

/** Portada: lo esencial queda dentro del recorte 3:4 de la cuadrícula del perfil. */
export const Portada: React.FC = () => (
	<AbsoluteFill style={{background: '#070504'}}>
		<Capa3D id="e1" t={5.15} />
		<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(8,5,3,.72) 0%, rgba(8,5,3,.35) 30%, rgba(8,5,3,0) 42%, rgba(8,5,3,0) 78%, rgba(8,5,3,.6) 100%)'}} />
		<div style={{position: 'absolute', left: 0, right: 0, top: 300, textAlign: 'center', fontFamily: FONT.serif, fontWeight: 700, fontSize: 178, lineHeight: 0.92, color: C.crema, textShadow: SOMBRA}}>
			Cerámica
			<br />
			prehispánica
		</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 640, textAlign: 'center', fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 600, fontSize: 60, color: C.ocreClaro, textShadow: SOMBRA}}>las historias que guarda el barro</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 1490, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 20}}>
			<Emblem size={76} />
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 62, letterSpacing: 12, color: C.crema, textShadow: SOMBRA}}>CHRONAX</div>
		</div>
		<Grain opacity={0.08} />
	</AbsoluteFill>
);
