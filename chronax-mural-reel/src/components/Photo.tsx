// Fotografía con movimiento de cámara (paneo y acercamiento) sin deformar la imagen: solo escala uniforme y traslación.
import React from "react";
import { Img, staticFile } from "remotion";
import type { ImageInfo } from "../data/images";
import { useSceneTime } from "../timing";
import { track, type Key } from "./anim";
import { W, H } from "../theme";
import { LOOKS } from "../data/details";

export type Box = { x: number; y: number; w: number; h: number };
export type Mapper = (u: number, v: number) => [number, number];

/** keys: v = [focoX, focoY, zoom] con foco en coordenadas normalizadas de la imagen (0–1). */
export const Photo: React.FC<{
  img: ImageInfo;
  keys: Key[];
  box?: Box;
  style?: React.CSSProperties;
  imgStyle?: React.CSSProperties;
  children?: (map: Mapper, scale: number) => React.ReactNode;
}> = ({ img, keys, box = { x: 0, y: 0, w: W, h: H }, style, imgStyle, children }) => {
  const t = useSceneTime();
  const [fx, fy, z] = track(t, keys);
  const s0 = Math.max(box.w / img.w, box.h / img.h);
  const dw = img.w * s0 * z;
  const dh = img.h * s0 * z;
  const left = Math.min(0, Math.max(box.w - dw, box.w / 2 - fx * dw));
  const top = Math.min(0, Math.max(box.h - dh, box.h / 2 - fy * dh));
  const map: Mapper = (u, v) => [left + u * dw, top + v * dh];
  return (
    <div style={{ position: "absolute", left: box.x, top: box.y, width: box.w, height: box.h, overflow: "hidden", ...style }}>
      <Img
        src={staticFile(img.src)}
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: dw,
          height: dh,
          transform: `translate(${left}px, ${top}px)`,
          transformOrigin: "0 0",
          filter: LOOKS[img.key],
          ...imgStyle,
        }}
      />
      {children ? children(map, s0 * z) : null}
    </div>
  );
};
