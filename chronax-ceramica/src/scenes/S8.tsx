import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {Etiqueta, Ficha, Rotulo} from '../components/Editorial';
import {Pieza, Sala} from '../components/Foto';
import {Emblem} from '../components/Marca';
import {cue} from '../lib/cues';
import {ease, lerp, prog} from '../lib/animframe';
import {Plano, useT} from '../lib/scene';
import {C, FONT} from '../theme';

const MET = 'The Met, CC0';

export const S8: React.FC = () => {
	const F = cue('s8', 'fotos');
	const R = cue('s8', 'regreso');
	const Q = cue('s8', 'frase');
	const M = cue('s8', 'marca');
	return (
		<>
			<AbsoluteFill style={{background: '#070504'}} />
			<Plano de={-0.2} a={F + 0.05} entra="fractura" origen={[540, 860]}>
				<Capa3D id="e8a" />
				<Velos />
				<Etiqueta tipo="digital" texto="Modelos digitales" de={0.1} a={F} />
			</Plano>
			<Plano de={F} a={5.55}>
				<Sala luz={[42, 44]} />
				<Pieza src="318444" prop={1500 / 1044} alto={590} base={1060} de={F} a={5.55} m0={{x: -20}} m1={{x: 14, s: 1.08}} />
				<Velos />
				<Ficha titulo="Recipientes para pigmentos" meta="Teotihuacán, 300–800 d. C." credito={MET} de={F + 0.05} a={5.5} y={1172} />
			</Plano>
			<Plano de={5.5} a={6.7}>
				<Sala luz={[56, 42]} />
				<Pieza src="309861" prop={831 / 1500} alto={790} base={1115} de={5.5} a={6.7} m0={{x: 24}} m1={{x: -8, s: 1.08}} luz="der" />
				<Velos />
				<Ficha titulo="Xantil, sahumador con deidad" meta="Valle de Tehuacán, 1200–1521 d. C." credito={MET} de={5.55} a={6.65} y={1172} />
			</Plano>
			<Plano de={6.65} a={R + 0.25}>
				<Sala luz={[42, 42]} />
				<Pieza src="316267" prop={881 / 1500} alto={770} base={1115} de={6.65} a={R + 0.25} m0={{x: -18}} m1={{x: 10, s: 1.08}} />
				<Velos />
				<Ficha titulo="Jugador de pelota" meta="Nopiloa, Veracruz, siglos VII–X" credito={MET} de={6.7} a={R + 0.05} y={1172} />
			</Plano>
			<Etiqueta tipo="foto" texto="Fotografías originales" de={F} a={R} />
			<Plano de={R - 0.1} a={11.0} entra="fundido" d={0.35}>
				<Capa3D id="e8b" />
				<Etiqueta tipo="digital" texto="Recreación digital" de={R + 0.1} a={9.4} />
			</Plano>
			<Plano de={11.0 - 0.001} a={99}>
				<AbsoluteFill style={{background: '#050403'}} />
			</Plano>
			<Rotulo
				de={Q}
				a={M - 0.1}
				alinea="center"
				paso={0.32}
				style={{left: 0, right: 0, top: 760}}
				lineas={[
					{texto: 'Cada fragmento de barro', tam: 88, peso: 600},
					{texto: 'guarda una parte', tam: 88, peso: 600},
					{texto: 'de nuestra historia.', tam: 88, peso: 600, color: C.ocreClaro},
				]}
			/>
			<Cierre at={M} />
		</>
	);
};

/** Identidad de Chronax, referencia bibliográfica y créditos. */
const Cierre: React.FC<{at: number}> = ({at}) => {
	const t = useT();
	if (t < at) return null;
	const p = prog(t, at, at + 0.9, ease.out);
	const q = prog(t, at + 0.35, at + 1.1, ease.out);
	const r = prog(t, at + 0.7, at + 1.4, ease.out);
	const fin = lerp(t, [16.35, 16.75], [1, 0], ease.inOut);
	return (
		<AbsoluteFill style={{opacity: fin}}>
			<AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 40% at 50% 38%, rgba(120,66,34,0.34) 0%, rgba(0,0,0,0) 100%)', opacity: p}} />
			<div style={{position: 'absolute', left: 0, right: 0, top: 500, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
				<Emblem size={190} draw={p} />
				<div style={{marginTop: 34, marginRight: -18, fontFamily: FONT.serif, fontWeight: 700, fontSize: 126, letterSpacing: 18 + (1 - p) * 12, color: C.crema, lineHeight: 1, opacity: p}}>CHRONAX</div>
				<div style={{marginTop: 22, fontFamily: FONT.sans, fontWeight: 500, fontSize: 38, letterSpacing: 2.500, color: C.ocre, opacity: q}}>Arqueología e Historia</div>
			</div>
			<div style={{position: 'absolute', left: 110, right: 110, top: 1010, textAlign: 'center', opacity: r, fontFamily: FONT.sans, color: C.crema}}>
				<div style={{fontFamily: FONT.mono, fontSize: 21, letterSpacing: 3, color: C.ocre, textTransform: 'uppercase'}}>Fuente</div>
				<div style={{fontSize: 29, lineHeight: 1.36, marginTop: 10}}>
					Fundación Cultural Armella Spitalier. 2008. <i>Documentos en barro. Artesanía prehispánica.</i> Cacciani, México.
				</div>
				<div style={{fontFamily: FONT.mono, fontSize: 21, letterSpacing: 3, color: C.ocre, textTransform: 'uppercase', marginTop: 34}}>Créditos</div>
				<div style={{fontSize: 23, lineHeight: 1.42, marginTop: 10, opacity: 0.88}}>
					Fotografías: The Metropolitan Museum of Art (CC0); FA2010, Kimbell Art Museum (dominio público).
					<br />
					Relieve: Terrain Tiles, con datos de INEGI (Continental relief, 2016).
					<br />
					Límites estatales: Natural Earth.
					<br />
					Modelos y animaciones: Chronax. Voz sintética: Dalia, de Microsoft.
				</div>
			</div>
		</AbsoluteFill>
	);
};
