import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Velos} from '../components/Atmosphere';
import {Capa3D} from '../components/Capa3D';
import {Etiqueta, Ficha} from '../components/Editorial';
import {Emblem} from '../components/Marca';
import {ease, lerp, prog} from '../lib/animframe';
import {Plano, useT} from '../lib/scene';
import {C, FONT, SAFE, SOMBRA} from '../theme';

/** La misma plaza en tres momentos, con las torres de la Catedral hacia el centro del cuadro. */
type Capa = {src: string; w: number; h: number; /** punto de la imagen que se fija y altura del cuadro donde cae */ x: number; y: number; en: number; s: number; filtro: string; relleno?: boolean};
const PLAZA: Capa[] = [
	{src: 'img/nebel_plaza.jpg', w: 1920, h: 1439, x: 0.585, y: 0.4, en: 780, s: 1.56, filtro: 'sepia(0.15) contrast(1.05)'},
	{src: 'img/catedral_1880s.jpg', w: 2400, h: 1663, x: 0.365, y: 0.26, en: 510, s: 1.2, filtro: 'sepia(0.4) contrast(1.06)'},
	{src: 'img/catedral_2024.jpg', w: 1920, h: 1080, x: 0.432, y: 0.36, en: 660, s: 1.16, filtro: 'saturate(0.8) contrast(1.05)', relleno: true},
];
const T1 = 1.75;
const T2 = 3.55;

const Plaza: React.FC = () => {
	const t = useT();
	const z = 1 + 0.07 * lerp(t, [-0.5, 5.6], [0, 1]);
	const k = [1, lerp(t, [T1, T1 + 0.75], [0, 1], ease.inOut), lerp(t, [T2, T2 + 0.75], [0, 1], ease.inOut)];
	return (
		<AbsoluteFill style={{background: '#0b0705', overflow: 'hidden'}}>
			{PLAZA.map((p, i) => {
				if (k[i] <= 0 || (i < 2 && k[i + 1] >= 1)) return null;
				const s = p.s * z;
				return (
					<AbsoluteFill key={p.src} style={{clipPath: `inset(0 ${(1 - k[i]) * 100}% 0 0)`, background: '#0b0705'}}>
						{p.relleno ? <Img src={staticFile(p.src)} style={{position: 'absolute', left: -900, top: -40, width: 3560, height: 2000, maxWidth: 'none', filter: 'blur(38px) saturate(0.7) brightness(0.6)'}} /> : null}
						<Img src={staticFile(p.src)} style={{position: 'absolute', left: 0, top: 0, width: p.w, height: p.h, maxWidth: 'none', transformOrigin: '0 0', transform: `translate(${540 - p.x * p.w * s}px, ${p.en - p.y * p.h * s}px) scale(${s})`, filter: p.filtro, ...(p.relleno ? {WebkitMaskImage: 'linear-gradient(to bottom, transparent 0%, #000 9%, #000 88%, transparent 100%)'} : {})}} />
					</AbsoluteFill>
				);
			})}
			{[1, 2].map((i) => (k[i] > 0 && k[i] < 1 ? <div key={i} style={{position: 'absolute', top: 0, bottom: 0, left: `${k[i] * 100}%`, width: 5, marginLeft: -2, background: C.ocreClaro, boxShadow: '0 0 40px 12px rgba(240,190,110,0.55)'}} /> : null))}
		</AbsoluteFill>
	);
};

const Anio: React.FC<{texto: string; de: number; a: number}> = ({texto, de, a}) => {
	const t = useT();
	const o = Math.min(lerp(t, [de, de + 0.3], [0, 1]), lerp(t, [a - 0.2, a], [1, 0]));
	return o > 0 ? <div style={{position: 'absolute', left: SAFE.left - 4, top: 1062, fontFamily: FONT.serif, fontWeight: 700, fontSize: 140, lineHeight: 1, color: C.crema, opacity: o, textShadow: SOMBRA}}>{texto}</div> : null;
};

export const S7: React.FC = () => (
	<>
		<Plano de={-0.4} a={5.65} entra="pagina" d={0.5}>
			<Plaza />
			<Velos />
			<Anio texto="1836" de={-0.1} a={T1 + 0.45} />
			<Anio texto="1880-1900" de={T1 + 0.45} a={T2 + 0.45} />
			<Anio texto="2024" de={T2 + 0.45} a={5.6} />
			<Etiqueta tipo="doc" texto="Litografía original" de={-0.1} a={T1 + 0.4} />
			<Etiqueta tipo="foto" texto="Fotografías originales" de={T1 + 0.4} a={5.5} />
			<Ficha titulo="Catedral de México" credito="Carl Nebel. Dominio público" de={0} a={T1 + 0.4} y={1222} />
			<Ficha titulo="Catedral de México" credito="Detroit Publishing Co., Library of Congress" de={T1 + 0.4} a={T2 + 0.4} y={1222} />
			<Ficha titulo="Catedral de México" credito="Foto: ProtoplasmaKid, CC BY-SA 4.0" de={T2 + 0.4} a={5.5} y={1222} />
		</Plano>
		<Plano de={5.6} a={9.75} entra="fundido" d={0.25}>
			<Capa3D id="galeria" />
			<Velos />
			<Etiqueta tipo="digital" texto="Galería 3D con imágenes originales" de={5.7} a={9.3} />
			<Negro de={9.2} a={9.7} />
		</Plano>
		<Cierre />
	</>
);

