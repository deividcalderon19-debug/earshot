import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {cue} from '../lib/cues';
import {ease, lerp, prog} from '../lib/animframe';
import {rng} from '../lib/random';
import {MaizePlant, ridgePath} from '../components/Botanica';
import {CatalogLabel, ChapterMark, MaskTitle} from '../components/Editorial';
import {Cutout, PhotoCard} from '../components/Cards';
import {MexicoMap, MAP_H, MAP_W} from '../components/Mapa';

const PW = 1080;
const HORIZON = 1180;

/** Escena 3 · Primeras sociedades agrícolas: paneo continuo de pastos silvestres a la milpa y a Teotihuacan. */
export const S3Sociedades: React.FC = () => {
	const t = useT();
	const tAgr = cue('s3', 'agricultura');
	const tSed = cue('s3', 'sedentarismo');
	const tUrb = cue('s3', 'urbanizacion');

	// cámara: avance lateral continuo, con dos traslados largos entre estaciones
	const camX = lerp(t, [tSed - 0.9, tSed + 0.5], [0, PW], ease.cine) + lerp(t, [tUrb - 0.8, tUrb + 0.6], [0, PW], ease.cine) + (t - 6.5) * 6;
	const camY = Math.sin(t * 0.45) * 5;
	const layer = (k: number, y = 0): React.CSSProperties => ({position: 'absolute', left: 0, top: 0, transform: `translate(${-camX * k}px, ${camY * k + y}px)`});

	// luz: la tarde avanza con el paneo
	const warm = prog(t, 0, 13, ease.inOut);

	return (
		<AbsoluteFill style={{overflow: 'hidden', background: C.tierraOscura}}>
			{/* cielo */}
			<AbsoluteFill
				style={{
					background: `linear-gradient(to bottom, ${mix('#CDBB93', '#C9A774', warm)} 0%, ${mix('#E9DCBC', '#E8C98A', warm)} 48%, ${mix('#F1E3BE', '#F2D08A', warm)} 61%, #D9C39A 70%)`,
				}}
			/>
			<Img src={staticFile('tex/papel.jpg')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, opacity: 0.35, mixBlendMode: 'multiply'}} />
			{/* sol bajo, fijo, para dar dirección a la luz */}
			<div style={{position: 'absolute', left: 620, top: HORIZON - 360, width: 520, height: 520, borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,236,180,0.75) 0%, rgba(240,200,120,0.25) 40%, rgba(0,0,0,0) 70%)', opacity: 0.6 + warm * 0.4}} />

			{/* cordilleras lejanas */}
			<svg width={4200} height={1920} style={layer(0.25)}>
				<path d={ridgePath(31, 4200, HORIZON - 120, 46, 0.55)} fill="#B9A17A" opacity={0.75} />
				<path d={ridgePath(32, 4200, HORIZON - 40, 34, 0.5)} fill="#9C8560" opacity={0.85} />
			</svg>
			{/* lomas medias con milpas lejanas */}
			<svg width={4200} height={1920} style={layer(0.55)}>
				<path d={ridgePath(33, 4200, HORIZON + 40, 26, 0.45)} fill="#6E6A45" />
				<DistantField t={t} />
				<path d={ridgePath(34, 4200, HORIZON + 140, 20, 0.4)} fill="#4F5233" />
			</svg>

			{/* estación de piezas (mundo, k = 1) */}
			<div style={layer(1)}>
				{/* I · AGRICULTURA */}
				<MaskTitle at={tAgr} until={tSed - 0.5} style={{left: 0, width: PW, top: 360}} lines={[{text: 'AGRICULTURA', size: 118, weight: 700, tracking: 6, color: C.tinta}]} />
				<Cutout src="img/deidad-agricola-coa-met-310473.png" h={840} x={330} y={1330} rot={lerp(t, [0, 4], [-1.5, 0.5])} opacity={prog(t, tAgr - 0.3, tAgr + 0.6)} shadow={0.5} />
				<CatalogLabel
					at={tAgr + 0.7}
					until={tSed}
					dark
					fig="FIG. 02"
					title="Deidad agrícola con coa"
					meta="Huasteca · 900–1521 d.C. · arenisca"
					source="The Met · dominio público (CC0)"
					style={{left: 560, top: 720}}
					width={420}
				/>

				{/* II · SEDENTARISMO */}
				<MaskTitle at={tSed} until={tUrb - 0.5} style={{left: PW, width: PW, top: 360}} lines={[{text: 'SEDENTARISMO', size: 112, weight: 700, tracking: 6, color: C.tinta}]} />
				<Cutout src="img/maqueta-casa-nayarit-met-312581.png" h={720} x={PW + 640} y={1290} rot={lerp(t, [tSed, tSed + 5], [1, -0.5])} opacity={prog(t, tSed - 0.6, tSed + 0.3)} shadow={0.5} />
				<CatalogLabel
					at={tSed + 0.6}
					until={tUrb}
					dark
					fig="FIG. 03"
					title="Maqueta de casa"
					meta="Nayarit · 200 a.C.–300 d.C. · cerámica"
					source="The Met · dominio público (CC0)"
					style={{left: PW + 80, top: 640}}
					width={330}
				/>

				{/* III · URBANIZACIÓN */}
				<MaskTitle at={tUrb} style={{left: PW * 2, width: PW, top: 360}} lines={[{text: 'URBANIZACIÓN', size: 112, weight: 700, tracking: 6, color: C.tinta}]} />
				<PhotoCard
					src="img/teotihuacan-valle-loc.jpg"
					w={600}
					h={572}
					x={PW * 2 + 370}
					y={800}
					rot={-3}
					torn={41}
					opacity={prog(t, tUrb - 0.4, tUrb + 0.3)}
					scale={lerp(t, [tUrb - 0.4, tUrb + 0.6], [0.94, 1], ease.out)}
					zoom={lerp(t, [tUrb, tUrb + 5], [1.04, 1.14])}
					focus={[50, 40]}
				/>
				<PhotoCard
					src="img/teotihuacan-piramide-sol-loc.jpg"
					w={500}
					h={477}
					x={PW * 2 + lerp(t, [tUrb + 0.9, tUrb + 1.7], [900, 730], ease.out)}
					y={1050}
					rot={lerp(t, [tUrb + 0.9, tUrb + 1.7], [8, 3.5], ease.out)}
					torn={43}
					opacity={prog(t, tUrb + 0.9, tUrb + 1.4)}
					zoom={lerp(t, [tUrb + 1, tUrb + 5], [1.02, 1.12])}
					focus={[40, 45]}
				/>
				<Locator t={t} at={tUrb + 2.2} x={PW * 2 + 712} y={496} />
			</div>

			{/* primer plano: pastos silvestres → milpa → llanura */}
			<svg width={5200} height={1920} style={layer(1.3)}>
				<path d={ridgePath(35, 5200, 1450, 14, 0.4)} fill="#2C2418" />
				<Foreground t={t} />
				<path d={ridgePath(36, 5200, 1600, 10, 0.4)} fill="#211A12" />
			</svg>

			<ChapterMark n={3} label="Sociedades agrícolas" dark hold={3.6} />
		</AbsoluteFill>
	);
};

