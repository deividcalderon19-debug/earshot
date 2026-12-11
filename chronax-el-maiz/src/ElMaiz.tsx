import React from 'react';
import {AbsoluteFill, Sequence, useVideoConfig} from 'remotion';
import {C} from './theme';
import {loadFonts} from './fonts';
import {TL, sceneSpan} from './lib/timeline';
import {SceneProvider} from './lib/scene';
import {Grain, Vignette} from './components/Atmosphere';
import {Subtitles, SubtitleBed} from './components/Subtitles';
import {Enter, EnterKind} from './components/Transition';
import {S1Origen} from './scenes/S1Origen';
import {S2Domesticacion} from './scenes/S2Domesticacion';
import {S3Sociedades} from './scenes/S3Sociedades';
import {S4Milpa} from './scenes/S4Milpa';
import {S5Mito} from './scenes/S5Mito';
import {S6Dioses} from './scenes/S6Dioses';
import {S7Patrimonio} from './scenes/S7Patrimonio';
import {S8Cierre} from './scenes/S8Cierre';
import {Soundtrack} from './Soundtrack';

loadFonts();

const SCENES: Array<{id: string; C: React.FC; enter: EnterKind; lead: number; origin?: [number, number]}> = [
	{id: 's1', C: S1Origen, enter: 'fundido', lead: 0},
	{id: 's2', C: S2Domesticacion, enter: 'hoja', lead: 0.8},
	{id: 's3', C: S3Sociedades, enter: 'rasgado', lead: 0.8},
	{id: 's4', C: S4Milpa, enter: 'hoja', lead: 0.8},
	{id: 's5', C: S5Mito, enter: 'iris', lead: 0.9, origin: [50, 52]},
	{id: 's6', C: S6Dioses, enter: 'cortina', lead: 0.7},
	{id: 's7', C: S7Patrimonio, enter: 'rasgado', lead: 0.8},
	{id: 's8', C: S8Cierre, enter: 'fundido', lead: 1.0},
];

export const ElMaiz: React.FC = () => {
	const {fps} = useVideoConfig();
	return (
		<AbsoluteFill style={{background: C.obsidiana}}>
			{SCENES.map((s, i) => {
				const span = TL.scenes[i];
				const lead = Math.round(s.lead * fps);
				const from = Math.round(span.from * fps) - lead;
				const dur = Math.round((span.to - span.from) * fps) + lead + (i < SCENES.length - 1 ? Math.round(SCENES[i + 1].lead * fps) + 2 : 0);
				return (
					<Sequence key={s.id} from={from} durationInFrames={dur} name={s.id}>
						<SceneProvider lead={lead} dur={Math.round((span.to - span.from) * fps)}>
							<Enter kind={s.enter} dur={s.lead} seed={i * 7 + 3} origin={s.origin}>
								<s.C />
							</Enter>
						</SceneProvider>
					</Sequence>
				);
			})}
			<SubtitleBed />
			<Vignette />
			<Grain opacity={0.13} />
			<Subtitles hideFrom={sceneSpan('s8').from + 6.4} />
			<Soundtrack />
		</AbsoluteFill>
	);
};
