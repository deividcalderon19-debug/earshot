/** Pseudoaleatorio determinista (mulberry32): mismo resultado en cada render. */
export const rng = (seed: number) => {
	let a = seed >>> 0;
	return () => {
		a = (a + 0x6d2b79f5) >>> 0;
		let t = a;
		t = Math.imul(t ^ (t >>> 15), t | 1);
		t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
		return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
	};
};

/** ruido 1D suave (suma de senos con fases fijas) para respiración de cámara y viento */
export const smoothNoise = (t: number, seed = 0) =>
	(Math.sin(t * 1.0 + seed * 1.7) * 0.5 + Math.sin(t * 2.3 + seed * 3.1) * 0.3 + Math.sin(t * 4.1 + seed * 5.3) * 0.2);
