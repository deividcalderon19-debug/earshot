import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {cue} from '../lib/cues';
import {wordAt} from '../lib/timeline';
import {ease, lerp, prog} from '../lib/animframe';
import {MexicoMap, MAP_H} from '../components/Mapa';
import {EarMorph} from '../components/EarMorph';
import {CatalogLabel, ChapterMark, MaskTitle} from '../components/Editorial';

const PW = 1080;

/** Escena 2 · La domesticación: mapa del Balsas → teocintle → transformación gradual (esquema) → comparación. */
export const S2Domesticacion: React.FC = () => {
	const t = useT();
	const tZoom = cue('s2', 'zoom');
	const tRio = cue('s2', 'rio');
	const tSites = cue('s2', 'sitios');
	const tTeo = cue('s2', 'teocintle');
	const tMorph = cue('s2', 'morfo');
	const tMorphEnd = cue('s2', 'morfoFin');
	const tFoto = cue('s2', 'foto');
	const tBalsas = wordAt('s2', 'Balsas');
	const tGuerrero = wordAt('s2', 'Guerrero');

	// cámara horizontal sobre una sola hoja de catálogo (tres paneles)
	const camX = lerp(t, [tTeo - 0.4, tTeo + 0.5], [0, PW], ease.cine) + lerp(t, [tMorph - 0.5, tMorph + 0.4], [0, PW], ease.cine);
	const camY = Math.sin(t * 0.5) * 4;

	// mapa: de México completo al Balsas
	const z = lerp(t, [tZoom, tZoom + 2.3], [1, 2.4], ease.cine) * (1 + t * 0.004);
	const fp = prog(t, tZoom, tZoom + 2.3, ease.cine);
	const F = {x: lerp(fp, [0, 1], [500, 596]), y: lerp(fp, [0, 1], [331, 497])};
	const A = {x: 540, y: lerp(fp, [0, 1], [860, 820])};
	const mapTx = A.x - F.x * z;
	const mapTy = A.y - F.y * z;

	// transformación gradual
	const m = prog(t, tMorph + 0.2, tMorphEnd, ease.inOut);
	const morphX = lerp(t, [tFoto - 0.2, tFoto + 0.6], [540, 250], ease.cine);
	const morphS = lerp(t, [tFoto - 0.2, tFoto + 0.6], [1.6, 1.1], ease.cine);
	const specimens = prog(t, tFoto, tFoto + 0.8, ease.out);

	return (
		<AbsoluteFill style={{background: C.crema, overflow: 'hidden'}}>
			<Img src={staticFile('tex/papel.jpg')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920}} />
			<AbsoluteFill style={{transform: `translate(${-camX}px, ${camY}px)`}}>
				{/* Panel 1: mapa */}
				<div style={{position: 'absolute', left: 0, top: 0, width: PW, height: 1920, overflow: 'hidden'}}>
					<div style={{position: 'absolute', left: 0, top: 0, width: 1000, height: MAP_H, transform: `translate(${mapTx}px, ${mapTy}px) scale(${z})`, transformOrigin: '0 0'}}>
						<MexicoMap
							draw={prog(t, -0.6, 1.4, ease.inOut)}
							states={prog(t, 0.6, 1.6)}
							guerrero={prog(t, tGuerrero - 0.3, tGuerrero + 0.5)}
							river={prog(t, tRio, tBalsas + 0.8, ease.inOut)}
							glow={prog(t, tBalsas - 0.1, tBalsas + 1.0)}
							sites={prog(t, tSites, tSites + 1.4)}
							labelScale={0.95}
						/>
					</div>
					<MapLabel t={t} at={tBalsas} />
					<CatalogLabel
						at={tSites + 0.5}
						until={tTeo}
						dark
						fig="●"
						title="Restos arqueológicos de mazorcas antiguas"
						meta="Valle de Tehuacán (Puebla) y cueva de Guilá Naquitz (Oaxaca)"
						source="Ubicación aproximada · Mapa: Natural Earth"
						style={{left: 90, top: 1140}}
						width={760}
					/>
				</div>

				{/* Panel 2: teocintle */}
				<div style={{position: 'absolute', left: PW, top: 0, width: PW, height: 1920, overflow: 'hidden'}}>
					<MaskTitle at={tTeo} until={tMorph - 0.2} style={{left: 0, right: 0, top: 330}} lines={[{text: 'TEOCINTLE', size: 150, weight: 700, tracking: 10, color: C.tinta}]} />
					<div style={{position: 'absolute', left: 120, right: 120, top: 520, height: 2, background: C.maiz, transform: `scaleX(${prog(t, tTeo + 0.3, tTeo + 1.1, ease.out)})`}} />
					<Specimen src="img/doebley-teocintle.png" x={400} base={1290} h={660} at={tTeo + 0.2} t={t} />
					<CatalogLabel
						at={tTeo + 0.8}
						until={tMorph}
						dark
						fig="FIG. 01"
						title="Mazorca de teocintle"
						meta="Pariente silvestre del maíz"
						source="Foto: John Doebley · CC BY 3.0 (recorte)"
						style={{left: 520, top: 760}}
						width={440}
					/>
				</div>

				{/* Panel 3: domesticación gradual */}
				<div style={{position: 'absolute', left: PW * 2, top: 0, width: PW, height: 1920, overflow: 'hidden'}}>
					<MaskTitle
						at={tMorph}
						style={{left: 0, right: 0, top: 300}}
						lines={[
							{text: 'DOMESTICACIÓN', size: 104, weight: 700, tracking: 6, color: C.tinta},
							{text: 'gradual', size: 76, italic: true, weight: 500, color: C.terracota},
						]}
					/>
					<svg width={1080} height={1500} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
						<g transform={`translate(${morphX}, 1200) scale(${morphS})`}>
							<EarMorph m={m} scale={1} reveal={prog(t, tMorph - 0.1, tMorph + 0.6)} />
						</g>
					</svg>
					<GenerationsRuler t={t} at={tMorph + 0.2} end={tMorphEnd} hide={tFoto - 0.2} />
					<div
						style={{
							position: 'absolute',
							left: morphX - 170,
							width: 340,
							top: 1222,
							textAlign: 'center',
							fontFamily: FONT.mono,
							fontSize: 18,
							letterSpacing: 2,
							color: C.tinta,
							opacity: 0.6 * prog(t, tMorph + 0.4, tMorph + 1),
						}}
					>
						RECONSTRUCCIÓN ESQUEMÁTICA
					</div>
					{/* comparación con ejemplares reales */}
					<div style={{position: 'absolute', left: 470, top: 600, width: 560, height: 640, opacity: specimens}}>
						{[
							{src: 'img/doebley-teocintle.png', h: 300, x: 40, label: 'Teocintle'},
							{src: 'img/doebley-hibrido.png', h: 420, x: 200, label: 'Híbrido'},
							{src: 'img/doebley-maiz.png', h: 560, x: 400, label: 'Maíz'},
						].map((sp, i) => {
							const p = prog(t, tFoto + i * 0.18, tFoto + 0.7 + i * 0.18, ease.out);
							return (
								<div key={i} style={{position: 'absolute', left: sp.x, bottom: 0, transform: `translate(-50%, ${(1 - p) * 40}px)`, opacity: p, textAlign: 'center'}}>
									<Img src={staticFile(sp.src)} style={{height: sp.h, width: 'auto', display: 'block', margin: '0 auto', filter: 'drop-shadow(0 14px 16px rgba(60,40,20,0.35))'}} />
									<div style={{fontFamily: FONT.mono, fontSize: 18, letterSpacing: 2, color: C.tinta, marginTop: 12, textTransform: 'uppercase'}}>{sp.label}</div>
								</div>
							);
						})}
					</div>
					<div style={{position: 'absolute', left: 470, width: 560, top: 1300, textAlign: 'center', fontFamily: FONT.mono, fontSize: 15, letterSpacing: 1.2, color: C.tinta, opacity: 0.55 * specimens}}>
						EJEMPLARES · FOTO: JOHN DOEBLEY · CC BY 3.0 (RECORTE)
					</div>
				</div>
			</AbsoluteFill>
			<ChapterMark n={2} label="La domesticación" dark hold={4.2} />
		</AbsoluteFill>
	);
};

