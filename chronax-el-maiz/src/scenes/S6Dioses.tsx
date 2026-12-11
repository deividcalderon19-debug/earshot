import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {cue} from '../lib/cues';
import {ease, lerp, prog} from '../lib/animframe';
import {rng} from '../lib/random';
import {MaizePlant} from '../components/Botanica';
import {ChapterMark, MaskTitle} from '../components/Editorial';
import {Cob, GRANOS} from '../components/Mazorca';

const CARD_W = 292;
const CARD_TOP = 560;
const IMG_H = 390;

/** Escena 6 · Los dioses del maíz: tríptico de fichas y ciclo de crecimiento. */
export const S6Dioses: React.FC = () => {
	const t = useT();
	const tCen = cue('s6', 'centeotl');
	const tChi = cue('s6', 'chicomecoatl');
	const tXil = cue('s6', 'xilonen');
	const tCiclo = cue('s6', 'ciclo');
	const push = lerp(t, [-0.7, 9.5], [1.03, 1.0]);

	return (
		<AbsoluteFill style={{background: C.tierra, overflow: 'hidden'}}>
			<Img src={staticFile('tex/papel-oscuro.jpg')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, opacity: 0.5, mixBlendMode: 'multiply'}} />
			<AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 45% at 50% 42%, rgba(217,171,69,0.18) 0%, rgba(0,0,0,0) 70%)'}} />
			<AbsoluteFill style={{transform: `scale(${push})`}}>
				<MaskTitle
					at={0.2}
					style={{left: 0, right: 0, top: 360}}
					lines={[
						{text: 'LOS DIOSES DEL MAÍZ', size: 76, weight: 700, tracking: 6, color: C.crema},
						{text: 'deidades mexicas', size: 40, italic: true, weight: 500, color: C.maizClaro},
					]}
					gap={6}
				/>
				<DeityCard t={t} at={tCen - 0.35} x={200} rot={-2.2} name="Centéotl" id="asociado con el maíz maduro" source="Ilustración · mazorca madura">
					<MatureEar />
				</DeityCard>
				<DeityCard t={t} at={tChi - 0.35} x={540} rot={0.8} name="Chicomecóatl" id="vinculada con el sustento" source="Escultura mexica, 1325–1521 · The Met (CC0)">
					<Img src={staticFile('img/chicomecoatl-met-307644.png')} style={{height: IMG_H - 30, width: 'auto', filter: 'drop-shadow(0 12px 14px rgba(0,0,0,0.45))'}} />
				</DeityCard>
				<DeityCard t={t} at={tXil - 0.35} x={880} rot={2} name="Xilonen" id="diosa del maíz tierno" source="Ilustración · elote">
					<YoungEar t={t} />
				</DeityCard>
				<GrowthCycle t={t} at={tCiclo} />
			</AbsoluteFill>
			<ChapterMark n={6} label="Los dioses del maíz" hold={3.0} />
		</AbsoluteFill>
	);
};

const DeityCard: React.FC<{t: number; at: number; x: number; rot: number; name: string; id: string; source: string; children: React.ReactNode}> = ({t, at, x, rot, name, id, source, children}) => {
	const p = prog(t, at, at + 0.8, ease.out);
	const settle = lerp(t, [at, at + 1.2], [rot * 3, rot], ease.out);
	return (
		<div
			style={{
				position: 'absolute',
				left: x - CARD_W / 2,
				top: CARD_TOP,
				width: CARD_W,
				opacity: Math.min(1, p * 1.4),
				transform: `translateY(${(1 - p) * 90}px) rotate(${settle}deg)`,
				boxShadow: '0 22px 40px rgba(0,0,0,0.45), 0 3px 8px rgba(0,0,0,0.3)',
				backgroundImage: `url(${staticFile('tex/papel.jpg')})`,
				backgroundSize: '1080px 1920px',
				backgroundColor: C.crema,
				padding: '16px 16px 20px',
			}}
		>
			<div style={{height: IMG_H, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', background: 'linear-gradient(to bottom, rgba(89,65,46,0.10), rgba(89,65,46,0.22))', overflow: 'hidden'}}>{children}</div>
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 42, lineHeight: 1, color: C.tinta, marginTop: 16, textAlign: 'center'}}>{name}</div>
			<div style={{fontFamily: FONT.sans, fontSize: 20, lineHeight: 1.25, color: C.tinta, opacity: 0.85, marginTop: 8, textAlign: 'center', minHeight: 50}}>{id}</div>
			<div style={{height: 1.5, background: C.maiz, width: 60 * p, margin: '10px auto 8px'}} />
			<div style={{fontFamily: FONT.mono, fontSize: 12.5, letterSpacing: 1, lineHeight: 1.35, color: C.tinta, opacity: 0.6, textAlign: 'center', textTransform: 'uppercase'}}>{source}</div>
		</div>
	);
};

