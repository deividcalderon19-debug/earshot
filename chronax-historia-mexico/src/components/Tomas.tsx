import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ease, lerp} from '../lib/animframe';
import claridad from '../data/claridad.json';
import {ACTO, C} from '../theme';
import {MAPAS, type Plano, TR} from '../guion';
import {DOCS, ENCIMA, Hueco, Sala} from './Docs';
import {Cedula, RotulosMapa} from './Rotulos';

const FPS = 30;
export const cuadro = (id: string, k: number) => staticFile(`cache/${id}/${String(k).padStart(5, '0')}.jpg`);
const LLENA: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1080, height: 1920};

const Vitrina: React.FC<{q: Plano; f: number}> = ({q, f}) => {
	const x = f / q.n;
	const e = lerp(f, [0, 26], [0, 1], ease.out);
	const [w, h] = [q.w as number, q.h as number];
	const mesa = q.estilo === 'mesa';
	const top = 316 + Math.max(0, (960 - h) / 2) * 0.8;
	const der = q.f0 % 2 ? 1 : -1;
	return (
		<Sala f={f} n={q.n} muro={mesa ? 'mesa' : ['muro', 'muro2', 'muro', 'muro3', 'muro', 'muro3', 'muro'][q.acto]}>
			<div style={{position: 'absolute', left: (1080 - w) / 2, top, width: w, height: h, perspective: 2100}}>
				<div style={{width: w, height: h, transform: mesa ? `rotateX(${10 - 7 * x}deg) rotateZ(${der * (2.6 - 3 * x)}deg) scale(${0.95 + 0.07 * x}) translateY(${(1 - e) * 70}px)` : `rotateY(${der * (5.5 - 9 * x)}deg) scale(${0.95 + 0.07 * x}) translateY(${(1 - e) * 40}px)`, opacity: e, boxShadow: '0 46px 90px rgba(0,0,0,0.72), 0 8px 20px rgba(0,0,0,0.6)'}}>
					<Img src={cuadro(q.id, Math.min(f, q.n - 1))} style={{width: w, height: h, display: 'block'}} />
					{mesa ? <div style={{position: 'absolute', inset: 0, boxShadow: 'inset 0 0 50px rgba(60,34,10,0.45)'}} /> : <div style={{position: 'absolute', inset: -15, border: '13px solid #24180E', outline: `2px solid ${C.ocre}`, outlineOffset: -15, boxShadow: 'inset 0 0 26px rgba(0,0,0,0.7)'}} />}
				</div>
			</div>
		</Sala>
	);
};

const Contenido: React.FC<{q: Plano; f: number}> = ({q, f}) => {
	if (q.tipo === 'doc') {
		const D = DOCS[q.doc as string];
		return <D f={f} n={q.n} acto={q.acto} d={q.d ?? {}} />;
	}
	if (q.tipo === 'foto' && q.estilo !== 'plena') return <Vitrina q={q} f={f} />;
	const D = q.doc && ENCIMA.has(q.doc) ? DOCS[q.doc] : null;
	const franja = (claridad as Record<string, number>)[q.id]; // respaldo del texto en imágenes claras
	return (
		<AbsoluteFill>
			<Img src={cuadro(q.id, Math.min(f, q.n - 1))} style={LLENA} />
			{q.tipo === 'mapa' ? <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 760, background: MAPAS[q.mapa as string].base === 'mundo' ? 'linear-gradient(rgba(11,7,5,0.8), rgba(11,7,5,0.55) 55%, transparent)' : 'linear-gradient(#0B0705 24%, rgba(11,7,5,0.86) 37%, rgba(11,7,5,0.6) 54%, rgba(11,7,5,0.22) 78%, transparent)'}} /> : null}
			{q.tipo === 'mapa' && MAPAS[q.mapa as string].base !== 'mundo' ? <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 220, background: 'linear-gradient(transparent, rgba(11,7,5,0.75) 70%, #0B0705 92%)'}} /> : null}
			{q.tipo === 'mapa' ? <RotulosMapa id={q.mapa as string} m={MAPAS[q.mapa as string]} t={(f / FPS) * (q.ritmo ?? 1)} f={f} n={q.n} fin={(q.n / FPS) * (q.ritmo ?? 1)} ced={q.ced} /> : null}
			{franja ? <div style={{position: 'absolute', inset: 0, background: `linear-gradient(transparent 56%, rgba(9,7,5,${franja}) 63.5%, rgba(9,7,5,${franja}) 79%, rgba(9,7,5,${(franja * 0.55).toFixed(2)}) 90%)`}} /> : null}
			{D ? <D f={f} n={q.n} acto={q.acto} d={q.d ?? {}} /> : null}
		</AbsoluteFill>
	);
};

