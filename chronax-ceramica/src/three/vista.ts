/** Página auxiliar para ver o renderizar tomas sin Remotion (tools/vista.mjs y tools/tomas.mjs). */
import {Motor} from './motor';
import {TOMAS} from './tomas';

let motor: Motor;
let act: {id: string; e: Awaited<ReturnType<(typeof TOMAS)[string]>>} | null = null;
const cv = document.createElement('canvas');
document.body.append(cv);

const trae = async (id: string) => {
	if (act?.id !== id) act = {id, e: await TOMAS[id]({url: (r) => `/${r}`, motor})};
	return act.e;
};
const W = window as unknown as Record<string, unknown>;
W.prepara = (w: number, h: number, escala?: number) => {
	motor = new Motor(cv, w, h, escala);
};
W.pinta = async (id: string, t: number, n: number, q = 0.95) => {
	const e = await trae(id);
	motor.pinta(e, t, n);
	return cv.toDataURL('image/jpeg', q).split(',')[1];
};
W.hoja = async (id: string, ts: number[], n: number, cols: number) => {
	const e = await trae(id);
	const o = document.createElement('canvas');
	const c = Math.min(cols, ts.length);
	o.width = c * motor.w;
	o.height = Math.ceil(ts.length / c) * motor.h;
	const g = o.getContext('2d')!;
	const T0 = performance.now();
	ts.forEach((t, i) => {
		motor.pinta(e, t, n);
		g.drawImage(cv, (i % c) * motor.w, Math.floor(i / c) * motor.h);
		g.fillStyle = '#fff';
		g.font = '16px monospace';
		g.fillText(t.toFixed(2), (i % c) * motor.w + 6, Math.floor(i / c) * motor.h + 18);
	});
	console.warn(`${((performance.now() - T0) / ts.length).toFixed(0)} ms/cuadro; ${motor.r.info.render.triangles} tri`);
	return o.toDataURL('image/jpeg', 0.92).split(',')[1];
};
W.trae = trae;
W.motor = () => motor;
W.mide = async (id: string, t: number, n: number) => {
	const e = await trae(id);
	motor.pinta(e, t, 1);
	const px = new Uint8Array(4);
	const g = motor.r.getContext();
	g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px);
	const a = performance.now();
	motor.pinta(e, t, n);
	g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px);
	return Math.round(performance.now() - a);
};
