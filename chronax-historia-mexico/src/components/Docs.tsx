/** Documentos, esquemas y vitrinas: todo lo que no es toma 3D, mapa ni fotografía a pantalla completa. */
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {ease, lerp} from '../lib/animframe';
import {ACTO, C, FONT} from '../theme';
import {CREDITOS_FOTO} from '../guion';

export type PD = {f: number; n: number; acto: number; d: Record<string, unknown>};
type Pieza = {f: string; t: string; s?: string};
const S = '0 2px 3px rgba(0,0,0,0.9), 0 0 16px rgba(0,0,0,0.6)';
const p01 = (f: number, a: number, b: number, e = ease.out) => lerp(f, [a, b], [0, 1], e);
const img = (k: string) => staticFile(`img/${k}.jpg`);
const sans = (tam: number, color: string = C.crema, w = 600): React.CSSProperties => ({fontFamily: FONT.sans, fontWeight: w, fontSize: tam, lineHeight: 1.28, color});
const serif = (tam: number, color: string = C.crema, w = 600): React.CSSProperties => ({fontFamily: FONT.serif, fontWeight: w, fontSize: tam, lineHeight: 1.08, color});

/** Mientras el título de la escena está en grande, lo expuesto se encoge hacia abajo para no quedar debajo de él. */
export const Hueco = React.createContext(1);
const Expuesto: React.FC<{children?: React.ReactNode}> = ({children}) => {
	const s = React.useContext(Hueco);
	return s < 1 ? <div style={{position: 'absolute', inset: 0, transform: `scale(${s})`, transformOrigin: '540px 1310px'}}>{children}</div> : <>{children}</>;
};

export const Sala: React.FC<{f: number; n: number; muro?: string; children?: React.ReactNode}> = ({f, n, muro = 'muro', children}) => (
	<AbsoluteFill style={{background: '#0B0907', overflow: 'hidden'}}>
		<Img src={staticFile(`tex/${muro}.jpg`)} style={{position: 'absolute', width: 1188, height: 2112, left: -54 - (f / n) * 26, top: -96, transform: `scale(${1 + 0.05 * (f / n)})`}} />
		<div style={{position: 'absolute', inset: 0, background: `radial-gradient(46% 34% at ${44 + 10 * (f / n)}% 36%, rgba(255,226,170,0.17), transparent 72%)`}} />
		<Expuesto>{children}</Expuesto>
	</AbsoluteFill>
);
const MURO = ['muro', 'muro2', 'muro', 'muro3', 'muro', 'muro3', 'muro'];

/** Hoja de papel iluminada, con giro lento en perspectiva */
const Hoja: React.FC<{f: number; n: number; w?: number; h?: number; y?: number; papel?: string; giro?: number; children: React.ReactNode}> = ({f, n, w = 850, h = 960, y = 330, papel = 'papel', giro = 1, children}) => {
	const e = p01(f, 0, 28);
	const x = f / n;
	return (
		<div style={{position: 'absolute', left: (1080 - w) / 2, top: y, width: w, height: h, perspective: 2200}}>
			<div style={{width: w, height: h, transformStyle: 'preserve-3d', transform: `translateY(${(1 - e) * 130}px) rotateX(${(1 - e) * 26 + 4 - 4 * x}deg) rotateY(${giro * (-6 + 10 * x)}deg) rotateZ(${giro * (-1.1 + 0.8 * x)}deg) scale(${0.97 + 0.05 * x})`, opacity: e, backgroundImage: `url(${staticFile(`tex/${papel}.jpg`)})`, backgroundSize: '100% 100%', boxShadow: '0 50px 90px rgba(0,0,0,0.65), 0 10px 24px rgba(0,0,0,0.5)', borderRadius: 3}}>
				{children}
				<div style={{position: 'absolute', inset: 0, background: `linear-gradient(105deg, transparent ${-30 + 130 * x}%, rgba(255,246,214,0.22) ${-12 + 130 * x}%, transparent ${8 + 130 * x}%)`}} />
			</div>
		</div>
	);
};
/** texto que aparece como tinta, palabra por palabra */
const Tinta: React.FC<{txt: string; f: number; a: number; v?: number; st: React.CSSProperties; marca?: [number, number]}> = ({txt, f, a, v = 2.2, st, marca}) => {
	const w = txt.split(' ');
	return (
		<div style={st}>
			{w.map((x, i) => {
				const q = lerp(f, [a + i * v, a + i * v + 9], [0, 1]);
				const m = marca && i >= marca[0] && i <= marca[1] ? lerp(f, [a + w.length * v + 6 + (i - marca[0]) * 2, a + w.length * v + 14 + (i - marca[0]) * 2], [0, 1]) : 0;
				return <span key={i} style={{opacity: q, backgroundImage: m ? `linear-gradient(rgba(196,81,46,${0.30 * m}), rgba(196,81,46,${0.30 * m}))` : undefined, padding: '0 0.02em'}}>{x}{i < w.length - 1 ? ' ' : ''}</span>;
			})}
		</div>
	);
};

