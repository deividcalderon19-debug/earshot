import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {cue} from '../lib/cues';
import {wordAt} from '../lib/timeline';
import {ease, lerp, prog} from '../lib/animframe';
import {rng} from '../lib/random';
import {Kernel, MaizePlant} from '../components/Botanica';
import {CatalogLabel, ChapterMark, MaskTitle} from '../components/Editorial';
import {PhotoCard} from '../components/Cards';

const SH = 1920;
const PLANT = {x: 430, y: 1340, h: 720};
const EAR = {x: PLANT.x - 16, y: PLANT.y - PLANT.h * 0.44 - 50};
const POT = {x: 540, y: SH + 960}; // centro del cuerpo de la olla (mundo)

/** Escena 4 · La milpa y la nixtamalización: lámina botánica → olla con agua y cal → tortillas. */
export const S4Milpa: React.FC = () => {
	const t = useT();
	const tFrijol = cue('s4', 'frijol');
	const tCalabaza = cue('s4', 'calabaza');
	const tOlla = cue('s4', 'olla');
	const tGranos = cue('s4', 'granos');
	const tNix = cue('s4', 'nixtamal');
	const tMetate = cue('s4', 'metate');
	const tComal = cue('s4', 'comal');
	const tMaiz = wordAt('s4', 'maíz');

	// cámara vertical continua: planta → olla → cocina
	const camY = lerp(t, [tOlla - 0.1, tNix + 0.3], [0, SH], ease.cine) + lerp(t, [tMetate - 0.5, tMetate + 0.5], [0, SH], ease.cine);
	const push = 1 + Math.max(0, t) * 0.003;

	return (
		<AbsoluteFill style={{background: C.crema, overflow: 'hidden'}}>
			<Img src={staticFile('tex/papel.jpg')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920}} />
			<AbsoluteFill style={{transform: `scale(${push}) translateY(${-camY}px)`, transformOrigin: '50% 40%'}}>
				{/* LÁMINA I · LA MILPA */}
				<MaskTitle at={0.1} until={tOlla} style={{left: 0, right: 0, top: 360}} lines={[{text: 'LA MILPA', size: 140, weight: 700, tracking: 12, color: C.tinta}]} />
				<svg width={1080} height={SH} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
					<GroundLine y={PLANT.y} />
					<Squash t={t} at={tCalabaza - 0.3} />
					<g transform={`translate(${PLANT.x},${PLANT.y})`}>
						<MaizePlant h={PLANT.h} seed={5} time={t} wind={0.35} grow={lerp(t, [-0.8, 1.6], [0.55, 1], ease.out)} style="tinta" fill="#7C8A55" ink={C.tinta} earColor={C.maiz} leafWidth={0.055} />
					</g>
					<Bean t={t} at={tFrijol - 0.25} />
				</svg>
				<Tag t={t} at={tMaiz - 0.1} text="MAÍZ" x={EAR.x} y={EAR.y} dx={260} dy={-150} />
				<Tag t={t} at={tFrijol} text="FRIJOL" x={PLANT.x - 18} y={PLANT.y - 250} dx={-190} dy={-70} />
				<Tag t={t} at={tCalabaza} text="CALABAZA" x={760} y={PLANT.y - 50} dx={40} dy={-230} />

				{/* LÁMINA II · NIXTAMALIZACIÓN */}
				<div style={{position: 'absolute', left: 0, top: SH, width: 1080, height: SH}}>
					<MaskTitle at={tNix} until={tMetate - 0.3} style={{left: 0, right: 0, top: 360}} lines={[{text: 'NIXTAMALIZACIÓN', size: 96, weight: 700, tracking: 4, color: C.tinta}]} />
					<div style={{position: 'absolute', left: 0, right: 0, top: 486, textAlign: 'center', fontFamily: FONT.serif, fontStyle: 'italic', fontSize: 44, color: C.terracota, opacity: prog(t, tNix + 0.5, tNix + 1.1)}}>
						cocción del maíz en agua con cal
					</div>
				</div>
				<FallingKernels t={t} at={tGranos} />
				<svg width={1080} height={SH} style={{position: 'absolute', left: 0, top: SH, overflow: 'visible'}}>
					<Pot t={t} cx={POT.x} cy={POT.y - SH} at={tOlla} />
				</svg>
				<Tag t={t} at={tNix + 0.8} text="AGUA + CAL" x={POT.x + 150} y={POT.y - 150} dx={110} dy={-130} />
				<Tag t={t} at={tGranos + 0.4} text="GRANOS DE MAÍZ" x={POT.x - 120} y={POT.y - 170} dx={-90} dy={-150} />

				{/* LÁMINA III · LA COCINA */}
				<div style={{position: 'absolute', left: 0, top: SH * 2, width: 1080, height: SH}}>
					<CatalogLabel
						at={tMetate + 0.4}
						dark
						fig="FIG. 05"
						title="Preparación de tortillas"
						meta="Aguascalientes, ca. 1880–1897"
						source="Library of Congress · sin restricciones conocidas"
						style={{left: 90, top: 330}}
						width={720}
					/>
					<PhotoCard
						src="img/tortillas-aguascalientes-loc.jpg"
						w={900}
						h={585}
						x={540}
						y={800}
						rot={-1.5}
						torn={57}
						zoom={lerp(t, [tMetate - 0.5, tMetate + 5], [1.16, 1.3])}
						focus={[46, 62]}
					/>
					<Comal t={t} at={tComal} />
				</div>
			</AbsoluteFill>
			<ChapterMark n={4} label="La milpa" dark hold={3.8} />
		</AbsoluteFill>
	);
};

