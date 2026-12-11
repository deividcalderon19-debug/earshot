// Señalamiento discreto de un detalle iconográfico: anillo o recuadro que se traza, línea guía y rótulo.
import React from "react";
import { COLOR, EASE, FONT } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";

export const Callout: React.FC<{
  x: number;
  y: number;
  r?: number;
  rect?: { w: number; h: number };
  label: string;
  lx: number;
  ly: number;
  t0: number;
  t1: number;
  color?: string;
}> = ({ x, y, r = 70, rect, label, lx, ly, t0, t1, color = COLOR.ocreClaro }) => {
  const t = useSceneTime();
  const draw = ramp(t, t0, 0.7, EASE.inOut);
  const line = ramp(t, t0 + 0.35, 0.5, EASE.inOut);
  const text = ramp(t, t0 + 0.6, 0.5);
  const out = ramp(t, t1 - 0.35, 0.35, EASE.inOut);
  if (t < t0 || out >= 1) return null;
  // la línea parte del borde de la forma, en dirección al rótulo
  const ang = Math.atan2(ly - y, lx - x);
  const sx = rect ? x + Math.max(-rect.w / 2, Math.min(rect.w / 2, Math.cos(ang) * 1e3)) : x + Math.cos(ang) * r;
  const sy = rect ? y + Math.max(-rect.h / 2, Math.min(rect.h / 2, Math.sin(ang) * 1e3)) : y + Math.sin(ang) * r;
  const ex = sx + (lx - sx) * line;
  const ey = sy + (ly - sy) * line;
  const labelLeft = lx >= x;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: 1 - out }}>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {rect ? (
          <rect x={x - rect.w / 2} y={y - rect.h / 2} width={rect.w} height={rect.h} fill="none" stroke={color} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        ) : (
          <circle cx={x} cy={y} r={r} fill="none" stroke={color} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} transform={`rotate(-90 ${x} ${y})`} />
        )}
        <line x1={sx} y1={sy} x2={ex} y2={ey} stroke={color} strokeWidth={2} />
        <circle cx={lx} cy={ly} r={4 * line} fill={color} />
      </svg>
      <div
        style={{
          position: "absolute",
          top: ly - 17,
          left: labelLeft ? lx + 14 : undefined,
          right: labelLeft ? undefined : 1080 - lx + 14,
          fontFamily: FONT.sans,
          fontWeight: 700,
          fontSize: 23,
          letterSpacing: "0.18em",
          textTransform: "uppercase",
          color: COLOR.crema,
          opacity: text,
          textShadow: "0 2px 10px rgba(0,0,0,0.85)",
          whiteSpace: "nowrap",
        }}
      >
        {label}
      </div>
    </div>
  );
};
