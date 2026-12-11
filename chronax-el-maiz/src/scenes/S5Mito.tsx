import React, {useMemo} from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {cue} from '../lib/cues';
import {wordAt} from '../lib/timeline';
import {ease, lerp, prog} from '../lib/animframe';
import {rng} from '../lib/random';
import {ChapterMark, MaskTitle} from '../components/Editorial';
import {Cutout} from '../components/Cards';

const FEET = {x: 540, y: 1330};

/** Escena 5 · Cosmovisión: primero la evidencia arqueológica (piezas mayas), después el relato del Popol Vuh. */
export const S5Mito: React.FC = () => {
	const t = useT();
	const tEv = cue('s5', 'evidencia');
	const tRel = cue('s5', 'relato');
	const tPart = cue('s5', 'particulas');
	const tSil = cue('s5', 'silueta');
	const tAmarillo = wordAt('s5', 'amarillo');
	const tBlanco = wordAt('s5', 'blanco.');

	const a = prog(t, tEv - 0.2, tEv + 0.8, ease.out); // luz de vitrina
	const out = prog(t, tRel - 0.5, tRel + 0.4, ease.inOut); // la evidencia se apaga
	const push = lerp(t, [0, tRel], [1, 1.06]);
	const myth = prog(t, tRel - 0.2, tRel + 1.2, ease.inOut);

	return (
		<AbsoluteFill style={{background: C.obsidiana, overflow: 'hidden'}}>
			<Img src={staticFile('tex/papel-oscuro.jpg')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, opacity: 0.55 * (1 - myth * 0.6)}} />

			{/* I · EVIDENCIA ARQUEOLÓGICA */}
			<AbsoluteFill style={{opacity: 1 - out, transform: `scale(${push - out * 0.04})`, transformOrigin: '50% 55%'}}>
				{[250, 560, 850].map((x, i) => (
					<div
						key={i}
						style={{
							position: 'absolute',
							left: x - 260,
							top: 380,
							width: 520,
							height: 900,
							background: 'radial-gradient(ellipse 50% 60% at 50% 62%, rgba(255,226,170,0.20) 0%, rgba(255,210,140,0.07) 45%, rgba(0,0,0,0) 70%)',
							opacity: prog(t, tEv + i * 0.25, tEv + 0.8 + i * 0.25),
						}}
					/>
				))}
				<div style={{position: 'absolute', left: 60, right: 60, top: 1150, height: 2, background: 'linear-gradient(90deg, rgba(217,171,69,0), rgba(217,171,69,0.5), rgba(217,171,69,0))', opacity: a}} />
				<Cutout src="img/vasija-mitologica-met-662967.png" h={430} x={250} y={1150} opacity={prog(t, tEv, tEv + 0.8)} light={0.95} shadow={0.7} />
				<Cutout src="img/silbato-dios-maiz-met-312915.png" h={590} x={560} y={1150} opacity={prog(t, tEv + 0.25, tEv + 1.05)} light={1} shadow={0.7} />
				<Cutout src="img/ornamento-dios-maiz-met-317760.png" h={290} x={850} y={1110} opacity={prog(t, tEv + 0.5, tEv + 1.3)} light={0.98} shadow={0.7} />
				<PieceLabel at={tEv + 0.9} t={t} x={250} title="Vasija con escena mitológica" meta="Maya · 600–800 d.C." />
				<PieceLabel at={tEv + 1.15} t={t} x={560} title="Silbato con el dios del maíz emergiendo de una flor" meta="Maya · 600–900 d.C." />
				<PieceLabel at={tEv + 1.4} t={t} x={850} title="Ornamento de concha con el dios del maíz" meta="Maya · 400–700 d.C." />
				<div style={{position: 'absolute', left: 0, right: 0, top: 1316, textAlign: 'center', fontFamily: FONT.mono, fontSize: 15, letterSpacing: 1.6, color: C.crema, opacity: 0.5 * prog(t, tEv + 1.6, tEv + 2.2)}}>
					THE METROPOLITAN MUSEUM OF ART · DOMINIO PÚBLICO (CC0)
				</div>
				<PartLabel t={t} at={tEv + 0.3} text="Evidencia arqueológica" dashed={false} />
			</AbsoluteFill>

			{/* II · RELATO MÍTICO */}
			<AbsoluteFill style={{opacity: myth}}>
				<div style={{position: 'absolute', left: 140, top: 520, width: 800, height: 900, background: 'radial-gradient(ellipse 50% 50% at 50% 55%, rgba(217,171,69,0.16) 0%, rgba(217,171,69,0.05) 50%, rgba(0,0,0,0) 72%)', opacity: prog(t, tSil - 0.5, tSil + 1.5)}} />
				<Particles t={t} tIn={tPart} tForm={tSil} tAmarillo={tAmarillo} tBlanco={tBlanco} />
				<MaskTitle at={tRel + 0.4} style={{left: 0, right: 0, top: 380}} lines={[{text: 'POPOL VUH', size: 124, weight: 600, tracking: 14, color: C.crema}]} />
				<MaskTitle at={tRel + 1.0} style={{left: 0, right: 0, top: 520}} lines={[{text: 'Los seres humanos hechos de maíz', size: 50, italic: true, weight: 500, color: C.maizClaro}]} />
				<PartLabel t={t} at={tRel + 0.2} text="Relato mítico · Popol Vuh" dashed />
			</AbsoluteFill>
			<ChapterMark n={5} label="Cosmovisión" hold={3.4} />
		</AbsoluteFill>
	);
};

