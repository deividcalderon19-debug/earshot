import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import datos from './data/avance.json';
import {MAPAS} from './guion';
import {ease, lerp} from './lib/animframe';
import {Emblem, Rotulo} from './components/Marca';
import {RotulosMapa} from './components/Rotulos';
import {cuadro} from './components/Tomas';
import {C, FONT, SAFE} from './theme';

/** Avance vertical de 36 s para TikTok, Reels y Shorts. Los cortes siguen las marcas de palabra de la voz. */
export const AV = datos;
const FPS = AV.fps;
/** cuadro en que empieza la n-ésima palabra de una línea */
const en = (linea: string, n: number, antes = 0.06) => Math.round((AV.palabras.filter((p) => p.linea === linea)[n].t0 - antes) * FPS);
const S = '0 2px 4px rgba(0,0,0,0.95), 0 0 18px rgba(0,0,0,0.75), 0 0 40px rgba(0,0,0,0.5)';

type Ced = {t: string; s?: string; hip?: boolean};
type Corte = {de: number; id?: string; k0?: number; k1?: number; vel?: number; ced?: Ced; nodo?: (f: number, n: number) => React.ReactNode; oy?: number; zoom?: [number, number]};

/** Litografía de Nebel recorrida con cámara: centro y alto del encuadre, en píxeles del original (3720 × 2430) */
const Nebel: React.FC<{cx: number; cy: number; h: number; lienzo?: string}> = ({cx, cy, h}) => {
	const k = 1920 / h;
	const w = 1080 / k;
	const x = Math.min(3720 - w / 2, Math.max(w / 2, cx));
	const y = Math.min(2430 - h / 2, Math.max(h / 2, cy));
	return <Img src={staticFile('img/nebel_grande.jpg')} style={{position: 'absolute', left: 0, top: 0, maxWidth: 'none', width: 3720, height: 2430, transformOrigin: '0 0', transform: `translate(${540 - x * k}px, ${960 - y * k}px) scale(${k})`, filter: 'contrast(1.1) saturate(1.12)'}} />;
};
const plaza = (f: number, n: number) => {
	const p = lerp(f, [6, en('av1', 7) - en('av1', 2) + 14], [0, 1], ease.inOut); // llega a la bandera con «ondeó»
	const z = lerp(f, [0, n], [0, 1]);
	return <Nebel cx={1880 + 1405 * p} cy={1215 + 135 * p} h={(2430 - 40 * z) * Math.pow(1010 / 2430, p) * (1 - 0.05 * z * p)} />;
};
const vecinos = (f: number, n: number) => <Nebel cx={610 + 30 * (f / n)} cy={1900} h={1130 - 90 * (f / n)} />;
const mapa = (f: number) => {
	const k = Math.min(40 + f, 138); // la cesión de La Mesilla, de 1853, queda fuera
	const m = MAPAS.perdida;
	return (
		<AbsoluteFill style={{transformOrigin: '520px 640px', transform: `translateY(150px) scale(${1.36 + 0.0009 * f})`}}>
			<Img src={cuadro('e19_5', k)} style={{position: 'absolute', width: 1080, height: 1920}} />
			<RotulosMapa id="perdida" m={{...m, rot: m.rot?.filter((x) => /1845|1848/.test(x.txt))}} t={(k / FPS) * 1.2222} f={0} n={9999} fin={138 / FPS * 1.2222} />
		</AbsoluteFill>
	);
};

