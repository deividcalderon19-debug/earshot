// Esquema gráfico de greca escalonada (xicalcoliuhqui): banda escalonada que remata en un gancho en espiral.
// Se dibuja progresivamente y se rotula como esquema, no como reproducción de un diseño concreto.
import React from "react";
import { COLOR, EASE } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";

// Unidad de 12 × 10: escalones que suben de izquierda a derecha y gancho cuadrado que se enrolla hacia dentro.
const UNIT: Array<[number, number]> = [
  [0, 10], [0, 8], [2, 8], [2, 6], [4, 6], [4, 4], [6, 4], [6, 0], [12, 0], [12, 8], [8.5, 8], [8.5, 3], [10, 3], [10, 5.6],
];

const unitPath = (ox: number, flip: boolean) =>
  UNIT.map(([x, y], i) => {
    const X = flip ? ox + 12 - x : ox + x;
    const Y = flip ? 10 - y : y;
    return `${i === 0 ? "M" : "L"}${X},${Y}`;
  }).join(" ");

export const FretDraw: React.FC<{ x: number; y: number; width: number; t0: number; t1: number; dur?: number; color?: string; count?: number }> = ({ x, y, width, t0, t1, dur = 1.8, color = COLOR.ocreClaro, count = 3 }) => {
  const t = useSceneTime();
  const out = ramp(t, t1 - 0.4, 0.4, EASE.inOut);
  if (t < t0 || out >= 1) return null;
  const vbW = count * 14;
  const vbH = 22;
  const s = width / vbW;
  // fila superior y fila inferior girada 180°: los ganchos se entrelazan
  const top = Array.from({ length: count }, (_, i) => `translate(${1 + i * 14}, 0.6)`);
  const bottom = Array.from({ length: count }, (_, i) => `translate(${1 + i * 14 + 7}, 11.4)`);
  const draw = (tr: string, i: number, flip: boolean) => {
    const p = ramp(t, t0 + i * (dur / (count * 2)), dur * 0.6, EASE.inOut);
    const d = unitPath(0, flip);
    return (
      <g key={`${flip}-${i}`} transform={tr}>
        <path d={d} fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={1.25} strokeLinejoin="miter" strokeLinecap="square" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
        <path d={d} fill="none" stroke={color} strokeWidth={0.8} strokeLinejoin="miter" strokeLinecap="square" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
      </g>
    );
  };
  return (
    <svg width={width} height={vbH * s} style={{ position: "absolute", left: x, top: y, overflow: "visible", opacity: 1 - out }} viewBox={`0 0 ${vbW} ${vbH}`}>
      <rect x={0} y={0} width={vbW} height={vbH} fill="rgba(16,13,10,0.55)" opacity={ramp(t, t0, 0.5)} />
      {top.map((tr, i) => draw(tr, i * 2, false))}
      {bottom.map((tr, i) => draw(tr, i * 2 + 1, true))}
    </svg>
  );
};
