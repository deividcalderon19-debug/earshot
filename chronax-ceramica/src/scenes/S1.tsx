import React from 'react';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {Etiqueta, Ficha, Rotulo} from '../components/Editorial';
import {cue} from '../lib/cues';
import {Plano} from '../lib/scene';
import {C} from '../theme';

/** Las historias del barro: excavación, tepalcate y reconstrucción hipotética de la urna. */
export const S1: React.FC = () => {
	const arma = cue('s1', 'arma');
	const T = cue('s1', 'titulo');
	return (
		<Plano de={0} a={8.1}>
			<Capa3D id="e1" />
			<Velos />
			<Etiqueta tipo="digital" texto="Recreación digital" de={0.3} a={arma} />
			<Etiqueta tipo="digital" texto="Reconstrucción hipotética" de={arma} a={7.9} />
			<Rotulo
				de={T}
				a={8.05}
				paso={0.16}
				alinea="center"
				style={{left: 0, right: 0, top: 292}}
				lineas={[
					{texto: 'Cerámica', tam: 158},
					{texto: 'prehispánica', tam: 158},
					{texto: 'las historias que guarda el barro', tam: 55, cursiva: true, peso: 600, color: C.ocreClaro},
				]}
			/>
			<Ficha titulo={'Urna\npolícroma'} meta={'Estilo mixteco,\nPosclásico'} de={T + 0.35} a={7.95} y={1150} tam={40} />
		</Plano>
	);
};
