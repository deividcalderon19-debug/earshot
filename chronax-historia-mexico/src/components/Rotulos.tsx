import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ease, lerp} from '../lib/animframe';
import {type Mapa, type Rotulo, proyecta} from '../lib/mapa';
import {ACTO, C, FONT, SAFE} from '../theme';
import type {Ced} from '../guion';

const S = '0 1px 2px rgba(0,0,0,0.95), 0 0 12px rgba(0,0,0,0.75), 0 0 26px rgba(0,0,0,0.5)';

/** Cédula de sala: qué se ve, de cuándo es y si se trata de una reconstrucción. */
export const Cedula: React.FC<{c: Ced; f: number; n: number; acto: number; demora?: number}> = ({c, f, n, acto, demora = 0}) => {
	const e = lerp(f, [demora + 8, demora + 26], [0, 1], ease.out);
	const s = lerp(f, [n - 16, n - 6], [1, 0], ease.inOut);
	if (e <= 0) return null;
	const pos: React.CSSProperties = c.arriba ? {top: SAFE.top + 74} : {bottom: SAFE.bottom + 172};
	return (
		<div style={{position: 'absolute', left: SAFE.left - 10, maxWidth: 800, ...pos, opacity: Math.min(e, s), display: 'flex', gap: 18}}>
			<div style={{position: 'absolute', left: -150, right: -170, top: -90, bottom: -90, background: 'radial-gradient(50% 50% at 46% 50%, rgba(6,5,4,0.66), rgba(6,5,4,0.44) 45%, transparent)'}} />
			<div style={{position: 'relative', width: 4, background: ACTO[acto].acento, transform: `scaleY(${e})`, transformOrigin: 'top', borderRadius: 2}} />
			<div style={{position: 'relative', transform: `translateX(${(1 - e) * -16}px)`}}>
				<div style={{fontFamily: FONT.sans, fontWeight: 600, fontSize: 35, lineHeight: 1.2, color: C.crema, textShadow: S}}>{c.t}</div>
				{c.s ? <div style={{fontFamily: FONT.sans, fontWeight: 500, fontSize: 29, lineHeight: 1.28, marginTop: 5, color: C.beige, textShadow: S}}>{c.s}</div> : null}
				{c.hip ? <div style={{display: 'inline-block', marginTop: 11, padding: '6px 13px 7px', fontFamily: FONT.sans, fontWeight: 600, fontSize: 25, letterSpacing: '0.02em', color: '#FFF1DC', background: 'rgba(140,50,32,0.88)', borderRadius: 3}}>{c.hip === true ? 'Reconstrucción hipotética' : c.hip}</div> : null}
			</div>
		</div>
	);
};

/** Cabecera de escena: el título entra grande y se retira a la esquina con la fecha. */
export const Cabecera: React.FC<{titulo: string; fecha: string; acto: number; num: number; f: number; n: number}> = ({titulo, fecha, acto, num, f, n}) => {
	const e = lerp(f, [6, 26], [0, 1], ease.out);
	const k = lerp(f, [84, 108], [0, 1], ease.inOut);
	const s = lerp(f, [n - 14, n - 2], [1, 0]);
	const g = 1 - k;
	return (
		<div style={{position: 'absolute', left: SAFE.left - 10, right: SAFE.left - 10, top: SAFE.top, opacity: Math.min(e, s)}}>
			<div style={{position: 'absolute', left: -SAFE.left, right: -SAFE.left, top: -SAFE.top, height: 430 + 210 * g, background: "linear-gradient(rgba(6,5,4,0.8), rgba(6,5,4,0.6) 58%, transparent)", opacity: 0.92 + 0.08 * g}} />
			<div style={{position: 'relative', display: 'flex', alignItems: 'baseline', gap: 16, fontFamily: FONT.sans, fontWeight: 600, fontSize: titulo.length > 40 ? 26 : 28, color: ACTO[acto].acento, textShadow: S, whiteSpace: 'nowrap'}}>
				<span style={{fontVariantNumeric: 'tabular-nums'}}>{num}</span>
				<span style={{color: C.beige, opacity: k, position: 'absolute', left: 50}}>{titulo}</span>
				<span style={{color: ACTO[acto].acento, opacity: g, position: 'absolute', left: 50}}>{fecha}</span>
				<span style={{marginLeft: 'auto', opacity: k, color: C.ocreClaro}}>{fecha}</span>
			</div>
			<div style={{position: 'relative', height: 2, marginTop: 12, background: `linear-gradient(90deg, ${ACTO[acto].acento}, rgba(255,255,255,0.12))`, transform: `scaleX(${e})`, transformOrigin: 'left', opacity: 0.8}} />
			{g > 0 ? <div style={{position: 'absolute', top: 62, fontFamily: FONT.serif, fontWeight: 600, fontSize: titulo.length > 34 ? 74 : 84, lineHeight: 1.02, color: '#FBF3DF', textShadow: '0 2px 4px rgba(0,0,0,0.9), 0 0 34px rgba(0,0,0,0.7)', opacity: g, transform: `translateY(${(1 - e) * 26 - k * 30}px)`, textWrap: 'balance' as never}}>{titulo}</div> : null}
		</div>
	);
};

