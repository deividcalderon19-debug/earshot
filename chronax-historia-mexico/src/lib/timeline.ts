import datos from '../data/timeline.json';

export type Palabra = {scene: string; text: string; t0: number; t1: number; hl: boolean};
export type Cue = {scene: string; t0: number; t1: number; lines: {text: string; hl: boolean; t0: number}[][]};
export type Escena = {id: string; acto: number; titulo?: string; f0: number; f1: number};
export const TL = datos as unknown as {fps: number; totalFrames: number; scenes: Escena[]; narration: {id: string; file: string; desde: number; t0: number; t1: number}[]; words: Palabra[]; cues: Cue[]};

export const escena = (id: string): Escena => {
	const s = TL.scenes.find((x) => x.id === id);
	if (!s) throw new Error(`no existe la escena ${id}`);
	return s;
};
const norma = (s: string) => s.toLowerCase().replace(/[^\p{L}\p{N}-]/gu, '');
/** segundo, relativo al inicio de la escena, en que se pronuncia la n-ésima aparición de una palabra */
export const palabra = (esc: string, texto: string, n = 0): number => {
	const w = TL.words.filter((x) => x.scene === esc && norma(x.text) === norma(texto))[n];
	if (!w) throw new Error(`«${texto}» (${n}) no está en ${esc}`);
	return w.t0 - escena(esc).f0 / TL.fps;
};
export const dura = (esc: string) => (escena(esc).f1 - escena(esc).f0) / TL.fps;