const Marco: React.FC<{q: Pieza; w: number; h: number; e: number; x: number; i: number}> = ({q, w, h, e, x, i}) => {
	const m = CREDITOS_FOTO[q.f] ?? {w: 800, h: 1000};
	const k = Math.max(w / m.w, h / m.h) * (1.04 + 0.07 * x);
	return (
		<div style={{width: w, opacity: e, transform: `translateY(${(1 - e) * 60}px) rotateY(${(1 - e) * (i % 2 ? -34 : 34) + (i % 2 ? -3 : 3) * (1 - x)}deg)`}}>
			<div style={{position: 'relative', width: w, height: h, overflow: 'hidden', border: '10px solid #2A1C10', outline: `2px solid ${C.ocre}`, outlineOffset: -12, boxSizing: 'border-box', boxShadow: '0 30px 60px rgba(0,0,0,0.65), 0 6px 14px rgba(0,0,0,0.6)', background: '#120D09'}}>
				<Img src={img(q.f)} style={{position: 'absolute', width: m.w * k, height: m.h * k, left: (w - 20 - m.w * k) / 2 + (i % 2 ? -1 : 1) * 8 * (x - 0.5), top: (h - 20 - m.h * k) * (m.h / m.w > 1.6 ? 0.03 : 0.28)}} />
				<div style={{position: 'absolute', inset: 0, background: `linear-gradient(115deg, transparent ${-20 + 120 * x}%, rgba(255,244,214,0.18) ${-6 + 120 * x}%, transparent ${10 + 120 * x}%)`}} />
			</div>
			<div style={{...sans(32), marginTop: 16, textShadow: S, textAlign: 'center'}}>{q.t}</div>
			{q.s ? <div style={{...sans(27, C.beige, 500), textAlign: 'center', textShadow: S, marginTop: 3}}>{q.s}</div> : null}
		</div>
	);
};
const Retratos: React.FC<PD> = ({f, n, acto, d}) => {
	const L = d.fotos as Pieza[];
	const x = f / n;
	const dos = L.length > 2;
	const [w, h] = dos ? [400, 384] : [430, 600];
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<div style={{position: 'absolute', left: 0, right: 0, top: dos ? 322 : 420, display: 'grid', gridTemplateColumns: `${w}px ${w}px`, justifyContent: 'center', gap: dos ? '24px 46px' : '20px 46px', perspective: 1800, transform: `scale(${1 + 0.035 * x})`}}>
				{L.map((q, i) => <Marco key={i} q={q} w={w} h={h} i={i} x={x} e={p01(f, 2 + i * 9, 30 + i * 9)} />)}
			</div>
			{d.pie ? <div style={{position: 'absolute', left: 0, right: 0, top: 1306, textAlign: 'center', ...sans(26, C.beige, 500), opacity: 0.85 * p01(f, 30, 50), textShadow: S}}>{String(d.pie)}</div> : null}
		</Sala>
	);
};
/** objetos recortados sobre un pedestal, o fotografías enmarcadas */
const Piezas: React.FC<PD> = (p) => {
	const {f, n, acto, d} = p;
	if (d.fotos) return <Retratos {...p} />;
	const L = d.p as Pieza[];
	const x = f / n;
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			{L.map((q, i) => {
				const e = p01(f, i * 14, 34 + i * 14);
				const der = i % 2 === 1;
				return (
					<div key={i} style={{position: 'absolute', left: der ? 480 : 90, top: 330 + i * 450, width: 510, height: 430, opacity: e, transform: `translateX(${(der ? 1 : -1) * (1 - e) * 80}px)`}}>
						<div style={{position: 'absolute', left: 40, right: 40, bottom: 66, height: 54, borderRadius: '50%', background: 'radial-gradient(rgba(0,0,0,0.75), transparent 68%)'}} />
						<Img src={staticFile(`piezas/${q.f}.png`)} style={{position: 'absolute', left: 30 + (der ? -1 : 1) * 10 * (x - 0.5), top: 0, width: 450, height: 350, objectFit: 'contain', objectPosition: 'center bottom', transform: `scale(${1 + 0.06 * x})`, transformOrigin: '50% 100%', filter: 'drop-shadow(0 24px 22px rgba(0,0,0,0.55))'}} />
						<div style={{position: 'absolute', bottom: 0, left: 0, right: 0, textAlign: 'center', textShadow: S}}><span style={sans(30)}>{q.t}</span><span style={{...sans(25, C.beige, 500), marginLeft: 14}}>{q.s}</span></div>
					</div>
				);
			})}
			<div style={{position: 'absolute', left: 0, right: 0, top: 1268, textAlign: 'center', ...sans(25, C.beige, 500), opacity: 0.8 * p01(f, 24, 44)}}>{String(d.pie ?? '')}</div>
		</Sala>
	);
};

const Maiz: React.FC<PD> = ({f, n}) => {
	const L: [string, string][] = [['Teocintle', 'pocos granos, cubiertos por una cápsula dura'], ['Primeras mazorcas', 'selección de plantas con más hileras'], ['Maíz', 'depende de la siembra humana para reproducirse']];
	return (
		<AbsoluteFill>
			{L.map(([a, b], i) => {
				const t0 = (i / 3) * n;
				const o = Math.min(p01(f, t0 + 6, t0 + 24), i < 2 ? lerp(f, [t0 + n / 3 - 8, t0 + n / 3 + 4], [1, 0]) : lerp(f, [n - 14, n - 4], [1, 0]));
				return o > 0 ? <div key={i} style={{position: 'absolute', left: 74, top: 330, opacity: o, maxWidth: 820, textShadow: S}}><div style={serif(78, C.ocreClaro)}>{a}</div><div style={{...sans(29, C.crema, 500), marginTop: 6}}>{b}</div></div> : null;
			})}
		</AbsoluteFill>
	);
};

const Glifos: React.FC<PD> = ({f, n, acto}) => {
	const x = f / n;
	const X = [0, 0.253, 0.524, 0.805, 1];
	const orden = [0, 2].flatMap((c) => [0, 1, 2, 3].flatMap((r) => [[c, r], [c + 1, r]]));
	const [W0, H0, X0, Y0] = [900, 820, 90, 352];
	const paso = Math.max(4, (n - 30) / 18);
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<div style={{position: 'absolute', left: X0, top: Y0, width: W0, height: H0, overflow: 'hidden', borderRadius: 4, boxShadow: '0 40px 80px rgba(0,0,0,0.7)', transform: `perspective(1900px) rotateY(${5 - 9 * x}deg) scale(${1 + 0.05 * x})`}}>
				<Img src={img('glifos')} style={{position: 'absolute', width: W0, height: H0, filter: 'brightness(0.42) saturate(0.8)'}} />
				{orden.map(([cx, cy], i) => {
					const a = p01(f, 10 + i * paso, 20 + i * paso);
					const [l, w, h] = [X[cx] * W0, (X[cx + 1] - X[cx]) * W0, H0 / 4];
					return (
						<div key={i} style={{position: 'absolute', left: l, top: cy * h, width: w, height: h, overflow: 'hidden', opacity: a}}>
							<Img src={img('glifos')} style={{position: 'absolute', left: -l, top: -cy * h, width: W0, height: H0, maxWidth: 'none'}} />
							<div style={{position: 'absolute', inset: 5, border: `2px solid rgba(240,208,138,${0.85 * (1 - p01(f, 30 + i * paso, 56 + i * paso))})`}} />
							<div style={{position: 'absolute', left: 14, top: 8, ...sans(27, C.ocreClaro, 700), textShadow: S}}>{i + 1}</div>
						</div>
					);
				})}
			</div>
		</Sala>
	);
};

/** Barras de apogeo de cada ciudad, 200-1200 */
const Siglos: React.FC<PD> = ({f, n, acto}) => {
	const L: [string, number, number, string][] = [['Teotihuacan', 200, 600, C.ocre], ['Monte Albán', 300, 750, C.rojoClaro], ['Palenque', 600, 800, C.jadeClaro], ['Tikal', 300, 869, C.jadeClaro], ['Cacaxtla', 650, 900, C.ocreClaro], ['Xochicalco', 700, 900, C.ocreClaro], ['Tula', 900, 1150, C.ocreClaro], ['Chichén Itzá', 800, 1100, C.jadeClaro]];
	const X = (a: number) => 100 + ((a - 200) / 1000) * 880;
	const cur = lerp(f, [10, n - 30], [200, 1200], (t) => t);
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			{[200, 400, 600, 800, 1000, 1200].map((a) => <React.Fragment key={a}><div style={{position: 'absolute', left: X(a), top: 480, width: 1, height: 780, background: 'rgba(239,228,203,0.16)'}} /><div style={{position: 'absolute', left: X(a) - 50, width: 100, top: 440, textAlign: 'center', ...sans(24, C.beige, 500), fontVariantNumeric: 'tabular-nums'}}>{a}</div></React.Fragment>)}
			{L.map(([t, a, b], i) => {
				const y = 520 + i * 92;
				const w = Math.max(0, Math.min(cur, b) - a);
				if (cur < a) return null;
				const vivo = cur <= b;
				return (
					<div key={t}>
						<div style={{position: 'absolute', left: X(a), top: y, ...sans(29, vivo ? '#FFF6E2' : C.beige), textShadow: S, whiteSpace: 'nowrap'}}>{t}</div>
						<div style={{position: 'absolute', left: X(a), top: y + 42, height: 16, width: (w / 1000) * 880, borderRadius: 4, background: C.ocre, opacity: vivo ? 1 : 0.62, boxShadow: vivo ? '0 0 22px rgba(214,162,74,0.55)' : 'none'}} />
					</div>
				);
			})}
			<div style={{position: 'absolute', left: X(cur), top: 480, width: 3, height: 780, background: '#FFF1CC', boxShadow: '0 0 18px rgba(255,226,160,0.8)'}} />
		</Sala>
	);
};

