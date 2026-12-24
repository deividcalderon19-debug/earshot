import React from 'react';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {ChapterMark, Etiqueta, Ficha, Rotulo} from '../components/Editorial';
import {Pieza, Sala} from '../components/Foto';
import {cue} from '../lib/cues';
import {Plano} from '../lib/scene';
import {C} from '../theme';

const MET = 'The Met, CC0';
const PASE = [
	{n: 'Vasijas', src: '316301', prop: 1500 / 1276, alto: 610, meta: 'Tecomate · Olmeca, 1250–800 a. C.', m: 1},
	{n: 'Cajetes', src: '317936', prop: 1500 / 963, alto: 545, meta: 'Cajete trípode · Veracruz, 600–1100 d. C.', m: -1},
	{n: 'Platos', src: '312156', prop: 1370 / 1316, alto: 690, meta: 'Plato con incisiones · Olmeca, siglos IX–VI a. C.', m: 1},
	{n: 'Figurillas', src: '313386', prop: 970 / 1500, alto: 715, meta: 'Figura sonriente · Veracruz, 600–1000 d. C.', m: -1},
];
const T = [-0.22, 0.8, 1.55, 2.28, 3.02];

/** Usos de la cerámica: piezas originales, espacio doméstico, urna ceremonial y vasija que se vuelve tepalcates. */
export const S2: React.FC = () => {
	const alm = cue('s2', 'almacenar');
	const rompe = cue('s2', 'rompe');
	return (
		<>
			{PASE.map((p, i) => (
				<Plano key={p.src} de={T[i]} a={T[i + 1] + (i === 3 ? 0.3 : 0.02)} entra={i ? 'corte' : 'fractura'} origen={[540, 760]}>
					<Sala luz={[p.m > 0 ? 40 : 58, 43]} />
					<Pieza src={p.src} prop={p.prop} alto={p.alto} base={1085} de={T[i]} a={T[i + 1] + 0.1} m0={{x: -34 * p.m, s: 1}} m1={{x: 22 * p.m, s: 1.07}} luz={p.m > 0 ? 'izq' : 'der'} />
					<Velos />
					<Rotulo de={T[i] + (i ? 0.03 : 0.25)} lineas={[{texto: p.n, tam: 104}]} style={{top: 1112}} />
					<Ficha titulo="" meta={p.meta} credito={MET} de={T[i] + (i ? 0.05 : 0.3)} a={T[i + 1] + 0.3} y={1236} />
				</Plano>
			))}
			<Etiqueta tipo="foto" texto="Fotografías originales" de={0} a={3.02} />

			<Plano de={3.02} a={6.12} entra="fundido" d={0.25}>
				<Capa3D id="e2a" />
				<Velos />
				<Rotulo de={3.15} a={alm - 0.02} lineas={[{texto: 'Preparar', tam: 112}]} style={{top: 1140}} />
				<Rotulo de={alm - 0.02} a={6.02} lineas={[{texto: 'Almacenar', tam: 112}]} style={{top: 1140}} />
				<Etiqueta tipo="digital" texto="Recreación ilustrativa" de={3.05} a={6.0} />
			</Plano>

			<Plano de={5.95} a={8.25} entra="fundido" d={0.22}>
				<Sala luz={[45, 40]} />
				<Pieza src="319468" prop={1229 / 1500} alto={745} base={1105} de={5.95} a={8.25} m0={{s: 0.99, y: 6}} m1={{s: 1.09, y: 16}} />
				<Velos />
				<Etiqueta tipo="foto" texto="Fotografía original" de={6.0} a={8.0} />
				<Ficha titulo="Urna efigie" meta="Zapoteca, Oaxaca, 350–600 d. C." credito={MET} de={6.15} a={8.1} y={1180} />
			</Plano>

			<Plano de={8.0} a={13.65} entra="fundido" d={0.22}>
				<Capa3D id="e2b" />
				<Velos />
				<Etiqueta tipo="digital" texto="Modelo digital" de={8.05} a={13.3} />
				<Rotulo
					de={rompe + 0.5}
					a={13.25}
					paso={0.18}
					style={{top: 330}}
					lineas={[
						{texto: 'Tepalcate', tam: 116},
						{texto: 'fragmento de una vasija de barro', tam: 46, cursiva: true, peso: 600, color: C.ocreClaro},
					]}
				/>
			</Plano>
			<ChapterMark n="I" label="Usos" hold={2.9} />
		</>
	);
};
