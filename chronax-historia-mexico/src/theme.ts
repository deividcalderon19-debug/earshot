// Identidad CHRONAX: tierra, verde jade, dorado envejecido, rojo óxido, azul oscuro y sepia
export const C = {
	ocre: '#D6A24A', ocreClaro: '#F0D08A', rojo: '#A8402E', rojoClaro: '#D0674A', jade: '#5FA58A', jadeClaro: '#93CDB2', azul: '#1C3444', azulClaro: '#7FB0C4',
	crema: '#EFE4CB', beige: '#D9C7A0', sepia: '#6B4527', noche: '#0B0705', tinta: '#20140C', obsidiana: '#14110F',
} as const;
export const FONT = {serif: '"Cormorant Garamond", "Times New Roman", serif', sans: '"Inter", "Helvetica Neue", Arial, sans-serif', mono: '"IBM Plex Mono", "Courier New", monospace'} as const;
export const W = 1080;
export const H = 1920;
export const FPS = 30;
// Zonas seguras de Reels, TikTok y Shorts
export const SAFE = {top: 230, bottom: 430, left: 84, right: 150} as const;
export const SOMBRA = '0 2px 4px rgba(0,0,0,0.85), 0 0 22px rgba(0,0,0,0.6)';
/** acento y fondo de cada acto */
export const ACTO = [
	{n: '', acento: C.ocre, fondo: '#120C07'},
	{n: 'I', acento: C.jade, fondo: '#0B1512'},
	{n: 'II', acento: C.rojoClaro, fondo: '#170D09'},
	{n: 'III', acento: '#C9A25A', fondo: '#0E1318'},
	{n: 'IV', acento: '#C08A56', fondo: '#15100B'},
	{n: 'V', acento: C.azulClaro, fondo: '#0A1319'},
	{n: '', acento: C.ocre, fondo: '#120C07'},
] as const;
