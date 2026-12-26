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
  const q = useCurrentFrame() / FPS, t = fijo ? 3 : q, fin = fijo ? 1e9 : dice("s1", "sinfónica") - 0.1; if (t > fin + 0.1) return null; const k = 1 - rampa(t, fin - 0.3, fin); const base: React.CSSProperties = { fontFamily: F.serif, fontWeight: 600, color: C.hueso, textShadow: FUERTE, letterSpacing: "-0.012em" };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: k, background: "linear-gradient(to bottom, rgba(6,9,10,.74) 0px, rgba(6,9,10,.58) 460px, rgba(6,9,10,0) 860px)" }} />
      <div style={{ position: "absolute", left: SEGURA.left, top: 240, width: 900 }}>
        <Linea t={t} a={0.0} b={fin} estilo={{ ...base, fontSize: 62, lineHeight: 1 }}>De los sonidos</Linea>
        <Linea t={t} a={0.08} b={fin} estilo={{ ...base, fontSize: 136, lineHeight: 0.86, color: "#f0d08a" }}>prehispánicos</Linea>
        <Linea t={t} a={0.2} b={fin} estilo={{ ...base, fontSize: 98, lineHeight: 0.94 }}>al rock y al metal</Linea>
        <div style={{ height: 3, width: 210 * rampa(t, 0.45, 1.1), background: C.terracota, margin: "14px 0 16px 4px", opacity: k }} />
        <Linea t={t} a={0.5} b={fin} estilo={{ fontFamily: F.sans, fontWeight: 500, fontSize: 36, color: C.hueso, textShadow: "0 2px 4px rgba(4,7,8,.9), 0 0 18px rgba(4,7,8,.8)" }}>La arqueología en la música mexicana</Linea>
      </div>
    </AbsoluteFill>
  );
};

/** Frase clave de la escena 3. */
export const Frase: React.FC = () => {
  const t = useCurrentFrame() / FPS, a = dice("s3", "desconocemos") + 0.15, b = esc("s3").fin - 0.05; if (t < a || t > b + 0.1) return null; const est: React.CSSProperties = { fontFamily: F.serif, fontWeight: 600, color: C.hueso, textShadow: FUERTE, textTransform: "uppercase", letterSpacing: "0.005em", lineHeight: 0.98 };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: pulso(t, a, b, 0.4), background: "radial-gradient(ellipse 80% 24% at 50% 40%, rgba(6,9,10,.78), rgba(6,9,10,.5) 55%, rgba(6,9,10,0))" }} />
      <div style={{ position: "absolute", left: 60, width: W - 120, top: 560, textAlign: "center" }}>
        <Linea t={t} a={a} b={b} estilo={{ ...est, fontSize: 82 }}>Recuperar un</Linea><Linea t={t} a={a + 0.12} b={b} estilo={{ ...est, fontSize: 150, color: "#f0c25a" }}>sonido</Linea>
        <Linea t={t} a={a + 0.55} b={b} estilo={{ ...est, fontSize: 60, whiteSpace: "nowrap" }}>no significa recuperar una</Linea><Linea t={t} a={a + 0.85} b={b} estilo={{ ...est, fontSize: 150, color: "#59c4cf" }}>melodía</Linea>
      </div>
    </AbsoluteFill>
  );
};

export const Antiguos: React.FC = () => {
  const t = useCurrentFrame() / FPS, a = dice("s7", "imaginarios") + 0.02, b = esc("s7").fin - 0.05; if (t < a || t > b + 0.1) return null; const est: React.CSSProperties = { fontFamily: F.serif, fontWeight: 600, textTransform: "uppercase", textShadow: "0 3px 6px rgba(10,3,2,.9), 0 0 40px rgba(180,50,20,.65)", lineHeight: 0.92, letterSpacing: "-0.005em" };
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: pulso(t, a, b, 0.3), background: "linear-gradient(to bottom, rgba(10,4,3,.74) 0px, rgba(10,4,3,.5) 420px, rgba(10,4,3,0) 760px)" }} />
      <div style={{ position: "absolute", left: 0, width: W, top: 236, textAlign: "center", transform: `scale(${1 + 0.035 * rampa(t, a, b)})` }}>
        <Linea t={t} a={a} b={b} estilo={{ ...est, fontSize: 126, whiteSpace: "nowrap", color: C.hueso }}>Los antiguos</Linea><Linea t={t} a={a + 0.2} b={b} estilo={{ ...est, fontSize: 126, whiteSpace: "nowrap", color: "#f0a63c" }}>nunca mueren</Linea>
        <Linea t={t} a={a + 0.6} b={b} estilo={{ fontFamily: F.sans, fontWeight: 500, fontSize: 29, color: C.hueso, textShadow: FUERTE }}>Título del libro de Stephen Castillo Bernal, INAH</Linea>
      </div>
    </AbsoluteFill>
  );
};

