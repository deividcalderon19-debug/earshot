import React from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame} from 'remotion';
import {HISTORIA, PLANOS} from './guion';
import {TL, escena} from './lib/timeline';
import {Acto, Cierre, Creditos, Intro} from './components/Portadillas';
import {Cabecera} from './components/Rotulos';
import {Subtitles} from './components/Subtitles';
import {Precarga, Toma} from './components/Tomas';

export const Documental: React.FC<{sonido?: boolean}> = ({sonido = true}) => {
	const f = useCurrentFrame();
	const s = TL.scenes.find((x) => f >= x.f0 && f < x.f1) ?? TL.scenes[TL.scenes.length - 1];
	const g = f - s.f0;
	const n = s.f1 - s.f0;
	const vivos = PLANOS.filter((q) => f >= q.f0 && f < q.f1);
	const H = HISTORIA[s.id];
	/* los mapas son claros: la cabecera y la cédula necesitan un velo que entra y sale con ellos */
	const velo = Math.max(0, ...vivos.filter((q) => q.tipo === 'mapa').map((q) => Math.min(1, (f - q.f0) / 12, (q.f1 - f) / 12)));
	return (
		<AbsoluteFill style={{background: '#0B0705'}}>
			<Precarga />
			{/^e\d/.test(s.id) || vivos.length ? vivos.map((q) => <Toma key={q.id} q={q} f={f - q.f0} demora={q.id.endsWith('_0') && q.esc !== 'e32' ? 100 : 0} />) : null}
			{H && s.id !== 'e32' ? <Cabecera titulo={s.titulo as string} fecha={H.fecha} acto={s.acto} num={Number(s.id.slice(1))} f={g} n={n} velo={velo} /> : null}
			{s.id === 'intro' ? <Intro f={g} n={n} /> : null}
			{/^c\d$/.test(s.id) ? <Acto acto={Number(s.id[1])} f={g} n={n} /> : null}
			{s.id === 'cierre' ? <Cierre f={g} n={n} /> : null}
			{s.id === 'creditos' ? <Creditos f={g} n={n} /> : null}
			<Subtitles />
			{sonido ? <Audio src={staticFile('audio/mezcla.mp3')} /> : null}
		</AbsoluteFill>
	);
};
export const EP_INI = 120;
export const EP_FIN = 240;
/** Episodio independiente: portada propia, acto completo y salida con la fuente */
export const Portadilla: React.FC<{acto: number}> = ({acto}) => <Acto acto={acto} f={useCurrentFrame()} n={EP_INI} episodio />;
export const Salida: React.FC = () => <Cierre f={useCurrentFrame()} n={EP_FIN} fuente />;
export const tramoActo = (a: number) => { const e = TL.scenes.filter((x) => x.acto === a && /^e/.test(x.id) && x.id !== 'e32'); return [e[0].f0, e[e.length - 1].f1]; };
void escena;
