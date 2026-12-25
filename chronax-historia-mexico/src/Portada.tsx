import React from 'react';
import {AbsoluteFill, Img} from 'remotion';
import {Emblem} from './components/Marca';
import {cuadro} from './components/Tomas';
import {C, FONT} from './theme';

const S = '0 3px 6px rgba(0,0,0,0.9), 0 0 40px rgba(0,0,0,0.7)';

/** Imagen fija para la miniatura. El texto queda dentro del recorte 4:5 que muestran las cuadrículas de perfil. */
export const Portada: React.FC = () => (
	<AbsoluteFill style={{background: '#0B0705', overflow: 'hidden'}}>
		<Img src={cuadro('e02_1', 62)} style={{position: 'absolute', width: 1080, height: 1920, transform: 'translateY(-270px) scale(1.2)', transformOrigin: '540px 1000px'}} />
		<AbsoluteFill style={{background: 'linear-gradient(rgba(11,7,5,0.5), transparent 16%, transparent 46%, rgba(11,7,5,0.82) 60%, #0B0705 74%)'}} />
		<div style={{position: 'absolute', left: 60, right: 60, top: 1105, textAlign: 'center'}}>
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 206, lineHeight: 0.95, letterSpacing: '0.03em', color: '#FBF1DA', textShadow: S}}>MÉXICO</div>
			<div style={{height: 3, margin: '24px auto', width: 640, background: C.ocre}} />
			<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 78, lineHeight: 1.06, color: C.ocreClaro, textShadow: S}}>Un viaje a través<br />de su historia</div>
		</div>
		<div style={{position: 'absolute', left: 0, right: 0, top: 1570, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22}}>
			<Emblem size={84} draw={1} />
			<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 54, letterSpacing: '0.2em', color: C.ocre}}>CHRONAX</div>
		</div>
	</AbsoluteFill>
);
