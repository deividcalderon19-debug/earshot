import React from 'react';
import {Velos} from '../components/Atmosphere';
import {Capa3D} from '../components/Capa3D';
import {ChapterMark, Etiqueta, Ficha} from '../components/Editorial';
import {Blender, Copia, Relieve, Sala} from '../components/Imagen';
import {Plano} from '../lib/scene';

export const S4: React.FC = () => (
	<>
		<Plano de={-0.4} a={3.0} entra="pagina" d={0.5}>
			<Blender id="e4" de={-0.35} n={96} />
			<Velos />
			<ChapterMark n="III" label="Profesionalización" hold={2.9} />
			<Etiqueta tipo="digital" texto="Recreación digital" de={-0.1} a={2.9} />
		</Plano>
		<Plano de={2.9} a={5.95} entra="fundido" d={0.22}>
			<Capa3D id="exilio" />
			<Velos />
			<Copia src="img/sinaia.jpg" ancho={560} prop={1280 / 721} x={640} y={520} de={3.95} a={6.2} r={2.4} ry={-10} deriva={[-26, 8]} desde={[380, -40]} borde={14} />
			<Etiqueta tipo="digital" texto="Mapa animado" de={2.95} a={3.95} />
			<Etiqueta tipo="foto" texto="Fotografía original, 1939" de={3.95} a={6.1} />
			<Ficha titulo="El exilio español llega a México" meta="Vapor Sinaia, de Sète a Veracruz, 1939" credito="Foto: autor desconocido, vía Wikimedia Commons" de={3.3} a={6.1} y={1190} />
		</Plano>
		<Plano de={5.85} a={7.05} entra="fundido" d={0.2}>
			<Sala luz={[46, 38]} />
			<Velos />
			<Copia src="img/ficha_gaos.jpg" ancho={790} prop={1250 / 760} x={510} y={590} de={5.89} a={7.05} r={-2.2} ry={9} deriva={[14, -10]} desde={[-420, 0]} borde={0} filtro="none" />
			<Copia src="img/ficha_miranda.jpg" ancho={790} prop={1250 / 760} x={560} y={1060} de={6.09} a={7.05} r={1.6} ry={-9} deriva={[-14, -10]} desde={[420, 0]} borde={0} filtro="none" />
			<Etiqueta tipo="digital" texto="Fichas bibliográficas recreadas" de={5.89} a={6.97} />
		</Plano>
		<Plano de={6.98} a={8.52}>
			<Sala luz={[50, 40]} />
			<Velos />
			<Copia src="img/inah_ogorman.jpg" ancho={760} prop={2200 / 1434} x={506} y={560} de={6.98} a={8.52} desde={[-300, 0]} deriva={[0, 0]} escala={[1, 1]} borde={14} integra dur={0.4} />
			<Copia src="img/zavala.jpg" ancho={400} prop={0.82} x={740} y={1090} de={7.46} a={8.52} r={1.6} ry={-8} desde={[300, 0]} deriva={[-8, -10]} borde={14} />
			<Etiqueta tipo="foto" texto="Fotografías originales" de={7.02} a={8.48} />
			<Ficha titulo="Edmundo O’Gorman" meta="1906–1995. Retrato de 1990-1994" credito={'Fototeca Nacional, INAH\nCC BY-NC-ND 4.0'} de={7.07} a={8.48} y={850} ancho={440} tam={48} />
			<Ficha titulo="Silvio Zavala" meta="1909–2014. Madrid, 1950" credito={'Foto: UNESCO\nCC BY-SA 3.0 IGO'} de={7.55} a={8.48} y={1130} ancho={400} tam={48} />
		</Plano>
		<Plano de={8.45} a={9.65} entra="fundido" d={0.18}>
			<Sala luz={[50, 40]} />
			<Velos />
			<Copia src="img/inah_cu_1960.jpg" ancho={820} prop={800 / 811} x={540} y={760} de={8.45} a={9.65} desde={[0, 90]} deriva={[0, 0]} escala={[1, 1]} borde={16} integra dur={0.35} />
			<Etiqueta tipo="foto" texto="Fotografía original" de={8.5} a={9.6} />
			<Ficha titulo="Ciudad Universitaria, UNAM" meta="Torre de Rectoría, h. 1960" credito="Casasola. Fototeca Nacional, INAH. CC BY-NC-ND 4.0" de={8.53} a={9.6} y={1212} />
		</Plano>
		<Plano de={9.6} a={11.85} entra="fundido" d={0.18}>
			<Relieve img="colmex_edificio" w={1280} h={739} de={9.6} a={11.85} e0={[0.62, 0.52, 0.40]} e1={[0.55, 0.52, 0.36]} mov={[[0.02, 0], [-0.03, 0]]} dolly={[0, 0.16]} filtro="sepia(0.7) contrast(1.08) brightness(0.72)" />
			<Velos />
			<Copia src="img/carta_exilio.jpg" ancho={470} prop={1216 / 1622} x={690} y={730} de={9.7} a={11.85} r={3} ry={-12} deriva={[-12, -16]} desde={[260, 80]} borde={0} filtro="sepia(0.35) brightness(1.25) contrast(1.05)" />
			<Etiqueta tipo="doc" texto="Carta original de 1939" de={9.7} a={11.0} />
			<Ficha titulo="El Colegio de México" meta="Carta de Alfonso Reyes, 27 de junio de 1939" credito={'Archivo Histórico de El Colegio de México, CC BY-SA 3.0\nEdificio: Ar.rosales, 2012, CC BY-SA 3.0'} de={9.68} a={11.0} y={1172} />
		</Plano>
	</>
);