const mix = (a: string, b: string, k: number) => {
	const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
	const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
	return `rgb(${pa.map((v, i) => Math.round(v + (pb[i] - v) * k)).join(',')})`;
};

/** Hileras lejanas de milpa sobre las lomas (a partir de la segunda estación). */
const DistantField: React.FC<{t: number}> = ({t}) => {
	const r = rng(77);
	return (
		<g>
			{Array.from({length: 90}, (_, i) => {
				const x = 700 + i * 30 + r() * 14;
				const y = HORIZON + 62 + Math.sin(i * 0.4) * 6 + r() * 8;
				return (
					<g key={i} transform={`translate(${x},${y})`}>
						<MaizePlant h={40 + r() * 16} seed={400 + i} time={t} wind={0.35} fill="#3E4028" ear={false} leafWidth={0.1} />
					</g>
				);
			})}
		</g>
	);
};

const Foreground: React.FC<{t: number}> = ({t}) => {
	const r = rng(91);
	const grass = Array.from({length: 46}, (_, i) => ({x: i * 40 + r() * 30, h: 70 + r() * 90, n: 5 + Math.floor(r() * 5), ph: r() * 6}));
	const plants = Array.from({length: 26}, (_, i) => ({x: 1700 + i * 62 + r() * 24, h: 260 + r() * 140, s: 600 + i}));
	return (
		<g>
			{grass.map((g, i) => (
				<g key={`g${i}`} transform={`translate(${g.x},${1468 + r() * 20})`}>
					{Array.from({length: g.n}, (_, k) => {
						const a = (k / (g.n - 1) - 0.5) * 0.9;
						const sw = Math.sin(t * 1.3 + g.ph + k) * 6;
						const len = g.h * (0.7 + ((k * 37) % 10) / 30);
						const ex = Math.sin(a) * len + sw;
						const ey = -Math.cos(a) * len;
						return <path key={k} d={`M0,0 Q${ex * 0.3},${ey * 0.6} ${ex},${ey}`} stroke="#2C2418" strokeWidth={3.2} fill="none" strokeLinecap="round" />;
					})}
				</g>
			))}
			{plants.map((p, i) => (
				<g key={`p${i}`} transform={`translate(${p.x},${1478 + (i % 2) * 18})`}>
					<MaizePlant h={p.h} seed={p.s} time={t} wind={0.6} fill="#2C2418" ear={i % 3 === 0} earColor="#7A5A2E" />
				</g>
			))}
		</g>
	);
};

