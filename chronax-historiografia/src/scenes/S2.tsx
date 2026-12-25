import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Velos} from '../components/Atmosphere';
import {Capa3D} from '../components/Capa3D';
import {ChapterMark, Etiqueta, Ficha} from '../components/Editorial';
import {Copia, Relieve, Sala} from '../components/Imagen';
import {ease, lerp} from '../lib/animframe';
import {Plano, useT} from '../lib/scene';
import {C, FONT, SOMBRA} from '../theme';

type Retrato = {src: string; w: number; h: number; nombre: string; fechas: string; credito: string; integra?: boolean};
const R: Retrato[] = [
	{src: 'img/mora.jpg', w: 620, h: 693, nombre: 'José María Luis Mora', fechas: '1794–1850', credito: 'Óleo anónimo, h. 1820-1830\nMuseo Nacional de Historia, INAH'},
	{src: 'img/inah_otero.jpg', w: 520, h: 723, nombre: 'Mariano Otero', fechas: '1817–1850', credito: 'Litografía, 1842. Fototeca Nacional, INAH\nCC BY-NC-ND 4.0', integra: true},
	{src: 'img/alaman_1861.jpg', w: 525, h: 724, nombre: 'Lucas Alamán', fechas: '1792–1853', credito: 'Óleo de Pascual Alamán, h. 1861\nDominio público'},
];

/** Los tres retratos cuelgan en un mismo muro; la cámara se detiene ante cada uno cuando la voz lo nombra. */
const Muro: React.FC = () => {
	const t = useT();
	const x = lerp(t, [4.2, 4.66], [0, 1], ease.inOut) + lerp(t, [5.0, 5.46], [0, 1], ease.inOut) - lerp(t, [6.1, 6.7], [0, 1], ease.inOut);
	const z = lerp(t, [6.1, 6.75], [1, 0.35], ease.inOut) * (1 + 0.02 * Math.min(3, t - 2.9));
	const PASO = 900;
	return (
		<AbsoluteFill>
			<Sala luz={[50, 40]} fuerza={0.9} />
			<div style={{position: 'absolute', inset: 0, opacity: 0.34}}>
				<Img src={staticFile('img/fondo_biblioteca.jpg')} style={{position: 'absolute', left: -460 - x * 170, top: -60, height: 2060, width: 2400, maxWidth: 'none', objectFit: 'cover', filter: 'blur(9px) brightness(0.75) sepia(0.3)'}} />
			</div>
			<Velos />
			<div style={{position: 'absolute', left: 540, top: 752, transform: `scale(${z}) translateX(${-x * PASO}px)`}}>
				{R.map((r, i) => (
					<div key={r.nombre} style={{position: 'absolute', left: i * PASO - r.w / 2, top: -r.h / 2 - 40}}>
						<div style={{position: 'absolute', inset: -34, background: 'linear-gradient(140deg, #a5722f, #5f3a14 38%, #c79343 52%, #5b3712 78%, #8c5d24)', boxShadow: '0 40px 80px rgba(0,0,0,0.85), 0 8px 18px rgba(0,0,0,0.7)', borderRadius: 3}} />
						<div style={{position: 'absolute', inset: -14, background: '#140b06', boxShadow: 'inset 0 0 18px rgba(0,0,0,0.9)'}} />
						<Img src={staticFile(r.src)} style={{position: 'relative', display: 'block', width: r.w, height: r.h, objectFit: 'fill'}} />
						<div style={{position: 'absolute', left: -120, right: -120, top: r.h + 52, textAlign: 'center', textShadow: SOMBRA}}>
							<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 68 + 50 * lerp(z, [0.4, 1], [1, 0]), lineHeight: 1, color: C.crema, whiteSpace: z < 0.7 ? 'normal' : 'nowrap'}}>{r.nombre}</div>
							<div style={{fontFamily: FONT.mono, fontSize: 30 + 26 * lerp(z, [0.4, 1], [1, 0]), marginTop: 8, color: C.ocreClaro}}>{r.fechas}</div>
							<div style={{fontFamily: FONT.mono, fontSize: 21, lineHeight: 1.35, marginTop: 8, color: C.crema, opacity: 0.82 * lerp(z, [0.6, 0.9], [0, 1]), whiteSpace: 'pre-line'}}>{r.credito}</div>
						</div>
					</div>
				))}
			</div>
		</AbsoluteFill>
	);
};

