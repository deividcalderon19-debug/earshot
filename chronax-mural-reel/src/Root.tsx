import React from "react";
import { Composition, Still } from "remotion";
import "./fonts";
import { Cover } from "./Cover";
import { Reel } from "./Reel";
import { FPS, H, W } from "./theme";
import { TL } from "./timing";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="MuralReel" component={Reel} durationInFrames={TL.durationInFrames} fps={FPS} width={W} height={H} />
    <Still id="Cover" component={Cover} width={W} height={H} />
  </>
);
