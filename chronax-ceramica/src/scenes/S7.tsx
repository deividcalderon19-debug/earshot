import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Capa3D} from '../components/Capa3D';
import {Velos} from '../components/Atmosphere';
import {ChapterMark, Etiqueta, Guia, Rotulo} from '../components/Editorial';
import {cue} from '../lib/cues';
import {ease, lerp} from '../lib/animframe';
import {proyector} from '../lib/proyecta';
import {Plano, useT} from '../lib/scene';
import {C, FONT, SOMBRA} from '../theme';
import {PARTES7, camaraE7c} from '../three/tomas/e7';

/** Curva esquemática de luz contra temperatura; sin valores porque no procede de una medición. */
const Curva: React.FC<{de: number; a: number}> = ({de, a}) => {
	const t = useT();
	if (t < de || t >= a) return null;
	const o = Math.min(lerp(t, [de, de + 0.3], [0, 1]), lerp(t, [a - 0.2, a], [1, 0]));
	const k = lerp(t, [de + 0.25, cue('s7', 'luz') + 0.9], [0, 1], ease.soft);
	const f = (x: number) => Math.exp(-(((x - 0.36) / 0.1) ** 2)) * 0.42 + Math.exp(-(((x - 0.68) / 0.13) ** 2)) * 0.95;
	const n = Math.round(80 * k);
	const pts = Array.from({length: n + 1}, (_, i) => `${20 + (i / 80) * 270},${186 - f(i / 80) * 150}`);
	const [cx, cy] = pts[pts.length - 1].split(',').map(Number);
	return (
		<div style={{position: 'absolute', left: 70, top: 800, opacity: o}}>
			<svg width={320} height={250} style={{filter: 'drop-shadow(0 2px 5px rgba(0,0,0,.8))', overflow: 'visible'}}>
				<path d="M20,20V190H300" fill="none" stroke={C.crema} strokeWidth={2.4} opacity={0.85} />
				<path d={`M${pts.join('L')}`} fill="none" stroke={C.azul} strokeWidth={4.500} strokeLinejoin="round" />
				<circle cx={cx} cy={cy} r={8} fill="#fff" />
			</svg>
			<div style={{position: 'absolute', left: 34, top: 4, fontFamily: FONT.sans, fontWeight: 600, fontSize: 25, color: C.crema, textShadow: SOMBRA}}>Luz emitida</div>
			<div style={{position: 'absolute', left: 20, width: 280, textAlign: 'right', top: 200, fontFamily: FONT.sans, fontWeight: 600, fontSize: 25, color: C.crema, textShadow: SOMBRA}}>Temperatura</div>
		</div>
	);
};

export const S7: React.FC = () => {
	const t = useT();
	const X = cue('s7', 'cristal');
	const L = cue('s7', 'lector');
	const P = proyector(camaraE7c(t));
	const tubo = P(PARTES7.tubo);
	const mue = P(PARTES7.muestra);
	const cal = P(PARTES7.calentador);
	return (
		<>
			<Plano de={-0.2} a={X + 0.15} entra="fractura" origen={[540, 800]}>
				<Capa3D id="e7a" />
				<Velos />
				<AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(6,9,11,0.55) 0%, rgba(6,9,11,0.6) 26%, rgba(6,9,11,0) 38%)', opacity: lerp(t, [0.7, 1.2], [0, 1])}} />
				<Rotulo
					de={cue('s7', 'termino') - 0.05}
					a={X}
					style={{top: 352}}
					paso={0.3}
					lineas={[
						{texto: 'Termoluminiscencia', tam: 107},
						{texto: 'la luz que libera el barro al calentarse', tam: 46, cursiva: true, peso: 600, color: C.ocreClaro},
					]}
				/>
				<Etiqueta tipo="digital" texto="Recreación digital" de={0.1} a={X} />
			</Plano>
			<Plano de={X - 0.1} a={L + 0.17} entra="fundido" d={0.24}>
				<Capa3D id="e7b" />
				<Velos />
				<Etiqueta tipo="digital" texto="Esquema sin escala" de={X + 0.05} a={L} />
				<Rotulo de={X + 0.12} a={X + 1.3} lineas={[{texto: 'Última cocción', tam: 104}]} style={{top: 300}} />
				<Rotulo
					de={X + 1.3}
					a={L - 0.02}
					style={{top: 300}}
					lineas={[
						{texto: 'Electrones atrapados', tam: 92},
						{texto: 'en defectos de la estructura cristalina', tam: 46, cursiva: true, peso: 600, color: '#CFE8FF'},
					]}
				/>
				<Rotulo de={X + 1.75} a={L - 0.02} lineas={[{texto: 'Radiación natural: uranio, torio y potasio', tam: 32, peso: 600, fuente: FONT.sans}]} style={{top: 1262}} />
			</Plano>
			<Plano de={L} a={11.1} entra="fundido" d={0.15}>
				<Capa3D id="e7c" />
				<Velos />
				<Etiqueta tipo="digital" texto="Esquema de medición" de={L + 0.05} a={10.9} />
				<Guia desde={tubo} hasta={[tubo[0] + 40, tubo[1] + 120]} texto={'Tubo foto-\nmultiplicador'} sub={'detecta la luz'} de={L + 0.35} a={10.85} tam={28} />
				<Guia desde={mue} hasta={[mue[0] + 70, mue[1] - 110]} texto="Muestra" de={L + 0.6} a={10.85} />
				<Guia desde={cal} hasta={[cal[0] + 10, cal[1] - 118]} texto="Calentador" sub="hasta 500 grados" de={L + 0.85} a={10.85} tam={28} />
				<Curva de={L + 1.0} a={10.85} />
			</Plano>
			<ChapterMark n="VI" label="Fechamiento" hold={X - 0.1} />
		</>
	);
};
