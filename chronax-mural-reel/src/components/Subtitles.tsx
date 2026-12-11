// Subtítulos sincronizados palabra por palabra: crema con sombra, términos clave en ocre, dos líneas como máximo.
import React from "react";
import { useCurrentFrame } from "remotion";
import { COLOR, FONT, FPS } from "../theme";
import { TL } from "../timing";

const TOP = 1296; // dentro de la zona segura de Reels y TikTok
const LEFT = 104;
const WIDTH = 832;

export const Subtitles: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const cue = TL.subtitles.find((c) => t >= c.start - 0.08 && t < c.end);
  if (!cue) return null;
  const appear = Math.min(1, (t - (cue.start - 0.08)) / 0.16);
  const leave = Math.min(1, Math.max(0, (cue.end - t) / 0.12));
  const a = Math.min(appear, leave);
  // las palabras se reparten en las líneas que calculó build_timeline.py
  const lineWords = cue.lines.map((l) => l.split(" ").length);
  let k = 0;
  const rows = lineWords.map((n) => {
    const row = cue.words.slice(k, k + n);
    k += n;
    return row;
  });
  return (
    <div style={{ position: "absolute", left: LEFT, top: TOP, width: WIDTH, textAlign: "center", opacity: a, transform: `translateY(${(1 - appear) * 8}px)` }}>
      {rows.map((row, i) => (
        <div key={i} style={{ fontFamily: FONT.sans, fontWeight: 600, fontSize: 47, lineHeight: 1.24, letterSpacing: "-0.005em", whiteSpace: "nowrap" }}>
          {row.map((w, j) => {
            const spoken = t >= w.s - 0.03;
            return (
              <span
                key={j}
                style={{
                  color: w.hl ? COLOR.ocreClaro : COLOR.crema,
                  opacity: spoken ? 1 : 0.58,
                  textShadow: "0 2px 3px rgba(0,0,0,0.55), 0 0 22px rgba(0,0,0,0.5)",
                }}
              >
                {w.w}
                {j < row.length - 1 ? " " : ""}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};