/** regreso en el tiempo: toma, cuadro inicial y años que recorre el contador mientras se ve */
const ATRAS: [string, number, number, number][] = [['e17_4', 100, 1847, 1821], ['e14_2', 60, 1790, 1732], ['e07_3', 56, 1580, 1519], ['e08_0', 200, 1511, 1492], ['e06_1', 150, 1150, 950], ['e03_1', 130, 600, 250]];
const a4 = en('av4', 0);
const olm = en('av4', 8);
const paso = (olm - a4) / ATRAS.length;
const CORTES: Corte[] = [
	{de: 0, id: 'e19_3', k0: 0, vel: 0.9, ced: {t: 'Asalto a Chapultepec', s: 'Litografía de E. B. y E. C. Kellogg, 1847'}, zoom: [1.02, 1.1], oy: 25},
	{de: en('av1', 2), nodo: plaza, ced: {t: 'Tropas de Estados Unidos en la capital', s: 'Litografía de Nebel y Bayot, 1851'}},
	{de: en('av2', 0), nodo: mapa},
	{de: en('av3', 0), nodo: vecinos, ced: {t: 'Detalle de la misma litografía', s: 'Nebel y Bayot, 1851'}},
	...ATRAS.map(([id, k0], i): Corte => ({de: Math.round(a4 + i * paso), id, k0, vel: -3, ced: {t: '', hip: true}, zoom: [1.16, 1.02]})),
	{de: olm, id: 'e02_1', k0: 40, vel: 1.5, ced: {t: 'Cabeza colosal olmeca', s: 'Escaneo 3D de rmark, CC BY 4.0'}, zoom: [1.12, 1.2], oy: 50},
	{de: en('av4', 10), id: 'e03_2', k0: 30, vel: 2, ced: {t: 'Teotihuacan', hip: true}, zoom: [1.12, 1.2], oy: 45},
	{de: en('av4', 11), id: 'e07_0', k0: 285, vel: -3.4, ced: {t: 'México-Tenochtitlan, hacia 1519', hip: true}},
	{de: en('av5', 0), id: 'e09_2', k0: 4, vel: 1.7, ced: {t: 'Cortés y Malintzin', s: 'Lienzo de Tlaxcala'}},
	{de: en('av5', 3), id: 'e13_0', k0: 60, vel: 4, ced: {t: 'Fachada barroca', hip: true}},
	{de: en('av5', 7), id: 'e16_0', k0: 6, vel: 1.4, ced: {t: 'Dolores, 1810', hip: true}, zoom: [1.06, 1.14], oy: 70},
	{de: en('av5', 9), id: 'e17_3', k0: 20, vel: 1.5, ced: {t: 'Entrada del Ejército Trigarante, 1821', s: 'Óleo anónimo'}},
	{de: Math.round((en('av5', 9) + en('av5', 11)) / 2) + 2, id: 'e21_3', k0: 40, vel: 2, ced: {t: 'Chapultepec, hacia 1865', hip: true}, zoom: [1.12, 1.18], oy: 30},
	{de: en('av5', 11), id: 'e25_5', k0: 0, vel: 1.2, ced: {t: 'Emiliano Zapata'}, zoom: [1.12, 1.24], oy: 12},
	{de: en('av5', 13) + 9, id: 'e26_4', k0: 20, vel: 1.4, ced: {t: 'Francisco Villa'}, zoom: [1.1, 1.2], oy: 8},
	{de: en('av6', 0), id: 'e23_2', k0: 60, vel: 2.4, ced: {t: 'Locomotora de vapor', hip: true}},
	{de: en('av6', 2), id: 'e28_5', k0: 6, vel: 1.8, ced: {t: 'Campo petrolero', hip: true}},
	{de: en('av6', 5), id: 'e32_4', k0: 8, vel: 2.4, ced: {t: 'Ciudad de México', hip: true}},
	{de: en('av7', 0, 0.14), nodo: (f, n) => <Tarjeta f={f} n={n} />},
];
const FINAL = CORTES[CORTES.length - 1].de;

