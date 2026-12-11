// Identidad visual CHRONAX · El maíz
export const C = {
	maiz: '#D9AB45',
	milpa: '#52613A',
	terracota: '#A44932',
	crema: '#E9DFC6',
	tierra: '#59412E',
	obsidiana: '#191919',
	// derivados para sombras y luces (mismas familias cromáticas)
	tinta: '#2A2119',
	maizClaro: '#F0D58C',
	cremaOscuro: '#CDBF9D',
	milpaOscuro: '#2F3A22',
	tierraOscura: '#2E2118',
} as const;

export const FONT = {
	serif: '"Cormorant Garamond", "Times New Roman", serif',
	sans: '"Inter", "Helvetica Neue", Arial, sans-serif',
	mono: '"IBM Plex Mono", "Courier New", monospace',
} as const;

export const W = 1080;
export const H = 1920;
export const FPS = 30;

// Zonas seguras (Instagram Reels y TikTok): se evita texto en estas franjas
export const SAFE = {
	top: 230,
	bottom: 430,
	left: 80,
	right: 150,
} as const;
