// Contenedor de escena: reloj local y entrada por pigmento sobre la escena anterior.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { COLOR, EASE, FPS, HALF, TRANS } from "../theme";
import { SceneClock } from "../timing";
import { PigmentReveal } from "./Pigment";

export const SceneShell: React.FC<{
  lead: number; // cuadros entre el inicio de la Sequence y el corte nominal
  growth?: string;
  rim?: string | null;
  invert?: boolean;
  background?: string;
  children: React.ReactNode;
}> = ({ lead, growth = "tex/growth_a.png", rim = COLOR.hematita, invert = false, background = COLOR.carbon, children }) => {
  const frame = useCurrentFrame();
  const t = (frame - lead) / FPS;
  const progress = lead === 0 ? 1 : interpolate(frame, [0, TRANS], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: EASE.inOut });
  return (
    <SceneClock.Provider value={t}>
      <PigmentReveal progress={progress} growth={growth} rim={rim} invert={invert}>
        <AbsoluteFill style={{ background }}>{children}</AbsoluteFill>
      </PigmentReveal>
    </SceneClock.Provider>
  );
};

export { HALF };
