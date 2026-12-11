// Escena 4. Teotihuacan: Tetitla, Tepantitla y Atetelco; felinos, personajes rituales y seres sobrenaturales.
import React from "react";
import { AbsoluteFill } from "remotion";
import { ReadingShade } from "../components/Grain";
import { Montage, type Cut } from "../components/Montage";
import { SiteTitle } from "../components/SiteTitle";
import { sceneById, sceneLength, wordAt } from "../timing";

const S = sceneById("s04");
const MET = "met-teotihuacan-mural-2012-517-1";

export const S04Teotihuacan: React.FC = () => {
  const len = sceneLength(S);
  const cuts: Cut[] = [
    { t: 0, keys: [MET], cam: [[0.5, 0.5, 1.25], [0.5, 0.44, 1.08]] },
    { t: wordAt(S, "Tetitla") - 0.1, keys: ["tetitla-jaguars-1"], fit: "card" },
    { t: wordAt(S, "Tepantitla") - 0.1, keys: ["teotihuacan-tepantitla-tlalocan"], fit: "card" },
    { t: wordAt(S, "Atetelco") - 0.1, keys: ["atetelco-jaguars-1"], fit: "card" },
    { t: wordAt(S, "felinos") - 0.15, keys: ["atetelco-jaguars-1"], cam: [[0.33, 0.57, 1.0], [0.33, 0.57, 1.12]], details: ["felino"], detailsAt: wordAt(S, "felinos") + 0.2 },
    { t: wordAt(S, "personajes") - 0.15, keys: ["teotihuacan-tepantitla-tlalocan"], cam: [[0.6, 0.45, 1.05], [0.62, 0.45, 1.15]], details: ["figuras"] },
    { t: wordAt(S, "seres") - 0.15, keys: ["tetitla-jaguars-1"], fit: "card", cam: [[0.55, 0.6, 2.0], [0.45, 0.6, 2.1]] },
  ];
  return (
    <AbsoluteFill>
      <Montage cuts={cuts} end={len} />
      <ReadingShade top={0.62} bottom={0.66} />
      <SiteTitle region="Altiplano central" title="TEOTIHUACÁN" motto="El lenguaje de lo sobrenatural" site="teotihuacan" t0={0.15} t1={len + 1} size={104} mapUntil={wordAt(S, "Tetitla") - 0.1} />
    </AbsoluteFill>
  );
};
