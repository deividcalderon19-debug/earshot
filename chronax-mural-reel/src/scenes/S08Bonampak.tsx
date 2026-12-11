// Escena 8. Bonampak: recorrido por los tres cuartos de la Estructura 1.
import React from "react";
import { AbsoluteFill } from "remotion";
import { ReadingShade } from "../components/Grain";
import { Montage, resolveCuts, type Cut } from "../components/Montage";
import { SiteFallback } from "../components/SiteFallback";
import { RoomPlan } from "../components/RoomPlan";
import { SiteTitle } from "../components/SiteTitle";
import { SAFE } from "../theme";
import { sceneById, sceneLength, wordAt } from "../timing";

const S = sceneById("s08");
const R1REP = "room-1-replica-of-bonampak-murals-maya-national-museum-of-antropology-";
const R2 = "murales-bonampak-idrg2";
const R3 = "bonampak-murals-july-2009-01";

export const S08Bonampak: React.FC = () => {
  const len = sceneLength(S);
  const tCer = wordAt(S, "ceremonias");
  const tBat = wordAt(S, "batallas");
  const tRit = wordAt(S, "rituales");
  const tOrg = wordAt(S, "organizacion");
  const cuts: Cut[] = [
    { t: 0, keys: [R1REP], cam: [[0.45, 0.2, 1.15], [0.4, 0.32, 1.2]], details: ["elite"], detailsAt: wordAt(S, "cortesana") - 0.2 },
    { t: tCer - 0.2, keys: [R1REP], cam: [[0.3, 0.66, 1.25], [0.45, 0.66, 1.3]], details: ["musicos"], detailsAt: tCer + 0.1 },
    { t: tBat - 0.2, keys: [R2] },
    { t: tRit - 0.1, keys: [R3] },
    { t: tOrg - 0.3, keys: [R1REP], cam: [[0.5, 0.3, 1.0], [0.5, 0.55, 1.0]] },
  ];
  const none = resolveCuts(cuts, len).length === 0;
  // la planta marca el cuarto de cada plano; no hay fotografía identificada del Cuarto 3
  const marks = [1.2, tBat + 0.15];
  return (
    <AbsoluteFill>
      {none ? (
        <SiteFallback
          site="bonampak"
          end={len}
          factsY={820}
          facts={[
            { t0: wordAt(S, "cortesana") - 0.3, label: "Cuarto 1", text: "Dedicación registrada en 791 d.C." },
            { t0: tBat - 0.2, label: "Cuarto 2", text: "La batalla" },
            { t0: tRit - 0.1, label: "Cuarto 3", text: "Celebración de la victoria" },
          ]}
        />
      ) : (
        <Montage cuts={cuts} end={len} />
      )}
      <ReadingShade top={0.62} bottom={0.66} />
      <SiteTitle region="Selva Lacandona · mayas del Clásico" title="BONAMPAK" motto="La historia pintada" site="bonampak" t0={0.15} t1={len + 1} mapUntil={none ? 0 : 1.6} />
      <RoomPlan x={SAFE.right - 300} y={SAFE.top + 296} width={300} t0={1.7} t1={tRit - 0.1} marks={marks} />
    </AbsoluteFill>
  );
};
