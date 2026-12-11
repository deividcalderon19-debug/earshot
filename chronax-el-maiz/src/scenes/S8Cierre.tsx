import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, FONT} from '../theme';
import {useT, useSceneDur} from '../lib/scene';
import {cue} from '../lib/cues';
import {ease, lerp, prog} from '../lib/animframe';
import {rng} from '../lib/random';
import {MaizePlant, ridgePath} from '../components/Botanica';
import {MaskTitle} from '../components/Editorial';
import {Cob, GRANOS} from '../components/Mazorca';
import {Emblem} from '../components/Marca';

const HZ = 1160;

/** Escena 8 · Cierre: milpa al atardecer → mazorca iluminada sobre negro → identidad de CHRONAX. */
export const S8Cierre: React.FC = () => {
	const t = useT();
	const dur = useSceneDur();
	const tMaz = cue('s8', 'mazorca');
	const tTit = cue('s8', 'titulo');
	const tMarca = cue('s8', 'marca');

	const dark = prog(t, tMaz - 0.8, tMaz + 0.2, ease.inOut);
	const camX = t * 11;
	const push = lerp(t, [-1, tMaz], [1, 1.1]);
	const beam = prog(t, tMaz - 0.1, tMaz + 1.0, ease.out);
	const earIn = prog(t, tMaz, tMaz + 1.4, ease.out);
	const titlesOut = prog(t, tMarca - 0.6, tMarca, ease.inOut);
	const end = prog(t, dur - 0.5, dur, ease.inOut);

	return (
		<AbsoluteFill style={{background: '#0B0908', overflow: 'hidden'}}>
			{/* I · milpa al atardecer */}
			<AbsoluteFill style={{opacity: 1 - dark, transform: `scale(${push})`, transformOrigin: '50% 62%'}}>
				<AbsoluteFill style={{background: `linear-gradient(to bottom, #241611 0%, #5A2C1C 30%, #A4532C 50%, #D98A3E 58%, #F0B45E 61%, #6B3520 66%, #1A100B 75%)`}} />
				<div style={{position: 'absolute', left: 640 - 150 - camX * 0.05, top: HZ - 190, width: 300, height: 300, borderRadius: '50%', background: 'radial-gradient(circle, #FCE3A6 0%, #F6C877 38%, rgba(240,170,80,0.35) 56%, rgba(240,150,60,0) 72%)'}} />
				<svg width={2400} height={1920} style={{position: 'absolute', left: 0, top: 0, transform: `translateX(${-camX * 0.2}px)`}}>
					<path d={ridgePath(81, 2400, HZ + 10, 22, 0.5)} fill="#3A2016" />
				</svg>
				<Row t={t} seed={1} count={34} y={HZ + 40} h={[150, 210]} gap={48} fill="#2E1911" k={0.35} camX={camX} />
				<Row t={t} seed={2} count={18} y={HZ + 170} h={[360, 460]} gap={96} fill="#1D110B" k={0.7} camX={camX} />
				<Row t={t} seed={3} count={8} y={1980} h={[1050, 1250]} gap={240} fill="#0F0907" k={1.15} camX={camX} offset={-200} />
				<Motes t={t} />
			</AbsoluteFill>

			{/* II · mazorca bajo la luz cenital (eco de la apertura) */}
			<AbsoluteFill style={{opacity: dark * (1 - end)}}>
				<div
					style={{
						position: 'absolute',
						left: 0,
						right: 0,
						top: 0,
						height: 1100,
						clipPath: 'polygon(44% 0, 56% 0, 74% 100%, 26% 100%)',
						background: 'linear-gradient(to bottom, rgba(255,228,170,0.0) 0%, rgba(255,228,170,0.10) 40%, rgba(255,220,150,0.20) 100%)',
						opacity: beam,
						filter: 'blur(16px)',
					}}
				/>
				<div style={{position: 'absolute', left: 290, top: 820, width: 500, height: 140, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(255,214,140,0.28) 0%, rgba(0,0,0,0) 70%)', opacity: beam}} />
				<div style={{position: 'absolute', left: 540 - 99, top: 380, width: 198, height: 550, opacity: earIn, transform: `translateY(${(1 - earIn) * 30}px) scale(${lerp(t, [tMaz, dur], [1.0, 1.06])}) rotate(${Math.sin(t * 0.6) * 0.8}deg)`, filter: `drop-shadow(0 0 ${30 * beam}px rgba(217,171,69,0.35)) drop-shadow(0 26px 30px rgba(0,0,0,0.8))`}}>
					<div style={{transform: 'scale(1.1)', transformOrigin: '0 0'}}>
						<Cob g={GRANOS[1]} id="cierre" />
					</div>
				</div>
				<AbsoluteFill style={{opacity: 1 - titlesOut}}>
					<MaskTitle at={tTit} style={{left: 0, right: 0, top: 980}} lines={[{text: 'EL MAÍZ', size: 150, weight: 700, tracking: 18, color: C.crema}]} />
					<MaskTitle at={tTit + 0.3} style={{left: 0, right: 0, top: 1150}} lines={[{text: 'Una historia que continúa cultivándose.', size: 44, italic: true, weight: 500, color: C.maizClaro}]} />
				</AbsoluteFill>
				<Brand t={t} at={tMarca} />
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

const Row: React.FC<{t: number; seed: number; count: number; y: number; h: [number, number]; gap: number; fill: string; k: number; camX: number; offset?: number}> = ({t, seed, count, y, h, gap, fill, k, camX, offset = -60}) => {
	const r = rng(seed * 101);
	return (
		<svg width={count * gap + 400} height={1920} style={{position: 'absolute', left: offset, top: 0, overflow: 'visible', transform: `translateX(${-camX * k}px)`}}>
			{Array.from({length: count}, (_, i) => (
				<g key={i} transform={`translate(${i * gap + r() * gap * 0.5},${y + r() * 20})`}>
					<MaizePlant h={h[0] + r() * (h[1] - h[0])} seed={seed * 50 + i} time={t} wind={0.9} fill={fill} ear={r() < 0.5} earColor={fill} leafWidth={0.06} />
				</g>
			))}
		</svg>
	);
};

const Motes: React.FC<{t: number}> = ({t}) => {
	const r = rng(13);
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
			{Array.from({length: 40}, (_, i) => {
				const x = (r() * 1080 + t * (8 + r() * 14)) % 1080;
				const y = 700 + r() * 700 + Math.sin(t * 0.8 + i) * 20;
				return <circle key={i} cx={x} cy={y} r={1 + r() * 2.2} fill="#FCE3A6" opacity={0.25 + r() * 0.4} />;
			})}
		</svg>
	);
};

const Brand: React.FC<{t: number; at: number}> = ({t, at}) => {
	const p = prog(t, at, at + 1.0, ease.out);
	const q = prog(t, at + 0.5, at + 1.4, ease.out);
	const r = prog(t, at + 1.0, at + 1.8, ease.out);
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: 990, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
			<div style={{display: 'flex', alignItems: 'center', gap: 26, opacity: p, transform: `translateY(${(1 - p) * 16}px)`}}>
				<Emblem size={104} draw={p} />
				<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 104, letterSpacing: 16 + (1 - p) * 10, color: C.crema, lineHeight: 1}}>CHRONAX</div>
			</div>
			<div style={{marginTop: 22, fontFamily: FONT.sans, fontWeight: 500, fontSize: 30, letterSpacing: 6, color: C.maiz, textTransform: 'uppercase', opacity: q}}>Historia y arqueología de México</div>
			<div style={{marginTop: 64, width: 820, textAlign: 'center', fontFamily: FONT.sans, fontSize: 19, lineHeight: 1.45, color: C.crema, opacity: 0.66 * r}}>
				Vela, Enrique. 2011. <i>El maíz. Catálogo visual.</i> Arqueología Mexicana, edición especial 38.
			</div>
			<div style={{marginTop: 12, width: 860, textAlign: 'center', fontFamily: FONT.mono, fontSize: 13, letterSpacing: 1, lineHeight: 1.5, color: C.crema, opacity: 0.45 * r, textTransform: 'uppercase'}}>
				Imágenes: The Met (CC0) · Library of Congress · John Doebley (CC BY 3.0) · Mapa: Natural Earth · Ilustraciones: CHRONAX
			</div>
		</div>
	);
};
