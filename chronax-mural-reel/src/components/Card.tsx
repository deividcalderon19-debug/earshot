// Recorte fotográfico montado como lámina de exposición: margen de cal, sombra y deriva en parallax.
import React from "react";
import type { ImageInfo } from "../data/images";
import { COLOR, EASE, FONT } from "../theme";
import { useSceneTime } from "../timing";
import { ramp, type Key } from "./anim";
import { Photo, type Mapper } from "./Photo";

export const Card: React.FC<{
  img: ImageInfo;
  x: number;
  y: number;
  w: number;
  h: number;
  t0: number;
  t1?: number;
  rot?: number;
  from?: [number, number];
  drift?: [number, number];
  keys?: Key[];
  border?: number;
  caption?: string;
  sub?: string;
  note?: string;
  noteColor?: string;
  /** rótulo encima de la imagen: así una lámina posterior que se superpone por abajo no lo tapa */
  captionTop?: boolean;
  children?: (map: Mapper, scale: number) => React.ReactNode;
}> = ({ img, x, y, w, h, t0, t1 = 999, rot = 0, from = [0, 140], drift = [0, -30], keys, border = 12, caption, sub, note, noteColor = COLOR.malaquita, captionTop = false, children }) => {
  const t = useSceneTime();
  const p = ramp(t, t0, 0.9, EASE.out);
  const out = ramp(t, t1 - 0.45, 0.45, EASE.inOut);
  if (p <= 0 || out >= 1) return null;
  const life = Math.max(0, t - t0);
  const dx = from[0] * (1 - p) + drift[0] * life * 0.1;
  const dy = from[1] * (1 - p) + drift[1] * life * 0.1 + out * 40;
  const r = rot * (0.4 + 0.6 * p) + (1 - p) * rot * 1.5;
  const label = (
    <div style={{ marginTop: captionTop ? 2 : 14, marginBottom: captionTop ? 14 : 0 }}>
      {caption ? (
        <div style={{ display: "flex", alignItems: "baseline", gap: 12, fontFamily: FONT.sans, color: COLOR.carbon, whiteSpace: "nowrap", overflow: "hidden" }}>
          <span style={{ fontWeight: 700, fontSize: 19, letterSpacing: "0.16em", textTransform: "uppercase" }}>{caption}</span>
          {sub ? <span style={{ fontWeight: 500, fontSize: 18, color: COLOR.hematitaOscura }}>{sub}</span> : null}
        </div>
      ) : null}
      {note ? (
        <div style={{ display: "flex", alignItems: "center", gap: 9, marginTop: 8, fontFamily: FONT.sans, fontWeight: 600, fontSize: 15, letterSpacing: "0.14em", textTransform: "uppercase", color: "rgba(26,22,19,0.72)", whiteSpace: "nowrap" }}>
          <span style={{ width: 10, height: 10, background: noteColor }} />
          {note}
        </div>
      ) : null}
    </div>
  );
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: w + border * 2,
        height: h + border * 2 + (caption ? 58 : 0) + (note ? 30 : 0),
        background: COLOR.cal,
        padding: border,
        boxShadow: "0 30px 60px rgba(0,0,0,0.55), 0 6px 14px rgba(0,0,0,0.35)",
        transform: `translate(${dx}px, ${dy}px) rotate(${r}deg)`,
        opacity: Math.min(1, p * 1.4) * (1 - out),
      }}
    >
      {captionTop ? label : null}
      <div style={{ position: "relative", width: w, height: h, overflow: "hidden" }}>
        <Photo img={img} keys={keys ?? [{ t: t0, v: [0.5, 0.5, 1.08] }, { t: t0 + 6, v: [0.5, 0.5, 1.0] }]} box={{ x: 0, y: 0, w, h }}>
          {children}
        </Photo>
      </div>
      {captionTop ? null : label}
    </div>
  );
};