const TITULO = 'México: un viaje a través de su historia';
const Tarjeta: React.FC<{f: number; n: number}> = ({f, n}) => {
	const e = lerp(f, [2, 24], [0, 1], ease.out);
	const b = lerp(f, [en('av7', 5) - FINAL - 6, en('av7', 5) - FINAL + 12], [0, 1], ease.out);
	const t0 = en('av7', 6) - FINAL;
	const letras = Math.floor(lerp(f, [t0, en('av7', 13) - FINAL + 8], [0, TITULO.length]));
	const pulso = 1 + 0.035 * Math.sin(Math.max(0, f - t0 - 80) / 7) * lerp(f, [t0 + 80, t0 + 95], [0, 1]);
	return (
		<AbsoluteFill style={{background: '#0B0705'}}>
			<Img src={staticFile('tex/muro.jpg')} style={{position: 'absolute', width: 1080, height: 1920, opacity: 0.9, transform: `scale(${1.02 + 0.05 * (f / n)})`}} />
			<div style={{position: 'absolute', left: 0, right: 0, top: 214, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 26, opacity: e}}>
				<Emblem size={104} draw={lerp(f, [4, 40], [0, 1], ease.inOut)} />
				<Rotulo p={e} tam={86} />
			</div>
			<div style={{position: 'absolute', left: 64, top: 384, width: 952, perspective: 1800}}>
				<div style={{position: 'relative', transform: `rotateX(${(1 - e) * 16}deg) translateY(${(1 - e) * 120}px) scale(${0.985 + 0.015 * pulso})`, opacity: e}}>
					<Img src={staticFile('img/miniatura.jpg')} style={{width: 952, height: 535.5, display: 'block', borderRadius: 22, boxShadow: `0 0 0 4px ${C.ocre}, 0 34px 80px rgba(0,0,0,0.75)`}} />
					<div style={{position: 'absolute', right: 18, bottom: 18, padding: '6px 13px 7px', borderRadius: 8, background: 'rgba(0,0,0,0.86)', color: '#fff', fontFamily: FONT.sans, fontWeight: 700, fontSize: 32, fontVariantNumeric: 'tabular-nums'}}>15:38</div>
				</div>
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 978, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 800, fontSize: 68, lineHeight: 1.12, letterSpacing: '-0.015em', color: '#FFF6E0', textShadow: S, opacity: lerp(f, [12, 28], [0, 1])}}>Documental completo<br /><span style={{color: C.ocreClaro}}>en YouTube</span></div>
			<div style={{position: 'absolute', left: 108, right: 108, top: 1184, height: 104, borderRadius: 52, background: '#FFF8EA', display: 'flex', alignItems: 'center', paddingLeft: 40, opacity: b, transform: `translateY(${(1 - b) * 40}px) scale(${pulso})`, boxShadow: '0 18px 50px rgba(0,0,0,0.55)'}}>
				<div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 36, color: C.tinta, whiteSpace: 'nowrap'}}>{TITULO.slice(0, letras)}<span style={{opacity: Math.floor(f / 12) % 2 ? 0 : 1, color: C.rojo}}>|</span></div>
				<svg width={104} height={104} viewBox="0 0 104 104" style={{position: 'absolute', right: 0, top: 0}}><circle cx={52} cy={52} r={44} fill={C.rojo} /><circle cx={48} cy={48} r={14} fill="none" stroke="#FFF6E0" strokeWidth={6} /><path d="M59 59 L71 71" stroke="#FFF6E0" strokeWidth={7} strokeLinecap="round" /></svg>
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 1316, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 600, fontSize: 34, color: C.beige, opacity: b}}>Búscalo con este título</div>
		</AbsoluteFill>
	);
};

const Etiqueta: React.FC<{c: Ced; f: number}> = ({c, f}) => {
	const e = c.t ? lerp(f, [2, 10], [0, 1], ease.out) : 1;
	return (
		<div style={{position: 'absolute', left: SAFE.left - 20, top: SAFE.top - 6, maxWidth: 700}}>
			{c.t ? <div style={{display: 'flex', gap: 16, opacity: e, marginBottom: 12}}>
				<div style={{width: 4, background: C.ocre, borderRadius: 2}} />
				<div>
					<div style={{fontFamily: FONT.sans, fontWeight: 700, fontSize: 36, lineHeight: 1.18, color: '#FFF6E0', textShadow: S}}>{c.t}</div>
					{c.s ? <div style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 28, lineHeight: 1.3, marginTop: 4, color: C.beige, textShadow: S}}>{c.s}</div> : null}
				</div>
			</div> : null}
			{c.hip ? <div style={{display: 'inline-block', padding: '6px 13px 7px', fontFamily: FONT.sans, fontWeight: 600, fontSize: 26, color: '#FFF1DC', background: 'rgba(140,50,32,0.9)', borderRadius: 3}}>Reconstrucción hipotética</div> : null}
		</div>
	);
};

