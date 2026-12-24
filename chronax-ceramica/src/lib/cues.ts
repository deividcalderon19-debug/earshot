import cuesJson from '../data/cues.json';

type SceneCues = Record<string, number>;
const all = cuesJson as unknown as Record<string, SceneCues | string>;

export const cue = (scene: string, key: string): number => {
	const s = all[scene];
	if (!s || typeof s === 'string' || s[key] === undefined) throw new Error(`cue ${scene}.${key} no existe`);
	return s[key];
};
