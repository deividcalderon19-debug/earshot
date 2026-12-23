import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { esc, pulso, rampa } from "../lib/tiempo";
import { C, F, FPS, SEGURA, W } from "../theme";
import { Emblema } from "./Marca";

const Linea: React.FC<{ t: number; a: number; b?: number; children: React.ReactNode; estilo: React.CSSProperties }> = ({ t, a, b = 1e9, children, estilo }) => {
  const k = rampa(t, a, a + 0.75), s = 1 - rampa(t, b - 0.35, b);
  return <div style={{ overflow: "hidden", padding: "0 0 0.12em" }}><div style={{ ...estilo, opacity: Math.min(k * 1.6, 1) * s, transform: `translateY(${(1 - k) * 62}%)` }}>{children}</div></div>;
};

export const Titulo: React.FC<{ fijo?: boolean }> = ({ fijo }) => {
  const q = useCurrentFrame() / FPS, t = fijo ? 2 : q, fin = fijo ? 1e9 : 5.35; if (t > fin + 0.1) return null; const k = 1 - rampa(t, fin - 0.35, fin); const base: React.CSSProperties = { fontFamily: F.serif, fontWeight: 600, color: C.hueso, textShadow: "0 3px 6px rgba(4,7,8,.8), 0 0 34px rgba(4,7,8,.7)", letterSpacing: "-0.012em" };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: k, background: "linear-gradient(to bottom, rgba(6,9,10,.72) 0px, rgba(6,9,10,.55) 420px, rgba(6,9,10,0) 760px)" }} />
      <div style={{ position: "absolute", left: SEGURA.left, top: 246, width: 880 }}>
        <Linea t={t} a={0.05} b={fin} estilo={{ ...base, fontSize: 104, lineHeight: 0.98 }}>El arte</Linea>
        <Linea t={t} a={0.17} b={fin} estilo={{ ...base, fontSize: 132, lineHeight: 0.9, color: "#f0d08a" }}>mesoamericano</Linea>
        <div style={{ height: 3, width: 210 * rampa(t, 0.55, 1.3), background: C.terracota, margin: "14px 0 18px 4px", opacity: k }} />
        <Linea t={t} a={0.6} b={fin} estilo={{ fontFamily: F.sans, fontWeight: 500, fontSize: 37, color: C.hueso, letterSpacing: "0.005em", textShadow: "0 2px 4px rgba(4,7,8,.9), 0 0 18px rgba(4,7,8,.8)" }}>Imágenes, poder y cosmovisión</Linea>
      </div>
      {!fijo && <div style={{ position: "absolute", left: 0, width: W, top: 1446, textAlign: "center", opacity: pulso(t, 0.9, fin - 0.1, 0.4) , fontFamily: F.sans, fontWeight: 500, fontSize: 24, color: C.hueso, textShadow: "0 1px 4px rgba(0,0,0,.95), 0 0 16px rgba(4,7,8,.8)" }}>Cabeza colosal 6 de San Lorenzo · Escaneo 3D: carrollths, CC BY</div>}
    </AbsoluteFill>
  );
};

export const Cierre: React.FC = () => {
  const t0 = esc("cierre").ini, t = useCurrentFrame() / FPS - t0; if (t < -0.4) return null;
  const c: React.CSSProperties = { position: "absolute", left: 0, width: W, textAlign: "center" };
  return (
    <AbsoluteFill>
      <div style={{ ...c, top: 520, opacity: rampa(t, -0.1, 0.4) }}><Emblema lado={236} traza={rampa(t, 0, 1.25)} /></div>
      <div style={{ ...c, top: 796, fontFamily: F.serif, fontWeight: 600, fontSize: 142, lineHeight: 1, letterSpacing: `${0.34 - 0.12 * rampa(t, 0.25, 1.6)}em`, textIndent: "0.22em", color: C.hueso, opacity: rampa(t, 0.3, 1.0) }}>CHRONAX</div>
      <div style={{ ...c, top: 972, display: "flex", justifyContent: "center" }}><div style={{ height: 3, width: 260 * rampa(t, 0.7, 1.4), background: C.terracota }} /></div>
      <div style={{ ...c, top: 1010, fontFamily: F.sans, fontWeight: 500, fontSize: 36, color: C.dorado, opacity: rampa(t, 0.9, 1.5) }}>Chronax | Arqueología, historia y cultura</div>
      <div style={{ ...c, top: 1180, fontFamily: F.serif, fontWeight: 500, fontSize: 40, color: C.hueso, opacity: rampa(t, 1.3, 1.9) }}>Fuente: Esther Pasztory, <i>El arte</i>.</div>
      <div style={{ ...c, top: 1250, fontFamily: F.sans, fontWeight: 400, fontSize: 23, color: "rgba(239,229,208,.78)", opacity: rampa(t, 1.6, 2.2), lineHeight: 1.45 }}>Créditos de imágenes y modelos 3D<br />en la descripción</div>
    </AbsoluteFill>
  );
};