const Chinampa: React.FC<PD> = ({f, n}) => {
	const e = Math.min(p01(f, 26, 48), lerp(f, [n - 14, n - 4], [1, 0]));
	const k = (i: number) => p01(f, 36 + i * 13, 58 + i * 13);
	const T: [string, number, number, number, number][] = [['ahuejotes que fijan el borde', 640, 66, 548, 70], ['cultivos todo el año', 640, 128, 470, 150], ['lodo fértil del fondo del lago', 640, 190, 480, 196], ['capas de vegetación', 640, 252, 480, 250]];
	return (
		<div style={{position: 'absolute', left: 74, top: 316, width: 932, height: 372, opacity: e, background: 'rgba(12,16,14,0.80)', borderRadius: 6, boxShadow: '0 20px 50px rgba(0,0,0,0.5)', overflow: 'hidden'}}>
			<svg width={932} height={372} viewBox="0 0 932 372">
				<rect x={0} y={196} width={600} height={130} fill="#2C5964" /><rect x={0} y={326} width={600} height={46} fill="#4A3A26" />
				{[0, 1, 2, 3, 4].map((i) => <rect key={i} x={110} y={302 - i * 23} width={380} height={24 * k(i * 0.6)} fill={i % 2 ? '#5E4A2C' : '#7C8A44'} />)}
				<rect x={110} y={176} width={380 * k(2)} height={24} fill="#3A2A1A" />
				{Array.from({length: 13}, (_, i) => <path key={i} d={`M${130 + i * 28},178 q-9,-20 -2,-${34 * k(2.6)} q9,14 2,34`} fill="#7FB05A" opacity={k(2.6)} />)}
				{[104, 496].map((x) => <g key={x} opacity={k(3.4)}><rect x={x - 4} y={60} width={8} height={262} fill="#5A3E24" /><ellipse cx={x} cy={90} rx={20} ry={64 * k(3.4)} fill="#4C7A44" /></g>)}
				{[0, 1, 2].map((i) => <path key={i} d={`M${20 + ((f * 0.6 + i * 40) % 70)},${222 + i * 28} h22`} stroke="#8FC0CC" strokeWidth={2} opacity={0.6} />)}
				{T.map(([t, x, y, x1, y1], i) => <g key={t} opacity={k(3.4 - i * 0.5)}><path d={`M${x - 8},${y - 8} L${x1},${y1}`} stroke={C.ocreClaro} strokeWidth={1.6} /><circle cx={x1} cy={y1} r={4} fill={C.ocreClaro} /></g>)}
			</svg>
			{T.map(([t, x, y], i) => <div key={t} style={{position: 'absolute', left: x, top: y - 26, width: 284, ...sans(25, C.crema, 500), lineHeight: 1.15, opacity: k(3.4 - i * 0.5)}}>{t}</div>)}
		</div>
	);
};

/** Oscurece las bandas donde van cabecera, cédula y subtítulos cuando el fondo es claro o tiene letra */
const Bandas: React.FC<{abajo?: number}> = ({abajo = 0.86}) => <div style={{position: 'absolute', inset: 0, background: `linear-gradient(rgba(8,6,4,0.86), rgba(8,6,4,0.7) 15%, transparent 21%, transparent 58%, rgba(8,6,4,${abajo}) 67%, rgba(8,6,4,${abajo}) 80%, rgba(8,6,4,0.62))`}} />;
const Florentino: React.FC<PD> = ({f, n}) => {
	const m = CREDITOS_FOTO.florentino;
	const x = f / n;
	const w = 1080 * (1.02 + 0.10 * x);
	const h = (w * m.h) / m.w;
	const g = (i: number) => p01(f, 22 + i * 40, 50 + i * 40, ease.inOut);
	const top = 960 - h * (0.46 + 0.05 * x);
	return (
		<AbsoluteFill style={{background: '#0B0907', overflow: 'hidden'}}>
			<Img src={staticFile('tex/mesa.jpg')} style={{position: 'absolute', width: 1080, height: 1920}} />
			<Img src={img('florentino')} style={{position: 'absolute', left: (1080 - w) / 2, top, width: w, height: h, boxShadow: '0 30px 80px rgba(0,0,0,0.7)', filter: 'brightness(0.92)'}} />
			{([['español', 0], ['náhuatl', 1]] as const).map(([t, i]) => (
				<React.Fragment key={t}>
					<div style={{position: 'absolute', left: i ? '51%' : '9%', width: '40%', top: 440, height: 700 * g(i), background: `linear-gradient(rgba(255,220,130,0.22), rgba(255,220,130,0.10))`, borderTop: `3px solid ${i ? C.rojoClaro : C.ocre}`, mixBlendMode: 'screen'}} />
					<div style={{position: 'absolute', left: i ? 560 : 104, top: 384, padding: '6px 16px 9px', background: 'rgba(16,10,6,0.86)', borderRadius: 3, opacity: g(i), ...sans(30)}}>{t}</div>
				</React.Fragment>
			))}
			<Bandas />
		</AbsoluteFill>
	);
};