/** Mazorca madura con hojas secas abiertas (ilustración). */
const MatureEar: React.FC = () => (
	<div style={{position: 'relative', width: 250, height: 375}}>
		<svg viewBox="0 0 200 300" width={250} height={375} style={{position: 'absolute', left: 0, top: 0}}>
			<path d="M100,262 C66,250 30,214 22,150 C46,186 74,214 98,232 Z" fill="#D8BC86" stroke={C.tinta} strokeWidth={1.2} />
			<path d="M100,262 C134,250 170,212 178,148 C154,184 126,214 102,232 Z" fill="#CDB07A" stroke={C.tinta} strokeWidth={1.2} />
			<path d="M100,270 C74,268 44,282 30,300 L172,300 C158,282 126,268 100,270 Z" fill="#B8955A" stroke={C.tinta} strokeWidth={1.2} />
		</svg>
		<div style={{position: 'absolute', left: 125 - 56, top: 14, transform: 'scale(0.62)', transformOrigin: '0 0'}}>
			<Cob g={GRANOS[1]} id="centeotl" />
		</div>
	</div>
);

/** Elote con hojas verdes y cabellos (ilustración). */
const YoungEar: React.FC<{t: number}> = ({t}) => {
	const r = rng(61);
	const silk = Array.from({length: 14}, () => [r() * 30 - 15, 40 + r() * 50, r() * 6]);
	return (
		<svg viewBox="0 0 200 300" width={250} height={375}>
			{silk.map(([dx, l, ph], i) => (
				<path key={i} d={`M100,70 C${100 + dx},${70 - l * 0.5} ${100 + dx * 2 + Math.sin(t * 1.2 + ph) * 5},${70 - l * 0.8} ${100 + dx * 2.6 + Math.sin(t + ph) * 8},${70 - l}`} stroke={i % 3 ? '#C9A36A' : '#A8744A'} strokeWidth={1.4} fill="none" />
			))}
			<path d="M100,72 C126,80 140,150 132,230 C128,262 112,282 100,286 C88,282 72,262 68,230 C60,150 74,80 100,72 Z" fill="#EDE0A6" stroke={C.tinta} strokeWidth={1.2} />
			{Array.from({length: 11}, (_, i) => (
				<path key={i} d={`M80,${100 + i * 16} Q100,${96 + i * 16} 120,${100 + i * 16}`} stroke="#C9B26A" strokeWidth={1.2} fill="none" />
			))}
			<path d="M100,290 C60,280 40,220 50,150 C56,118 66,96 80,84 C72,140 78,210 100,290 Z" fill="#7E9150" stroke={C.tinta} strokeWidth={1.3} />
			<path d="M100,290 C140,280 162,220 152,150 C146,116 136,94 122,82 C128,140 124,212 100,290 Z" fill="#6C8044" stroke={C.tinta} strokeWidth={1.3} />
			<path d="M100,290 C78,250 70,190 86,128 C90,170 94,230 100,290 Z" fill="#8FA35E" stroke={C.tinta} strokeWidth={1.1} />
			<path d="M96,288 L96,300 M104,288 L104,300" stroke="#55663A" strokeWidth={7} />
		</svg>
	);
};

/** Ciclo de crecimiento: de la semilla a la planta con mazorca. */
const GrowthCycle: React.FC<{t: number; at: number}> = ({t, at}) => {
	const stages = [0.05, 0.22, 0.45, 0.72, 1];
	const p = prog(t, at - 0.3, at + 0.4, ease.out);
	return (
		<div style={{position: 'absolute', left: 90, right: 90, top: 1180, height: 190, opacity: p}}>
			<div style={{position: 'absolute', left: 0, top: 0, fontFamily: FONT.mono, fontSize: 16, letterSpacing: 3, color: C.maizClaro}}>CICLO AGRÍCOLA</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 182, height: 1.5, background: C.crema, opacity: 0.45}} />
			<svg width={900} height={190} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
				{stages.map((g, i) => {
					const a = prog(t, at + i * 0.38, at + i * 0.38 + 0.6, ease.out);
					const x = 110 + i * 175;
					return (
						<g key={i} transform={`translate(${x},182)`} opacity={a}>
							{i > 0 ? <path d={`M${-175 + 30},-20 L-30,-20`} stroke={C.maiz} strokeWidth={1.2} strokeDasharray="4 5" opacity={0.6} /> : null}
							{g < 0.1 ? <ellipse cx={0} cy={-8} rx={7} ry={9} fill={C.maiz} /> : <MaizePlant h={150} seed={30 + i} time={t} wind={0.5} grow={g * a} fill="#E9DFC6" ear={g > 0.7} earColor={C.maiz} leafWidth={0.08} />}
						</g>
					);
				})}
			</svg>
		</div>
	);
};
