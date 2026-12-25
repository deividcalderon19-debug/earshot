import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ease, lerp} from '../lib/animframe';
import {ACTO, C, FONT, SAFE} from '../theme';
import {cuadro} from './Tomas';
import {Emblem, Rotulo} from './Marca';
import {PLANOS} from '../guion';
import creditos from '../data/creditos.json';

const S = '0 2px 4px rgba(0,0,0,0.9), 0 0 30px rgba(0,0,0,0.75)';
export const ACTOS = [
	{t: 'El México prehispánico', a: 'Del poblamiento a 1521'},
	{t: 'La Conquista y la Nueva España', a: '1488-1788'},
	{t: 'La Independencia y la construcción del Estado mexicano', a: '1780-1876'},
	{t: 'Del Porfiriato a la Revolución', a: '1876-1917'},
	{t: 'El México del siglo XX', a: '1920-1994'},
];
/** plano de una escena por contenido: evita repetir números de toma aquí */
const plano = (esc: string, que: string) => {
	const q = PLANOS.find((x) => x.esc === esc && (x.toma === que || x.foto === que || x.mapa === que));
	if (!q) throw new Error(`${esc}/${que}`);
	return q;
};
const Fondo: React.FC<{esc: string; que: string; f: number; o?: number; ini?: number; z?: number; vel?: number}> = ({esc, que, f, o = 1, ini = 0.1, z = 1, vel = 1}) => {
	const q = plano(esc, que);
	return <Img src={cuadro(q.id, Math.min(q.n - 1, Math.max(0, Math.round(q.n * ini + f * vel))))} style={{position: 'absolute', width: 1080, height: 1920, opacity: o, transform: `scale(${z})`}} />;
};
const Vela: React.FC<{o: number}> = ({o}) => <AbsoluteFill style={{background: `linear-gradient(rgba(8,5,3,${0.35 * o}), rgba(8,5,3,${0.62 * o}) 45%, rgba(8,5,3,${0.86 * o}))`}} />;

/** Entrada: cinco vistas encadenadas y el título */
export const Intro: React.FC<{f: number; n: number}> = ({f, n}) => {
	const L: [string, string, number][] = [['e07', 'tenochtitlan', 0.55], ['e13', 'retablo', 0.1], ['e22', 'tren_fondo', 0.35], ['e25', 'zapata', 0.2], ['e29', 'ciudad', 0.62]];
	const k = 25;
	const tit = lerp(f, [118, 146], [0, 1], ease.out);
	const fin = lerp(f, [n - 14, n], [0, 1]);
	return (
		<AbsoluteFill style={{background: '#0B0705'}}>
			{L.map(([e, q, ini], i) => {
				const f0 = i * k;
				if (f < f0 || (i < 4 && f > f0 + k + 8)) return null;
				const a = i ? lerp(f, [f0, f0 + 8], [0, 1]) : lerp(f, [0, 14], [0, 1]);
				return <Fondo key={i} esc={e} que={q} f={f - f0} o={a} ini={ini} z={lerp(f, [f0, f0 + (i < 4 ? k + 8 : 140)], [1.18, 1.02], ease.out)} />;
			})}
			<Vela o={lerp(f, [100, 140], [0.25, 1])} />
			<div style={{position: 'absolute', left: 74, right: 74, top: 560, textAlign: 'center', opacity: tit}}>
				<div style={{display: 'flex', justifyContent: 'center', marginBottom: 40}}><Emblem size={150} draw={lerp(f, [112, 160], [0, 1], ease.inOut)} /></div>
				<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 178, lineHeight: 0.95, letterSpacing: `${0.09 - 0.05 * tit}em`, color: '#FBF1DA', textShadow: S}}>MÉXICO</div>
				<div style={{height: 3, margin: '26px auto 26px', width: 620 * lerp(f, [130, 168], [0, 1], ease.inOut), background: C.ocre}} />
				<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 70, lineHeight: 1.06, color: C.ocreClaro, textShadow: S, opacity: lerp(f, [138, 162], [0, 1])}}>Un viaje a través<br />de su historia</div>
				<div style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 28, lineHeight: 1.45, marginTop: 44, color: C.beige, textShadow: S, opacity: lerp(f, [156, 176], [0, 1])}}>Basado en <i>Viaje por la historia de México</i>,<br />de Luis González y González</div>
			</div>
			<AbsoluteFill style={{background: '#0B0705', opacity: fin}} />
		</AbsoluteFill>
	);
};

