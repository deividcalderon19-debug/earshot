import React from 'react';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {ChapterMark, Etiqueta, Ficha, Rotulo} from '../components/Editorial';
import {Macro, Pieza, Sala} from '../components/Foto';
import {ease} from '../lib/animframe';
import {Plano} from '../lib/scene';
import {C} from '../theme';

const MET = 'The Met, CC0';
const TEC = [
	{k: 'incision', n: 'Incisión', s: 'trazos en el barro aún plástico', id: 'e6a'},
	{k: 'policromia', n: 'Policromía', s: 'grecas escalonadas', id: 'e6b'},
	{k: 'calado', n: 'Calado', s: 'paredes atravesadas', id: 'e6c'},
	{k: 'pastillaje', n: 'Pastillaje', s: 'efigie de Tláloc', id: 'e6d'},
];

/** Decoraciones: fotografías de piezas y ejemplo tridimensional de cada técnica. */
export const S6: React.FC = () => {
	const c = [8.6, 9.72, 10.85, 11.62, 13.5];
	return (
		<>
			<Plano de={-0.2} a={1.5} entra="fundido" d={0.35}>
				<Sala luz={[42, 42]} />
				<Pieza src="316710" prop={868 / 1166} alto={745} base={1105} de={-0.2} a={1.5} m0={{s: 1, x: -12}} m1={{s: 1.1, x: 10}} />
				<Velos />
				<Ficha titulo="Botella con escena ritual" meta="Nayarit, 1400–1500 d. C." credito={MET} de={0.1} a={1.42} y={1178} />
			</Plano>
			<Plano de={1.42} a={3.45}>
				<Sala luz={[40, 38]} />
				<Pieza src="kimbell" prop={1277 / 1500} alto={790} base={1120} de={1.42} a={3.45} m0={{s: 1.02, x: 14}} m1={{s: 1.13, x: 30, y: 30}} />
				<Velos />
				<Ficha titulo="Vasija del dios de la lluvia" meta="Estilo mixteco, El Chanal, Colima, 1100–1400 d. C." credito="Kimbell Art Museum. Foto: FA2010, dominio público" de={1.5} a={3.35} y={1172} />
			</Plano>
			<Plano de={3.35} a={4.95}>
				<Macro src="316710-detalle" w={1450} h={3000} de={3.35} a={4.95} e0={[667, 960, 729]} e1={[802, 1000, 1010]} />
				<Velos />
				<Ficha titulo="Banda de grecas" meta="Detalle de la botella de Nayarit" credito={MET} de={3.42} a={4.85} y={1190} />
			</Plano>
			<Plano de={4.85} a={7.05}>
				<Macro src="319009-detalle" w={2600} h={1857} de={4.85} a={7.05} e0={[800, 1010, 860]} e1={[1720, 930, 930]} suave={ease.soft} />
				<Velos />
				<Ficha titulo="Escenas del juego de pelota" meta="Centro de Veracruz, 500–900 d. C." credito={MET} de={4.95} a={6.95} y={1190} />
			</Plano>
			<Plano de={6.95} a={8.62}>
				<Sala luz={[56, 42]} />
				<Pieza src="307755" prop={1500 / 1071} alto={600} base={1070} de={6.95} a={8.62} m0={{s: 1, x: 24}} m1={{s: 1.1, x: -12}} luz="der" />
				<Velos />
				<Ficha titulo="Motivos geométricos" meta="Isla de Sacrificios, Veracruz, siglos IX–XV" credito={MET} de={7.05} a={8.55} y={1178} />
			</Plano>
			<Etiqueta tipo="foto" texto="Fotografías originales" de={0} a={8.6} />
			{TEC.map((x, i) => (
				<Plano key={x.id} de={c[i]} a={c[i + 1] + (i < 3 ? 0.02 : 0)}>
					<Capa3D id={x.id} />
					<Velos />
				</Plano>
			))}
			{TEC.map((x, i) => (
				<Rotulo
					key={x.k}
					de={c[i] + 0.04}
					a={i < 3 ? c[i + 1] : 13.25}
					paso={0.08}
					style={{top: 286}}
					lineas={[
						{texto: x.n, tam: 122},
						{texto: x.s, tam: 44, cursiva: true, peso: 600, color: C.ocreClaro},
					]}
				/>
			))}
			<Etiqueta tipo="digital" texto="Modelos digitales" de={8.6} a={13.2} />
			<ChapterMark n="V" label="Decoración" hold={3.0} />
		</>
	);
};