const Nodo: React.FC<{x: number; y: number; w: number; t: string; s?: string; e: number; c: string}> = ({x, y, w, t, s, e, c}) => (
	<div style={{position: 'absolute', left: x - w / 2, top: y, width: w, padding: '20px 18px 22px', boxSizing: 'border-box', textAlign: 'center', background: 'rgba(18,13,9,0.88)', borderTop: `4px solid ${c}`, borderRadius: 4, boxShadow: '0 18px 40px rgba(0,0,0,0.5)', opacity: e, transform: `translateY(${(1 - e) * 30}px)`}}>
		<div style={sans(33)}>{t}</div>{s ? <div style={{...sans(25, C.beige, 500), marginTop: 4}}>{s}</div> : null}
	</div>
);
const Encomienda: React.FC<PD> = ({f, n, acto}) => {
	const k = lerp(f, [n * 0.34, n * 0.5], [0, 1], ease.inOut);
	const flujo = (x0: number, y0: number, x1: number, y1: number, o: number, c: string) => (
		<g opacity={o}><path d={`M${x0},${y0} C${x0},${(y0 + y1) / 2} ${x1},${(y0 + y1) / 2} ${x1},${y1}`} stroke={c} strokeWidth={3} fill="none" opacity={0.5} />
			{Array.from({length: 7}, (_, i) => { const u = (i / 7 + f * 0.012) % 1; const v = u * u * (3 - 2 * u); const bx = x0 * (1 - v) + x1 * v; const by = y0 * (1 - u) + y1 * u; return <circle key={i} cx={bx} cy={by} r={8} fill={c} opacity={Math.sin(Math.PI * u)} />; })}</g>
	);
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<svg width={1080} height={1920} style={{position: 'absolute'}}>
				{flujo(540, 960, 540, 640, (1 - k) * p01(f, 24, 44), C.jadeClaro)}
				{flujo(480, 960, 290, 640, k, C.ocreClaro)}{flujo(600, 960, 800, 640, k, C.rojoClaro)}
			</svg>
			<div style={{position: 'absolute', left: 0, right: 0, top: 424, textAlign: 'center', ...serif(56, C.ocreClaro), textShadow: S}}><span style={{opacity: 1 - k}}>Antes de 1521</span><span style={{opacity: k, position: 'absolute', left: 0, right: 0}}>Después de 1521</span></div>
			<div style={{opacity: 1 - k}}><Nodo x={540} y={520} w={560} t="Señores locales y Triple Alianza" e={p01(f, 14, 34)} c={C.jade} /></div>
			<Nodo x={290} y={520} w={400} t="Encomendero" s="español beneficiario" e={k} c={C.ocre} />
			<Nodo x={800} y={520} w={400} t="Corona" s="corregidores" e={k} c={C.rojoClaro} />
			<Nodo x={540} y={970} w={840} t="Pueblos de indios" s="maíz, mantas, dinero y trabajo" e={p01(f, 6, 26)} c={C.crema} />
			<div style={{position: 'absolute', left: 120, right: 120, top: 1140, textAlign: 'center', ...sans(27, C.beige, 500), opacity: k, textShadow: S}}>El gobernador y el cabildo indígenas siguieron recaudando.</div>
		</Sala>
	);
};

const Libro: React.FC<PD> = ({f, n, d}) => {
	const x = f / n;
	const a = p01(f, 6, 50, ease.inOut);
	const k = String(d.a);
	const m = CREDITOS_FOTO[k];
	const w = 640;
	const h = Math.min(840, (w * m.h) / m.w);
	return (
		<AbsoluteFill style={{background: '#0B0907', overflow: 'hidden'}}>
			<Img src={staticFile('tex/mesa.jpg')} style={{position: 'absolute', width: 1080, height: 1920}} />
			<div style={{position: 'absolute', left: 220, top: 345 + (860 - h) / 2, width: w, height: h, perspective: 2400, transform: `rotate(${-2.4 + 2 * x}deg) scale(${1 + 0.05 * x})`}}>
				<div style={{position: 'absolute', inset: '10px -14px -14px 6px', background: '#4B2E1C', borderRadius: 6, boxShadow: '0 50px 80px rgba(0,0,0,0.75)'}} />
				{[6, 4, 2].map((q) => <div key={q} style={{position: 'absolute', inset: `${q}px ${-q}px ${-q}px ${q}px`, background: '#D9C7A0', borderRadius: 2}} />)}
				<Img src={img(k)} style={{position: 'absolute', width: w, height: h, objectFit: 'cover', objectPosition: 'top', borderRadius: 2}} />
				<div style={{position: 'absolute', inset: 0, background: `linear-gradient(90deg, rgba(20,10,4,${0.55 - 0.2 * a}), transparent 16%)`}} />
				<div style={{position: 'absolute', inset: 0, transformOrigin: '0% 50%', transformStyle: 'preserve-3d', transform: `rotateY(${-172 * a}deg)`}}>
					<div style={{position: 'absolute', inset: '-6px -10px -10px -4px', background: 'linear-gradient(110deg, #5A2C1E, #7A3E29 40%, #4A2418)', borderRadius: 6, backfaceVisibility: 'hidden', boxShadow: 'inset 0 0 60px rgba(0,0,0,0.5)'}}><div style={{position: 'absolute', inset: 34, border: `3px solid ${C.ocre}`, opacity: 0.8}} /><div style={{position: 'absolute', inset: 50, border: `1px solid ${C.ocre}`, opacity: 0.7}} /></div>
					<div style={{position: 'absolute', inset: '-6px -10px -10px -4px', background: 'linear-gradient(250deg, #C9B58A, #E3D3AE)', borderRadius: 6, backfaceVisibility: 'hidden', transform: 'rotateY(180deg)'}} />
				</div>
			</div>
			<div style={{position: 'absolute', inset: 0, background: 'radial-gradient(64% 52% at 50% 42%, transparent 45%, rgba(8,5,3,0.75))'}} />
		</AbsoluteFill>
	);
};

/** Cronología vertical con riel; reutilizada con datos distintos */
const Hitos: React.FC<PD & {L: [string, string, string?][]; foto?: string; pie?: string}> = ({f, n, acto, L, foto, pie}) => {
	const x = f / n;
	const paso = Math.min(30, (n - 50) / L.length);
	const alto = Math.min(230, 860 / L.length);
	const y0 = 430;
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			{foto ? <div style={{position: 'absolute', inset: 0, opacity: 0.34, WebkitMaskImage: 'linear-gradient(90deg, transparent 20%, #000 90%)'}}><Img src={img(foto)} style={{position: 'absolute', right: -60 + 30 * x, top: 300, height: 1150, filter: 'sepia(0.4) contrast(1.05)'}} /></div> : null}
			<div style={{position: 'absolute', left: 118, top: y0, width: 3, height: (L.length - 0.5) * alto * p01(f, 4, 20 + L.length * paso, (t) => t), background: ACTO[acto].acento}} />
			{L.map(([a, t, s], i) => {
				const e = p01(f, 10 + i * paso, 30 + i * paso);
				return (
					<div key={i} style={{position: 'absolute', left: 104, top: y0 + i * alto, width: 880, opacity: e}}>
						<div style={{position: 'absolute', left: 4, top: 22, width: 24, height: 24, borderRadius: 12, background: '#120D09', border: `4px solid ${ACTO[acto].acento}`, transform: `scale(${e})`}} />
						<div style={{marginLeft: 64, transform: `translateX(${(1 - e) * 34}px)`, textShadow: S}}><div style={serif(62, C.ocreClaro)}>{a}</div><div style={{...sans(32), marginTop: 2}}>{t}</div>{s ? <div style={{...sans(26, C.beige, 500), marginTop: 2}}>{s}</div> : null}</div>
					</div>
				);
			})}
			{pie ? <div style={{position: 'absolute', left: 104, top: 1290, ...sans(22, C.beige, 500), opacity: 0.8}}>{pie}</div> : null}
		</Sala>
	);
};
const Crisis1808: React.FC<PD> = (p) => <Hitos {...p} foto={String(p.d.foto)} L={[['Julio de 1808', 'El Ayuntamiento pide una junta', 'y Fray Melchor de Talamantes defiende la soberanía'], ['Septiembre de 1808', 'Golpe contra el virrey Iturrigaray', 'encabezado por el hacendado Gabriel de Yermo'], ['1809', 'Conspiración de Valladolid'], ['1810', 'Conspiración de Querétaro']]} />;
const Instituciones: React.FC<PD> = (p) => <Hitos {...p} L={[['1921', 'Secretaría de Educación Pública'], ['1925', 'Banco de México'], ['1926', 'Comisión Nacional de Irrigación'], ['1929', 'Partido Nacional Revolucionario', 'antecedente del PRM y del PRI']]} />;
const Crisis82: React.FC<PD> = (p) => <Hitos {...p} L={[['Febrero de 1982', 'Devaluación del peso'], ['Agosto de 1982', 'El gobierno declara que no puede cubrir los vencimientos de la deuda'], ['1 de septiembre de 1982', 'Nacionalización de la banca y control de cambios']]} />;

