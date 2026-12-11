// Escena 5. Cacaxtla: Mural de la Batalla en paneo horizontal, Hombre Ave y Hombre Jaguar; afinidades con otras tradiciones.
import React from "react";
import { AbsoluteFill } from "remotion";
import { ReadingShade } from "../components/Grain";
import { Montage, resolveCuts, type Cut } from "../components/Montage";
import { SiteFallback } from "../components/SiteFallback";
import { SiteTitle } from "../components/SiteTitle";
import { Overline } from "../components/Text";
import { COLOR, SAFE } from "../theme";
import { ramp } from "../components/anim";
import { sceneById, sceneLength, useSceneTime, wordAt } from "../timing";

const S = sceneById("s05");

export const S05Cacaxtla: React.FC = () => {
  const t = useSceneTime();
  const len = sceneLength(S);
  const tAf = wordAt(S, "afinidades");
  const cuts: Cut[] = [
    { t: 0, keys: ["mural-de-la-batalla-en-cacaxtla-tlaxcala"] },
    { t: wordAt(S, "aves") - 0.15, keys: ["vestidosdesacerdotes-hombre-ave"], fit: "card", details: ["ave", "serpiente"], detailsAt: wordAt(S, "aves") + 0.15 },
    { t: wordAt(S, "jaguares") - 0.05, keys: ["mural-hombre-jaguar-cacaxtla"], details: ["jaguar"], detailsAt: wordAt(S, "jaguares") + 0.35 },
  ];
  const none = resolveCuts(cuts, len).length === 0;
  return (
    <AbsoluteFill>
      {none ? (
        <SiteFallback
          site="cacaxtla"
          end={len}
          links={[["cacaxtla", "tajin"], ["cacaxtla", "bonampak"]]}
          linksAt={tAf}
          facts={[
            { t0: wordAt(S, "enfrentamientos"), label: "Edificio B", text: "Mural de la Batalla" },
            { t0: wordAt(S, "aves") - 0.2, label: "Edificio A", text: "Personajes con atributos de ave y de jaguar" },
            { t0: tAf, label: "Afinidades", text: "Xochicalco, El Tajín y el área maya" },
          ]}
        />
      ) : (
        <Montage cuts={cuts} end={len} />
      )}
      <ReadingShade top={0.62} bottom={0.66} />
      <SiteTitle region="Valle de Puebla-Tlaxcala" title="CACAXTLA" motto="Guerra y simbolismo" site="cacaxtla" t0={0.15} t1={len + 1} links={[["cacaxtla", "tajin"], ["cacaxtla", "bonampak"]]} linksAt={tAf} mapUntil={none ? 0 : len + 1} />
      {none ? null : (
      <div style={{ position: "absolute", right: 1080 - SAFE.right - 18, top: SAFE.top + 296 + 196, display: "flex", justifyContent: "flex-end" }}>
        <div style={{ background: "rgba(20,17,15,0.62)", padding: "8px 12px 6px", borderRadius: 4, opacity: ramp(t, tAf + 0.3, 0.4) }}>
          <Overline t0={tAf + 0.3} size={17} color={COLOR.ocreClaro}>
            Afinidades: Golfo · área maya
          </Overline>
        </div>
      </div>
      )}
    </AbsoluteFill>
  );
};
