import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { TL, rampa } from "./lib/tiempo";
import { FPS } from "./theme";
import { Etiquetas } from "./ui/Etiquetas";
import { Mundo } from "./ui/Mundo";
import { Subtitulos } from "./ui/Subtitulos";
import { Antiguos, Cierre, Frase, Titulo } from "./ui/Textos";

export const Reel: React.FC<{ audio?: boolean }> = ({ audio = true }) => {
  const t = useCurrentFrame() / FPS;
  return (
    <AbsoluteFill style={{ backgroundColor: "#07090a" }}>
      <Mundo /><Etiquetas /><Subtitulos /><Titulo /><Frase /><Antiguos /><Cierre />
      <AbsoluteFill style={{ background: "#07090a", opacity: rampa(t, TL.duracion - 0.45, TL.duracion - 0.05) }} />
      {audio && <Audio src={staticFile("audio/mezcla.flac")} />}
    </AbsoluteFill>
  );
};
