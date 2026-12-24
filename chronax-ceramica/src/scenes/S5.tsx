import React from 'react';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {ChapterMark, Etiqueta, Rotulo} from '../components/Editorial';
import {cue} from '../lib/cues';
import {Plano} from '../lib/scene';
import {C} from '../theme';

const Tecnica: React.FC<{n: string; sub: string; de: number; a: number; y?: number}> = ({n, sub, de, a, y = 296}) => (
	<Rotulo
		de={de}
		a={a}
		style={{top: y}}
		lineas={[
			{texto: n, tam: 116},
			{texto: sub, tam: 44, cursiva: true, peso: 600, color: C.ocreClaro},
		]}
	/>
);

/** Técnicas de manufactura descritas en la fuente: modelado, moldeado y enrollado; después, la cocción. */
export const S5: React.FC = () => {
	const m = cue('s5', 'molde');
	const r = cue('s5', 'rollo0');
	const c = cue('s5', 'coccion');
	return (
		<>
			<Plano de={-0.2} a={m + 0.02} entra="fractura" origen={[540, 760]}>
				<Capa3D id="e5a" />
				<Velos />
				<Tecnica n="Modelado" sub="a partir de una esfera de barro" de={0.9} a={m} y={346} />
			</Plano>
			<Plano de={m} a={r + 0.02}>
				<Capa3D id="e5b" />
				<Velos />
				<Tecnica n="Moldeado" sub="barro plástico dentro de un molde" de={m + 0.05} a={r} />
			</Plano>
			<Plano de={r} a={c + 0.02}>
				<Capa3D id="e5c" />
				<Velos />
				<Tecnica n="Enrollado" sub="rollos de barro en espiral" de={r + 0.05} a={c} />
			</Plano>
			<Plano de={c} a={11.15}>
				<Capa3D id="e5d" />
				<Velos />
				<Rotulo de={c + 0.05} a={10.9} lineas={[{texto: 'Cocción', tam: 116}]} style={{top: 296}} />
			</Plano>
			<Etiqueta tipo="digital" texto="Recreación digital" de={0} a={10.8} />
			<ChapterMark n="IV" label="Manufactura" hold={3.4} />
		</>
	);
};
