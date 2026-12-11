import React, {createContext, useContext} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';

/** Cada escena se monta T cuadros antes de su inicio nominal para la transición de entrada. */
const Ctx = createContext<{lead: number; dur: number}>({lead: 0, dur: 0});

export const SceneProvider: React.FC<{lead: number; dur: number; children: React.ReactNode}> = ({lead, dur, children}) => (
	<Ctx.Provider value={{lead, dur}}>{children}</Ctx.Provider>
);

/** Tiempo en segundos relativo al inicio nominal de la escena (negativo durante la entrada). */
export const useT = () => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const {lead} = useContext(Ctx);
	return (f - lead) / fps;
};

/** Duración nominal de la escena en segundos */
export const useSceneDur = () => {
	const {fps} = useVideoConfig();
	return useContext(Ctx).dur / fps;
};