const Sentimientos: React.FC<PD> = ({f, n, acto}) => (
	<Sala f={f} n={n} muro={MURO[acto]}>
		<Hoja f={f} n={n} y={320} h={850} papel="papel">
			<div style={{padding: '58px 62px', color: '#2A1A0E'}}>
				<Tinta f={f} a={6} txt="Sentimientos de la Nación" st={{...serif(66, '#5E2415', 700), textAlign: 'center'}} />
				<Tinta f={f} a={12} v={1.4} txt="Chilpancingo, 14 de septiembre de 1813" st={{...sans(25, '#5A432C', 500), textAlign: 'center', marginTop: 8}} />
				{([['1', 'América libre e independiente'], ['5', 'La soberanía dimana del pueblo'], ['15', '«Que la esclavitud se proscriba para siempre, y lo mismo la distinción de castas, quedando todos iguales…»']] as const).map(([a, t], i) => (
					<div key={a} style={{display: 'flex', gap: 24, marginTop: i ? 34 : 46, alignItems: 'baseline'}}><div style={{...serif(54, '#8E3420', 700), width: 60, textAlign: 'right', opacity: p01(f, 22 + i * n * 0.12, 32 + i * n * 0.12)}}>{a}</div><Tinta f={f} a={22 + i * n * 0.12} v={1.1} txt={t} st={{...serif(i === 2 ? 47 : 48, '#2A1A0E', 600), flex: 1, fontStyle: i === 2 ? 'italic' : 'normal'}} /></div>
				))}
			</div>
		</Hoja>
	</Sala>
);
const C1857: React.FC<PD> = ({f, n, acto}) => (
	<Sala f={f} n={n} muro={MURO[acto]}>
		<Hoja f={f} n={n} y={350} h={720} papel="papel2" giro={-1}>
			<div style={{padding: '56px 62px', color: '#2A1A0E'}}>
				<Tinta f={f} a={10} txt="Constitución de 1857" st={{...serif(72, '#22364A', 700), textAlign: 'center'}} />
				<div style={{height: 2, background: '#22364A', opacity: 0.5, margin: '18px 60px 8px', transform: `scaleX(${p01(f, 16, 40)})`}} />
				{([['Artículo 3', 'La enseñanza es libre.'], ['Artículo 7', 'Se protege la libertad de imprenta.'], ['Artículo 13', 'Nadie puede ser juzgado por leyes privativas ni por tribunales especiales.']] as const).map(([a, t], i) => (
					<div key={a} style={{marginTop: 34}}><div style={{...sans(27, '#8E3420'), opacity: p01(f, 24 + i * 24, 36 + i * 24)}}>{a}</div><Tinta f={f} a={28 + i * 24} v={1.8} txt={t} st={{...serif(46, '#2A1A0E', 600), marginTop: 4}} /></div>
				))}
			</div>
		</Hoja>
	</Sala>
);
const SanLuis: React.FC<PD> = ({f, n, acto}) => {
	const g = lerp(f, [30, n - 20], [0, 1], ease.inOut);
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<Hoja f={f} n={n} y={330} h={820} papel="papel">
				<div style={{padding: '54px 62px', color: '#2A1A0E'}}>
					<Tinta f={f} a={10} txt="Plan de San Luis" st={{...serif(78, '#5E2415', 700), textAlign: 'center'}} />
					<Tinta f={f} a={26} v={1.5} txt="«…designado el domingo 20 del entrante noviembre para que de las seis de la tarde en adelante, en todas las poblaciones de la República se levanten en armas…»" marca={[2, 5]} st={{...serif(42, '#2A1A0E', 600), fontStyle: 'italic', marginTop: 30}} />
					<div style={{display: 'flex', alignItems: 'center', gap: 34, marginTop: 34}}>
						<svg width={190} height={190} viewBox="-100 -100 200 200" style={{opacity: p01(f, 40, 56)}}><circle r={92} fill="#F6EBCF" stroke="#4A2E18" strokeWidth={7} />{Array.from({length: 12}, (_, i) => <rect key={i} x={-3} y={-84} width={6} height={i % 3 ? 11 : 19} fill="#4A2E18" transform={`rotate(${i * 30})`} />)}<rect x={-5} y={-50} width={10} height={58} rx={4} fill="#2A1A0E" transform={`rotate(${90 + 90 * g})`} /><rect x={-3.5} y={-74} width={7} height={84} rx={3} fill="#8E3420" transform={`rotate(${1080 * g})`} /><circle r={8} fill="#2A1A0E" /></svg>
						<div style={{flex: 1, opacity: p01(f, 70, 90)}}><div style={sans(26, '#5A432C', 500)}>Lema del movimiento</div><div style={{...serif(47, '#8E3420', 700), marginTop: 4}}>Sufragio efectivo, no reelección</div></div>
					</div>
				</div>
			</Hoja>
		</Sala>
	);
};
const Articulos: React.FC<PD> = ({f, n, acto}) => {
	const L: [string, string, string][] = [['3', 'Educación', '«La enseñanza es libre; pero será laica la que se dé en los establecimientos oficiales de educación…»'], ['27', 'Tierra y subsuelo', 'La propiedad de tierras y aguas «corresponde originariamente a la Nación».'], ['123', 'Trabajo', '«La duración de la jornada máxima será de ocho horas».']];
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			{L.map(([a, t, s], i) => {
				const e = p01(f, 4 + i * 20, 34 + i * 20);
				return (
					<div key={a} style={{position: 'absolute', left: 90, top: 322 + i * 268, width: 900, height: 246, perspective: 1700}}>
						<div style={{width: 900, height: 246, transform: `translateY(${(1 - e) * 80}px) rotateX(${(1 - e) * -50}deg) rotateY(${2.5 - 5 * (f / n)}deg)`, opacity: e, backgroundImage: `url(${staticFile('tex/papel2.jpg')})`, backgroundSize: '900px 1260px', backgroundPosition: `0 ${-i * 300}px`, borderRadius: 3, boxShadow: '0 26px 50px rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center'}}>
							<div style={{width: 214, textAlign: 'center', ...serif(a.length > 2 ? 112 : 132, '#8E3420', 700)}}>{a}</div>
							<div style={{flex: 1, paddingRight: 34}}><div style={sans(27, '#5A432C')}>{t}</div><Tinta f={f} a={24 + i * 20} v={1.3} txt={s} st={{...serif(37, '#2A1A0E', 600), marginTop: 5}} /></div>
						</div>
					</div>
				);
			})}
		</Sala>
	);
};
const Expropiacion: React.FC<PD> = ({f, n, acto}) => (
	<Sala f={f} n={n} muro={MURO[acto]}>
		<Hoja f={f} n={n} y={330} h={800} papel="papel2">
			<div style={{padding: '56px 62px', color: '#2A1A0E'}}>
				<Tinta f={f} a={8} txt="18 de marzo de 1938" st={{...serif(76, '#22364A', 700), textAlign: 'center'}} />
				<Tinta f={f} a={20} txt="Por causa de utilidad pública pasan a la Nación" st={{...sans(30, '#5A432C', 600), textAlign: 'center', marginTop: 14}} />
				<div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 18, marginTop: 40}}>
					{['Maquinaria e instalaciones', 'Oleoductos', 'Refinerías', 'Tanques de almacenamiento', 'Vías de comunicación', 'Embarcaciones'].map((t, i) => <div key={t} style={{border: '2px solid rgba(34,54,74,0.55)', borderRadius: 3, padding: '20px 18px', minHeight: 62, display: 'flex', alignItems: 'center', ...serif(39, '#2A1A0E', 700), opacity: p01(f, 32 + i * 9, 50 + i * 9), transform: `scale(${0.92 + 0.08 * p01(f, 32 + i * 9, 50 + i * 9)})`}}>{t}</div>)}
				</div>
				<div style={{...sans(25, '#5A432C', 500), marginTop: 30, textAlign: 'center', opacity: p01(f, 90, 106)}}>Resumen del artículo 1 del decreto</div>
			</div>
		</Hoja>
	</Sala>
);

