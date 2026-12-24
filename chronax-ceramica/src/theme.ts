// Identidad visual CHRONAX · Cerámica prehispánica
export const C = {
	ocre: '#D9AB45',
	ocreClaro: '#F0D08A',
	terracota: '#A44932',
	arcilla: '#C98A5A',
	crema: '#E9DFC6',
	obsidiana: '#14110F',
	tierra: '#2A1A10',
	tinta: '#0D0A08',
	azul: '#8CC8F2',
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
