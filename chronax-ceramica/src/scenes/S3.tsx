import React from 'react';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {ChapterMark, Etiqueta, Guia, Rotulo} from '../components/Editorial';
import {LineaTiempo, PERIODOS, Y_BARRA, xAno} from '../components/LineaTiempo';
import {cue} from '../lib/cues';
import {ease, lerp} from '../lib/animframe';
import {proyector} from '../lib/proyecta';
import {Plano, useT} from '../lib/scene';
import {C, FONT, SOMBRA} from '../theme';
import {POS3, camaraE3} from '../three/tomas/e3';
import type {V3} from '../three/motor';
import perfiles from '../data/perfiles.json';

type Vas = keyof typeof POS3;
const PERF = perfiles as unknown as Record<Vas, {ext: [number, number][]}>;
/** altura a la que arranca el cuello de cada vasija */
const CUELLO: Record<Vas, number> = {botellon: 1.3, teoti: 1.0, jarra: 1.32};

/** Perfil de la vasija proyectado con la cámara de la toma: cuerpo en crema y cuello en ocre. */
const Perfil: React.FC<{v: Vas; de: number; a: number; grosor?: number}> = ({v, de, a, grosor = 4}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const P = proyector(camaraE3(t));
	const pr = PERF[v].ext;
	const k = lerp(t, [de, de + 0.75], [0, 1], ease.inOut);
	const o = lerp(t, [a - 0.2, a], [1, 0]);
	const lado = (s: number, f: (z: number) => boolean) => pr.filter(([, z]) => f(z)).map(([r, z]) => P([POS3[v] + s * r, z, 0]).map((q) => q.toFixed(1)).join(',')).join('L');
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: o, filter: 'drop-shadow(0 0 7px rgba(0,0,0,.75))'}}>
			{[-1, 1].map((s) => (
				<React.Fragment key={s}>
					<path d={`M${lado(s, (z) => z <= CUELLO[v] + 0.03)}`} fill="none" stroke={C.crema} strokeWidth={grosor} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - Math.min(1, k * 1.6)} />
					<path d={`M${lado(s, (z) => z >= CUELLO[v])}`} fill="none" stroke={C.ocre} strokeWidth={grosor * 1.5} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - Math.max(0, k * 2.6 - 1.6)} />
				</React.Fragment>
			))}
		</svg>
	);
};

/** Cota horizontal: compara anchos de cuerpo y boca. */
const Cota: React.FC<{v: Vas; z: number; r: number; de: number; a: number; color?: string}> = ({v, z, r, de, a, color = C.crema}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const P = proyector(camaraE3(t));
	const k = lerp(t, [de, de + 0.4], [0, 1], ease.out);
	const [xa, y] = P([POS3[v] - r * k, z, 0]);
	const [xb] = P([POS3[v] + r * k, z, 0]);
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: lerp(t, [a - 0.2, a], [1, 0]), filter: 'drop-shadow(0 1px 4px rgba(0,0,0,.9))'}}>
			<path d={`M${xa},${y}H${xb}M${xa},${y - 13}V${y + 13}M${xb},${y - 13}V${y + 13}`} stroke={color} strokeWidth={3} fill="none" />
		</svg>
	);
};

const COL: {v: Vas; n: string; f: string; ano: number; p: number}[] = [
	{v: 'botellon', n: 'Botellón de la\nfase Manantial', f: '1000–800 a. C.', ano: -900, p: 0},
	{v: 'teoti', n: 'Jarra\nteotihuacana', f: '200–900 d. C.', ano: 550, p: 1},
	{v: 'jarra', n: 'Jarra con\nvertedera', f: '900–1521 d. C.', ano: 1210, p: 2},
];

