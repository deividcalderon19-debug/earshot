import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { TL, esc, lim, mezcla, suave, velo } from "../lib/tiempo";
import { C, F, FPS } from "../theme";

const HABLA = [{ ini: TL.subs[0].s, fin: TL.subs[TL.subs.length - 1].e }];     // el velo inferior permanece durante toda la narración
/** Oscurece la franja de los subtítulos; va debajo de los rótulos del mundo 3D. */
export const Velo: React.FC = () => { const t = useCurrentFrame() / FPS; return <AbsoluteFill style={{ opacity: velo(t, HABLA, 0.6), background: "linear-gradient(to bottom, rgba(6,9,10,0) 59%, rgba(6,9,10,.55) 67%, rgba(6,9,10,.62) 74%, rgba(6,9,10,.30) 84%, rgba(6,9,10,.22) 100%)" }} />; };
/** Subtítulos sincronizados por palabra, dos líneas como máximo, dentro de la zona libre de la interfaz. */
export const Subtitulos: React.FC = () => {
  const t = useCurrentFrame() / FPS; const s = TL.subs.find((x) => t >= x.s - 0.1 && t < x.e + 0.04);
  if (!s || t >= esc("s9").ini) return null;      // en la pregunta final el texto grande ya va palabra por palabra
  const a = Math.min(suave((t - s.s + 0.1) / 0.16), 1 - suave((t - s.e + 0.08) / 0.12)); let n = 0;
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 60, right: 60, top: 1270, height: 150, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 4, opacity: a, transform: `translateY(${(1 - suave((t - s.s + 0.1) / 0.2)) * 10}px)` }}>
        {s.lineas.map((l, i) => { const k = l.split(" ").length, ps = s.palabras.slice(n, n + k); n += k; return (
          <div key={i} style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 50, lineHeight: 1.24, letterSpacing: "-0.005em", whiteSpace: "nowrap", color: C.hueso, textShadow: "0 2px 4px rgba(0,0,0,.9), 0 0 20px rgba(0,0,0,.65)" }}>
            {ps.map((p, j) => <span key={j} style={{ color: p.hl ? "#f0b954" : C.hueso, opacity: mezcla(0.6, 1, lim((t - p.s + 0.05) / 0.14)) }}>{p.w}{j < ps.length - 1 ? " " : ""}</span>)}
          </div>); })}
      </div>
    </AbsoluteFill>
  );
};