const GroundLine: React.FC<{y: number}> = ({y}) => {
	const r = rng(14);
	return (
		<g stroke={C.tinta} strokeLinecap="round">
			<path d={`M60,${y} C300,${y - 6} 700,${y + 5} 1020,${y - 2}`} strokeWidth={2} fill="none" opacity={0.75} />
			{Array.from({length: 60}, (_, i) => {
				const x = 70 + i * 16 + r() * 8;
				const l = 6 + r() * 14;
				return <path key={i} d={`M${x},${y + 6 + r() * 10} l${-l * 0.6},${l * 0.5}`} strokeWidth={1} opacity={0.4} />;
			})}
		</g>
	);
};

/** Frijol: guía que trepa en espiral por la caña, con hojas trifoliadas. */
const Bean: React.FC<{t: number; at: number}> = ({t, at}) => {
	const p = prog(t, at, at + 1.5, ease.inOut);
	if (p <= 0) return null;
	const n = 120;
	const pts: string[] = [];
	const top = PLANT.h * 0.66;
	for (let i = 0; i <= n; i++) {
		const u = i / n;
		const y = PLANT.y - u * top;
		const x = PLANT.x + Math.sin(u * Math.PI * 2 * 4.2) * (14 + 6 * (1 - u)) + u * 6;
		pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
	}
	const leaves = [0.12, 0.24, 0.36, 0.47, 0.58, 0.7, 0.82, 0.93];
	return (
		<g>
			<path d={`M${pts.join(' L')}`} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - p} stroke="#3D4A27" strokeWidth={3} fill="none" strokeLinecap="round" />
			{leaves.map((u, i) => {
				const a = prog(p, u, Math.min(1, u + 0.12));
				if (a <= 0) return null;
				const y = PLANT.y - u * top;
				const x = PLANT.x + Math.sin(u * Math.PI * 2 * 4.2) * (14 + 6 * (1 - u)) + u * 6;
				const dir = i % 2 ? 1 : -1;
				const sw = Math.sin(t * 1.4 + i) * 3;
				return (
					<g key={i} transform={`translate(${x},${y}) rotate(${dir * 50 + sw}) scale(${a})`}>
						<path d="M0,0 L0,-26" stroke="#3D4A27" strokeWidth={1.6} />
						{[-38, 0, 38].map((ang, k) => (
							<ellipse key={k} cx={0} cy={-46} rx={11} ry={21} transform={`rotate(${ang} 0 -26)`} fill="#66784A" stroke={C.tinta} strokeWidth={1.2} />
						))}
						{i === 3 || i === 5 ? <path d={`M${dir * 6},-6 q${dir * 30},18 ${dir * 24},64`} stroke="#4E5B30" strokeWidth={8} fill="none" strokeLinecap="round" /> : null}
					</g>
				);
			})}
		</g>
	);
};