export const S3: React.FC = () => {
	const t = useT();
	const M = cue('s3', 'material');
	const D = cue('s3', 'decoracion');
	const L = cue('s3', 'linea');
	const F = cue('s3', 'final');
	const W = F + 1.0;
	const P = proyector(camaraE3(t));
	const q = (v: Vas, x: number, z: number): [number, number] => P([POS3[v] + x, z, 0] as V3);
	const pasa: [number, number, number] = [L + 0.05, L + 1.72, L + 3.28];
	return (
		<Plano de={-0.2} a={12.65} entra="fundido" d={0.4}>
			<Capa3D id="e3" />
			<Velos />
			<Etiqueta tipo="digital" texto="Reconstrucciones digitales" de={0.1} a={12.3} />
			<ChapterMark n="II" label="Cronología" hold={3.2} />

			<Perfil v="botellon" de={1.35} a={M - 0.02} />
			<Rotulo de={cue('s3', 'forma') - 0.12} a={M} lineas={[{texto: 'Forma', tam: 108}]} style={{top: 352}} />
			<Rotulo de={M} a={D} lineas={[{texto: 'Material', tam: 124}]} style={{top: 352}} />
			<Rotulo de={D} a={L} lineas={[{texto: 'Decoración', tam: 124}]} style={{top: 352}} />

			<LineaTiempo de={L - 0.1} pasos={pasa} todos={W - 0.1} />
			<Perfil v="botellon" de={L + 0.12} a={L + 1.62} />
			<Guia desde={q('botellon', 0.21, 1.72)} hasta={[q('botellon', 0.21, 1.72)[0] + 90, q('botellon', 0.21, 1.86)[1]]} texto={'cuello cilíndrico\nmuy estrecho'} de={L + 0.45} a={L + 1.6} />
			<Perfil v="teoti" de={L + 1.95} a={L + 3.15} />
			<Cota v="teoti" z={0.43} r={0.645} de={L + 2.15} a={L + 3.12} />
			<Cota v="teoti" z={1.8} r={0.69} de={L + 2.35} a={L + 3.12} color={C.ocre} />
			<Guia desde={q('teoti', 0.5, 1.3)} hasta={[q('teoti', 0.5, 1.3)[0] + 80, q('teoti', 0.5, 1.2)[1]]} texto={'cuello tan ancho\ncomo el cuerpo'} de={L + 2.2} a={L + 3.12} />
			<Perfil v="jarra" de={L + 3.35} a={F + 0.55} />
			<Guia desde={q('jarra', -0.8, 1.55)} hasta={[q('jarra', -0.8, 1.55)[0] - 40, q('jarra', 0, 1.95)[1]]} lado="izq" texto="asa" de={L + 3.45} a={F + 0.5} />
			<Guia desde={q('jarra', 0.62, 2.05)} hasta={[q('jarra', 0.62, 2.05)[0] + 50, q('jarra', 0, 1.7)[1]]} texto={'vertedera\nprolongada'} de={L + 3.5} a={F + 0.5} />

			{COL.map((c, i) => {
				const o = lerp(t, [W + i * 0.12, W + 0.4 + i * 0.12], [0, 1], ease.out);
				if (o <= 0) return null;
				const [x, y] = q(c.v, 0, PERF[c.v].ext.at(-1)![1]);
				const [, yb] = q(c.v, 0, 0);
				const xa = xAno(c.ano);
				const ym = 600;
				const cx = Math.min(Math.max(x, 214), 880);
				return (
					<React.Fragment key={c.v}>
						<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 1px 4px rgba(0,0,0,.9))'}}>
							<path d={`M${xa},${Y_BARRA + 8}V${ym}H${x}V${y - 26}`} fill="none" stroke={PERIODOS[c.p].col} strokeWidth={3} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - o} />
							<circle cx={xa} cy={Y_BARRA + 8} r={8} fill={C.crema} opacity={o} />
						</svg>
						<div style={{position: 'absolute', left: cx - 170, width: 340, top: yb + 46, textAlign: 'center', opacity: o, transform: `translateY(${(1 - o) * 18}px)`, textShadow: SOMBRA}}>
							<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 40, lineHeight: 1, color: C.crema, whiteSpace: 'pre-line'}}>{c.n}</div>
							<div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 25, marginTop: 10, color: C.ocreClaro}}>{c.f}</div>
						</div>
					</React.Fragment>
				);
			})}
			{(['botellon', 'teoti', 'jarra'] as Vas[]).map((v, i) => (
				<Perfil key={v} v={v} de={W + 0.15 + i * 0.12} a={12.5} grosor={3} />
			))}
		</Plano>
	);
};
