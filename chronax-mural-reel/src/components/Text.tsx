import React from "react";
import { COLOR, EASE, FONT } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";

/** Rótulo pequeño en versalitas espaciadas (sans). */
export const Overline: React.FC<{ t0: number; t1?: number; color?: string; size?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  t0,
  t1 = 999,
  color = COLOR.ocreClaro,
  size = 23,
  children,
  style,
}) => {
  const t = useSceneTime();
  const a = ramp(t, t0, 0.6) * (1 - ramp(t, t1 - 0.4, 0.4, EASE.inOut));
  return (
    <div
      style={{
        fontFamily: FONT.sans,
        fontWeight: 600,
        fontSize: size,
        letterSpacing: "0.3em",
        textTransform: "uppercase",
        color,
        opacity: a,
        transform: `translateY(${(1 - ramp(t, t0, 0.7)) * 14}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** Título que emerge de una máscara, línea por línea. */
export const MaskTitle: React.FC<{
  lines: string[];
  t0: number;
  t1?: number;
  size: number;
  italic?: boolean;
  weight?: number;
  color?: string;
  stagger?: number;
  lineHeight?: number;
  align?: "left" | "center";
  tracking?: string;
  shadow?: boolean;
}> = ({ lines, t0, t1 = 999, size, italic = false, weight = 600, color = COLOR.crema, stagger = 0.14, lineHeight = 1.02, align = "left", tracking = "0.01em", shadow = true }) => {
  const t = useSceneTime();
  const out = ramp(t, t1 - 0.5, 0.5, EASE.inOut);
  return (
    <div style={{ textAlign: align }}>
      {lines.map((line, i) => {
        const p = ramp(t, t0 + i * stagger, 0.95, EASE.out);
        return (
          <div key={i} style={{ overflow: "hidden", paddingBottom: size * 0.08, marginBottom: -size * 0.06 }}>
            <div
              style={{
                fontFamily: FONT.serif,
                fontStyle: italic ? "italic" : "normal",
                fontWeight: weight,
                fontSize: size,
                lineHeight,
                letterSpacing: tracking,
                color,
                transform: `translateY(${(1 - p) * 105 + out * -40}%)`,
                opacity: 1 - out,
                textShadow: shadow ? "0 3px 24px rgba(0,0,0,0.45)" : undefined,
                whiteSpace: "nowrap",
              }}
            >
              {line}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Filete que se dibuja de izquierda a derecha. */
export const Rule: React.FC<{ t0: number; t1?: number; width: number; color?: string; thickness?: number; style?: React.CSSProperties }> = ({
  t0,
  t1 = 999,
  width,
  color = COLOR.ocre,
  thickness = 3,
  style,
}) => {
  const t = useSceneTime();
  const p = ramp(t, t0, 0.8, EASE.inOut);
  const out = ramp(t, t1 - 0.4, 0.4, EASE.inOut);
  return <div style={{ width, height: thickness, background: color, transform: `scaleX(${p})`, transformOrigin: "0 50%", opacity: 1 - out, ...style }} />;
};
