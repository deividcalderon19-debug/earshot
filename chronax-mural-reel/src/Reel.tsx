// Montaje general: escenas encadenadas con transiciones de pigmento, subtítulos, grano y mezcla de audio.
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { Grain } from "./components/Grain";
import { SceneShell } from "./components/SceneShell";
import { Subtitles } from "./components/Subtitles";
import { S01Color } from "./scenes/S01Color";
import { S02Lenguaje } from "./scenes/S02Lenguaje";
import { S03Tecnica } from "./scenes/S03Tecnica";
import { S04Teotihuacan } from "./scenes/S04Teotihuacan";
import { S05Cacaxtla } from "./scenes/S05Cacaxtla";
import { S06MonteAlban } from "./scenes/S06MonteAlban";
import { S07Tajin } from "./scenes/S07Tajin";
import { S08Bonampak } from "./scenes/S08Bonampak";
import { S09Tulum } from "./scenes/S09Tulum";
import { S10Cierre } from "./scenes/S10Cierre";
import { Outro } from "./scenes/Outro";
import { COLOR, HALF } from "./theme";
import { TL } from "./timing";

type SceneDef = { C: React.FC; growth: string; rim: string | null; invert?: boolean };

const SCENES: Record<string, SceneDef> = {
  s01: { C: S01Color, growth: "tex/growth_a.png", rim: null },
  s02: { C: S02Lenguaje, growth: "tex/growth_c.png", rim: COLOR.hematita },
  s03: { C: S03Tecnica, growth: "tex/growth_a.png", rim: COLOR.ocre },
  s04: { C: S04Teotihuacan, growth: "tex/growth_d.png", rim: COLOR.hematita },
  s05: { C: S05Cacaxtla, growth: "tex/growth_b.png", rim: COLOR.azulMaya },
  s06: { C: S06MonteAlban, growth: "tex/growth_c.png", rim: COLOR.terracota, invert: true },
  s07: { C: S07Tajin, growth: "tex/growth_a.png", rim: COLOR.malaquita },
  s08: { C: S08Bonampak, growth: "tex/growth_d.png", rim: COLOR.azulMaya },
  s09: { C: S09Tulum, growth: "tex/growth_b.png", rim: COLOR.malaquita },
  s10: { C: S10Cierre, growth: "tex/growth_c.png", rim: COLOR.ocre },
  outro: { C: Outro, growth: "tex/growth_a.png", rim: COLOR.hematita, invert: true },
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{ background: COLOR.carbon }}>
    {TL.scenes.map((s, i) => {
      const def = SCENES[s.id];
      const lead = i === 0 ? 0 : HALF;
      const tail = i === TL.scenes.length - 1 ? 0 : HALF;
      return (
        <Sequence key={s.id} from={s.from - lead} durationInFrames={s.durationInFrames + lead + tail} name={s.id}>
          <SceneShell lead={lead} growth={def.growth} rim={def.rim} invert={def.invert}>
            <def.C />
          </SceneShell>
        </Sequence>
      );
    })}
    <Subtitles />
    <Grain />
    <Audio src={staticFile("audio/mezcla.wav")} />
  </AbsoluteFill>
);
