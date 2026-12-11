import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {cue} from '../lib/cues';
import {ease, lerp, prog} from '../lib/animframe';
import {rng} from '../lib/random';
import {Kernel, MaizePlant, ridgePath} from '../components/Botanica';
import {MaskTitle} from '../components/Editorial';

const LAND_X = 540;
const LAND_Y = 1480; // borde del suelo (mundo)

/** Escena 1 · El origen: un grano iluminado cae a la tierra; la cámara se eleva y descubre el paisaje. */
export const S1Origen: React.FC = () => {
	const t = useT();
	const tFall = cue('s1', 'granoCae');
	const tLand = cue('s1', 'granoToca');
	const tSprout = cue('s1', 'brote');
	const tWide = cue('s1', 'paisaje');
	const tTitle = cue('s1', 'titulo');

	// cámara: plano cerrado sobre el grano → plano general
	const pull = prog(t, tLand + 0.35, tWide + 2.6, ease.cine);
	const s = lerp(pull, [0, 1], [1.85, 1.0]);
	const py = lerp(pull, [0, 1], [1210, LAND_Y]);
	const drift = t * 3; // respiración lenta
	const camera = `translate(${LAND_X}px, ${py - drift * 0.4}px) scale(${s + t * 0.004}) translate(${-LAND_X}px, ${-LAND_Y}px)`;

	// grano: aparece en la luz, cae con leve giro, rebota y se asienta
	const fall = prog(t, tFall, tLand, ease.in);
	const kStartY = LAND_Y - (1210 - 620) / 1.85;
	let ky = lerp(fall, [0, 1], [kStartY, LAND_Y - 40]);
	if (t > tLand) {
		const b = t - tLand;
		ky = LAND_Y - 40 - Math.abs(Math.sin(b * 9)) * 18 * Math.exp(-b * 5) + Math.min(1, b * 0.8) * 10;
	}
	const kRot = lerp(t, [0, tLand], [-14, 22]) + (t > tLand ? Math.sin((t - tLand) * 10) * 4 * Math.exp(-(t - tLand) * 4) : 0);
	const kAppear = prog(t, 0.15, 1.0, ease.out);
	const kFade = 1 - prog(t, tSprout + 1.3, tSprout + 2.6);

	// luz cenital y paisaje cálido
	const beam = Math.min(prog(t, cue('s1', 'luz'), 1.1, ease.out), 1 - prog(t, tWide, tWide + 1.8));
	const dawn = prog(t, tWide - 0.6, tWide + 2.2, ease.inOut);

	// polvo en el haz de luz
	const r = rng(7);
	const motes = Array.from({length: 46}, () => ({x: r(), y: r(), z: 0.4 + r() * 0.8, ph: r() * 6}));
	// impacto: polvo que se levanta
	const puff = Array.from({length: 26}, () => ({a: -Math.PI * (0.1 + r() * 0.8), v: 40 + r() * 120, z: 1.5 + r() * 3.5}));
	const pt = Math.max(0, t - tLand);

	return (
		<AbsoluteFill style={{background: '#0D0C0B', overflow: 'hidden'}}>
			<AbsoluteFill style={{transform: camera, transformOrigin: '0 0'}}>
				{/* cielo y paisaje (mundo) */}
				<div
					style={{
						position: 'absolute',
						left: -400,
						top: -600,
						width: 1880,
						height: 2200,
						opacity: dawn,
						background: `linear-gradient(to bottom, #110E0C 0%, #1E1712 38%, #3A2A1E 58%, ${C.tierra} 68%, #A8743A 76%, ${C.maiz} 80%, #EBCB8A 82.5%, #9A7A52 85%)`,
					}}
				/>
				<div
					style={{
						position: 'absolute',
						left: LAND_X - 300,
						top: 1150 - 520,
						width: 1040,
						height: 1040,
						opacity: dawn * 0.85,
						background: `radial-gradient(circle, rgba(250,222,150,0.95) 0%, rgba(217,171,69,0.5) 18%, rgba(217,171,69,0) 55%)`,
					}}
				/>
				<svg width={1880} height={2400} viewBox="0 0 1880 2400" style={{position: 'absolute', left: -400, top: 0, opacity: dawn}}>
					<path d={ridgePath(5, 1880, 1150 + t * 1.5, 70, 0.55)} fill="#8C6E4C" opacity={0.6} transform={`translate(${-t * 2},0)`} />
					<path d={ridgePath(21, 1880, 1205 + t * 2, 84, 0.5)} fill="#5E4733" opacity={0.85} transform={`translate(${-t * 3},0)`} />
					<path d={ridgePath(9, 1880, 1272 + t * 2.4, 70, 0.5)} fill="#3A2C20" transform={`translate(${-t * 4},0)`} />
					<path d={ridgePath(14, 1880, 1350 + t * 3.2, 30, 0.6)} fill={C.milpaOscuro} transform={`translate(${-t * 7},0)`} />
					{/* milpas lejanas */}
					{Array.from({length: 46}, (_, i) => {
						const rr = rng(100 + i);
						const x = 40 + i * 40 + rr() * 20;
						const y = 1398 + rr() * 50 + t * 3.6;
						return (
							<g key={i} transform={`translate(${x - t * 9},${y})`}>
								<MaizePlant h={60 + rr() * 40} seed={200 + i} time={t} wind={0.7} style="silueta" fill="#241C14" ear={false} />
							</g>
						);
					})}
				</svg>
				{/* suelo */}
				<Img src={staticFile('tex/suelo.png')} style={{position: 'absolute', left: LAND_X - 1100, top: LAND_Y - 60, width: 2200, height: 900}} />
				<div style={{position: 'absolute', left: LAND_X - 1100, top: LAND_Y - 60, width: 2200, height: 900, background: `rgba(13,12,11,${0.55 * (1 - dawn) + 0.12})`}} />
				{/* charco de luz sobre la tierra */}
				<div
					style={{
						position: 'absolute',
						left: LAND_X - 300,
						top: LAND_Y - 110,
						width: 600,
						height: 220,
						opacity: beam * prog(t, tLand - 1.2, tLand),
						background: 'radial-gradient(ellipse at 50% 50%, rgba(246,214,140,0.55) 0%, rgba(217,171,69,0.15) 45%, rgba(0,0,0,0) 70%)',
						mixBlendMode: 'screen',
					}}
				/>
				{/* brote */}
				<svg width={1080} height={1600} viewBox="0 0 1080 1600" style={{position: 'absolute', left: LAND_X - 540, top: LAND_Y - 1560, overflow: 'visible', display: t > tSprout ? 'block' : 'none'}}>
					<g transform={`translate(540, 1560)`}>
						<MaizePlant
							h={560}
							seed={11}
							time={t}
							wind={0.8}
							grow={lerp(t, [tSprout, tSprout + 6.2], [0.02, 0.62], ease.out)}
							style="silueta"
							fill="#262818"
							ear={false}
						/>
					</g>
				</svg>
				{/* polvo del impacto */}
				{t > tLand
					? puff.map((p, i) => {
							const d = p.v * (1 - Math.exp(-pt * 3));
							const o = Math.max(0, 0.7 - pt * 0.55);
							return (
								<div
									key={i}
									style={{
										position: 'absolute',
										left: LAND_X + Math.cos(p.a) * d,
										top: LAND_Y - 8 + Math.sin(p.a) * d * 0.45 + pt * pt * 12,
										width: p.z,
										height: p.z,
										borderRadius: p.z,
										background: '#C9A57A',
										opacity: o,
									}}
								/>
							);
						})
					: null}
				{/* grano */}
				<div
					style={{
						position: 'absolute',
						left: LAND_X - 34,
						top: ky - 44,
						transform: `rotate(${kRot}deg)`,
						opacity: kAppear * kFade,
						filter: 'drop-shadow(0 8px 10px rgba(0,0,0,0.6))',
					}}
				>
					<Kernel size={68} glow={beam} id="s1k" />
				</div>
			</AbsoluteFill>

			{/* haz de luz cenital (pantalla) */}
			<AbsoluteFill style={{opacity: beam * 0.9, mixBlendMode: 'screen', pointerEvents: 'none'}}>
				<div
					style={{
						position: 'absolute',
						left: 0,
						top: -100,
						width: 1080,
						height: 1500,
						clipPath: 'polygon(42% 0%, 58% 0%, 74% 100%, 26% 100%)',
						background: 'linear-gradient(to bottom, rgba(255,231,170,0.42) 0%, rgba(240,200,120,0.18) 45%, rgba(217,171,69,0.0) 100%)',
						filter: 'blur(18px)',
					}}
				/>
				{motes.map((m, i) => {
					const y = ((m.y * 1300 + t * 18 * m.z) % 1300) + 50;
					const spread = 0.16 + (y / 1300) * 0.3;
					const x = 540 + (m.x - 0.5) * 1080 * spread * 2 + Math.sin(t * 0.6 + m.ph) * 12;
					return <div key={i} style={{position: 'absolute', left: x, top: y, width: 2.2 * m.z, height: 2.2 * m.z, borderRadius: 4, background: '#FBE3A6', opacity: 0.55 * m.z * (0.6 + 0.4 * Math.sin(t * 2 + m.ph))}} />;
				})}
			</AbsoluteFill>

			{/* título */}
			<MaskTitle
				at={tTitle}
				until={9.95}
				style={{left: 0, right: 0, top: 455}}
				lines={[{text: 'EL MAÍZ', size: 214, weight: 700, tracking: 20, color: C.crema}]}
			/>
			<TitleRule at={tTitle + 0.55} until={9.95} />
			<MaskTitle
				at={tTitle + 0.7}
				until={9.95}
				style={{left: 0, right: 0, top: 740}}
				lines={[{text: 'El origen de una civilización', size: 66, italic: true, weight: 500, color: C.maizClaro}]}
			/>
		</AbsoluteFill>
	);
};

const TitleRule: React.FC<{at: number; until: number}> = ({at, until}) => {
	const t = useT();
	const p = prog(t, at, at + 0.9, ease.out);
	const o = 1 - prog(t, until, until + 0.5);
	return (
		<div style={{position: 'absolute', left: 540 - 170 * p, top: 708, width: 340 * p, height: 2, background: C.maiz, opacity: o, boxShadow: '0 0 12px rgba(217,171,69,0.6)'}}>
			<div style={{position: 'absolute', left: '50%', top: -5, width: 12, height: 12, marginLeft: -6, transform: 'rotate(45deg)', background: C.maiz, opacity: p}} />
			<div style={{position: 'absolute', left: 0, right: 0, top: 18, textAlign: 'center', fontFamily: FONT.mono, fontSize: 1, opacity: 0}} />
		</div>
	);
};
