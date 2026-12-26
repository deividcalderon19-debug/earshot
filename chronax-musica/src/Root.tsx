import React from "react";
import { Composition, Still } from "remotion";
import { TL } from "./lib/tiempo";
import { Portada } from "./Portada";
import { Reel } from "./Reel";
import { FPS, H, W } from "./theme";

export const Root: React.FC = () => (
  <>
    <Composition id="Musica" component={Reel} durationInFrames={TL.cuadros} fps={FPS} width={W} height={H} defaultProps={{ audio: true }} />
    <Still id="Portada" component={Portada} width={W} height={H} defaultProps={{ cuadro: 168 }} />
  </>
);