/** Localizador: Cuenca de México, sin trazos inventados. */
const Locator: React.FC<{t: number; at: number; x: number; y: number}> = ({t, at, x, y}) => {
	const p = prog(t, at, at + 0.7, ease.out);
	const W = 236;
	const k = W / MAP_W;
	// Cuenca de México en coordenadas del mapa (misma proyección que tools/mapa.py)
	const cx = 601 * k;
	const cy = 463 * k;
	return (
		<div style={{position: 'absolute', left: x, top: y, width: W + 36, padding: 18, opacity: p, transform: `translateY(${(1 - p) * 16}px)`, background: 'rgba(233,223,198,0.9)', boxShadow: '0 10px 24px rgba(40,25,10,0.3)'}}>
			<div style={{position: 'relative', width: W, height: MAP_H * k}}>
				<MexicoMap draw={1} states={0.5} guerrero={0} river={0} glow={0} sites={0} labelScale={0} />
				<div style={{position: 'absolute', left: cx - 7, top: cy - 7, width: 14, height: 14, borderRadius: 7, background: C.terracota, boxShadow: `0 0 0 ${4 + Math.sin(t * 4) * 2}px rgba(164,73,50,0.25)`}} />
			</div>
			<div style={{fontFamily: FONT.mono, fontSize: 15, letterSpacing: 2.5, color: C.terracota, marginTop: 12}}>CUENCA DE MÉXICO</div>
			<div style={{fontFamily: FONT.serif, fontSize: 25, fontWeight: 600, lineHeight: 1.12, color: C.tinta, marginTop: 4}}>
				Teotihuacan
				<br />
				México-Tenochtitlan
			</div>
			<div style={{fontFamily: FONT.mono, fontSize: 12.5, letterSpacing: 1, lineHeight: 1.4, color: C.tinta, opacity: 0.6, marginTop: 10}}>
				FIG. 04 · TEOTIHUACAN, 1900 Y 1906
				<br />
				LIBRARY OF CONGRESS
			</div>
		</div>
	);
};