/** Bandera de las Tres Garantías: franjas que ondean */
const Iguala: React.FC<PD> = ({f, n, acto}) => {
	const N = 60;
	const [W0, H0] = [820, 520];
	const e = p01(f, 0, 26);
	const G: [string, string, string][] = [['Religión', 'fuero de la Iglesia católica', '#F4EEDF'], ['Independencia', 'monarquía constitucional propia', '#4E9A67'], ['Unión', 'entre americanos y europeos', '#C24A3A']];
	const band = 'linear-gradient(121deg, #EFE8D6 0 36%, #1F6B45 36% 65%, #A62C25 65% 100%)';
	const est = (x: number, y: number, c: string) => <polygon points={Array.from({length: 16}, (_, i) => { const a = (i / 16) * Math.PI * 2 - Math.PI / 2; const r = i % 2 ? 17 : 38; return `${x + Math.cos(a) * r},${y + Math.sin(a) * r}`; }).join(' ')} fill={c} />;
	const capa = (
		<div style={{position: 'relative', width: W0, height: H0, background: band}}>
			<svg width={W0} height={H0} style={{position: 'absolute'}}>{est(150, 120, '#1F6B45')}{est(400, 270, '#A62C25')}{est(690, 400, '#EFE8D6')}
				<g transform="translate(410,150)" fill="#C9973A"><path d="M-46,24 L-54,-20 L-26,4 L0,-32 L26,4 L54,-20 L46,24 Z" /><rect x={-46} y={28} width={92} height={10} /></g></svg>
		</div>
	);
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<div style={{position: 'absolute', left: 118, top: 340, width: 12, height: 850, borderRadius: 6, background: 'linear-gradient(90deg,#3A2412,#9A6B3C,#3A2412)', opacity: e}} />
			<div style={{position: 'absolute', left: 130, top: 356, width: W0, height: H0 + 90, opacity: e, filter: 'drop-shadow(0 34px 30px rgba(0,0,0,0.5))'}}>
				{Array.from({length: N}, (_, i) => {
					const u = i / N;
					const g = u * 7.2 - f * 0.105;
					const y = Math.sin(g) * 24 * u ** 0.7 + Math.sin(g * 1.7 + 1) * 7 * u;
					const luz = Math.cos(g) * 0.24 * Math.min(1, u * 3);
					return <div key={i} style={{position: 'absolute', left: Math.floor((i * W0) / N), top: y + 20, width: Math.ceil(W0 / N) + 1, height: H0, overflow: 'hidden'}}><div style={{position: 'absolute', left: -Math.floor((i * W0) / N)}}>{capa}</div><div style={{position: 'absolute', inset: 0, background: luz > 0 ? `rgba(0,0,0,${luz})` : `rgba(255,248,225,${-luz * 0.8})`}} /></div>;
				})}
			</div>
			{G.map(([a, b, c], i) => { const q = p01(f, 26 + i * 16, 48 + i * 16); return <div key={a} style={{position: 'absolute', left: 178, top: 966 + i * 88, display: 'flex', alignItems: 'baseline', gap: 20, opacity: q, transform: `translateX(${(1 - q) * 40}px)`, textShadow: S}}><div style={{width: 22, height: 22, borderRadius: 11, background: c}} /><div style={serif(56, C.crema, 700)}>{a}</div><div style={sans(26, C.beige, 500)}>{b}</div></div>; })}
		</Sala>
	);
};

const Constituciones: React.FC<PD> = ({f, n, acto}) => {
	const L: [string, string, string, number][] = [['1824', 'Constitución federal', 'estados con congreso y gobierno propios', -1], ['1836', 'Siete Leyes', 'república central, departamentos', 1], ['1843', 'Bases Orgánicas', 'segunda constitución centralista', 1], ['1846', 'Vuelve la de 1824', 'en plena guerra con Estados Unidos', -1]];
	const paso = (n - 40) / 4;
	const i = Math.min(3, Math.max(0, Math.floor((f - 6) / paso)));
	const ang = (k: number) => L[k][3] * 9;
	const u = p01(f, 6 + i * paso, 26 + i * paso, ease.inOut);
	const a = (i ? ang(i - 1) : 0) * (1 - u) + ang(i) * u;
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<svg width={1080} height={700} style={{position: 'absolute', top: 400}}>
				<path d="M500,620 L540,190 L580,620 Z" fill="#6E4F2C" /><rect x={420} y={612} width={240} height={22} rx={5} fill="#8A6536" />
				<g transform={`rotate(${a} 540 200)`}>
					<rect x={170} y={192} width={740} height={14} rx={7} fill={C.ocre} />
					{([[200, 'Federalismo', C.jadeClaro], [880, 'Centralismo', C.rojoClaro]] as const).map(([x, t, c]) => <g key={t} transform={`rotate(${-a} ${x} 199)`}><path d={`M${x},199 L${x - 100},380 M${x},199 L${x + 100},380`} stroke={C.ocre} strokeWidth={3} /><path d={`M${x - 116},380 H${x + 116} Q${x},470 ${x - 116},380 Z`} fill={c} /><text x={x} y={500} textAnchor="middle" fontFamily={FONT.sans} fontWeight={600} fontSize={32} fill={C.crema}>{t}</text></g>)}
				</g>
				<circle cx={540} cy={199} r={18} fill={C.ocreClaro} />
			</svg>
			<div style={{position: 'absolute', left: 90, right: 90, top: 1066, textAlign: 'center', textShadow: S, opacity: Math.min(p01(f, 8 + i * paso, 22 + i * paso), i < 3 ? lerp(f, [(i + 1) * paso - 2, 6 + (i + 1) * paso], [1, 0]) : 1)}}><div style={serif(104, C.ocreClaro, 700)}>{L[i][0]}</div><div style={{...sans(36), marginTop: 2}}>{L[i][1]}</div><div style={{...sans(27, C.beige, 500), marginTop: 2}}>{L[i][2]}</div></div>
		</Sala>
	);
};