/** entrada de una toma sobre la anterior */
const Entra: React.FC<{q: Plano; f: number; children: React.ReactNode}> = ({q, f, children}) => {
	const p = lerp(f, [0, TR], [0, 1], ease.inOut);
	if (p >= 1 || q.tr === 'corte') return <AbsoluteFill>{children}</AbsoluteFill>;
	const ac = ACTO[q.acto].acento;
	if (q.tr === 'barrido') {
		const x = -8 + 116 * p;
		return <><AbsoluteFill style={{clipPath: `polygon(0 0, ${x + 8}% 0, ${x - 8}% 100%, 0 100%)`}}>{children}</AbsoluteFill><AbsoluteFill><svg width={1080} height={1920} style={{position: 'absolute'}}><path d={`M${(x + 8) * 10.8},0 L${(x - 8) * 10.8},1920`} stroke={ac} strokeWidth={5} opacity={1 - p} /></svg></AbsoluteFill></>;
	}
	if (q.tr === 'cortina') return <><AbsoluteFill style={{clipPath: `inset(${(1 - p) * 100}% 0 0 0)`}}><AbsoluteFill style={{transform: `translateY(${(1 - p) * 90}px)`}}>{children}</AbsoluteFill></AbsoluteFill><div style={{position: 'absolute', left: 0, right: 0, top: (1 - p) * 1920, height: 4, background: ac, opacity: 1 - p}} /></>;
	if (q.tr === 'iris') return <><AbsoluteFill style={{clipPath: `circle(${p * 1200}px at 540px 780px)`}}>{children}</AbsoluteFill><svg width={1080} height={1920} style={{position: 'absolute'}}><circle cx={540} cy={780} r={p * 1200} fill="none" stroke={ac} strokeWidth={4} opacity={1 - p} /></svg></>;
	if (q.tr === 'zoom') return <AbsoluteFill style={{opacity: Math.min(1, p * 1.35), transform: `scale(${1.16 - 0.16 * p})`}}>{children}</AbsoluteFill>;
	if (q.tr === 'tinta') {
		const k = Math.min(13, Math.floor((f / TR) * 14));
		const url = `url(${staticFile(`tex/tinta/${String(k).padStart(2, '0')}.png`)})`;
		return <AbsoluteFill style={{WebkitMaskImage: url, maskImage: url, WebkitMaskSize: '100% 100%', maskSize: '100% 100%'}}>{children}</AbsoluteFill>;
	}
	return <AbsoluteFill style={{opacity: p}}>{children}</AbsoluteFill>;
};

export const Toma: React.FC<{q: Plano; f: number; demora: number; lineas?: number}> = ({q, f, demora, lineas = 1}) => (
	<Entra q={q} f={f}>
		<Hueco.Provider value={demora ? lerp(f, [84, 112], [lineas > 1 ? 0.81 : 0.88, 1], ease.inOut) : 1}>
			<Contenido q={q} f={f} />
		</Hueco.Provider>
		{q.ced && q.n - demora > 50 ? <Cedula c={q.ced} f={f} n={q.n - 6} acto={q.acto} demora={demora} /> : null}
	</Entra>
);
/** precarga: mantiene en memoria las máscaras de tinta, para que la primera transición no parpadee */
export const Precarga: React.FC = () => <div style={{position: 'absolute', width: 1, height: 1, overflow: 'hidden', opacity: 0.001}}>{Array.from({length: 14}, (_, k) => <Img key={k} src={staticFile(`tex/tinta/${String(k).padStart(2, '0')}.png`)} style={{width: 1, height: 1}} />)}</div>;
