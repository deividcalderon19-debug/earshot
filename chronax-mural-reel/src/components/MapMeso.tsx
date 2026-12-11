// Mapa de Mesoamérica (Natural Earth, dominio público) con las zonas arqueológicas del reel.
import React from "react";
import map from "../data/map.json";
import { COLOR, EASE, FONT } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";

export type SiteId = "teotihuacan" | "cacaxtla" | "montealban" | "tajin" | "bonampak" | "tulum";

export const MapMeso: React.FC<{
  x: number;
  y: number;
  width: number;
  t0: number;
  t1?: number;
  sites?: SiteId[];
  highlight?: SiteId[];
  links?: Array<[SiteId, SiteId]>;
  linksAt?: number;
  labels?: boolean;
  water?: boolean;
  pinStagger?: number;
  pinsAt?: number;
  compact?: boolean;
}> = ({ x, y, width, t0, t1 = 999, sites = ["teotihuacan", "cacaxtla", "montealban", "tajin", "bonampak", "tulum"], highlight = [], links = [], linksAt = 0, labels = true, water = true, pinStagger = 0.18, pinsAt, compact = false }) => {
  const t = useSceneTime();
  const s = width / map.width;
  const draw = ramp(t, t0, 1.4, EASE.inOut);
  const fill = ramp(t, t0 + 0.5, 1.0);
  const out = ramp(t, t1 - 0.5, 0.5, EASE.inOut);
  if (t < t0 - 0.01 || out >= 1) return null;
  const pin0 = pinsAt ?? t0 + 0.8;
  const byId = Object.fromEntries(map.sites.map((p) => [p.id, p]));
  return (
    <div style={{ position: "absolute", left: x, top: y, width, height: map.height * s, opacity: 1 - out }}>
      {compact ? (
        // el mapa pequeño va sobre fotografías: un velo oscuro lo separa de la imagen
        <div
          style={{
            position: "absolute",
            inset: "-16px -18px -16px -18px",
            borderRadius: 6,
            background: "rgba(20,17,15,0.55)",
            backdropFilter: "blur(6px)",
            opacity: ramp(t, t0, 0.6),
          }}
        />
      ) : null}
      <svg width={width} height={map.height * s} viewBox={`0 0 ${map.width} ${map.height}`} style={{ position: "relative", overflow: "visible" }}>
        <path d={map.land} fill={`rgba(239,230,214,${0.1 * fill})`} stroke={COLOR.cal} strokeOpacity={0.85} strokeWidth={compact ? 2.2 : 1.6} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} vectorEffect="non-scaling-stroke" />
        {map.borders.map((d, i) => (
          <path key={i} d={d} fill="none" stroke={COLOR.cal} strokeOpacity={0.28 * fill} strokeWidth={1} strokeDasharray="4 5" vectorEffect="non-scaling-stroke" />
        ))}
        {water && !compact
          ? map.water.map((w) => (
              <text key={w.name} x={w.x} y={w.y} textAnchor="middle" fill={COLOR.cal} fillOpacity={0.5 * fill} style={{ fontFamily: FONT.serif, fontStyle: "italic", fontSize: 24 }}>
                {w.name}
              </text>
            ))
          : null}
        {links.map(([a, b], i) => {
          const pa = byId[a];
          const pb = byId[b];
          const p = ramp(t, linksAt + i * 0.25, 0.9, EASE.inOut);
          const mx = (pa.x + pb.x) / 2;
          const my = Math.min(pa.y, pb.y) - 70;
          return (
            <path key={i} d={`M${pa.x},${pa.y} Q${mx},${my} ${pb.x},${pb.y}`} fill="none" stroke={COLOR.ocreClaro} strokeWidth={2.4} strokeDasharray="1" pathLength={1} strokeDashoffset={1 - p} strokeLinecap="round" vectorEffect="non-scaling-stroke" opacity={0.9} />
          );
        })}
        {sites.map((id, i) => {
          const p = byId[id];
          const hl = highlight.includes(id);
          const a = ramp(t, pin0 + i * pinStagger, 0.45);
          const dim = highlight.length > 0 && !hl ? 0.45 : 1;
          const pulse = hl ? 1 + 0.5 * ((t * 0.9) % 1) : 1;
          const r = (compact ? 7 : 6) / s;
          return (
            <g key={id} opacity={a * dim}>
              {hl ? <circle cx={p.x} cy={p.y} r={r * 2.2 * pulse} fill="none" stroke={COLOR.ocreClaro} strokeWidth={2 / s} opacity={Math.max(0, 1.6 - pulse)} /> : null}
              <circle cx={p.x} cy={p.y} r={r * (hl ? 1.25 : 1)} fill={hl ? COLOR.ocreClaro : COLOR.cal} />
              {labels ? (
                <text
                  x={p.x + (id === "cacaxtla" ? 12 : -12) / s * 1}
                  y={p.y + (id === "cacaxtla" ? 26 : id === "tajin" ? -14 : id === "teotihuacan" ? -14 : -14) / s}
                  textAnchor={id === "cacaxtla" ? "start" : id === "tulum" ? "end" : "end"}
                  fill={hl ? COLOR.ocreClaro : COLOR.crema}
                  style={{ fontFamily: FONT.sans, fontWeight: 700, fontSize: (compact ? 17 : 15.5) / s, letterSpacing: "0.12em", textTransform: "uppercase" }}
                >
                  {p.name}
                </text>
              ) : null}
            </g>
          );
        })}
      </svg>
    </div>
  );
};