const IglesiaEstado: React.FC<PD> = ({f, n, acto}) => {
	const L: [string, string][] = [['Nacimientos, matrimonios y defunciones', 'Registro Civil, 1859'], ['Fincas y capitales eclesiásticos', 'bienes nacionales, 1859'], ['Cementerios', 'autoridad civil, 1859'], ['Culto único', 'libertad de cultos, 1860']];
	const paso = (n - 60) / 4;
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<div style={{position: 'absolute', left: 539, top: 440, width: 2, height: 830 * p01(f, 4, 40), background: 'rgba(240,208,138,0.6)'}} />
			{(['Iglesia', 'Estado'] as const).map((t, i) => <div key={t} style={{position: 'absolute', left: i ? 560 : 60, width: 460, top: 420, textAlign: 'center', ...serif(68, i ? C.jadeClaro : C.ocreClaro, 700), opacity: p01(f, 4, 24), transform: `translateX(${(i ? 1 : -1) * 26 * (p01(f, 4, 50) - 1) * -1}px)`, textShadow: S}}>{t}</div>)}
			{L.map(([a, b], i) => {
				const e = p01(f, 14 + i * 5, 34 + i * 5);
				const m = p01(f, 34 + i * paso * 0.8, 62 + i * paso * 0.8, ease.inOut);
				return (
					<div key={a} style={{position: 'absolute', left: 74 + 500 * m, top: 540 + i * 182, width: 432, height: 156, opacity: e, background: m > 0.5 ? 'rgba(28,58,46,0.92)' : 'rgba(58,38,18,0.92)', borderLeft: `5px solid ${m > 0.5 ? C.jadeClaro : C.ocre}`, borderRadius: 4, boxShadow: `0 ${14 + 26 * Math.sin(Math.PI * m)}px ${30 + 30 * Math.sin(Math.PI * m)}px rgba(0,0,0,0.55)`, display: 'flex', alignItems: 'center', padding: '0 24px', boxSizing: 'border-box'}}>
						<div style={{position: 'absolute', ...sans(30), width: 380, opacity: lerp(m, [0.35, 0.5], [1, 0])}}>{a}</div><div style={{position: 'absolute', width: 380, opacity: lerp(m, [0.5, 0.7], [0, 1])}}><div style={{...sans(24, C.beige, 500)}}>{a}</div><div style={sans(30)}>{b}</div></div>
					</div>
				);
			})}
		</Sala>
	);
};

/** Parcelas: la hacienda absorbe tierras de los pueblos; con d.reparto, el proceso inverso */
const Tierra: React.FC<PD> = ({f, n, acto, d}) => {
	const rep = Boolean(d.reparto);
	const [cx, cy, q] = [15, 11, 58];
	const u = lerp(f, [16, n - 34], [0, 1], ease.inOut);
	const celdas = [];
	for (let j = 0; j < cy; j++) for (let i = 0; i < cx; i++) {
		const s = Math.sin(i * 12.9898 + j * 78.233) * 43758.5453;
		const r = s - Math.floor(s);
		const dist = Math.hypot((i - 7) / 7.5, (j - 5) / 5.5) * 0.72 + r * 0.26;
		const v = rep ? lerp(u * 1.18 - (1 - dist), [0, 0.1], [0, 1]) : lerp(u * 1.18 - dist, [0, 0.1], [0, 1]);
		const pueblo = r > 0.955 || dist > 0.97;
		const hac = rep ? (r > 0.86 ? 1 : 1 - v) : pueblo ? 0 : v;
		celdas.push(<g key={`${i}-${j}`} transform={`translate(${i * q},${j * q})`}><rect width={q - 3 * (1 - hac) - 0.4} height={q - 3 * (1 - hac) - 0.4} fill={hac > 0.5 ? '#B98A3C' : r > 0.5 ? '#5F8F5A' : '#77A565'} opacity={0.95} />{[1, 2, 3].map((k) => <path key={k} d={`M4,${k * 14} H${q - 8}`} stroke={hac > 0.5 ? '#9A6E28' : '#456B42'} strokeWidth={2} opacity={0.8} />)}</g>);
	}
	const e = p01(f, 0, 24);
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<div style={{position: 'absolute', left: 105, top: 440, width: cx * q, height: cy * q, perspective: 1700}}><svg width={cx * q} height={cy * q} style={{opacity: e, transform: `rotateX(${30 - 10 * (f / n)}deg) rotateZ(${-3 + 4 * (f / n)}deg) scale(${0.92 + 0.05 * (f / n)})`, filter: 'drop-shadow(0 40px 40px rgba(0,0,0,0.6))'}}>{celdas}{!rep ? <g transform="translate(400,280)" opacity={u}><rect x={0} y={20} width={90} height={46} fill="#E9DCC0" /><path d="M-8,22 L45,-10 L98,22 Z" fill="#8E3420" /><rect x={36} y={38} width={18} height={28} fill="#3A2412" /></g> : null}</svg></div>
			<div style={{position: 'absolute', left: 74, right: 74, top: 1146, display: 'flex', alignItems: 'center', gap: 34, textShadow: S, opacity: p01(f, 40, 62)}}>
				<div style={{...serif(94, C.ocreClaro, 700), whiteSpace: 'nowrap'}}>{rep ? '18 millones' : '5 000'}</div>
				<div style={{...sans(30), flex: 1}}>{rep ? 'de hectáreas repartidas, en cifras aproximadas' : 'hacendados tenían la mayor parte de las tierras cultivables'}<div style={{...sans(23, C.beige, 500), marginTop: 4}}>{rep ? 'La unidad fue el ejido, dotación colectiva' : 'Cifra de Luis González y González'}</div></div>
			</div>
		</Sala>
	);
};
const Reparto: React.FC<PD> = (p) => <Tierra {...p} d={{reparto: true}} />;

const Prensa: React.FC<PD> = ({f, n, d}) => {
	const L = d.fotos as string[];
	const x = f / n;
	return (
		<AbsoluteFill style={{background: '#0B0907', overflow: 'hidden'}}>
			<Img src={staticFile('tex/mesa.jpg')} style={{position: 'absolute', width: 1080, height: 1920}} />
			{L.map((k, i) => {
				const m = CREDITOS_FOTO[k];
				const e = p01(f, i * 22, 20 + i * 22);
				const w = 610;
				const h = Math.min((w * m.h) / m.w, 800);
				return <div key={k} style={{position: 'absolute', left: 130 + i * 210, top: 318 + i * 50, width: w, height: h, overflow: 'hidden', opacity: Math.min(1, e * 3), transform: `translate(${(1 - e) * (i % 2 ? 500 : -400)}px, ${(1 - e) * 400}px) rotate(${(i % 2 ? 4 : -5) + (1 - e) * 50 + 1.2 * x}deg) scale(${1.2 - 0.2 * e + 0.05 * x})`, boxShadow: '0 30px 60px rgba(0,0,0,0.7)', background: '#E3D5B4'}}><Img src={img(k)} style={{width: w, height: (w * m.h) / m.w}} /><div style={{position: 'absolute', inset: 0, background: 'linear-gradient(115deg, rgba(120,80,30,0.16), transparent 50%, rgba(60,30,10,0.25))'}} /></div>;
			})}
			<Bandas abajo={0.8} />
		</AbsoluteFill>
	);
};

