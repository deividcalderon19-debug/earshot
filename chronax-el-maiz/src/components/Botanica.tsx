import React from 'react';
import {C} from '../theme';
import {rng} from '../lib/random';

export type KernelColor = 'amarillo' | 'blanco' | 'rojo' | 'azul' | 'morado';

const KPAL: Record<KernelColor, [string, string, string]> = {
	amarillo: ['#F8E1A0', C.maiz, '#9C6E24'],
	blanco: ['#FBF5E6', '#E7DCC0', '#A99A78'],
	rojo: ['#E3876A', C.terracota, '#5E2418'],
	azul: ['#7E86A8', '#3B3F63', '#1C1D2E'],
	morado: ['#A0708E', '#5E2F4E', '#2B1424'],
};

/** Grano de maíz ilustrado (vista frontal, corona ancha y punta con pedicelo), iluminado desde arriba. Caja 200×260. */
export const Kernel: React.FC<{size?: number; color?: KernelColor; glow?: number; id?: string}> = ({size = 200, color = 'amarillo', glow = 0, id = 'k'}) => {
	const [hi, mid, lo] = KPAL[color];
	return (
		<svg width={size} height={(size * 260) / 200} viewBox="0 0 200 260" style={{overflow: 'visible'}}>
			<defs>
				<radialGradient id={`${id}-g`} cx="40%" cy="18%" r="88%">
					<stop offset="0%" stopColor={hi} />
					<stop offset="48%" stopColor={mid} />
					<stop offset="100%" stopColor={lo} />
				</radialGradient>
				<radialGradient id={`${id}-germ`} cx="50%" cy="38%" r="62%">
					<stop offset="0%" stopColor="#FFF4D2" stopOpacity={0.62} />
					<stop offset="100%" stopColor="#FFF4D2" stopOpacity={0.04} />
				</radialGradient>
				<filter id={`${id}-glow`} x="-60%" y="-60%" width="220%" height="220%">
					<feGaussianBlur stdDeviation="16" />
				</filter>
			</defs>
			{glow > 0 ? <ellipse cx="100" cy="120" rx="120" ry="140" fill={hi} opacity={glow * 0.32} filter={`url(#${id}-glow)`} /> : null}
			<path
				d="M42,22 C72,8 128,8 158,22 C184,33 192,62 188,96 C182,150 150,205 122,242 C112,254 88,254 78,242 C50,205 18,150 12,96 C8,62 16,33 42,22 Z"
				fill={`url(#${id}-g)`}
			/>
			<path d="M50,36 C80,24 120,24 150,36" stroke={lo} strokeOpacity={0.3} strokeWidth={3} fill="none" strokeLinecap="round" />
			<path
				d="M100,74 C127,76 137,112 131,150 C125,188 112,212 100,220 C88,212 75,188 69,150 C63,112 73,76 100,74 Z"
				fill={`url(#${id}-germ)`}
				stroke={lo}
				strokeOpacity={0.22}
				strokeWidth={2}
			/>
			<path d="M86,238 C92,250 108,250 114,238 L110,256 C105,262 95,262 90,256 Z" fill={C.tierra} opacity={0.9} />
			<ellipse cx="66" cy="54" rx="20" ry="9" fill="#FFFFFF" opacity={0.34} transform="rotate(-18 66 54)" />
		</svg>
	);
};

type P = {x: number; y: number};
const cubic = (a: P, b: P, c: P, d: P, u: number): P => {
	const v = 1 - u;
	return {
		x: v * v * v * a.x + 3 * v * v * u * b.x + 3 * v * u * u * c.x + u * u * u * d.x,
		y: v * v * v * a.y + 3 * v * v * u * b.y + 3 * v * u * u * c.y + u * u * u * d.y,
	};
};