const CRED = ["Fotografías: The Met (CC0), A. Zwegers, C. Van Vechten, T. Santiago Gómez,", "A. Lawen, Gobierno CDMX/MAF, Á. de la Paz Franco, Ritmodelalluvia", "Modelos 3D: Världskulturmuseerna, B. Fischer, F. Bertrand, albertosotov, Mirfen,", "dbolanos414, J. Sun, jblock, Ryan_Nein, Skabl, Aid, F. Johansen, M. Perez y otros", "Fuentes: INAH, INBAL, UNAM y S. Castillo Bernal · Voz sintética · Música original"];
export const Cierre: React.FC = () => {
  const t0 = esc("cierre").ini, t = useCurrentFrame() / FPS - t0; if (t < -0.4) return null; const m = 2.95, q = pulso(t, -0.15, m + 0.1, 0.4), l = rampa(t, m, m + 0.45);
  const c: React.CSSProperties = { position: "absolute", left: 0, width: W, textAlign: "center" }, p: React.CSSProperties = { fontFamily: F.serif, fontWeight: 600, color: C.hueso, lineHeight: 1.04, textShadow: FUERTE };
  return (
    <AbsoluteFill>
      {q > 0 && <div style={{ ...c, top: 610, opacity: q }}>
        <Linea t={t} a={-0.1} estilo={{ ...p, fontSize: 82 }}>¿De qué otras maneras</Linea><Linea t={t} a={0.05} estilo={{ ...p, fontSize: 82 }}>sobrevive el pasado</Linea><Linea t={t} a={0.2} estilo={{ ...p, fontSize: 128, color: "#f0c25a", lineHeight: 0.98 }}>prehispánico</Linea><Linea t={t} a={0.35} estilo={{ ...p, fontSize: 82 }}>en nuestra cultura?</Linea>
      </div>}
      {l > 0 && <>
        <div style={{ ...c, top: 470, opacity: l }}><Emblema lado={236} traza={rampa(t, m, m + 0.9)} /></div>
        <div style={{ ...c, top: 742, fontFamily: F.serif, fontWeight: 600, fontSize: 142, lineHeight: 1, letterSpacing: `${0.34 - 0.12 * rampa(t, m + 0.1, m + 1.3)}em`, textIndent: "0.22em", color: C.hueso, opacity: rampa(t, m + 0.1, m + 0.7) }}>CHRONAX</div>
        <div style={{ ...c, top: 914, display: "flex", justifyContent: "center" }}><div style={{ height: 3, width: 260 * rampa(t, m + 0.3, m + 0.9), background: C.terracota }} /></div>
        <div style={{ ...c, top: 942, fontFamily: F.sans, fontWeight: 500, fontSize: 36, color: C.dorado, opacity: rampa(t, m + 0.35, m + 0.8) }}>Chronax | Arqueología, historia y cultura</div>
        <div style={{ ...c, top: 1096, fontFamily: F.sans, fontWeight: 400, fontSize: 23.5, lineHeight: 1.5, color: "rgba(239,229,208,.9)", opacity: rampa(t, m + 0.35, m + 0.8) }}>{CRED.map((x) => <div key={x}>{x}</div>)}<div style={{ marginTop: 16, color: C.dorado, fontWeight: 500 }}>Lista completa de créditos y licencias en la descripción</div></div>
      </>}
    </AbsoluteFill>
  );
};