const PartLabel: React.FC<{t: number; at: number; text: string; dashed: boolean}> = ({t, at, text, dashed}) => {
	const p = prog(t, at, at + 0.6, ease.out);
	return (
		<div style={{position: 'absolute', left: 84, right: 84, top: dashed ? 318 : 372, display: 'flex', alignItems: 'center', gap: 16, opacity: p}}>
			<div style={{fontFamily: FONT.mono, fontSize: 20, letterSpacing: 4, color: dashed ? C.maizClaro : C.crema, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>{text}</div>
			<div style={{flex: 1, height: 0, borderTop: `2px ${dashed ? 'dashed' : 'solid'} ${C.maiz}`, opacity: 0.7, transform: `scaleX(${p})`, transformOrigin: '0 0'}} />
		</div>
	);
};

const PieceLabel: React.FC<{t: number; at: number; x: number; title: string; meta: string}> = ({t, at, x, title, meta}) => {
	const p = prog(t, at, at + 0.6, ease.out);
	return (
		<div style={{position: 'absolute', left: x - 140, width: 280, top: 1172, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 10}px)`}}>
			<div style={{fontFamily: FONT.serif, fontWeight: 600, fontSize: 25, lineHeight: 1.1, color: C.crema}}>{title}</div>
			<div style={{fontFamily: FONT.sans, fontSize: 17, marginTop: 6, color: C.crema, opacity: 0.7}}>{meta}</div>
		</div>
	);
};

type Seg = [number, number, number, number, number];
// Silueta humana esquemática (pies en 0,0; y negativa hacia arriba): cápsulas [x1, y1, x2, y2, radio]
const BODY: Seg[] = [
	[0, -650, 0, -650, 50],
	[0, -600, 0, -565, 22],
	[-52, -528, 52, -528, 38],
	[0, -505, 0, -330, 68],
	[-90, -518, -112, -340, 25],
	[-112, -340, -118, -180, 21],
	[90, -518, 112, -340, 25],
	[112, -340, 118, -180, 21],
	[-32, -318, 32, -318, 52],
	[-38, -290, -46, -150, 34],
	[-46, -150, -50, -12, 26],
	[38, -290, 46, -150, 34],
	[46, -150, 50, -12, 26],
];
const segDist = (px: number, py: number, [x1, y1, x2, y2, r]: Seg) => {
	const dx = x2 - x1;
	const dy = y2 - y1;
	const l2 = dx * dx + dy * dy;
	const u = l2 === 0 ? 0 : Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / l2));
	return Math.hypot(px - (x1 + u * dx), py - (y1 + u * dy)) - r;
};

const KERNEL = 'M0,-7 C4.5,-7 6.5,-2.5 5.6,2 C4.6,5.6 2.2,7.6 0,7.6 C-2.2,7.6 -4.6,5.6 -5.6,2 C-6.5,-2.5 -4.5,-7 0,-7 Z';

const Particles: React.FC<{t: number; tIn: number; tForm: number; tAmarillo: number; tBlanco: number}> = ({t, tIn, tForm, tAmarillo, tBlanco}) => {
	const ps = useMemo(() => {
		const r = rng(55);
		const out: Array<{tx: number; ty: number; sx: number; sy: number; ph: number; rot: number; white: boolean; s: number}> = [];
		const step = 17;
		for (let y = -710; y <= 0; y += step) {
			for (let x = -170; x <= 170; x += step) {
				const jx = x + (r() - 0.5) * 7;
				const jy = y + (r() - 0.5) * 7;
				if (Math.min(...BODY.map((b) => segDist(jx, jy, b))) > 0) continue;
				out.push({tx: jx, ty: jy, sx: (r() - 0.5) * 980, sy: -150 - r() * 820, ph: r() * 6.28, rot: r() * 360, white: r() < 0.45, s: 0.8 + r() * 0.5});
			}
		}
		return out;
	}, []);
	const yellowGlow = prog(t, tAmarillo, tAmarillo + 0.4) * (1 - prog(t, tBlanco, tBlanco + 0.5) * 0.6);
	const whiteGlow = prog(t, tBlanco, tBlanco + 0.4);
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
			<g transform={`translate(${FEET.x},${FEET.y})`}>
				{ps.map((p, i) => {
					const d = (-p.ty / 710) * 0.9 + (p.ph / 6.28) * 0.35;
					const c = prog(t, tForm - 1.0 + d, tForm + 0.5 + d, ease.inOut);
					const vis = prog(t, tIn + (p.ph / 6.28) * 0.8, tIn + 0.6 + (p.ph / 6.28) * 0.8);
					if (vis <= 0) return null;
					const fx = p.sx + Math.sin(t * 0.7 + p.ph) * 26;
					const fy = p.sy + Math.cos(t * 0.5 + p.ph) * 22 - t * 6;
					const x = fx + (p.tx - fx) * c + Math.sin(t * 1.3 + p.ph) * 1.5 * c;
					const y = fy + (p.ty - fy) * c;
					const glow = p.white ? whiteGlow : yellowGlow;
					const fill = p.white ? (glow > 0 ? '#FFF8E6' : '#E8E0CA') : glow > 0 ? '#F2C65A' : '#D9AB45';
					return (
						<path
							key={i}
							d={KERNEL}
							transform={`translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${(p.rot + t * 40 * (1 - c)).toFixed(1)}) scale(${p.s * (1 + glow * 0.15)})`}
							fill={fill}
							opacity={vis * (0.78 + glow * 0.22)}
						/>
					);
				})}
			</g>
		</svg>
	);
};
