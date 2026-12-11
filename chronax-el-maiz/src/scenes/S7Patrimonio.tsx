import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT} from '../theme';
import {useT} from '../lib/scene';
import {cue} from '../lib/cues';
import {ease, lerp, prog} from '../lib/animframe';
import {ChapterMark, MaskTitle, tornPolygon} from '../components/Editorial';
import {PhotoCard} from '../components/Cards';
import {Cob, GRANOS} from '../components/Mazorca';


/** Escena 7 · Un patrimonio vivo: fotografías de archivo → lámina de catálogo con mazorcas de colores. */
export const S7Patrimonio: React.FC = () => {
	const t = useT();
	const tCat = cue('s7', 'catalogo');
	const tDiv = cue('s7', 'diversidad');
	const tMem = cue('s7', 'memoria');
	const tPat = cue('s7', 'patrimonio');

	const sheet = prog(t, tCat - 0.5, tCat + 0.5, ease.cine);
	const photoPush = lerp(t, [-0.8, tCat], [1, 1.05]);

	return (
		<AbsoluteFill style={{background: C.tierraOscura, overflow: 'hidden'}}>
			<Img src={staticFile('tex/papel-oscuro.jpg')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, opacity: 0.6}} />
			{/* I · fotografías de archivo */}
			<AbsoluteFill style={{transform: `scale(${photoPush}) translateY(${-sheet * 120}px)`, opacity: 1 - prog(t, tCat + 0.2, tCat + 0.6)}}>
				<PhotoCard
					src="img/desgranando-maiz-guadalajara-loc.jpg"
					w={680}
					h={746}
					x={460}
					y={830}
					rot={-2.5}
					torn={71}
					zoom={lerp(t, [-0.8, tCat], [1.04, 1.16])}
					focus={[55, 60]}
				/>
				<PhotoCard
					src="img/mercado-tortillas-guadalupe-loc.jpg"
					w={420}
					h={400}
					x={lerp(t, [1.2, 2.1], [1200, 790], ease.out)}
					y={1060}
					rot={lerp(t, [1.2, 2.1], [10, 4], ease.out)}
					torn={73}
					zoom={1.08}
				/>
				<div style={{position: 'absolute', left: 90, width: 560, top: 1240, fontFamily: FONT.mono, fontSize: 15, letterSpacing: 1.4, lineHeight: 1.5, color: C.crema, opacity: 0.75 * prog(t, 0.8, 1.4)}}>
					FIG. 06 · DESGRANANDO MAÍZ, GUADALAJARA, 1903
					<br />
					MERCADO DE TORTILLAS, GUADALUPE, 1900 · LIBRARY OF CONGRESS
				</div>
			</AbsoluteFill>

			{/* II · lámina de catálogo */}
			<div
				style={{
					position: 'absolute',
					left: -20,
					right: -20,
					top: lerp(sheet, [0, 1], [1980, 0]),
					height: 2000,
					clipPath: tornPolygon(19, 0.9, 30, ['top']),
					backgroundImage: `url(${staticFile('tex/papel.jpg')})`,
					backgroundSize: '1120px 2000px',
					backgroundColor: C.crema,
					boxShadow: '0 -20px 40px rgba(0,0,0,0.4)',
				}}
			/>
			<AbsoluteFill style={{opacity: prog(t, tCat + 0.1, tCat + 0.5)}}>
				<div style={{position: 'absolute', left: 84, right: 84, top: 300, display: 'flex', justifyContent: 'space-between', fontFamily: FONT.mono, fontSize: 18, letterSpacing: 3, color: C.tinta, opacity: 0.7}}>
					<span>LÁMINA VII · COLOR DEL GRANO</span>
					<span>ILUSTRACIÓN</span>
				</div>
				<div style={{position: 'absolute', left: 84, right: 84, top: 334, height: 1.5, background: C.tinta, opacity: 0.4}} />
				<MaskTitle at={tDiv} style={{left: 0, right: 0, top: 368}} lines={[{text: 'DIVERSIDAD', size: 92, weight: 700, tracking: 8, color: C.tinta}]} />
				<MaskTitle at={tMem} style={{left: 0, right: 0, top: 468}} lines={[{text: 'MEMORIA', size: 64, weight: 600, tracking: 10, color: C.terracota}]} />
				<MaskTitle at={tPat} style={{left: 0, right: 0, top: 545}} lines={[{text: 'PATRIMONIO BIOCULTURAL', size: 46, italic: true, weight: 600, tracking: 2, color: C.milpa}]} />
				{GRANOS.map((g, i) => {
					const at = tCat + 0.35 + i * 0.28;
					const p = prog(t, at, at + 0.8, ease.out);
					const x = 152 + i * 194;
					const sway = Math.sin(t * 0.9 + i * 1.3) * 1.2;
					return (
						<div key={g.name} style={{position: 'absolute', left: x - 90, top: 640, width: 180, opacity: Math.min(1, p * 1.5), transform: `translateY(${(1 - p) * 70}px) rotate(${(i - 2) * 1.5 + sway}deg)`, transformOrigin: '50% 100%'}}>
							<Cob g={g} id={`cob${i}`} />
							<div style={{textAlign: 'center', marginTop: 10, fontFamily: FONT.mono, fontSize: 15, letterSpacing: 2, color: C.tinta, opacity: 0.65}}>N.º {String(i + 1).padStart(2, '0')}</div>
							<div style={{textAlign: 'center', marginTop: 2, fontFamily: FONT.serif, fontWeight: 600, fontSize: 30, color: C.tinta}}>{g.name}</div>
						</div>
					);
				})}
			</AbsoluteFill>
			<ChapterMark n={7} label="Un patrimonio vivo" dark={false} hold={3.0} />
		</AbsoluteFill>
	);
};
