import data from '../data/timeline.json';

export type Word = {scene: string; i: number; text: string; t0: number; t1: number; hl: boolean};
export type CueWord = {text: string; hl: boolean; t0: number};
export type Cue = {scene: string; t0: number; t1: number; lines: CueWord[][]};
export type SceneSpan = {id: string; from: number; to: number};
export type Narr = {id: string; file: string; fileStart: number; speechStart: number; speechEnd: number; fileDur: number};

export const TL = data as unknown as {
	fps: number;
	totalSeconds: number;
	totalFrames: number;
	narration: Narr[];
	scenes: SceneSpan[];
	words: Word[];
	cues: Cue[];
};

export const sceneSpan = (id: string): SceneSpan => {
	const s = TL.scenes.find((x) => x.id === id);
	if (!s) throw new Error(`escena ${id} no existe`);
	return s;
};

/** Momento (s, relativo al inicio de la escena) en que se pronuncia la palabra n-ésima que coincide con `text`. */
export const wordAt = (scene: string, text: string, nth = 0): number => {
	const norm = (s: string) => s.toLowerCase().replace(/[^\p{L}]/gu, '');
	const hits = TL.words.filter((w) => w.scene === scene && norm(w.text) === norm(text));
	const w = hits[nth];
	if (!w) throw new Error(`palabra «${text}» no está en ${scene}`);
	return w.t0 - sceneSpan(scene).from;
};

/** Fin del habla de la escena, relativo a su inicio */
export const speechEnd = (scene: string) => {
	const n = TL.narration.find((x) => x.id === scene);
	if (!n) throw new Error(scene);
	return n.speechEnd - sceneSpan(scene).from;
};