const Subtitulos: React.FC<{t: number}> = ({t}) => {
	const c = AV.cues.find((x) => t >= x.t0 - 0.08 && t < x.t1);
	if (!c || c.linea === 'av7') return null;
	const e = lerp(t, [c.t0 - 0.08, c.t0 + 0.12], [0, 1], ease.out);
	const tam = Math.min(78, 860 / (0.535 * Math.max(...c.lines.map((l) => l.reduce((a, w) => a + w.text.length + 1, -1)))));
	return (
		<div style={{position: 'absolute', left: 40, right: 40, top: 1210, height: 220, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', opacity: e, transform: `scale(${0.92 + 0.08 * e})`}}>
			{c.lines.map((l, i) => (
				<div key={i} style={{fontFamily: FONT.sans, fontWeight: 800, fontSize: tam, lineHeight: 1.16, letterSpacing: '-0.02em', whiteSpace: 'nowrap', textShadow: S}}>
					{l.map((w, k) => <span key={k} style={{color: w.hl ? C.ocreClaro : '#FFFBF0', opacity: lerp(t, [w.t0 - 0.06, w.t0 + 0.06], [0.42, 1])}}>{w.text}{k < l.length - 1 ? ' ' : ''}</span>)}
				</div>
			))}
		</div>
	);
};

/** contador que retrocede de 1847 a la época olmeca mientras las tomas corren hacia atrás */
const Contador: React.FC<{f: number}> = ({f}) => {
	if (f < a4 || f >= olm + 24) return null;
	const i = Math.min(ATRAS.length, Math.floor((f - a4) / paso));
	const v = i < ATRAS.length && f < olm ? Math.round(lerp(f - a4 - i * paso, [0, paso], [ATRAS[i][2], ATRAS[i][3]])) : -1200;
	return <div style={{position: 'absolute', left: 0, right: 0, top: v > 0 ? 690 : 372, textAlign: 'center', fontFamily: FONT.serif, fontWeight: 700, fontSize: v > 0 ? 268 : 172, lineHeight: 1, letterSpacing: '-0.01em', color: '#FFF6E0', fontVariantNumeric: 'lining-nums tabular-nums', textShadow: '0 6px 14px rgba(0,0,0,0.9), 0 0 70px rgba(0,0,0,0.8)', opacity: lerp(f, [olm + 14, olm + 24], [1, 0])}}>{Math.abs(v)}<span style={{fontSize: 80, letterSpacing: 0}}>{v > 0 ? '' : ' a. C.'}</span></div>;
};

export const Avance: React.FC<{cortes?: {de: number; id: string}[]}> = () => {
	const f = useCurrentFrame();
	const i = CORTES.reduce((a, c, k) => (f >= c.de ? k : a), 0);
	const c = CORTES[i];
	const n = (CORTES[i + 1]?.de ?? AV.total) - c.de;
	const g = f - c.de;
	const golpe = i && f < FINAL ? 1 + 0.07 * (1 - lerp(g, [0, 9], [0, 1], ease.out)) : 1;
	const [z0, z1] = c.zoom ?? [1.02, 1.07];
	const atras = f >= a4 && f < olm;
	return (
		<AbsoluteFill style={{background: '#0B0705', overflow: 'hidden'}}>
			<AbsoluteFill style={{transform: `scale(${golpe})`, filter: atras ? `blur(${lerp(g, [0, 5], [9, 1.5])}px) brightness(0.72)` : g < 3 && i ? `brightness(${1.35 - 0.12 * g})` : undefined}}>
				{c.nodo ? c.nodo(g, n) : <Img src={cuadro(c.id as string, Math.max(0, Math.round((c.k0 ?? 0) + g * (c.vel ?? 1))))} style={{position: 'absolute', width: 1080, height: 1920, transformOrigin: `50% ${c.oy ?? 45}%`, transform: `scale(${z0 + (z1 - z0) * (g / n)})`}} />}
			</AbsoluteFill>
			{f < FINAL ? <>
				<AbsoluteFill style={{background: 'linear-gradient(rgba(8,6,4,0.74), rgba(8,6,4,0.42) 14%, transparent 23%, transparent 60%, rgba(8,6,4,0.4) 68%, rgba(8,6,4,0.4) 74%, transparent 88%)'}} />
				{c.ced ? <Etiqueta c={c.ced} f={g} /> : null}
				<div style={{position: 'absolute', right: 58, top: SAFE.top - 14, opacity: 0.92}}><Emblem size={92} draw={1} /></div>
				{i < 2 && f < en('av1', 7) ? <div style={{position: 'absolute', left: 0, right: 0, top: 960, textAlign: 'center', fontFamily: FONT.serif, fontWeight: 700, fontSize: 300, lineHeight: 0.9, color: '#FFF6E0', fontVariantNumeric: 'lining-nums', textShadow: '0 6px 14px rgba(0,0,0,0.9), 0 0 70px rgba(0,0,0,0.8)', opacity: lerp(f, [en('av1', 2), en('av1', 2) + 8], [1, 0])}}>1847</div> : null}
				<Contador f={f} />
				<Subtitulos t={f / FPS} />
			</> : null}
			<AbsoluteFill style={{background: '#0B0705', opacity: lerp(f, [AV.total - 9, AV.total - 1], [0, 1])}} />
		</AbsoluteFill>
	);
};
/** tomas con su cuadro inicial; `node tools/render.mjs cortes` las copia a src/data/avance_cortes.json para la mezcla de sonido */
export const CORTES_AVANCE = CORTES.map(({de, id}) => ({de, id: id ?? ''}));