const FONDOS: [string, string, number][] = [['e02', 'laventa', 0.1], ['e08', 'barco', 0.15], ['e17', 'plaza_mayor', 0.1], ['e23', 'loco_fondo', 0.3], ['e29', 'ciudad', 0.7]];
export const Acto: React.FC<{acto: number; f: number; n: number; episodio?: boolean}> = ({acto, f, n, episodio}) => {
	const A = ACTOS[acto - 1];
	const [e, q, ini] = FONDOS[acto - 1];
	const p = lerp(f, [8, 34], [0, 1], ease.out);
	const s = lerp(f, [n - 13, n], [1, 0]);
	const c = ACTO[acto].acento;
	return (
		<AbsoluteFill style={{background: ACTO[acto].fondo}}>
			<Fondo esc={e} que={q} f={f} ini={ini} vel={0.6} z={1.1 - 0.05 * (f / n)} o={lerp(f, [0, 16], [0, 1]) * (0.4 + 0.6 * s)} />
			<Vela o={1} />
			<div style={{position: 'absolute', left: 84, right: 84, top: 520, opacity: p * s}}>
				{episodio ? <div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 29, color: C.beige, marginBottom: 26, textShadow: S}}>México: un viaje a través de su historia</div> : null}
				<div style={{display: 'flex', alignItems: 'flex-end', gap: 28}}><div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 250, lineHeight: 0.8, color: c, textShadow: S, transform: `translateY(${(1 - p) * 40}px)`}}>{ACTO[acto].n}</div><div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 32, paddingBottom: 14, color: C.beige, textShadow: S}}>{A.a}</div></div>
				<div style={{height: 3, marginTop: 44, background: c, transform: `scaleX(${lerp(f, [14, 50], [0, 1], ease.inOut)})`, transformOrigin: 'left'}} />
				<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: A.t.length > 32 ? 88 : 104, lineHeight: 1.03, marginTop: 38, color: '#FBF1DA', textShadow: S, textWrap: 'balance' as never, transform: `translateY(${(1 - p) * 26}px)`}}>{A.t}</div>
			</div>
			<AbsoluteFill style={{background: '#0B0705', opacity: 1 - s}} />
		</AbsoluteFill>
	);
};

export const Cierre: React.FC<{f: number; n: number; fuente?: boolean}> = ({f, n, fuente}) => {
	const p = lerp(f, [24, 80], [0, 1], ease.out);
	const s = lerp(f, [n - 16, n - 2], [1, 0]);
	return (
		<AbsoluteFill style={{background: '#0B0705'}}>
			<Img src={staticFile('tex/muro.jpg')} style={{position: 'absolute', width: 1080, height: 1920, opacity: 0.85 * lerp(f, [0, 30], [0, 1]) * s, transform: `scale(${1.02 + 0.05 * (f / n)})`}} />
			<AbsoluteFill style={{opacity: s, alignItems: 'center'}}>
				<div style={{position: 'absolute', top: 560, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
					<Emblem size={250} draw={lerp(f, [6, 66], [0, 1], ease.inOut)} />
					<div style={{marginTop: 52}}><Rotulo p={p} tam={118} /></div>
					<div style={{height: 2, width: 560 * lerp(f, [54, 96], [0, 1], ease.inOut), background: C.ocre, marginTop: 40, opacity: 0.8}} />
					<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 54, lineHeight: 1.18, textAlign: 'center', color: C.crema, marginTop: 36, opacity: lerp(f, [66, 96], [0, 1])}}>Descubriendo el pasado,<br />comprendiendo el presente</div>
					{fuente ? <div style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 24, lineHeight: 1.45, textAlign: 'center', color: C.beige, marginTop: 90, width: 820, opacity: lerp(f, [96, 120], [0, 1])}}>González y González, Luis. 2009. <i>Viaje por la historia de México</i>. Quinta edición. Secretaría de Educación Pública y Editorial Clío, México.</div> : null}
				</div>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

/** Créditos: bibliografía principal fija y relación de imágenes en movimiento */
export const Creditos: React.FC<{f: number; n: number}> = ({f, n}) => {
	const s = Math.min(lerp(f, [0, 18], [0, 1]), lerp(f, [n - 24, n - 4], [1, 0]));
	const L = creditos as {h: string; l: string[]}[];
	const alto = L.reduce((a, q) => a + 74 + q.l.length * 36, 0);
	const y = lerp(f, [96, n - 40], [0, -(alto + 220 - 900)], (t) => t);
	return (
		<AbsoluteFill style={{background: '#0B0705', opacity: 1}}>
			<Img src={staticFile('tex/muro.jpg')} style={{position: 'absolute', width: 1080, height: 1920, opacity: 0.5 * s}} />
			<div style={{position: 'absolute', left: 84, right: 84, top: SAFE.top + 10, opacity: s}}>
				<div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 27, color: C.ocre}}>Fuente principal</div>
				<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 43, lineHeight: 1.16, color: C.crema, marginTop: 12}}>González y González, Luis. 2009. <i>Viaje por la historia de México</i>. Quinta edición. Secretaría de Educación Pública y Editorial Clío, México.</div>
			</div>
			<div style={{position: 'absolute', left: 84, right: 60, top: 540, height: 980, overflow: 'hidden', opacity: s, WebkitMaskImage: 'linear-gradient(transparent, #000 7%, #000 92%, transparent)'}}>
				<div style={{paddingTop: 60, transform: `translateY(${y}px)`}}>
					{L.map((q) => <div key={q.h} style={{marginBottom: 26}}><div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 26, color: C.ocre, height: 48}}>{q.h}</div>{q.l.map((x, i) => <div key={i} style={{fontFamily: FONT.sans, fontWeight: 400, fontSize: 22.5, height: 36, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', color: C.crema}}>{x}</div>)}</div>)}
				</div>
			</div>
		</AbsoluteFill>
	);
};
