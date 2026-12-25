import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Velos} from '../components/Atmosphere';
import {Capa3D} from '../components/Capa3D';
import {ChapterMark, Etiqueta, Ficha, Rotulo} from '../components/Editorial';
import {Blender, Copia, Foto, Relieve} from '../components/Imagen';
import {lerp} from '../lib/animframe';
import {Plano, useT} from '../lib/scene';
import {C} from '../theme';

const LOC = 'Library of Congress';

/** luz de incendio que parpadea sobre las fotografías de la Revolución */
const Fuego: React.FC = () => {
	const t = useT();
	const p = 0.55 + 0.25 * Math.sin(t * 21) + 0.15 * Math.sin(t * 34.7 + 1) + 0.1 * Math.sin(t * 57);
	const o = lerp(t, [9.2, 11.6], [0.62, 0.16]);
	return <AbsoluteFill style={{mixBlendMode: 'soft-light', opacity: o * p + 0.08, background: 'radial-gradient(ellipse 110% 80% at 20% 90%, #ff8a3a 0%, #b52d12 45%, #2a0603 100%)'}} />;
};

export const S3: React.FC = () => (
	<>
		<Plano de={-0.4} a={2.5} entra="pagina" d={0.5}>
			<Blender id="e3" de={-0.4} n={108} />
			<Velos />
			<ChapterMark n="II" label="Porfiriato y Revolución" hold={2.4} />
			<Etiqueta tipo="digital" texto="Recreación digital, h. 1905" de={-0.1} a={2.35} />
		</Plano>
		<Plano de={2.35} a={4.95} entra="fundido" d={0.22}>
			<Foto src="img/sierra.jpg" w={1681} h={2000} de={2.35} a={4.95} e0={[0.50, 0.42, 0.90]} e1={[0.52, 0.41, 0.80]} cy={760} funde />
			<Velos />
			<Copia src="img/sierra_portada.jpg" ancho={250} prop={979 / 1500} x={812} y={1010} de={3.1} a={4.95} r={4} ry={-16} deriva={[-8, -22]} desde={[240, 60]} borde={0} filtro="saturate(0.8) sepia(0.15)" />
			<Etiqueta tipo="foto" texto="Fotografía original, 1910" de={2.4} a={4.85} />
			<Ficha titulo="Justo Sierra" meta={'1848–1912. Dirigió la obra colectiva\nMéxico: su evolución social (1900-1902)'} credito={`Bain News Service, ${LOC}`} de={2.55} a={4.85} y={1132} tam={64} />
		</Plano>
		<Plano de={4.85} a={6.3} entra="fundido" d={0.2}>
			<Relieve img="tren_estacion" w={2400} h={1713} de={4.85} a={6.3} e0={[0.60, 0.56, 0.40]} e1={[0.66, 0.56, 0.36]} mov={[[-0.03, 0], [0.03, 0]]} dolly={[0, 0.2]} />
			<Velos />
			<Ficha titulo="Ferrocarril Central Mexicano" meta="Entre 1880 y 1897" credito={`Detroit Publishing Co., ${LOC}`} de={4.95} a={6.25} y={1190} />
		</Plano>
		<Plano de={6.25} a={7.45}>
			<Relieve img="correos" w={2200} h={1559} de={6.25} a={7.45} e0={[0.48, 0.50, 0.40]} e1={[0.50, 0.49, 0.34]} mov={[[0.02, 0], [-0.02, 0]]} dolly={[0, 0.3]} />
			<Velos />
			<Ficha titulo="Palacio de Correos" meta="Ciudad de México, inaugurado en 1907" credito={`Foto: Kahlo, ${LOC}`} de={6.3} a={7.4} y={1190} />
		</Plano>
		<Etiqueta tipo="foto" texto="Fotografías originales" de={4.9} a={7.3} />
		<Rotulo de={6.35} a={7.4} style={{top: 350}} lineas={[{texto: 'Progreso', tam: 170, peso: 700, color: C.ocreClaro}]} />
		<Plano de={7.3} a={9.4} entra="fundido" d={0.2}>
			<Capa3D id="hojas" />
			<Velos />
			<Etiqueta tipo="doc" texto="Hojas volantes originales, 1911" de={7.45} a={9.2} />
			<Ficha titulo="" credito={`Imprenta de A. Vanegas Arroyo, México. ${LOC}`} de={7.6} a={9.2} y={1300} />
		</Plano>
		<Plano de={9.2} a={10.95} entra="luz" d={0.4}>
			<Relieve img="fuego_1911" w={2200} h={1524} de={9.2} a={10.95} e0={[0.24, 0.50, 0.40]} e1={[0.50, 0.50, 0.37]} mov={[[-0.02, 0], [0.025, 0]]} dolly={[0, 0.12]} />
			<Fuego />
			<Velos />
			<Ficha titulo="Revolucionarios haciendo fuego" meta="10 de abril de 1911" credito={`Bain Collection, ${LOC}`} de={9.4} a={10.85} y={1190} />
		</Plano>
		<Plano de={10.9} a={12.25}>
			<Foto src="img/zapata_1911.jpg" w={1484} h={2200} de={10.9} a={12.25} e0={[0.5, 0.36, 0.86]} e1={[0.48, 0.30, 0.70]} cy={820} />
			<Fuego />
			<Velos />
			<Ficha titulo="Emiliano Zapata" meta="1911" credito={`Bain Collection, ${LOC}`} de={11.0} a={12.15} y={1190} tam={58} />
		</Plano>
		<Plano de={12.2} a={14.5}>
			<Foto src="img/juarez_1911.jpg" w={1676} h={2200} de={12.2} a={14.5} e0={[0.52, 0.52, 0.72]} e1={[0.50, 0.50, 0.82]} cy={840} />
			<Fuego />
			<Velos />
			<Ficha titulo="Entrada a Ciudad Juárez" meta="Mayo de 1911" credito={`Bain Collection, ${LOC}`} de={12.3} a={13.9} y={1190} />
		</Plano>
		<Etiqueta tipo="foto" texto="Fotografías originales" de={9.4} a={13.9} />
	</>
);