const Negro: React.FC<{de: number; a: number}> = ({de, a}) => {
	const t = useT();
	return <AbsoluteFill style={{background: '#050302', opacity: lerp(t, [de, a], [0, 1], ease.inOut)}} />;
};

const Tit: React.FC<{children: React.ReactNode}> = ({children}) => <div style={{fontFamily: FONT.mono, fontWeight: 500, fontSize: 22, letterSpacing: 3, color: C.ocre, textTransform: 'uppercase', marginBottom: 8}}>{children}</div>;

/** Identidad de Chronax con la frase final; después, referencia bibliográfica y créditos. */
const M = 9.7;
const K = 13.0;
const Cierre: React.FC = () => {
	const t = useT();
	if (t < M) return null;
	const p = prog(t, M, M + 0.9, ease.out);
	const q = prog(t, M + 0.5, M + 1.2, ease.out);
	const s = prog(t, K, K + 0.7, ease.cine);
	const r = prog(t, K + 0.35, K + 0.95, ease.out);
	const fin = lerp(t, [17.35, 17.72], [1, 0], ease.inOut);
	return (
		<AbsoluteFill style={{background: '#050302'}}>
			<AbsoluteFill style={{opacity: fin}}>
				<AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 42% at 50% 38%, rgba(128,72,32,0.42) 0%, rgba(0,0,0,0) 100%)', opacity: p}} />
				<div style={{position: 'absolute', left: 0, right: 0, top: 560 - 265 * s, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${1 - 0.36 * s})`, transformOrigin: '50% 0'}}>
					<Emblem size={210} draw={p} />
					<div style={{marginTop: 30, marginRight: -18, fontFamily: FONT.serif, fontWeight: 700, fontSize: 132, letterSpacing: 18 + (1 - p) * 12, color: C.crema, lineHeight: 1, opacity: p}}>CHRONAX</div>
				</div>
				<div style={{position: 'absolute', left: 60, right: 60, top: 1000 - 405 * s, textAlign: 'center', fontFamily: FONT.serif, fontStyle: 'italic', fontWeight: 600, fontSize: 70 - 18 * s, lineHeight: 1.12, color: C.ocreClaro, opacity: q, transform: `translateY(${(1 - q) * 20}px)`}}>
					Comprender el pasado
					<br />
					para interpretar el presente.
				</div>
				<div style={{position: 'absolute', left: 92, right: 120, top: 770, opacity: r, transform: `translateY(${(1 - r) * 24}px)`, fontFamily: FONT.sans, color: C.crema}}>
					<Tit>Fuente</Tit>
					<div style={{fontSize: 28, lineHeight: 1.34}}>
						Hira de Gortari Rabiela, «La historiografía mexicana y lo contemporáneo», <i>Historias</i>, núm. 24, INAH, abril-septiembre de 1990, pp. 45-53.
					</div>
					<div style={{height: 26}} />
					<Tit>Imágenes</Tit>
					<div style={{fontSize: 23, lineHeight: 1.4, opacity: 0.94}}>
						Library of Congress: Disturnell, Detroit Publishing Co., Bain, Kahlo, Vanegas Arroyo y Posada, vistas estereoscópicas.
						<br />
						Fototeca Nacional, INAH, CC BY-NC-ND 4.0: Otero, O’Gorman, Rectoría, censos.
						<br />
						Wikimedia Commons: H. Gallardo y ProtoplasmaKid (CC BY-SA 4.0); Ar.rosales, Correogsk y Sinaia (CC BY-SA 3.0); UNESCO (CC BY-SA 3.0 IGO); Nebel, Mora, Alamán, Otero, Sierra y Lumholtz (dominio público).
					</div>
					<div style={{height: 26}} />
					<Tit>Datos y realización</Tit>
					<div style={{fontSize: 23, lineHeight: 1.4, opacity: 0.94}}>
						Población: INEGI. Relieve: Terrain Tiles. Recreaciones 3D, música y montaje: Chronax. Voz sintética: Dalia, de Microsoft.
					</div>
				</div>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};
