// Escena 7. El Tajín: arquitectura, restos de pintura y color; trazo progresivo de grecas y espirales.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { IMAGES } from "../data/images";
import { Chips } from "../components/Chips";
import { FretDraw } from "../components/Fret";
import { ReadingShade } from "../components/Grain";
import { Montage, resolveCuts, type Cut } from "../components/Montage";
import { SiteFallback } from "../components/SiteFallback";
import { SiteTitle } from "../components/SiteTitle";
import { SourceTag } from "../components/SourceTag";
import { ramp } from "../components/anim";
import { COLOR, EASE, SAFE } from "../theme";
import { sceneById, sceneLength, useSceneTime, wordAt } from "../timing";

const S = sceneById("s07");
const FRETS = "fretsbldgatchico";

export const S07Tajin: React.FC = () => {
  const t = useSceneTime();
  const len = sceneLength(S);
  const tEd = wordAt(S, "edificios");
  const tLineas = wordAt(S, "lineas");
  const fretLines = IMAGES[`${FRETS}-lineas`];
  const cuts: Cut[] = [
    { t: 0, keys: ["el-tajn-pirmide-de-los-nichos", FRETS] },
    { t: tEd - 0.2, keys: [FRETS] },
    { t: wordAt(S, "azules") - 0.3, keys: ["muralfragmentsbldg10tajin"] },
    { t: tLineas - 0.4, keys: [FRETS], dim: 0.4, cam: [[0.62, 0.2, 1.45], [0.52, 0.2, 1.55]] },
  ];
  const drawT0 = tLineas - 0.1;
  const none = resolveCuts(cuts, len).length === 0;
  const lineP = ramp(t, drawT0, 1.8, EASE.inOut);
  return (
    <AbsoluteFill>
      {none ? (
        <SiteFallback site="tajin" end={len} factsY={760} factsUntil={drawT0} facts={[{ t0: tEd - 0.2, label: "Tajín Chico", text: "Conserva restos de pintura mural" }]} />
      ) : (
        <Montage cuts={cuts} end={len} tagUntil={fretLines ? 999 : drawT0 + 0.4} />
      )}
      <ReadingShade top={0.62} bottom={0.66} />
      <SiteTitle region="Costa del Golfo · Veracruz" title="EL TAJÍN" motto="Color y geometría" site="tajin" t0={0.15} t1={len + 1} mapUntil={none ? 0 : tEd - 0.3} />
      <Chips
        x={SAFE.left}
        y={1040}
        t1={tLineas - 0.2}
        items={[
          { label: "ROJO", t0: wordAt(S, "rojos"), color: COLOR.hematita },
          { label: "AZUL", t0: wordAt(S, "azules"), color: COLOR.azulMaya },
          { label: "VERDE", t0: wordAt(S, "verdes"), color: COLOR.malaquita },
          { label: "AMARILLO", t0: wordAt(S, "amarillos"), color: COLOR.ocre },
        ]}
      />
      {fretLines ? (
        <AbsoluteFill style={{ clipPath: `inset(0 ${(1 - lineP) * 100}% 0 0)` }}>
          <Img src={staticFile(fretLines.src)} style={{ width: 1080, height: 1920, objectFit: "cover" }} />
        </AbsoluteFill>
      ) : (
        <>
          <FretDraw x={SAFE.left + 18} y={720} width={820} t0={drawT0} t1={len + 1} dur={2.2} />
          <SourceTag kind="esquema" title="Greca escalonada y espiral: esquema gráfico" credit="Ilustración de Chronax · no reproduce un diseño concreto" t0={drawT0 + 0.5} t1={len + 0.3} />
        </>
      )}
    </AbsoluteFill>
  );
};
