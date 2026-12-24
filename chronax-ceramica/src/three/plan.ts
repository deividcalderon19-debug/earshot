import planJson from '../data/plan.json';
import {TL, sceneSpan} from '../lib/timeline';

/** Ventana de cada toma 3D, en segundos desde el inicio de su escena. Incluye los traslapes de las transiciones. */
export type Toma = {id: string; escena: string; de: number; a: number};
export const PLAN = planJson as Toma[];

export const toma = (id: string): Toma => {
	const x = PLAN.find((p) => p.id === id);
	if (!x) throw new Error(`la toma ${id} no está en el plan`);
	return x;
};
/** cuadro global en que empieza una escena */
export const cuadroEscena = (id: string) => Math.round(sceneSpan(id).from * TL.fps);
