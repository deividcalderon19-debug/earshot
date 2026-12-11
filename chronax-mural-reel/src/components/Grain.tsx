// Grano de película sutil y viñeta, comunes a todo el reel.
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";

export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.11 }) => {
  const f = useCurrentFrame();
  const i = Math.floor(f / 2) % 8; // cambia cada dos cuadros, como el grano de 15 fps de una película
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <Img src={staticFile(`tex/grain_${i}.png`)} style={{ width: 1080, height: 1920, mixBlendMode: "overlay", opacity, imageRendering: "auto" }} />
      <AbsoluteFill style={{ background: "radial-gradient(120% 85% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.42) 100%)" }} />
    </AbsoluteFill>
  );
};

/** Degradados de lectura arriba y abajo para títulos y subtítulos. */
export const ReadingShade: React.FC<{ top?: number; bottom?: number }> = ({ top = 0.55, bottom = 0.7 }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 760, background: `linear-gradient(180deg, rgba(12,10,8,${top}) 0%, rgba(12,10,8,${top * 0.55}) 45%, rgba(12,10,8,0) 100%)` }} />
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 900, background: `linear-gradient(0deg, rgba(12,10,8,${bottom}) 0%, rgba(12,10,8,${bottom * 0.7}) 40%, rgba(12,10,8,0) 100%)` }} />
  </AbsoluteFill>
);
