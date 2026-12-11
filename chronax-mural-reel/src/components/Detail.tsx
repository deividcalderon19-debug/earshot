// Señalamiento de un detalle dentro de una fotografía: anillo trazado y rótulo breve, en coordenadas de la imagen.
import React from "react";
import { COLOR, EASE, FONT } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";
import type { Mapper } from "./Photo";
import { DETAILS, type DetailSpot } from "../data/details";

export const DetailRing: React.FC<{ map: Mapper; scale: number; spot: DetailSpot; t0: number; t1: number; size?: number; color?: string }> = ({ map, scale, spot, t0, t1, size = 22, color = COLOR.crema }) => {
  const t = useSceneTime();
  const draw = ramp(t, t0, 0.7, EASE.inOut);
  const out = ramp(t, t1 - 0.35, 0.35, EASE.inOut);
  if (t < t0 || out >= 1) return null;
  const [x, y] = map(spot.u, spot.v);
  const r = Math.max(26, spot.r * scale);
  const below = spot.labelBelow ?? false;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: 1 - out, pointerEvents: "none" }}>
      <svg style={{ position: "absolute", inset: 0, overflow: "visible" }} width="100%" height="100%">
        <circle cx={x} cy={y} r={r} fill="none" stroke="rgba(10,8,6,0.55)" strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} transform={`rotate(-90 ${x} ${y})`} />
        <circle cx={x} cy={y} r={r} fill="none" stroke={color} strokeWidth={3.2} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} transform={`rotate(-90 ${x} ${y})`} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: x,
          top: below ? y + r + 10 : y - r - 10,
          transform: `translate(-50%, ${below ? "0" : "-100%"})`,
          fontFamily: FONT.sans,
          fontWeight: 700,
          fontSize: size,
          letterSpacing: "0.18em",
          textTransform: "uppercase",
          color: COLOR.crema,
          whiteSpace: "nowrap",
          opacity: ramp(t, t0 + 0.4, 0.4),
          textShadow: "0 2px 8px rgba(0,0,0,0.9)",
        }}
      >
        {spot.label}
      </div>
    </div>
  );
};

/** Anillos de los detalles registrados para una imagen, escalonados a partir de t0. */
export const Details: React.FC<{ imgKey: string; map: Mapper; scale: number; t0: number; t1: number; only?: string[]; max?: number; gap?: number; size?: number }> = ({ imgKey, map, scale, t0, t1, only, max = 9, gap = 0.5, size }) => {
  const spots = (DETAILS[imgKey] ?? []).filter((s) => !only || only.includes(s.id)).slice(0, max);
  return (
    <>
      {spots.map((s, i) => (
        <DetailRing key={s.id} map={map} scale={scale} spot={s} t0={(s.at ?? t0 + i * gap)} t1={t1} size={size} />
      ))}
    </>
  );
};
