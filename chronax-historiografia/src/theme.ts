// Identidad visual CHRONAX · Historiografía mexicana: sepia, beige, negro, ocre y rojo oscuro
export const C = {
	ocre: '#D6A24A',
	ocreClaro: '#F0D08A',
	rojo: '#8A1D16',
	rojoClaro: '#C4472F',
	crema: '#EFE4CB',
	beige: '#D9C7A0',
	sepia: '#6B4527',
	noche: '#0B0705',
	tinta: '#20140C',
	obsidiana: '#14110F',
} as const;

export const FONT = {
	serif: '"Cormorant Garamond", "Times New Roman", serif',
	sans: '"Inter", "Helvetica Neue", Arial, sans-serif',
	mono: '"IBM Plex Mono", "Courier New", monospace',
} as const;

export const W = 1080;
export const H = 1920;
export const FPS = 30;

// Zonas seguras (Reels, TikTok y Shorts): ningún texto invade estas franjas
export const SAFE = {top: 230, bottom: 430, left: 84, right: 150} as const;
export const SOMBRA = '0 2px 4px rgba(0,0,0,0.85), 0 0 22px rgba(0,0,0,0.6)';