/** Cinta de hoja a lo largo de una curva cúbica: ancha cerca de la base, termina en punta. */
export const ribbon = (a: P, b: P, c: P, d: P, wmax: number, n = 18) => {
	const L: string[] = [];
	const R: string[] = [];
	for (let k = 0; k <= n; k++) {
		const u = k / n;
		const p0 = cubic(a, b, c, d, Math.max(0, u - 0.01));
		const p1 = cubic(a, b, c, d, Math.min(1, u + 0.01));
		const tl = Math.hypot(p1.x - p0.x, p1.y - p0.y) || 1;
		const nx = -(p1.y - p0.y) / tl;
		const ny = (p1.x - p0.x) / tl;
		const w = wmax * (0.45 + 0.55 * Math.sin(Math.PI * Math.min(1, u * 1.6))) * Math.pow(1 - u, 0.55);
		const q = cubic(a, b, c, d, u);
		L.push(`${(q.x + nx * w).toFixed(1)},${(q.y + ny * w).toFixed(1)}`);
		R.push(`${(q.x - nx * w).toFixed(1)},${(q.y - ny * w).toFixed(1)}`);
	}
	return `M${L.join(' L')} L${R.reverse().join(' L')} Z`;
};

export type PlantStyle = 'silueta' | 'tinta';

