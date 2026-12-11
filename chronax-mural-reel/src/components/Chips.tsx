// Rótulos breves que aparecen sincronizados con palabras de la narración.
import React from "react";
import { COLOR, EASE, FONT } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";

export type ChipSpec = { label: string; t0: number; color: string };

export const Chips: React.FC<{ items: ChipSpec[]; t1: number; x: number; y: number; width?: number; size?: number }> = ({ items, t1, x, y, width = 880, size = 25 }) => {
  const t = useSceneTime();
  return (
    <div style={{ position: "absolute", left: x, top: y, width, display: "flex", flexWrap: "wrap", gap: 14 }}>
      {items.map((c) => {
        const a = ramp(t, c.t0, 0.45) * (1 - ramp(t, t1 - 0.4, 0.4, EASE.inOut));
        if (a <= 0) return null;
        return (
          <div
            key={c.label}
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 12,
              padding: "11px 20px 11px 14px",
              background: "rgba(16,13,10,0.72)",
              border: `1.5px solid ${c.color}`,
              borderRadius: 3,
              opacity: a,
              transform: `translateY(${(1 - ramp(t, c.t0, 0.6)) * 22}px)`,
              fontFamily: FONT.sans,
              fontWeight: 700,
              fontSize: size,
              letterSpacing: "0.18em",
              color: COLOR.crema,
            }}
          >
            <span style={{ width: 14, height: 14, borderRadius: 7, background: c.color }} />
            {c.label}
          </div>
        );
      })}
    </div>
  );
};