const Uno: React.FC<{r: Rotulo; m: Mapa; t: number}> = ({r, m, t}) => {
	const a = Math.min(lerp(t, [r.en, r.en + 0.45], [0, 1], ease.out), r.hasta === undefined ? 1 : lerp(t, [r.hasta, r.hasta + 0.5], [1, 0]));
	if (a <= 0) return null;
	const p = proyecta(m, r.ll[0], r.ll[1], t);
	const borde = Math.min(1, Math.max(0, Math.min(p.x - 10, 1070 - p.x) / 60)) * Math.min(1, Math.max(0, (1330 - p.y) / 60)) * Math.min(1, Math.max(0, (p.y - 330) / 40));
	const o = a * p.vis * borde;
	if (o <= 0.01) return null;
	const k = r.k ?? 'ciudad';
	const base: React.CSSProperties = {position: 'absolute', whiteSpace: 'nowrap', textShadow: S, opacity: o};
	if (k === 'ciudad') {
		const izq = p.x > 700 || (r.dx ?? 0) < 0;
		return (
			<>
				<div style={{position: 'absolute', left: p.x - 8, top: p.y - 8, width: 16, height: 16, borderRadius: 8, background: '#FFF6E2', boxShadow: `0 0 0 3px rgba(20,14,8,0.85), 0 0 16px ${r.c ?? C.ocre}`, opacity: o, transform: `scale(${0.4 + 0.6 * a})`}} />
				<div style={{position: 'absolute', left: p.x - 8, top: p.y - 8, width: 16, height: 16, borderRadius: 8, border: `2px solid ${r.c ?? C.ocreClaro}`, opacity: o * Math.max(0, 1 - (t - r.en) / 1.2), transform: `scale(${1 + Math.max(0, t - r.en) * 3})`}} />
				<div style={{...base, top: p.y - 19 + (r.dy ?? 0), ...(izq ? {right: 1080 - p.x + 18 - Math.min(0, (r.dx ?? 0) + 10)} : {left: p.x + 18 + Math.max(0, r.dx ?? 0)}), fontFamily: FONT.sans, fontWeight: 600, fontSize: 29, color: r.c ?? '#FFF9EC'}}>{r.txt}</div>
			</>
		);
	}
	const est: Record<string, React.CSSProperties> = {
		region: {fontFamily: FONT.serif, fontWeight: 700, fontSize: 44, letterSpacing: `${0.02 + 0.03 * a}em`, color: r.c ?? '#FFF3D6'},
		mar: {fontFamily: FONT.serif, fontWeight: 500, fontStyle: 'italic', fontSize: 34, color: '#B9D6DF', textShadow: '0 0 10px rgba(5,20,30,0.9)'},
		nota: {fontFamily: FONT.sans, fontWeight: 600, fontSize: 26, color: r.c ?? C.beige},
		fecha: {fontFamily: FONT.serif, fontWeight: 700, fontSize: 84, color: r.c ?? C.ocreClaro},
	};
	return <div style={{...base, left: p.x + (r.dx ?? 0), top: p.y + (r.dy ?? 0), transform: 'translate(-50%,-50%)', ...est[k]}}>{r.txt}</div>;
};
export const RotulosMapa: React.FC<{m: Mapa; t: number; f: number; n: number}> = ({m, t, f, n}) => (
	<AbsoluteFill style={{opacity: lerp(f, [n - 14, n - 4], [1, 0])}}>{(m.rot ?? []).map((r, i) => <Uno key={i} r={r} m={m} t={t} />)}</AbsoluteFill>
);