/** Calabaza: hojas lobuladas, flor y fruto al pie de la milpa. */
const Squash: React.FC<{t: number; at: number}> = ({t, at}) => {
	const leaf = (R: number) => {
		const pts: string[] = [];
		for (let i = 0; i <= 60; i++) {
			const th = (i / 60) * Math.PI * 2;
			const r = R * (0.8 + 0.2 * Math.cos(th * 5)) * (th > Math.PI * 1.4 && th < Math.PI * 1.6 ? 0.82 : 1);
			pts.push(`${(Math.cos(th) * r).toFixed(1)},${(Math.sin(th) * r * 0.78).toFixed(1)}`);
		}
		return `M${pts.join(' L')} Z`;
	};
	const items = [
		{x: 640, y: PLANT.y - 52, R: 70, d: 0},
		{x: 820, y: PLANT.y - 70, R: 88, d: 0.25},
		{x: 230, y: PLANT.y - 40, R: 58, d: 0.45},
	];
	const fr = prog(t, at + 0.4, at + 1.2, ease.out);
	const fl = prog(t, at + 0.7, at + 1.4, ease.out);
	return (
		<g>
			<path d={`M${PLANT.x + 20},${PLANT.y - 4} C560,${PLANT.y - 30} 760,${PLANT.y + 6} 930,${PLANT.y - 10}`} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - prog(t, at, at + 0.9)} stroke="#4E5B30" strokeWidth={4} fill="none" />
			<g transform={`translate(745,${PLANT.y - 38}) scale(${fr})`}>
				<ellipse cx={0} cy={0} rx={62} ry={44} fill="#B8913E" stroke={C.tinta} strokeWidth={1.6} />
				{[-36, -12, 12, 36].map((x, i) => (
					<path key={i} d={`M${x},-42 Q${x * 1.35},0 ${x},42`} stroke={C.tinta} strokeOpacity={0.45} strokeWidth={1.2} fill="none" />
				))}
				<path d="M0,-44 q4,-14 14,-18" stroke="#4E5B30" strokeWidth={5} fill="none" strokeLinecap="round" />
			</g>
			{items.map((it, i) => {
				const a = prog(t, at + it.d, at + it.d + 0.7, ease.out);
				const sw = Math.sin(t * 1.1 + i * 2) * 2;
				return (
					<g key={i} transform={`translate(${it.x},${it.y}) rotate(${sw}) scale(${a})`}>
						<path d={leaf(it.R)} fill="#6F7F4A" stroke={C.tinta} strokeWidth={1.4} />
						{[0, 1, 2, 3, 4].map((k) => {
							const th = -Math.PI / 2 + (k - 2) * 0.62;
							return <path key={k} d={`M0,${it.R * 0.3} L${Math.cos(th) * it.R * 0.75},${Math.sin(th) * it.R * 0.6}`} stroke={C.tinta} strokeOpacity={0.4} strokeWidth={1} />;
						})}
						<path d={`M0,${it.R * 0.3} L0,${it.R * 0.75}`} stroke="#4E5B30" strokeWidth={4} />
					</g>
				);
			})}
			<g transform={`translate(560,${PLANT.y - 96}) scale(${fl})`}>
				{[0, 1, 2, 3, 4].map((k) => (
					<path key={k} d="M0,0 C-12,-14 -10,-34 0,-40 C10,-34 12,-14 0,0 Z" transform={`rotate(${k * 72 + Math.sin(t) * 3})`} fill="#E0A73A" stroke={C.tinta} strokeWidth={1.1} />
				))}
				<circle r={7} fill="#C27A22" />
			</g>
		</g>
	);
};

