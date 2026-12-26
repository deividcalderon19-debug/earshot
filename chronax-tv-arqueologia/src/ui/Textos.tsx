import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { dice, esc, pulso, rampa } from "../lib/tiempo";
import { C, F, FPS, SEGURA, W } from "../theme";
import { Emblema } from "./Marca";

const FUERTE = "0 3px 6px rgba(4,7,8,.8), 0 0 34px rgba(4,7,8,.75)";
const Linea: React.FC<{ t: number; a: number; b?: number; children: React.ReactNode; estilo: React.CSSProperties }> = ({ t, a, b = 1e9, children, estilo }) => {
  const k = rampa(t, a, a + 0.6), s = 1 - rampa(t, b - 0.3, b);
  return <div style={{ overflow: "hidden", fontSize: estilo.fontSize, padding: "0.14em 0 0.3em", margin: "calc(1px - 0.14em) 0 calc(2px - 0.3em)" }}><div style={{ ...estilo, opacity: Math.min(k * 1.6, 1) * s, transform: `translateY(${(1 - k) * 62}%)` }}>{children}</div></div>;
};

export const Titulo: React.FC<{ fijo?: boolean }> = ({ fijo }) => {
  const q = useCurrentFrame() / FPS, t = fijo ? 3 : q, fin = fijo ? 1e9 : dice("s1", "papel") + 0.1; if (t > fin + 0.1) return null; const k = 1 - rampa(t, fin - 0.35, fin), base: React.CSSProperties = { fontFamily: F.serif, fontWeight: 600, color: C.hueso, textShadow: FUERTE, letterSpacing: "0.004em", textTransform: "uppercase", whiteSpace: "nowrap" };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: k, background: "linear-gradient(to bottom, rgba(6,9,10,.80) 0px, rgba(6,9,10,.62) 460px, rgba(6,9,10,0) 860px)" }} />
      <div style={{ position: "absolute", left: SEGURA.left, top: 244, width: 930 }}>
        <Linea t={t} a={0.0} b={fin} estilo={{ ...base, fontSize: 121, lineHeight: 0.93, color: "#f0d08a" }}>Arqueología</Linea>
        <Linea t={t} a={0.10} b={fin} estilo={{ ...base, fontSize: 121, lineHeight: 0.93 }}>y televisión</Linea>
        <Linea t={t} a={0.20} b={fin} estilo={{ ...base, fontSize: 121, lineHeight: 0.93 }}>mexicana</Linea>
        <div style={{ height: 3, width: 210 * rampa(t, 0.45, 1.1), background: C.terracota, margin: "16px 0 16px 6px", opacity: k }} />
      </div>
    </AbsoluteFill>
  );
};
/** Firma discreta de Chronax durante la pieza. */
export const Firma: React.FC = () => { const t = useCurrentFrame() / FPS, a = pulso(t, 0.6, esc("s9").fin - 0.2, 0.6); return a <= 0 ? null : <div style={{ position: "absolute", right: W - SEGURA.right + 8, top: 168, display: "flex", alignItems: "center", gap: 12, opacity: a * 0.82, filter: "drop-shadow(0 2px 6px rgba(4,7,8,.8))" }}><Emblema lado={44} /><span style={{ fontFamily: F.serif, fontWeight: 600, fontSize: 28, letterSpacing: "0.2em", color: C.hueso }}>CHRONAX</span></div>; };

export const Pregunta: React.FC = () => {
  const t = useCurrentFrame() / FPS, a = esc("s9").ini + 0.05, b = esc("cierre").ini - 0.05; if (t < a - 0.1 || t > b + 0.1) return null; const est: React.CSSProperties = { fontFamily: F.serif, fontWeight: 600, color: C.hueso, textShadow: FUERTE, lineHeight: 1.04, whiteSpace: "nowrap" }; const d = (p: string) => dice("s9", p) - 0.06;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: pulso(t, a, b, 0.4), background: "linear-gradient(to bottom, rgba(6,9,10,.82) 0px, rgba(6,9,10,.60) 520px, rgba(6,9,10,0) 900px)" }} />
      <div style={{ position: "absolute", left: 40, width: W - 80, top: 262, textAlign: "center" }}>
        <Linea t={t} a={d("Cuánto")} b={b} estilo={{ ...est, fontSize: 80 }}>¿Cuánto de lo que sabemos</Linea><Linea t={t} a={d("México") - 0.1} b={b} estilo={{ ...est, fontSize: 100, color: "#f0c25a" }}>del México prehispánico</Linea><Linea t={t} a={d("lo")} b={b} estilo={{ ...est, fontSize: 80 }}>lo aprendimos a través</Linea><Linea t={t} a={d("una")} b={b} estilo={{ ...est, fontSize: 118, color: C.jadeClaro }}>de una pantalla?</Linea>
      </div>
    </AbsoluteFill>
  );
};

const CRED = ["Fotografías: Museo Archivo de la Fotografía / Gobierno CDMX, Världskulturmuseerna,", "O. Apenes, S. Linné, Infrogmation, G. Todd, E. Cabrera, Secretaría de Cultura CDMX y otros", "Modelos 3D de terceros: Sketchfab, licencias CC BY y CC0", "Fuentes: J. S. A. López Escalera (Cuicuilco, 2022), INAH, UNESCO,", "Canal Once, Canal 22 y TV UNAM", "Voz sintética: Microsoft Dalia Neural · Música y recreaciones 3D originales"];
export const Cierre: React.FC = () => {
  const t0 = esc("cierre").ini, t = useCurrentFrame() / FPS - t0; if (t < -0.1) return null; const m = 0.35, l = rampa(t, m, m + 0.5); const c: React.CSSProperties = { position: "absolute", left: 0, width: W, textAlign: "center" };
  return (
    <AbsoluteFill>
      <div style={{ ...c, top: 470, opacity: l }}><Emblema lado={236} traza={rampa(t, m, m + 1.0)} /></div>
      <div style={{ ...c, top: 742, fontFamily: F.serif, fontWeight: 600, fontSize: 142, lineHeight: 1, letterSpacing: `${0.34 - 0.12 * rampa(t, m + 0.1, m + 1.5)}em`, textIndent: "0.22em", color: C.hueso, opacity: rampa(t, m + 0.1, m + 0.8) }}>CHRONAX</div>
      <div style={{ ...c, top: 914, display: "flex", justifyContent: "center" }}><div style={{ height: 3, width: 260 * rampa(t, m + 0.4, m + 1.1), background: C.terracota }} /></div>
      <div style={{ ...c, top: 942, fontFamily: F.sans, fontWeight: 500, fontSize: 37, color: C.dorado, opacity: rampa(t, m + 0.5, m + 1) }}>CHRONAX | Historia y Arqueología de México</div>
      <div style={{ ...c, top: 1096, fontFamily: F.sans, fontWeight: 400, fontSize: 23, lineHeight: 1.52, color: "rgba(239,229,208,.9)", opacity: rampa(t, m + 0.8, m + 1.3) }}>{CRED.map((x) => <div key={x}>{x}</div>)}<div style={{ marginTop: 16, color: C.dorado, fontWeight: 500 }}>Lista completa de créditos, licencias y bibliografía en la descripción</div></div>
    </AbsoluteFill>
  );
};
