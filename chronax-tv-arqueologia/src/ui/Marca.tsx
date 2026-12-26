import React from "react";
import { C } from "../theme";

/** Emblema de Chronax: anillo de 36 marcas con un caracol cortado al centro. */
export const Emblema: React.FC<{ lado?: number; traza?: number; color?: string }> = ({ lado = 200, traza = 1, color = C.dorado }) => (
  <svg width={lado} height={lado} viewBox="0 0 120 120">
    <circle cx={60} cy={60} r={54} fill="none" stroke={color} strokeWidth={2.4} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - traza} transform="rotate(-90 60 60)" />
    {Array.from({ length: 36 }, (_, i) => { const a = (i / 36) * Math.PI * 2 - Math.PI / 2, l = i % 9 === 0, r = l ? 40 : 45; return <line key={i} x1={60 + Math.cos(a) * r} y1={60 + Math.sin(a) * r} x2={60 + Math.cos(a) * 49} y2={60 + Math.sin(a) * 49} stroke={color} strokeWidth={l ? 2.4 : 1.2} opacity={traza * 36 > i ? 1 : 0} />; })}
    <path d="M60,60 C60,56 65,55 67,59 C70,66 62,72 55,69 C46,65 46,52 55,47 C67,41 79,50 78,63 C77,76 63,83 51,78" fill="none" stroke={color} strokeWidth={4.6} strokeLinecap="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - traza} />
    <path d="M51,78 L41,84 M60,81 L58,91 M71,78 L77,87" fill="none" stroke={color} strokeWidth={2.6} strokeLinecap="round" opacity={traza} />
  </svg>
);