/** Planta de maíz paramétrica con hojas que se mecen. Origen en la base del tallo (0,0); crece hacia y negativo. */
export const MaizePlant: React.FC<{
	h: number;
	seed: number;
	time: number;
	wind?: number;
	grow?: number;
	style?: PlantStyle;
	fill?: string;
	ink?: string;
	ear?: boolean;
	earColor?: string;
	leafWidth?: number;
}> = ({h, seed, time, wind = 1, grow = 1, style = 'silueta', fill = C.obsidiana, ink = C.tinta, ear = true, earColor = C.maiz, leafWidth = 0.05}) => {
	const r = rng(seed);
	const nodes = 8;
	const lean = (r() - 0.5) * 0.08;
	const phase0 = r() * 6;
	const sway = (k: number, ph: number) => (Math.sin(time * 1.15 + ph + phase0) * 0.8 + Math.sin(time * 2.6 + ph * 1.7) * 0.2) * wind * k;
	const g = Math.max(0, Math.min(1, grow));
	const H = h * (g < 0.25 ? g * 1.6 : 0.2 + 0.8 * g);
	const top = {x: H * lean + sway(H * 0.025, 0), y: -H};
	const stalk = `M0,0 Q${top.x * 0.35},${-H * 0.55} ${top.x},${top.y}`;
	const leafRand = Array.from({length: nodes}, () => [r(), r(), r(), r()]);
	const leaves: React.ReactNode[] = [];
	for (let i = 0; i < nodes; i++) {
		const appear = Math.max(0, Math.min(1, g * nodes * 1.15 - i * 0.95));
		if (appear <= 0) continue;
		const [a, b, c, d] = leafRand[i];
		const fy = (i + 0.8) / (nodes + 0.6);
		const by = -H * fy;
		const bx = top.x * fy * fy;
		const dir = (i + (seed % 2)) % 2 === 0 ? 1 : -1;
		const len = h * (0.34 + a * 0.16) * (1 - fy * 0.35) * (0.3 + 0.7 * appear);
		const sw = sway(len * 0.1, i * 0.8 + d * 3);
		const P0 = {x: bx, y: by};
		const P1 = {x: bx + dir * len * 0.2, y: by - len * (0.42 + b * 0.22)};
		const P2 = {x: bx + dir * len * 0.62 + sw * 0.5, y: by - len * (0.36 + c * 0.16)};
		const P3 = {x: bx + dir * len * (0.84 + a * 0.08) + sw, y: by + len * (0.02 + c * 0.3)};
		const p = ribbon(P0, P1, P2, P3, len * leafWidth);
		leaves.push(
			<path key={i} d={p} fill={fill} fillOpacity={style === 'tinta' ? 0.86 : 1} stroke={style === 'tinta' ? ink : 'none'} strokeWidth={style === 'tinta' ? 1.6 : 0} strokeLinejoin="round" />,
		);
		if (style === 'tinta') {
			const mid = `M${P0.x},${P0.y} C${P1.x},${P1.y} ${P2.x},${P2.y} ${P3.x},${P3.y}`;
			leaves.push(<path key={`v${i}`} d={mid} stroke={ink} strokeOpacity={0.35} strokeWidth={1} fill="none" />);
		}
	}
	const tassel: React.ReactNode[] = [];
	if (g > 0.85) {
		const ta = (g - 0.85) / 0.15;
		for (let k = 0; k < 7; k++) {
			const ang = -Math.PI / 2 + (k - 3) * 0.24;
			const L = h * 0.1 * ta * (k === 3 ? 1.3 : 1);
			const ex = top.x + Math.cos(ang) * L + sway(5, k);
			const ey = top.y + Math.sin(ang) * L;
			tassel.push(
				<path key={k} d={`M${top.x},${top.y} Q${(top.x + ex) / 2},${ey - 6} ${ex},${ey + L * 0.3}`} stroke={style === 'silueta' ? fill : ink} strokeWidth={Math.max(1.6, h * 0.004)} fill="none" strokeLinecap="round" />,
			);
		}
	}
	let earNode: React.ReactNode = null;
	if (ear && g > 0.7) {
		const ea = (g - 0.7) / 0.3;
		const fy = 0.44;
		const ex = top.x * fy * fy + 2;
		const ey = -H * fy;
		const L = h * 0.15 * ea;
		const tilt = (seed % 2 ? -1 : 1) * (16 + sway(5, 2));
		earNode = (
			<g transform={`translate(${ex},${ey}) rotate(${tilt})`}>
				<path
					d={`M0,0 C${L * 0.26},${-L * 0.2} ${L * 0.24},${-L * 0.85} 0,${-L} C${-L * 0.22},${-L * 0.85} ${-L * 0.24},${-L * 0.2} 0,0 Z`}
					fill={style === 'silueta' ? fill : '#B7AE76'}
					stroke={style === 'tinta' ? ink : 'none'}
					strokeWidth={1.6}
				/>
				{style === 'tinta' ? (
					<path d={`M-${L * 0.1},${-L * 0.22} C-${L * 0.13},${-L * 0.5} -${L * 0.07},${-L * 0.8} 0,${-L * 0.9}`} stroke={earColor} strokeWidth={L * 0.11} fill="none" opacity={0.6} strokeLinecap="round" />
				) : null}
				<path
					d={`M0,${-L} q-6,-${L * 0.25} -2,-${L * 0.35} M0,${-L} q6,-${L * 0.2} 8,-${L * 0.3} M0,${-L} q1,-${L * 0.3} 2,-${L * 0.4}`}
					stroke={style === 'silueta' ? fill : '#8A4E2C'}
					strokeWidth={1.5}
					fill="none"
				/>
			</g>
		);
	}
	return (
		<g>
			<path d={stalk} stroke={style === 'silueta' ? fill : ink} strokeWidth={Math.max(2.5, h * 0.014)} fill="none" strokeLinecap="round" />
			{style === 'tinta' ? <path d={stalk} stroke={C.milpa} strokeWidth={Math.max(1.2, h * 0.008)} fill="none" strokeLinecap="round" opacity={0.75} /> : null}
			{leaves}
			{earNode}
			{tassel}
		</g>
	);
};

/** Cresta montañosa determinista (para capas de parallax). */
export const ridgePath = (seed: number, width: number, baseY: number, amp: number, rough = 0.5, height = 2400) => {
	const r = rng(seed);
	const n = 64;
	const o = Array.from({length: 6}, () => [r() * 10, 0.5 + r() * 2.5]);
	const pts: string[] = [];
	for (let i = 0; i <= n; i++) {
		const u = i / n;
		let y = 0;
		o.forEach(([ph, fr], k) => {
			y += Math.sin(u * Math.PI * fr * (k + 1) + ph) * Math.pow(rough, k);
		});
		pts.push(`${(u * width).toFixed(1)},${(baseY - y * amp).toFixed(1)}`);
	}
	return `M0,${height} L${pts.join(' L')} L${width},${height} Z`;
};
