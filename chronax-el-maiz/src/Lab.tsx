import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {EarMorph} from './components/EarMorph';
import {MexicoMap} from './components/Mapa';
import {C} from './theme';
import {loadFonts} from './fonts';

loadFonts();

export const Lab: React.FC = () => {
	return (
		<AbsoluteFill style={{background: C.obsidiana}}>
			<Img src={staticFile('tex/papel.jpg')} style={{position: 'absolute', width: 1080, height: 1920, objectFit: 'cover'}} />
			<svg width={1080} height={900} style={{position: 'absolute', left: 0, top: 0}}>
				{[0, 0.33, 0.66, 1].map((m, i) => (
					<g key={i} transform={`translate(${150 + i * 260},800)`}>
						<EarMorph m={m} scale={1.3} />
					</g>
				))}
			</svg>
			<div style={{position: 'absolute', left: 40, top: 1000, width: 1000, height: 662}}>
				<MexicoMap draw={1} states={1} guerrero={1} river={1} glow={1} sites={1} />
			</div>
		</AbsoluteFill>
	);
};
