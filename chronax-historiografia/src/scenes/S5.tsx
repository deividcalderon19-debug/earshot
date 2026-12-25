import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Velos} from '../components/Atmosphere';
import {Capa3D} from '../components/Capa3D';
import {ChapterMark, Etiqueta, Ficha, Lectura, Rotulo} from '../components/Editorial';
import {Foto, Relieve} from '../components/Imagen';
import {Plano} from '../lib/scene';
import {wordAt} from '../lib/timeline';
import {C} from '../theme';

const G = 'Foto: Héctor Gallardo, CC BY-SA 4.0';
const LOC = 'Library of Congress';

export const S5: React.FC = () => {
	const poder = wordAt('s5', 'poder');
	const estado = wordAt('s5', 'Estado');
	const trab = wordAt('s5', 'trabajadores');
	return (
		<>
			<Plano de={-0.4} a={2.4} entra="pagina" d={0.5}>
				<Foto src="img/m68_60.jpg" w={1920} h={1306} de={-0.4} a={2.4} e0={[0.62, 0.50, 0.43]} e1={[0.50, 0.50, 0.39]} cy={830} />
				<Velos />
				<ChapterMark n="IV" label="1968" hold={2.3} />
				<Ficha titulo="Movimiento estudiantil" meta="México, 1968" credito={G} de={0.4} a={2.35} y={1190} />
			</Plano>
			<Plano de={2.35} a={4.75}>
				<Relieve img="m68_48" w={1920} h={1326} de={2.35} a={4.75} e0={[0.46, 0.55, 0.42]} e1={[0.50, 0.55, 0.33]} mov={[[-0.02, 0], [0.02, 0]]} dolly={[0, 0.24]} />
				<Velos />
				<Lectura texto="«…por lo menos para mi generación el año de 1968, cuando se abrieron paso nuevas interrogantes e inquietudes.»" fuente="Lectura del autor: H. de Gortari Rabiela, p. 50" de={2.6} a={4.7} y={330} />
				<Ficha titulo="" credito={G} de={2.45} a={4.7} y={1290} />
			</Plano>
			<Etiqueta tipo="foto" texto="Fotografías originales, 1968" de={0} a={4.65} />
			<Plano de={4.7} a={7.65} entra="fundido" d={0.2}>
				<Capa3D id="campus" />
				<Velos />
				<Etiqueta tipo="digital" texto="Recreación digital" de={4.75} a={7.55} />
				<Ficha titulo="" credito={'Titular de Excélsior, 3 de octubre de 1968.\nLemas y demandas documentados del movimiento'} de={5.0} a={7.55} y={1278} />
			</Plano>
			<Plano de={7.55} a={estado - 0.12} entra="fundido" d={0.2}>
				<Foto src="img/m68_35.jpg" w={1292} h={1920} de={7.55} a={estado} e0={[0.47, 0.44, 0.92]} e1={[0.45, 0.42, 0.80]} cy={860} />
				<Velos />
				<Ficha titulo="" credito={G} de={7.6} a={estado - 0.15} y={1290} />
			</Plano>
			<Plano de={estado - 0.12} a={trab - 0.05}>
				<Relieve img="m68_44" w={1920} h={1255} de={estado - 0.12} a={trab} e0={[0.52, 0.50, 0.40]} e1={[0.50, 0.49, 0.34]} mov={[[-0.025, 0], [0.025, 0]]} dolly={[0, 0.24]} />
				<Velos />
				<Ficha titulo="" credito={G} de={estado} a={trab - 0.1} y={1290} />
			</Plano>
			<Etiqueta tipo="foto" texto="Fotografías originales, 1968" de={7.6} a={trab - 0.1} />
			<Plano de={poder - 0.15} a={trab - 0.05} entra="fundido" d={0.25}>
				<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(10,6,4,0) 40%, rgba(10,6,4,0.55) 52%, rgba(10,6,4,0.5) 66%, rgba(10,6,4,0) 80%)'}} />
			</Plano>
			<Rotulo de={poder - 0.15} a={trab - 0.08} style={{top: 940}} lineas={[{texto: 'Poder', tam: 190, peso: 700}]} />
			<Rotulo de={estado - 0.12} a={trab - 0.08} style={{top: 1105}} lineas={[{texto: 'Estado', tam: 190, peso: 700, color: C.ocreClaro}]} />
			<Plano de={trab - 0.05} a={11.1}>
				<Relieve img="orizaba_hilado" w={1185} h={1129} de={trab} a={11.1} e0={[0.50, 0.48, 0.60]} e1={[0.46, 0.48, 0.52]} mov={[[-0.03, 0], [0.03, 0]]} dolly={[0, 0.24]} />
				<Velos />
				<Ficha titulo="" meta="Fábrica de algodón, Orizaba, h. 1900" credito={LOC} de={trab} a={11.05} y={1244} />
			</Plano>
			<Plano de={11.1} a={12.4}>
				<Relieve img="jalapa_1903" w={1194} h={1108} de={11.1} a={12.4} e0={[0.52, 0.52, 0.62]} e1={[0.52, 0.50, 0.52]} mov={[[0.025, 0], [-0.025, 0]]} dolly={[0, 0.2]} />
				<Velos />
				<Ficha titulo="" meta="Secado de madejas, fábrica de Jalapa, 1903" credito={LOC} de={11.15} a={12.35} y={1244} />
			</Plano>
			<Plano de={12.4} a={14.7}>
				<Foto src="img/cal_1926.jpg" w={1125} h={1116} de={12.4} a={14.7} e0={[0.42, 0.62, 0.62]} e1={[0.58, 0.62, 0.55]} cy={840} />
				<Velos />
				<Ficha titulo="" meta="Cargadores de cal viva, 1926" credito={LOC} de={12.45} a={14.2} y={1244} />
			</Plano>
			<Etiqueta tipo="foto" texto="Fotografías originales" de={trab} a={14.2} />
			<Plano de={trab + 0.3} a={14.7} entra="fundido" d={0.3}>
				<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(10,6,4,0) 10%, rgba(10,6,4,0.42) 18%, rgba(10,6,4,0.42) 34%, rgba(10,6,4,0) 46%)'}} />
			</Plano>
			<Rotulo de={trab + 0.35} a={14.15} style={{top: 340}} lineas={[{texto: 'Clases', tam: 170, peso: 700}, {texto: 'sociales', tam: 170, peso: 700, color: C.ocreClaro}]} />
		</>
	);
};
