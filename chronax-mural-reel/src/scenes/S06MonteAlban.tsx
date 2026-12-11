// Escena 6. Monte Albán: el mundo funerario zapoteco; entrada a la tumba y pinturas de las tumbas 104 y 105.
import React from "react";
import { AbsoluteFill } from "remotion";
import { ReadingShade } from "../components/Grain";
import { Montage, resolveCuts, type Cut } from "../components/Montage";
import { SiteFallback } from "../components/SiteFallback";
import { SiteTitle } from "../components/SiteTitle";
import { Stucco } from "../components/Stucco";
import { ramp } from "../components/anim";
import { sceneById, sceneLength, useSceneTime, wordAt } from "../timing";

const S = sceneById("s06");
const T104I = "interior-replica-of-tomb-104-of-mount-albn-200-500-ce-oaxaca-national-";
const T104 = "replica-of-tomb-104-of-mount-albn-200-500-ce-oaxaca-national-museum-of";
const T105 = "monte-alban-wandmalereien-grab-105-1";

/** Luz cálida y oscilante, como la de una antorcha dentro de la cámara. */
const Torch: React.FC<{ t0: number; t1: number }> = ({ t0, t1 }) => {
  const t = useSceneTime();
  const a = ramp(t, t0, 0.8) * (1 - ramp(t, t1 - 0.5, 0.5));
  if (a <= 0) return null;
  const f = 0.06 * Math.sin(t * 9.3) + 0.04 * Math.sin(t * 15.1 + 1.3) + 0.03 * Math.sin(t * 23.7 + 0.4);
  return (
    <AbsoluteFill style={{ opacity: a, pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(75% 50% at 50% ${46 + 3 * Math.sin(t * 2.1)}%, rgba(255,170,80,${0.16 + f}) 0%, rgba(0,0,0,0) 55%, rgba(0,0,0,${0.5 - f}) 100%)`, mixBlendMode: "soft-light" }} />
      <AbsoluteFill style={{ background: `rgba(0,0,0,${0.08 + f * 0.6})` }} />
    </AbsoluteFill>
  );
};

export const S06MonteAlban: React.FC = () => {
  const len = sceneLength(S);
  const tFun = wordAt(S, "funerario");
  const tGlifos = wordAt(S, "glifos");
  // la cámara se acerca al acceso de la tumba y entra en la cámara pintada
  const cuts: Cut[] = [
    { t: 0, keys: [T104], cam: [[0.55, 0.42, 1.0], [0.5, 0.6, 1.4], [0.47, 0.72, 2.3]] },
    { t: tFun - 0.6, keys: [T104I], growth: "tex/growth_c.png" },
    { t: tGlifos - 0.35, keys: [T105], fit: "card", details: ["procesion"], detailsAt: tGlifos + 0.4 },
  ];
  const none = resolveCuts(cuts, len).length === 0;
  return (
    <AbsoluteFill>
      <Stucco tex="stone_dark" dim={0.25} />
      {none ? (
        <SiteFallback
          site="montealban"
          end={len}
          facts={[
            { t0: tFun - 0.2, label: "Pintura funeraria", text: "Tumbas 104, 105 y 112, entre las más notables" },
            { t0: tGlifos - 0.3, label: "Tumba 105", text: "Procesión de dieciocho personajes" },
          ]}
        />
      ) : (
        <>
          <Montage cuts={cuts} end={len} />
          <Torch t0={tFun - 0.2} t1={tGlifos} />
        </>
      )}
      <ReadingShade top={0.62} bottom={0.66} />
      <SiteTitle region="Valles Centrales de Oaxaca · zapotecos" title="MONTE ALBÁN" motto="El mundo funerario" site="montealban" t0={0.15} t1={len + 1} size={104} mapUntil={none ? 0 : tFun - 0.6} />
    </AbsoluteFill>
  );
};
