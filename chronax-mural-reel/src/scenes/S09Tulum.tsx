// Escena 9. Tulum y la costa oriental: continuidad de la pintura mural en el Posclásico.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Chips } from "../components/Chips";
import { ReadingShade } from "../components/Grain";
import { Montage, resolveCuts, type Cut } from "../components/Montage";
import { SiteFallback } from "../components/SiteFallback";
import { SiteTitle } from "../components/SiteTitle";
import { COLOR, SAFE } from "../theme";
import { sceneById, sceneLength, wordAt } from "../timing";

const S = sceneById("s09");

export const S09Tulum: React.FC = () => {
  const len = sceneLength(S);
  const cuts: Cut[] = [
    { t: 0, keys: ["el-castillo-tulum-ruinas-2023"] },
    { t: wordAt(S, "pintura") - 0.15, keys: ["tulum-tancah-25"] },
    { t: wordAt(S, "conceptos") - 0.1, keys: ["templo-de-las-pinturas-tulum-quintana-roo-mexico-20130905-03"], details: ["manos"], detailsAt: wordAt(S, "conceptos") + 0.4 },
    { t: wordAt(S, "cosmovision") - 0.35, keys: ["xelha02"], fit: "card" },
  ];
  const none = resolveCuts(cuts, len).length === 0;
  return (
    <AbsoluteFill>
      {none ? (
        <SiteFallback
          site="tulum"
          end={len}
          factsY={760}
          facts={[
            { t0: wordAt(S, "Tulum") + 0.1, label: "Templo de los Frescos", text: "Posclásico tardío, 1250–1550 d.C." },
            { t0: wordAt(S, "conceptos") - 0.2, label: "Estilo", text: "Costa oriental de Quintana Roo" },
          ]}
        />
      ) : (
        <Montage cuts={cuts} end={len} />
      )}
      <ReadingShade top={0.62} bottom={0.66} />
      <SiteTitle region="Costa oriental · Quintana Roo" title="TULUM" motto="La continuidad de una tradición" site="tulum" t0={0.15} t1={len + 1} mapUntil={none ? 0 : 3.6} />
      <Chips
        x={SAFE.left}
        y={1040}
        t1={len + 0.5}
        items={[
          { label: "AGRICULTURA", t0: wordAt(S, "agricultura"), color: COLOR.malaquita },
          { label: "FERTILIDAD", t0: wordAt(S, "fertilidad"), color: COLOR.ocre },
          { label: "COSMOVISIÓN", t0: wordAt(S, "cosmovision"), color: COLOR.azulMaya },
        ]}
      />
    </AbsoluteFill>
  );
};
