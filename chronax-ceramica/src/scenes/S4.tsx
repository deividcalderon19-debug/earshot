import React from 'react';
import {Img, staticFile} from 'remotion';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {ChapterMark, Etiqueta} from '../components/Editorial';
import {cue} from '../lib/cues';
import {ease, lerp} from '../lib/animframe';
import {proyector} from '../lib/proyecta';
import {Plano, useT} from '../lib/scene';
import {C, FONT, SAFE, SOMBRA} from '../theme';
import {SITIOS, camaraE4} from '../three/tomas/e4';
import type {V3} from '../three/motor';

const REG = [
	{k: 'altiplano', n: ['Altiplano', 'Central'], src: '312586', prop: 1057 / 1223, alto: 300, t: 'Vaso trípode', m: 'Teotihuacán, 350–450 d. C.', col: C.ocreClaro},
	{k: 'golfo', n: ['Costa', 'del Golfo'], src: '310533', prop: 1500 / 709, alto: 205, t: 'Cuenco con forma de zopilote', m: 'Isla de Sacrificios, Veracruz, siglos XIII–XV', col: '#F2936F'},
	{k: 'oaxaca', n: ['Oaxaca'], src: '313145', prop: 1445 / 1480, alto: 290, t: 'Jarra con vertedera', m: 'Monte Albán, siglos III–I a. C.', col: C.ocreClaro},
] as const;
const LUGAR: Record<string, V3> = {altiplano: [-1.55, 0.45, 0.35], golfo: [2.15, 0.1, -0.75], oaxaca: [0.55, 0.35, 2.0]};
const NOM: {k: keyof typeof SITIOS; n: string; dx: number; dy: number; de: (A: number, G: number) => number}[] = [
	{k: 'teotihuacan', n: 'Teotihuacán', dx: 20, dy: -14, de: (A) => A + 0.45},
	{k: 'treszapotes', n: 'Tres Zapotes', dx: -84, dy: -54, de: (_, G) => G + 0.45},
	{k: 'quauhtochco', n: 'Quauhtochco', dx: 18, dy: -30, de: (_, G) => G + 0.85},
];

export const S4: React.FC = () => {
	const t = useT();
	const A = cue('s4', 'altiplano');
	const G = cue('s4', 'golfo');
	const O = cue('s4', 'oaxaca');
	const P = proyector(camaraE4(t));
	const ini = [A, G, O];
	const fin = [G + 0.1, O + 0.1, 8.7];
	return (
		<Plano de={-0.2} a={9.0} entra="fundido" d={0.4}>
			<Capa3D id="e4" />
			<Velos />
			<Etiqueta tipo="digital" texto="Mapa en relieve" de={0.1} a={A} />
			<ChapterMark n="III" label="Regiones" hold={A + 0.05} />
			{REG.map((r, i) => {
				const p = lerp(t, [ini[i] + 0.05, ini[i] + 0.6], [0, 1], ease.out);
				if (p <= 0) return null;
				const [x0, y] = P(LUGAR[r.k]);
				const x = Math.min(x0, 900);
				const act = t < fin[i] ? 1 : 0.8;
				return (
					<div key={r.k} style={{position: 'absolute', left: x - 200, top: r.k === 'golfo' ? Math.max(y - 68, 654) : y - 40, width: 400, textAlign: 'center', opacity: p * act, transform: `translateY(${(1 - p) * 16}px)`, fontFamily: FONT.serif, fontWeight: 700, fontSize: 47, lineHeight: 0.96, color: C.crema, textShadow: '0 2px 3px rgba(20,8,2,.9), 0 0 16px rgba(30,12,4,.85), 0 0 30px rgba(30,12,4,.6)'}}>
						{r.n.map((l) => (
							<div key={l}>{l}</div>
						))}
					</div>
				);
			})}
			{NOM.map((s) => {
				const t0 = s.de(A, G);
				const p = lerp(t, [t0, t0 + 0.35], [0, 1], ease.out);
				if (p <= 0) return null;
				const q = SITIOS[s.k];
				const [x, y] = P([q[0], q[1] + 0.55, q[2]]);
				return (
					<div key={s.k} style={{position: 'absolute', left: x + s.dx, top: y + s.dy, opacity: p, fontFamily: FONT.sans, fontWeight: 600, fontSize: 28, color: '#fff6e2', whiteSpace: 'nowrap', textShadow: '0 2px 3px rgba(0,0,0,.95), 0 0 12px rgba(0,0,0,.8)'}}>
						{s.n}
					</div>
				);
			})}
			{REG.map((r, i) => {
				const o = Math.min(lerp(t, [ini[i] + 0.2, ini[i] + 0.55], [0, 1], ease.out), lerp(t, [fin[i] - 0.2, fin[i] + 0.05], [1, 0], ease.inOut));
				if (o <= 0) return null;
				const k = lerp(t, [ini[i] + 0.2, fin[i]], [0, 1]);
				const an = r.alto * r.prop;
				return (
					<div key={r.src} style={{position: 'absolute', right: SAFE.left, top: 206, width: 560, opacity: o, textAlign: 'right'}}>
						<Img src={staticFile(`img/${r.src}.png`)} style={{height: r.alto, width: an, marginLeft: 'auto', display: 'block', marginTop: 300 - r.alto, transform: `translateX(${(1 - o) * 40}px) scale(${1 + k * 0.05})`, transformOrigin: '100% 100%', filter: 'contrast(1.050) drop-shadow(0 16px 18px rgba(0,0,0,.8))'}} />
						<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 35, lineHeight: 1.05, color: C.crema, marginTop: 20, textShadow: SOMBRA}}>{r.t}</div>
						<div style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 23, lineHeight: 1.3, color: C.crema, opacity: 0.92, marginTop: 5, marginLeft: 'auto', width: 540, textShadow: SOMBRA}}>{r.m}</div>
						<div style={{fontFamily: FONT.mono, fontSize: 20, color: C.crema, opacity: 0.85, marginTop: 5, textShadow: SOMBRA}}>Fotografía: The Met, CC0</div>
					</div>
				);
			})}
			<div style={{position: 'absolute', left: SAFE.left, top: 1296, fontFamily: FONT.sans, fontWeight: 600, fontSize: 23, color: C.crema, opacity: 0.95 * lerp(t, [A + 0.4, A + 0.9], [0, 1]), textShadow: SOMBRA}}>Límites aproximados, según los estados actuales</div>
		</Plano>
	);
};
