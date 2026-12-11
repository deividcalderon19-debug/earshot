// Fondo de estuco o piedra con movimiento lento, tono y oscurecido.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { useSceneTime } from "../timing";

export const Stucco: React.FC<{ tex?: "stucco" | "stone_dark"; dim?: number; tint?: string; drift?: number }> = ({ tex = "stucco", dim = 0.55, tint, drift = 1 }) => {
  const t = useSceneTime();
  const s = 1.08 + 0.006 * t * drift;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img src={staticFile(`tex/${tex}.jpg`)} style={{ width: 1080, height: 1920, objectFit: "cover", transform: `scale(${s}) translateY(${-6 * t * drift}px)` }} />
      {tint ? <AbsoluteFill style={{ background: tint, mixBlendMode: "multiply" }} /> : null}
      <AbsoluteFill style={{ background: `rgba(14,11,9,${dim})` }} />
    </AbsoluteFill>
  );
};