const Tag: React.FC<{t: number; at: number; text: string; x: number; y: number; dx: number; dy: number}> = ({t, at, text, x, y, dx, dy}) => {
	const p = prog(t, at, at + 0.6, ease.out);
	const q = prog(t, at + 0.3, at + 0.8, ease.out);
	const ex = x + dx * p;
	const ey = y + dy * p;
	return (
		<>
			<svg width={1080} height={10} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: p > 0 ? 1 : 0}}>
				<circle cx={x} cy={y} r={4} fill={C.terracota} />
				<line x1={x} y1={y} x2={ex} y2={ey} stroke={C.terracota} strokeWidth={1.4} />
			</svg>
			<div
				style={{
					position: 'absolute',
					left: dx > 0 ? ex + 10 : undefined,
					right: dx > 0 ? undefined : 1080 - ex + 10,
					top: ey - 16,
					fontFamily: FONT.mono,
					fontSize: 26,
					letterSpacing: 4,
					color: C.tinta,
					opacity: q,
					whiteSpace: 'nowrap',
				}}
			>
				{text}
			</div>
		</>
	);
};

/** Granos que se desprenden de la mazorca y caen, con la cámara, hasta la olla. */
const FallingKernels: React.FC<{t: number; at: number}> = ({t, at}) => {
	const r = rng(23);
	const ks = Array.from({length: 26}, (_, i) => ({d: i * 0.018 + r() * 0.12, x0: EAR.x - 12 + r() * 40, x1: POT.x - 60 + r() * 120, rot: r() * 360, vr: (r() - 0.5) * 500, c: r() < 0.82 ? 'amarillo' : 'blanco'}));
	return (
		<>
			{ks.map((k, i) => {
				// caen con la cámara: el plano sigue a los granos hasta la boca de la olla
				const s = t - at - k.d;
				if (s < 0 || s > 1.7) return null;
				const u = Math.min(1, s / 1.55);
				const yy = lerp(u, [0, 1], [EAR.y, POT.y - 150], ease.cine) + Math.sin(u * Math.PI) * 140;
				const xx = lerp(u, [0, 1], [k.x0, k.x1], ease.inOut);
				return (
					<div key={i} style={{position: 'absolute', left: xx - 14, top: yy - 18, transform: `rotate(${k.rot + k.vr * s}deg)`, opacity: u >= 1 ? 0 : 1}}>
						<Kernel size={28} color={k.c as 'amarillo' | 'blanco'} id={`fk${i}`} />
					</div>
				);
			})}
		</>
	);
};

