import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ETIQUETAS, type Etiqueta } from "../data/etiquetas";
import { pulso, rampa, une, velo } from "../lib/tiempo";
import { C, F, FPS, SEGURA } from "../theme";

const SOMBRA = "0 2px 4px rgba(4,7,8,.9), 0 0 22px rgba(4,7,8,.75)";
export const Chip: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = C.turquesa }) => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "9px 18px 10px", borderRadius: 40, border: `1.5px solid ${color}`, background: "rgba(8,12,13,.62)", color: C.hueso, fontFamily: F.sans, fontWeight: 500, fontSize: 24, letterSpacing: "0.01em", whiteSpace: "nowrap" }}>
    <span style={{ width: 10, height: 10, background: color, transform: "rotate(45deg)" }} />{children}
  </div>
);

const Bloque: React.FC<{ e: Etiqueta; t: number }> = ({ e, t }) => {
  const corta = e.fin - e.ini < 1.2, d = corta ? 0.16 : 0.3, a = pulso(t, e.ini, e.fin, d), x = (1 - rampa(t, e.ini, e.ini + 0.5)) * 22; if (a <= 0) return null;
  const n = (e.nombre ?? "").length;
  return (
    <div style={{ opacity: a, transform: `translateX(${-x}px)`, textShadow: SOMBRA, display: "flex", flexDirection: "column", alignItems: "flex-start", width: 880 }}>
      {e.epoca && <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: 25, letterSpacing: "0.10em", textTransform: "uppercase", color: C.dorado }}>{e.epoca}</div>}
      {e.nombre && <div style={{ fontFamily: F.serif, fontWeight: 600, fontSize: n > 26 ? 56 : 66, lineHeight: 1.04, color: C.hueso, marginTop: 4 }}>{e.nombre}</div>}
      {e.lugar && <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 28, color: C.hueso, marginTop: 8 }}>{e.lugar}</div>}
      {e.credito && <div style={{ fontFamily: F.sans, fontWeight: 400, fontSize: 22, color: "rgba(239,229,208,.86)", marginTop: 7 }}>{e.credito}</div>}
      {e.nota && <div style={{ marginTop: e.nombre ? 14 : 0, textShadow: "none" }}><Chip>{e.nota}</Chip></div>}
    </div>
  );
};

const VELADOS = une(ETIQUETAS.filter((e) => e.nombre || e.epoca), 1.2);
export const Etiquetas: React.FC = () => {
  const t = useCurrentFrame() / FPS; const visibles = ETIQUETAS.filter((e) => t >= e.ini && t < e.fin); const k = velo(t, VELADOS, 0.45);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: k, background: "linear-gradient(to bottom, rgba(6,9,10,.74) 0px, rgba(6,9,10,.60) 330px, rgba(6,9,10,.26) 480px, rgba(6,9,10,0) 640px)" }} />
      {visibles.map((e) => <div key={e.ini} style={{ position: "absolute", left: SEGURA.left, top: SEGURA.top }}><Bloque e={e} t={t} /></div>)}
    </AbsoluteFill>
  );
};
