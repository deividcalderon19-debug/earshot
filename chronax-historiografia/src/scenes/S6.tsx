import React from 'react';
import {Velos} from '../components/Atmosphere';
import {Capa3D} from '../components/Capa3D';
import {ChapterMark, Etiqueta, Ficha} from '../components/Editorial';
import {Grafica} from '../components/Grafica';
import {Copia, Foto, Sala} from '../components/Imagen';
import {ease, lerp} from '../lib/animframe';
import {proyector} from '../lib/proyecta';
import {Plano, useT} from '../lib/scene';
import {C, FONT, SOMBRA} from '../theme';
import {NODOS, camaraRed} from '../three/tomas/red';

/** Nombres de las disciplinas, pegados a sus nodos con la misma cámara de la toma. */
const Nombres: React.FC = () => {
	const t = useT();
	const q = proyector(camaraRed(t));
	const [cx, cy] = q([0, 0, 0]);
	const h = lerp(t, [0.35, 0.85], [0, 1], ease.out);
	return (
		<>
			<div style={{position: 'absolute', left: cx - 300, width: 600, top: cy - 36, textAlign: 'center', fontFamily: FONT.serif, fontWeight: 700, fontSize: 62, color: C.crema, textShadow: SOMBRA, opacity: h}}>Historia</div>
			{NODOS.map((n) => {
				const [x, y] = q(n.p);
				const k = lerp(t, [n.t - 0.1, n.t + 0.25], [0, 1], ease.out);
				const abajo = n.p[1] > 0;
				return (
					<div key={n.id} style={{position: 'absolute', left: Math.min(880, Math.max(230, x)) - 230, width: 460, top: y + (abajo ? 62 : -118), textAlign: 'center', fontFamily: FONT.serif, fontWeight: 700, fontSize: 52, lineHeight: 1, color: C.ocreClaro, textShadow: SOMBRA, opacity: k, transform: `translateY(${(1 - k) * 16}px)`}}>
						{n.nombre}
					</div>
				);
			})}
		</>
	);
};

export const S6: React.FC = () => (
	<>
		<Plano de={-0.4} a={6.25} entra="pagina" d={0.5}>
			<Capa3D id="red" />
			<Velos />
			<Nombres />
			<ChapterMark n="V" label="Ciencias sociales" hold={3.4} />
			<Etiqueta tipo="digital" texto="Red de disciplinas, animación 3D" de={-0.1} a={6.15} />
		</Plano>
		<Plano de={6.15} a={7.7} entra="fundido" d={0.2}>
			<Sala luz={[44, 38]} />
			<Velos />
			<Copia src="img/huichol_2.jpg" ancho={510} prop={1183 / 1800} x={715} y={690} de={6.2} a={7.7} r={3} ry={-12} deriva={[-14, -10]} desde={[360, 0]} filtro="sepia(0.3)" />
			<Copia src="img/huichol_1.jpg" ancho={510} prop={959 / 1460} x={385} y={715} de={6.4} a={7.7} r={-2.5} ry={9} deriva={[14, -14]} desde={[-360, 0]} filtro="sepia(0.3)" />
			<Etiqueta tipo="foto" texto="Láminas originales, 1898" de={6.25} a={7.6} />
			<Ficha titulo="Estudio antropológico de los huicholes" meta="Expedición de Carl Lumholtz, 1894-1897" credito="Bulletin of the AMNH, vol. X. Dominio público" de={6.3} a={7.62} y={1184} tam={44} />
		</Plano>
		<Plano de={7.62} a={9.65}>
			<Sala luz={[50, 34]} />
			<Velos />
			<Copia src="img/inah_censo.jpg" ancho={700} prop={720 / 502} x={540} y={560} de={7.62} a={9.65} desde={[0, -200]} deriva={[0, 0]} escala={[1, 1]} borde={14} integra dur={0.4} />
			<Etiqueta tipo="foto" texto="Fotografía original, h. 1939" de={7.66} a={9.6} />
			<Ficha titulo="" credito="Desfile en apoyo a los censos. Casasola. Fototeca Nacional, INAH. CC BY-NC-ND 4.0" de={7.7} a={9.6} y={826} ancho={740} />
			<Ficha titulo="Población de México" credito="Censos de 1895 a 1970, INEGI" de={7.75} a={9.6} y={908} tam={40} />
			<Grafica de={7.75} x={120} y={1090} w={760} h={210} />
		</Plano>
		<Plano de={9.6} a={11.8} entra="fundido" d={0.2}>
			<Foto src="img/disturnell.jpg" w={3000} h={2131} de={9.6} a={11.8} e0={[0.50, 0.76, 0.34]} e1={[0.44, 0.70, 0.27]} cy={820} filtro="sepia(0.35) brightness(0.55) contrast(1.05)" />
			<Velos />
			<Copia src="img/sinaia_lista.jpg" ancho={600} prop={1185 / 1800} x={640} y={748} de={9.65} a={11.8} r={3} ry={-12} deriva={[-26, -26]} desde={[420, 60]} borde={0} filtro="sepia(0.35)" />
			<Copia src="img/alaman_ms.jpg" ancho={470} prop={1194 / 1757} x={350} y={815} de={9.95} a={11.8} r={-4} ry={13} deriva={[24, -44]} desde={[-420, 120]} borde={0} filtro="sepia(0.3)" />
			<Etiqueta tipo="doc" texto="Documentos originales" de={9.7} a={11.4} />
			<Ficha titulo="Archivos, listas y mapas" meta={'Lista de pasajeros del Sinaia, 1939\nMemorias de Lucas Alamán, 1840'} credito="Mapa de J. Disturnell, 1847" de={9.75} a={11.4} y={1190} />
		</Plano>
	</>
);
