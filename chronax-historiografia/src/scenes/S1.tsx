import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Velos} from '../components/Atmosphere';
import {Etiqueta, Rotulo} from '../components/Editorial';
import {Blender} from '../components/Imagen';
import {Plano} from '../lib/scene';
import {C} from '../theme';

/** ¿Quién escribe la historia? Biblioteca, máquina de escribir y libro del que sale la línea del tiempo (Blender). */
export const S1: React.FC = () => (
	<>
		<Plano de={-0.1} a={3.5}>
			<Blender id="e1a" de={0} n={108} />
			<Velos />
		</Plano>
		<Plano de={3.45} a={6.15}>
			<Blender id="e1b" de={3.45} n={84} />
			<Velos />
		</Plano>
		<Plano de={5.95} a={11.2} entra="fundido" d={0.25}>
			<Blender id="e1c" de={5.95} n={150} />
			<Velos />
		</Plano>
		<Etiqueta tipo="digital" texto="Recreación digital" de={-0.2} a={10.6} />
		<Plano de={-0.4} a={3.4} cola={0}>
			<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(8,5,3,0) 8%, rgba(8,5,3,0.62) 19%, rgba(8,5,3,0.62) 33%, rgba(8,5,3,0) 46%)'}} />
		</Plano>
		<Rotulo
			de={-0.35}
			a={3.4}
			paso={0.12}
			style={{top: 322, rowGap: 16}}
			lineas={[
				{texto: '¿Cómo ha cambiado', tam: 104, peso: 700},
				{texto: 'la forma de escribir', tam: 104, peso: 700},
				{texto: 'la historia de México?', tam: 104, peso: 700, color: C.ocreClaro},
			]}
		/>
	</>
);
