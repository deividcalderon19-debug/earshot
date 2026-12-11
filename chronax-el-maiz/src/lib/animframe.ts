import {Easing, interpolate} from 'remotion';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** interpolate con extremos fijos */
export const lerp = (f: number, input: readonly number[], output: readonly number[], easing?: (t: number) => number) =>
	interpolate(f, input as number[], output as number[], {...clamp, easing});

export const ease = {
	out: Easing.bezier(0.16, 1, 0.3, 1),
	inOut: Easing.bezier(0.65, 0, 0.35, 1),
	in: Easing.bezier(0.55, 0, 1, 0.45),
	soft: Easing.bezier(0.33, 0, 0.2, 1),
	cine: Easing.bezier(0.45, 0.05, 0.15, 1),
} as const;

/** progreso 0..1 entre dos cuadros */
export const prog = (f: number, a: number, b: number, easing: (t: number) => number = ease.inOut) => lerp(f, [a, b], [0, 1], easing);

/** aparición y desaparición: 0 -> 1 -> 0 */
export const inOut = (f: number, a: number, b: number, c: number, d: number, easing: (t: number) => number = ease.inOut) => {
	if (f <= b) return lerp(f, [a, b], [0, 1], easing);
	return lerp(f, [c, d], [1, 0], easing);
};

export const s2f = (s: number, fps = 30) => Math.round(s * fps);
