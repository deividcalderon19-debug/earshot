import React from "react"; import { useCurrentFrame } from "remotion"; import { C, F, FPS, SOMBRA } from "../theme"; import { TOMAS, esc, lim, mezcla, rampa, suave } from "../lib/tiempo"; import { GENERADAS } from "../data/textos";
const E = { doc: { n: "DOCUMENTADO", c: C.hueso, x: 0 }, esq: { n: "ESQUEMA", c: C.jadeClaro, x: 0 }, hip: { n: "RECONSTRUCCIÓN HIPOTÉTICA", c: C.oroClaro, x: 0 }, pro: { n: "PROYECCIÓN A 2050", c: C.azulClaro, x: 1 } } as const;
/** Etiqueta de estado y dial HOY–2050: indica en cada toma si lo que se ve está documentado o es una proyección. */
export const Dial: React.FC = () => {
  const t = useCurrentFrame() / FPS, fin = esc("cierre").ini; if (t > fin) return null; const i = Math.max(0, TOMAS.findIndex((x) => t < x.fin)), T = TOMAS[i], A = TOMAS[Math.max(0, i - 1)], gen = GENERADAS.has(T.id), e = gen && T.estado === "doc" ? { ...E.doc, n: "ILUSTRACIÓN" } : E[T.estado], k = suave((t - T.ini) / 0.45), x = mezcla(E[A.estado].x, e.x, k);
  const cambia = A.estado !== T.estado || GENERADAS.has(A.id) !== GENERADAS.has(T.id), a = cambia ? lim((t - T.ini) / 0.25) : 1, op = rampa(t, 0.1, 0.5) * (1 - rampa(t, fin - 0.4, fin)), L = 250;
  return (
    <div style={{ position: "absolute", left: 64, right: 64, top: 176, height: 70, opacity: op, fontFamily: F.mono, textShadow: SOMBRA }}>
      <div style={{ position: "absolute", left: 0, top: 0, opacity: a, display: "flex", alignItems: "center", gap: 14, color: e.c, fontSize: 27, fontWeight: 500 }}><span style={{ width: 15, height: 15, background: e.c, transform: T.estado === "pro" ? "rotate(45deg)" : undefined, borderRadius: T.estado === "esq" ? 8 : 0, boxShadow: "0 0 10px rgba(0,0,0,.6)" }} />{e.n}</div>
      {gen && <div style={{ position: "absolute", left: 29, top: 38, opacity: a, color: C.hueso, fontSize: 25 }}>Imagen generada con IA</div>}
      <div style={{ position: "absolute", right: 0, top: 0, width: L + 178, height: 36, color: C.hueso, fontSize: 25 }}>
        <span style={{ position: "absolute", left: 0, top: 1 }}>HOY</span><span style={{ position: "absolute", right: 0, top: 1, color: x > 0.5 ? C.azulClaro : C.hueso }}>2050</span>
        <svg style={{ position: "absolute", left: 66, top: 0, overflow: "visible", filter: "drop-shadow(0 1px 3px rgba(0,0,0,.8))" }} width={L + 24} height={36}>
          {Array.from({ length: 25 }, (_, j) => <line key={j} x1={12 + (j / 24) * L} x2={12 + (j / 24) * L} y1={j % 6 === 0 ? 8 : 13} y2={j % 6 === 0 ? 28 : 23} stroke={j / 24 <= x + 0.01 ? C.jadeClaro : C.hueso} strokeWidth={j % 6 === 0 ? 2.4 : 1.8} opacity={j / 24 <= x + 0.01 ? 1 : 0.5} />)}
          <path d={`M${12 + x * L},${2} l10,16 l-10,16 l-10,-16 Z`} fill={x > 0.5 ? C.azulClaro : C.hueso} />
        </svg>
      </div>
    </div>);
};