/** Película en marcha: el cine como parte de la vida urbana */
const Cine: React.FC<PD> = ({f}) => {
	const L = ['cine_a', 'cine_c', 'cine_b'].filter((k) => CREDITOS_FOTO[k]);
	const v = f * 5.2;
	const par = 0.94 + 0.06 * Math.sin(f * 2.1) * Math.sin(f * 0.7);
	return (
		<AbsoluteFill style={{background: '#080706', overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 540 - 900, top: -520, width: 1800, height: 2300, background: 'conic-gradient(from 168deg at 50% 0%, transparent 0deg, rgba(255,240,205,0.26) 5deg, rgba(255,240,205,0.30) 12deg, rgba(255,240,205,0.26) 19deg, transparent 24deg)', opacity: par, filter: 'blur(6px)'}} />
			<div style={{position: 'absolute', left: 170, top: -200, width: 740, height: 2400, transform: 'perspective(1800px) rotateY(-16deg) rotateZ(4deg)', background: '#14100C', boxShadow: '0 0 90px rgba(0,0,0,0.8)'}}>
				{Array.from({length: 7}, (_, i) => { const y = ((i * 470 - v) % (7 * 470) + 7 * 470) % (7 * 470) - 470; const k = L[i % L.length]; return k ? <div key={i} style={{position: 'absolute', left: 88, top: y, width: 564, height: 440, overflow: 'hidden', borderRadius: 10}}><Img src={img(k)} style={{width: '100%', height: '100%', objectFit: 'cover', filter: `grayscale(1) sepia(0.25) contrast(1.15) brightness(${par})`}} /></div> : null; })}
				{[26, 676].map((x) => Array.from({length: 34}, (_, i) => <div key={`${x}-${i}`} style={{position: 'absolute', left: x, top: ((i * 74 - v) % 2516 + 2516) % 2516 - 74, width: 38, height: 46, borderRadius: 8, background: 'rgba(255,236,196,0.72)'}} />))}
			</div>
			<Bandas />
		</AbsoluteFill>
	);
};

/** barras sobre un eje temporal real: una sola serie, rótulos directos */
const Deuda: React.FC<PD> = ({f, n, acto}) => {
	const L: [number, number, string][] = [[1970, 3.2, '3.2'], [1975, 16, '16'], [1982, 86, '86']];
	const X = (a: number) => 200 + ((a - 1970) / 12) * 680;
	const base = 1130;
	const H = (v: number) => (v / 90) * 560;
	return (
		<Sala f={f} n={n} muro={MURO[acto]}>
			<div style={{position: 'absolute', left: 100, top: 420, ...sans(27, C.beige, 500), textShadow: S}}>miles de millones de dólares corrientes</div>
			{[30, 60, 90].map((v) => <React.Fragment key={v}><div style={{position: 'absolute', left: 100, right: 100, top: base - H(v), height: 1, background: 'rgba(239,228,203,0.14)'}} /><div style={{position: 'absolute', left: 100, top: base - H(v) + 6, ...sans(26, 'rgba(217,199,160,0.8)', 500)}}>{v}</div></React.Fragment>)}
			<div style={{position: 'absolute', left: 100, right: 100, top: base, height: 2, background: 'rgba(239,228,203,0.55)'}} />
			{L.map(([a, v, t], i) => {
				const e = p01(f, 12 + i * 16, 48 + i * 18, ease.inOut);
				return (
					<React.Fragment key={a}>
						<div style={{position: 'absolute', left: X(a) - 35, width: 70, top: base - H(v) * e, height: H(v) * e, background: `linear-gradient(90deg, #D9A54C, #B77F2C)`, borderRadius: '5px 5px 0 0'}} />
						<div style={{position: 'absolute', left: X(a) - 100, width: 200, textAlign: 'center', top: base - H(v) * e - 78, ...serif(68, C.crema, 700), opacity: e, textShadow: S}}>{t}</div>
						<div style={{position: 'absolute', left: X(a) - 100, width: 200, textAlign: 'center', top: base + 14, ...sans(30), opacity: p01(f, 6 + i * 10, 20 + i * 10)}}>{a}</div>
					</React.Fragment>
				);
			})}
			<div style={{position: 'absolute', left: 100, right: 100, top: base + 78, ...sans(26, C.beige, 500), opacity: p01(f, 40, 60)}}>Fuente: Banco Mundial, cifras redondeadas</div>
			
		</Sala>
	);
};

const Mosaico: React.FC<PD> = ({f, n, d}) => {
	const L = d.fotos as string[];
	const z = lerp(f, [0, n - 10], [2.5, 1], ease.inOut);
	return (
		<AbsoluteFill style={{background: '#0B0907', overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 30, top: 60, width: 1020, display: 'grid', gridTemplateColumns: 'repeat(3, 332px)', gap: 12, transform: `scale(${z})`, transformOrigin: '52% 30%'}}>
				{L.map((k, i) => <div key={k} style={{height: 436, overflow: 'hidden', opacity: 0.35 + 0.65 * p01(f, i * 3, 20 + i * 3)}}><Img src={img(k)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 25%', filter: 'sepia(0.28) contrast(1.04)'}} /></div>)}
			</div>
			<div style={{position: 'absolute', inset: 0, background: 'linear-gradient(rgba(8,5,3,0.5), transparent 18%, transparent 60%, rgba(8,5,3,0.82) 71%, rgba(8,5,3,0.82) 80%, rgba(8,5,3,0.5))'}} />
		</AbsoluteFill>
	);
};

export const DOCS: Record<string, React.FC<PD>> = {
	maiz: Maiz, piezas: Piezas, piedras: Piezas, glifos: Glifos, siglos: Siglos, chinampa: Chinampa, florentino: Florentino, encomienda: Encomienda, libro: Libro, crisis1808: Crisis1808, retratos: Retratos,
	sentimientos: Sentimientos, iguala: Iguala, constituciones: Constituciones, c1857: C1857, iglesia_estado: IglesiaEstado, tierra: Tierra, prensa: Prensa, sanluis: SanLuis, articulos: Articulos, instituciones: Instituciones,
	reparto: Reparto, expropiacion: Expropiacion, cine: Cine, deuda: Deuda, crisis82: Crisis82, mosaico: Mosaico,
};
/** documentos que se dibujan encima de una toma y no llevan fondo propio */
export const ENCIMA = new Set(['maiz', 'chinampa']);
