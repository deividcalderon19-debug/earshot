import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ETIQUETAS, MAYA, TEO, type Etiqueta } from "../data/etiquetas";
import { dice, esc, pulso, rampa, une, velo } from "../lib/tiempo";
import { corteS4 } from "../mundo/vistas/s4";
import { C, F, FPS, H, SEGURA, W } from "../theme";

const SOMBRA = "0 2px 4px rgba(4,7,8,.9), 0 0 22px rgba(4,7,8,.75)";
export const Chip: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = C.jadeClaro }) => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 12, padding: "9px 18px 10px", borderRadius: 40, border: `1.5px solid ${color}`, background: "rgba(8,12,13,.62)", color: C.hueso, fontFamily: F.sans, fontWeight: 500, fontSize: 23, letterSpacing: "0.01em", whiteSpace: "nowrap" }}>
    <span style={{ width: 10, height: 10, background: color, transform: "rotate(45deg)" }} />{children}
  </div>
);
const RECON = "Reconstrucción 3D · interpretación visual";

const Bloque: React.FC<{ e: Etiqueta; t: number; compacto?: boolean }> = ({ e, t, compacto }) => {
  const corta = e.fin - e.ini < 1.2, d = corta ? 0.16 : 0.32, a = pulso(t, e.ini, e.fin, d), x = (1 - rampa(t, e.ini, e.ini + 0.5)) * 22; if (a <= 0) return null;
  return (
    <div style={{ opacity: a, transform: `translateX(${-x}px)`, textShadow: SOMBRA, display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
      {e.epoca && <div style={{ fontFamily: F.sans, fontWeight: 600, fontSize: compacto ? 22 : 24, letterSpacing: "0.15em", textTransform: "uppercase", color: C.dorado }}>{e.epoca}</div>}
      {e.nombre && <div style={{ fontFamily: F.serif, fontWeight: 600, fontSize: compacto ? 46 : 58, lineHeight: 1.06, color: C.hueso, marginTop: 4 }}>{e.nombre}</div>}
      {e.lugar && <div style={{ fontFamily: F.sans, fontWeight: 500, fontSize: 26, color: C.hueso, marginTop: 8 }}>{e.lugar}</div>}
      {e.credito && <div style={{ fontFamily: F.sans, fontWeight: 400, fontSize: 20, color: "rgba(239,229,208,.82)", marginTop: 7 }}>{e.credito}</div>}
      {(e.recon || e.nota) && <div style={{ marginTop: e.nombre ? 16 : 0, textShadow: "none" }}><Chip>{e.recon ? RECON : e.nota}</Chip></div>}
    </div>
  );
};

const VELADOS = une([{ ini: 5.35, fin: 5.75 }, ...ETIQUETAS.filter((e) => e.nombre)], 1.2);
export const Etiquetas: React.FC = () => {
  const t = useCurrentFrame() / FPS; const visibles = ETIQUETAS.filter((e) => t >= e.ini && t < e.fin); const k = velo(t, VELADOS, 0.45);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: k, background: "linear-gradient(to bottom, rgba(6,9,10,.74) 0px, rgba(6,9,10,.62) 330px, rgba(6,9,10,.28) 480px, rgba(6,9,10,0) 640px)" }} />
      {visibles.map((e) => <div key={e.ini} style={{ position: "absolute", left: SEGURA.left, top: SEGURA.top }}><Bloque e={e} t={t} /></div>)}
    </AbsoluteFill>
  );
};

export const EtiquetasS4: React.FC = () => {
  const t = useCurrentFrame() / FPS, e = esc("s4"); if (t < e.ini - 0.4 || t > e.fin + 0.4) return null; const y = corteS4(t) * H, a = pulso(t, e.ini - 0.1, e.fin + 0.2, 0.35); const p = dice("s4", "Pasztory"), q = pulso(t, p + 0.3, e.fin + 0.05, 0.4);
  const banda = (alto: number): React.CSSProperties => ({ position: "absolute", left: 0, width: W, height: alto, background: "linear-gradient(to bottom, rgba(6,9,10,.72), rgba(6,9,10,.5) 55%, rgba(6,9,10,0))" });
  return (
    <AbsoluteFill>
      <div style={{ ...banda(540), top: 0, opacity: a }} /><div style={{ ...banda(230), top: y, opacity: a }} />
      <div style={{ position: "absolute", left: 0, top: y - 1.5, width: W, height: 3, opacity: a, background: `linear-gradient(to right, rgba(227,189,106,0), ${C.dorado} 18%, ${C.dorado} 82%, rgba(227,189,106,0))` }} />
      {TEO.filter((x) => t >= x.ini && t < x.fin).map((x) => <div key={x.ini} style={{ position: "absolute", left: SEGURA.left, top: SEGURA.top }}><Bloque e={x} t={t} compacto /></div>)}
      {MAYA.filter((x) => t >= x.ini && t < x.fin).map((x) => <div key={x.ini} style={{ position: "absolute", left: SEGURA.left, top: y + (q > 0 ? 26 + 26 * q : 26) }}><Bloque e={x} t={t} compacto /></div>)}
      {q > 0 && <div style={{ position: "absolute", left: 0, width: W, top: y - 26, display: "flex", justifyContent: "center", opacity: q }}><div style={{ background: C.obsidiana, borderRadius: 40 }}><Chip color={C.dorado}>Lectura de Esther Pasztory, una entre otras</Chip></div></div>}
    </AbsoluteFill>
  );
};