const MapLabel: React.FC<{t: number; at: number}> = ({t, at}) => {
	const p = prog(t, at, at + 0.7, ease.out);
	return (
		<div style={{position: 'absolute', left: 300, top: 560, opacity: p, transform: `translateY(${(1 - p) * 14}px)`}}>
			<div style={{fontFamily: FONT.mono, fontSize: 20, letterSpacing: 4, color: C.milpa}}>CUENCA DEL</div>
			<div style={{fontFamily: FONT.serif, fontWeight: 700, fontSize: 64, lineHeight: 1, color: C.tinta}}>río Balsas</div>
			<div style={{width: 3, height: 120 * p, background: C.milpa, marginLeft: 200, marginTop: 10, opacity: 0.7}} />
		</div>
	);
};

const Specimen: React.FC<{src: string; x: number; base: number; h: number; at: number; t: number}> = ({src, x, base, h, at, t}) => {
	const p = prog(t, at, at + 1.0, ease.out);
	return (
		<div style={{position: 'absolute', left: x, top: base, transform: `translate(-50%, -100%) translateY(${(1 - p) * 60}px) rotate(${(1 - p) * -4}deg)`, opacity: p}}>
			<Img src={staticFile(src)} style={{height: h, width: 'auto', display: 'block', filter: 'drop-shadow(0 20px 22px rgba(60,40,20,0.35))'}} />
		</div>
	);
};

const GenerationsRuler: React.FC<{t: number; at: number; end: number; hide: number}> = ({t, at, end, hide}) => {
	const o = Math.min(prog(t, at, at + 0.6), 1 - prog(t, hide, hide + 0.4));
	const shift = lerp(t, [at, end], [0, -420], ease.inOut);
	return (
		<div style={{position: 'absolute', left: 140, width: 800, top: 1262, height: 60, opacity: o, overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 0, right: 0, top: 30, height: 1.5, background: C.tinta, opacity: 0.6}} />
			{Array.from({length: 40}, (_, i) => (
				<div key={i} style={{position: 'absolute', left: i * 30 + shift, top: i % 5 === 0 ? 16 : 22, width: 1.5, height: i % 5 === 0 ? 28 : 16, background: C.tinta, opacity: 0.55}} />
			))}
			<div style={{position: 'absolute', right: 0, top: 0, fontFamily: FONT.mono, fontSize: 17, letterSpacing: 3, color: C.terracota, background: C.crema, paddingLeft: 10}}>GENERACIONES →</div>
		</div>
	);
};
