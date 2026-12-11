// Planta esquemática de la Estructura 1 de Bonampak: tres cuartos, el activo resaltado.
import React from "react";
import { COLOR, EASE, FONT } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";

export const RoomPlan: React.FC<{ x: number; y: number; width: number; t0: number; t1: number; marks: number[] }> = ({ x, y, width, t0, t1, marks }) => {
  const t = useSceneTime();
  const a = ramp(t, t0, 0.5) * (1 - ramp(t, t1 - 0.4, 0.4, EASE.inOut));
  if (a <= 0) return null;
  const active = marks.filter((m) => t >= m).length - 1;
  const cw = (width - 16) / 3;
  return (
    <div style={{ position: "absolute", left: x, top: y, width, opacity: a }}>
      <div style={{ fontFamily: FONT.sans, fontWeight: 600, fontSize: 17, letterSpacing: "0.22em", color: COLOR.ocreClaro, textTransform: "uppercase", textAlign: "right", marginBottom: 10 }}>Estructura 1</div>
      <div style={{ display: "flex", gap: 8, padding: 8, border: `2px solid rgba(239,230,214,0.85)`, background: "rgba(16,13,10,0.55)" }}>
        {[0, 1, 2].map((i) => {
          const on = i === active;
          return (
            <div key={i} style={{ position: "relative", width: cw - 6, height: 62, background: on ? "rgba(226,180,90,0.9)" : "rgba(239,230,214,0.12)", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <span style={{ fontFamily: FONT.serif, fontWeight: 600, fontSize: 34, color: on ? COLOR.carbon : COLOR.crema }}>{i + 1}</span>
              <div style={{ position: "absolute", bottom: -10, left: "50%", width: 18, height: 10, marginLeft: -9, background: COLOR.carbon }} />
            </div>
          );
        })}
      </div>
      <div style={{ marginTop: 14, fontFamily: FONT.sans, fontWeight: 700, fontSize: 21, letterSpacing: "0.2em", color: COLOR.crema, textAlign: "right", textTransform: "uppercase" }}>
        {active >= 0 ? `Cuarto ${active + 1}` : ""}
      </div>
    </div>
  );
};