/** Olla de barro sobre tres piedras, con agua, cal y vapor. */
const Pot: React.FC<{t: number; cx: number; cy: number; at: number}> = ({t, cx, cy, at}) => {
	const a = prog(t, at - 0.2, at + 0.6, ease.out);
	const steam = prog(t, at + 1.2, at + 2.4);
	const flick = 0.75 + Math.sin(t * 13) * 0.08 + Math.sin(t * 7.3) * 0.08;
	return (
		<g transform={`translate(${cx},${cy}) scale(${0.96 + a * 0.04})`} opacity={a}>
			<defs>
				<radialGradient id="olla-g" cx="38%" cy="30%" r="80%">
					<stop offset="0%" stopColor="#C4684A" />
					<stop offset="55%" stopColor="#A44932" />
					<stop offset="100%" stopColor="#5E2618" />
				</radialGradient>
				<linearGradient id="piedra-g" x1="0" y1="0" x2="0" y2="1">
					<stop offset="0%" stopColor="#7A6F62" />
					<stop offset="100%" stopColor="#3B342D" />
				</linearGradient>
			</defs>
			<ellipse cx={0} cy={250} rx={250} ry={40} fill="rgba(60,40,20,0.22)" />
			<ellipse cx={0} cy={232} rx={170} ry={46} fill={`rgba(240,150,60,${0.35 * flick})`} style={{filter: 'blur(10px)'}} />
			{[-150, 0, 150].map((x, i) => (
				<path key={i} transform={`translate(${x},${215 + (i === 1 ? 14 : 0)})`} d="M-46,10 C-52,-14 -30,-34 -4,-33 C24,-36 50,-18 47,6 C44,28 18,36 -6,35 C-30,36 -42,28 -46,10 Z" fill="url(#piedra-g)" stroke={C.tinta} strokeWidth={1.2} />
			))}
			{/* cuerpo */}
			<path d="M-118,-150 C-150,-120 -250,-40 -240,60 C-230,170 -130,215 0,215 C130,215 230,170 240,60 C250,-40 150,-120 118,-150 Z" fill="url(#olla-g)" stroke={C.tinta} strokeWidth={2} />
			<path d="M-200,40 C-150,70 150,70 200,40" stroke="#E9DFC6" strokeOpacity={0.5} strokeWidth={3} fill="none" />
			<path d="M-190,70 C-140,100 140,100 190,70" stroke="#E9DFC6" strokeOpacity={0.35} strokeWidth={2} fill="none" strokeDasharray="10 8" />
			<path d="M-160,-30 C-170,40 -120,150 -40,190" stroke="#F0C9A0" strokeOpacity={0.3} strokeWidth={14} fill="none" strokeLinecap="round" />
			{/* cuello y boca */}
			<path d="M-118,-150 C-108,-180 -120,-196 -138,-206 L138,-206 C120,-196 108,-180 118,-150 Z" fill="#8E3D29" stroke={C.tinta} strokeWidth={2} />
			<ellipse cx={0} cy={-206} rx={138} ry={26} fill="#6F2F20" stroke={C.tinta} strokeWidth={2} />
			<ellipse cx={0} cy={-202} rx={118} ry={19} fill="#C9BFA4" />
			<ellipse cx={0} cy={-202} rx={118} ry={19} fill="#E9DFC6" opacity={0.5 + Math.sin(t * 6) * 0.08} />
			{Array.from({length: 9}, (_, i) => (
				<circle key={i} cx={-80 + i * 20 + Math.sin(t * 5 + i) * 3} cy={-202 + Math.sin(i * 2.3) * 6} r={6} fill={C.maiz} stroke={C.tinta} strokeWidth={0.8} opacity={prog(t, at + 0.9 + i * 0.05, at + 1.2 + i * 0.05)} />
			))}
			{/* vapor */}
			{[-60, 0, 60].map((x, i) => {
				const ph = (t * 0.6 + i * 0.33) % 1;
				return (
					<path
						key={i}
						d={`M${x},-226 C${x - 26},-262 ${x + 26},-300 ${x},-340 C${x - 22},-372 ${x + 18},-398 ${x},-420`}
						stroke={C.crema}
						strokeWidth={10}
						strokeLinecap="round"
						fill="none"
						opacity={steam * 0.55 * Math.sin(ph * Math.PI)}
						transform={`translate(${Math.sin(t + i) * 8},${-ph * 60})`}
						style={{filter: 'blur(4px)'}}
					/>
				);
			})}
		</g>
	);
};

/** Comal con una tortilla que se infla. */
const Comal: React.FC<{t: number; at: number}> = ({t, at}) => {
	const a = prog(t, at - 0.3, at + 0.5, ease.out);
	const puff = prog(t, at + 0.6, at + 1.8, ease.inOut);
	return (
		<svg width={1080} height={420} style={{position: 'absolute', left: 0, top: 1020 + (1 - a) * 120, opacity: a, overflow: 'visible'}}>
			<ellipse cx={540} cy={230} rx={330} ry={44} fill="rgba(40,25,10,0.35)" style={{filter: 'blur(8px)'}} />
			<ellipse cx={540} cy={200} rx={300} ry={62} fill="#2A2420" stroke={C.tinta} strokeWidth={2} />
			<ellipse cx={540} cy={194} rx={280} ry={54} fill="#3A322B" />
			<g transform={`translate(540,190)`}>
				<path d={`M-190,0 C-170,${-34 - puff * 48} 170,${-34 - puff * 48} 190,0 C150,30 -150,30 -190,0 Z`} fill="#E6D3A0" stroke="#8A6A3A" strokeWidth={1.6} />
				{[
					[-80, -10],
					[30, -18],
					[100, -4],
					[-20, 4],
				].map(([x, y], i) => (
					<ellipse key={i} cx={x} cy={y - puff * 22} rx={16} ry={6} fill="#A87A3C" opacity={0.35 + puff * 0.3} />
				))}
			</g>
			<text x={850} y={130} fontFamily={FONT.mono} fontSize={24} letterSpacing={4} fill={C.tinta}>
				COMAL
			</text>
		</svg>
	);
};