export const S2: React.FC = () => (
	<>
		<Plano de={-0.4} a={3.05} entra="pagina" d={0.5}>
			<Capa3D id="mapa" />
			<Velos />
			<ChapterMark n="I" label="Siglo XIX" hold={3.0} />
			<Etiqueta tipo="doc" texto="Mapa original de 1847, relieve digital" de={-0.1} a={2.95} />
			<Ficha titulo="Estados Unidos de Méjico" meta="Mapa de J. Disturnell, Nueva York, 1847" credito="Library of Congress. Relieve: Terrain Tiles" de={0.5} a={2.95} y={1190} />
		</Plano>
		<Plano de={2.95} a={7.0} entra="fundido" d={0.22}>
			<Muro />
			<Etiqueta tipo="foto" texto="Retratos originales" de={3.05} a={6.9} />
		</Plano>
		<Plano de={6.85} a={9.85} entra="fundido" d={0.25}>
			<Sala luz={[52, 42]} />
			<Velos />
			<Copia src="recreaciones/portada_mora.jpg" ancho={510} prop={980 / 1560} x={540} y={735} de={6.9} a={8.05} r={-2} ry={10} deriva={[0, -12]} sale={[-900, -40]} borde={0} escala={[1, 1.03]} filtro="none" />
			<Copia src="img/otero_portada.jpg" ancho={480} prop={927 / 1700} x={545} y={720} de={7.72} a={9.85} r={2} ry={-9} deriva={[210, -26]} desde={[620, 60]} borde={0} escala={[1, 0.92]} filtro="sepia(0.15)" />
			<Copia src="img/alaman_ms.jpg" ancho={560} prop={1194 / 1757} x={470} y={730} de={8.62} a={9.85} r={-1.5} ry={5} deriva={[-10, -14]} desde={[-120, 620]} borde={0} escala={[1, 1.04]} filtro="sepia(0.25) contrast(1.05)" />
			<Etiqueta tipo="digital" texto="Recreación de portada" de={6.95} a={7.98} />
			<Etiqueta tipo="doc" texto="Portada original" de={7.98} a={8.62} />
			<Etiqueta tipo="doc" texto="Manuscrito original" de={8.62} a={9.8} />
			<Ficha titulo="Méjico y sus revoluciones" meta="J. M. L. Mora, París, 1836" de={6.95} a={7.72} y={1186} />
			<Ficha titulo={'Ensayo sobre el verdadero estado\nde la cuestión social y política'} meta="M. Otero, México, 1842" de={7.74} a={8.62} y={1186} tam={40} />
			<Ficha titulo="Memorias" meta="L. Alamán, manuscrito, 1840" credito="Centro de Estudios de Historia de México Carso" de={8.64} a={9.8} y={1186} />
		</Plano>
		<Plano de={9.7} a={12.5} entra="fundido" d={0.3}>
			<Relieve img="nebel_plaza" w={1920} h={1439} area={[0.035, 0.05, 0.955, 0.895]} de={9.7} a={12.4} e0={[0.44, 0.60, 0.44]} e1={[0.55, 0.60, 0.40]} mov={[[-0.022, 0], [0.026, 0.004]]} dolly={[0, 0.20]} filtro="sepia(0.18) contrast(1.05) brightness(0.95)" />
			<Velos />
			<Etiqueta tipo="doc" texto="Litografía original" de={9.8} a={12.0} />
			<Ficha titulo="Plaza Mayor de México" meta="Carl Nebel, 1836" credito="Dominio público, vía Wikimedia Commons" de={9.9} a={12.0} y={1190} />
		</Plano>
	</>
);
