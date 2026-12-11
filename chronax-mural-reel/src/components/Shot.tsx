// Plano dentro de una escena, con entrada por pigmento y movimiento de cámara.
// fit="cover": la fotografía llena la pantalla. fit="card": la fotografía se monta como lámina sobre una versión
// desenfocada de sí misma, para imágenes pequeñas o apaisadas que no deben recortarse ni ampliarse de más.
import React from "react";
import { AbsoluteFill } from "remotion";
import type { ImageInfo } from "../data/images";
import { COLOR, EASE } from "../theme";
import { useSceneTime } from "../timing";
import { ramp, type Key } from "./anim";
import { Photo, type Mapper } from "./Photo";
import { PigmentReveal } from "./Pigment";

export const cardBox = (img: ImageInfo, center = 895, maxW = 896, maxH = 530) => {
  const aspect = Math.min(1.5, Math.max(0.62, img.w / img.h));
  let w = maxW;
  let h = w / aspect;
  if (h > maxH) {
    h = maxH;
    w = h * aspect;
  }
  return { x: Math.round((1080 - w) / 2), y: Math.round(center - h / 2), w: Math.round(w), h: Math.round(h) };
};

export const Shot: React.FC<{
  img: ImageInfo;
  t0: number;
  t1: number;
  keys: Key[];
  enter?: number;
  growth?: string;
  rim?: string | null;
  invert?: boolean;
  dim?: number;
  fit?: "cover" | "card";
  children?: (map: Mapper, scale: number) => React.ReactNode;
}> = ({ img, t0, t1, keys, enter = 0.75, growth = "tex/growth_b.png", rim = COLOR.hematita, invert, dim = 0, fit = "cover", children }) => {
  const t = useSceneTime();
  if (t < t0 || t > t1 + 1.2) return null; // se mantiene un poco para que el siguiente plano lo cubra
  const p = enter <= 0 ? 1 : ramp(t, t0, enter, EASE.inOut);
  if (fit === "card") {
    const box = cardBox(img);
    const settle = ramp(t, t0, 1.0, EASE.out);
    const bgKeys: Key[] = [
      { t: t0, v: [0.5, 0.5, 1.25] },
      { t: t1 + 1.2, v: [0.5, 0.5, 1.15] },
    ];
    return (
      <PigmentReveal progress={p} growth={growth} rim={rim} invert={invert}>
        <AbsoluteFill style={{ background: COLOR.carbon }} />
        <Photo img={img} keys={bgKeys} imgStyle={{ filter: "blur(28px) brightness(0.4) saturate(0.85)" }} />
        <div
          style={{
            position: "absolute",
            left: box.x - 10,
            top: box.y - 10,
            width: box.w + 20,
            height: box.h + 20,
            background: COLOR.cal,
            boxShadow: "0 34px 70px rgba(0,0,0,0.6), 0 8px 18px rgba(0,0,0,0.4)",
            transform: `translateY(${(1 - settle) * 36}px)`,
          }}
        >
          <Photo img={img} keys={keys} box={{ x: 10, y: 10, w: box.w, h: box.h }}>
            {children}
          </Photo>
        </div>
        {dim > 0 ? <AbsoluteFill style={{ background: `rgba(10,8,6,${dim})` }} /> : null}
      </PigmentReveal>
    );
  }
  return (
    <PigmentReveal progress={p} growth={growth} rim={rim} invert={invert}>
      <Photo img={img} keys={keys}>
        {children}
      </Photo>
      {dim > 0 ? <AbsoluteFill style={{ background: `rgba(10,8,6,${dim})` }} /> : null}
    </PigmentReveal>
  );
};
