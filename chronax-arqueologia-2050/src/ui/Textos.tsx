import React from "react"; import { AbsoluteFill, useCurrentFrame } from "remotion"; import { AVISO_LIDAR, FRASES, ROTULOS } from "../data/textos"; import { TL, esc, lim, mezcla, rampa, suave, toma } from "../lib/tiempo"; import { C, F, FPS, SOMBRA } from "../theme";
/** Rótulos de lugar, fecha y fuente. */
export const Rotulos: React.FC = () => { const t = useCurrentFrame() / FPS; return <>{Object.entries(ROTULOS).flatMap(([id, L]) => { const T = toma(id); return L.map((r, i) => {
  const a = T.ini + (r.a ?? 0.05), b = Math.min(T.fin, T.ini + (r.b ?? 1e3)), corto = b - a < 2.4; if (t < a || t > b + 0.12) return null; const k = suave((t - a) / (corto ? 0.18 : 0.35)), s = 1 - rampa(t, b - 0.02, b + 0.12);
  return <div key={id + i} style={{ position: "absolute", left: 64, width: 880, ...(r.arriba ? { top: 290 } : { bottom: 1920 - 1262 }), opacity: k * s, transform: `translateY(${(1 - k) * 14}px)`, color: C.hueso, textShadow: SOMBRA, fontFamily: F.sans }}><div style={{ position: "absolute", left: -260, right: -40, top: -110, bottom: -130, zIndex: -1, background: "radial-gradient(closest-side, rgba(5,8,9,.54), rgba(5,8,9,.34) 55%, rgba(5,8,9,0))" }} />
    {r.t && <div style={{ fontSize: 54, fontWeight: 700, fontStretch: "106%", lineHeight: 1.1, letterSpacing: "-0.01em" }}>{r.t}</div>}
    {r.s && <div style={{ fontSize: 35, fontWeight: 500, lineHeight: 1.24, marginTop: 8, maxWidth: 800, textWrap: "balance" }}>{r.s}</div>}
    {r.r && <div style={{ fontFamily: F.mono, fontSize: 25.5, lineHeight: 1.3, marginTop: 10, color: C.oroClaro }}>{r.r}</div>}
  </div>; }); })}</>; };
/** Frases del guion en pantalla: cada línea sube desde su propia máscara. */
export const Frases: React.FC = () => { const t = useCurrentFrame() / FPS; return <>{FRASES.map((f, i) => {
  const a = toma(f.toma).ini + f.a, b = toma(f.hasta).ini + f.b; if (t < a - 0.1 || t > b + 0.1) return null; const s = 1 - rampa(t, b - 0.35, b);
  return <AbsoluteFill key={i} style={{ opacity: s }}>
    <div style={{ position: "absolute", inset: 0, opacity: rampa(t, a - 0.1, a + 0.5), background: "linear-gradient(to bottom, rgba(5,8,9,.72) 0%, rgba(5,8,9,.62) 22%, rgba(5,8,9,.30) 34%, rgba(5,8,9,0) 44%)" }} />
    <div style={{ position: "absolute", left: 64, right: 64, top: f.y ?? 296, fontFamily: F.sans, color: C.hueso }}>
      {f.lineas.map((l, j) => { const k = suave((t - a - j * 0.16) / 0.6); return <div key={j} style={{ overflow: "hidden", paddingBottom: 10, marginBottom: -4 }}><div style={{ fontSize: f.talla ?? 80, fontWeight: 720, fontStretch: "108%", lineHeight: 1.08, letterSpacing: "-0.018em", whiteSpace: "nowrap", transform: `translateY(${(1 - k) * 105}%)`, textShadow: "0 2px 18px rgba(0,0,0,.55)" }}>{l}</div></div>; })}
      {f.nota && <div style={{ marginTop: 20, fontSize: 36, fontWeight: 500, lineHeight: 1.28, color: C.oroClaro, opacity: rampa(t, a + 1.0, a + 1.5), maxWidth: 860, textWrap: "balance", textShadow: SOMBRA }}>{f.nota}</div>}
    </div></AbsoluteFill>; })}</>; };
export const AvisoLidar: React.FC = () => { const t = useCurrentFrame() / FPS, q = AVISO_LIDAR, a = toma(q.toma).ini + q.a, b = toma(q.toma).ini + q.b; if (t < a || t > b) return null; const k = rampa(t, a, a + 0.4), m = rampa(t, a + 1.5, a + 2.0), s = 1 - rampa(t, b - 0.3, b);
  return <div style={{ position: "absolute", left: 64, right: 64, top: 300, opacity: s, fontFamily: F.sans, textShadow: SOMBRA, letterSpacing: "-0.012em", fontWeight: 660, fontSize: 60, lineHeight: 1.12, textWrap: "balance" }}><div style={{ opacity: k, transform: `translateY(${(1 - k) * 16}px)`, color: C.hueso }}>{q.t}</div><div style={{ opacity: m, transform: `translateY(${(1 - m) * 16}px)`, marginTop: 18, color: C.jadeClaro }}>{q.s}</div></div>; };
/** Subtítulos por palabra, dos líneas como máximo, dentro de la zona libre de TikTok e Instagram. */
export const Subtitulos: React.FC = () => { const t = useCurrentFrame() / FPS, s = TL.subs.find((x) => t >= x.s - 0.1 && t < x.e + 0.04); if (!s || t > esc("cierre").ini) return null; const a = Math.min(suave((t - s.s + 0.1) / 0.14), 1 - suave((t - s.e + 0.06) / 0.1)); let n = 0;
  return <div style={{ position: "absolute", left: 50, right: 50, top: 1296, height: 160, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: a }}>
    {s.lineas.map((l, i) => { const k = l.split(" ").length, ps = s.palabras.slice(n, n + k); n += k; return <div key={i} style={{ fontFamily: F.sans, fontWeight: 660, fontSize: 56, lineHeight: 1.22, letterSpacing: "-0.008em", whiteSpace: "nowrap", textShadow: "0 2px 4px rgba(0,0,0,.95), 0 0 22px rgba(0,0,0,.75)" }}>
      {ps.map((p, j) => { const d = lim((t - p.s + 0.04) / 0.12); return <span key={j} style={{ color: p.hl && d > 0.3 ? C.oroClaro : C.hueso, opacity: mezcla(0.5, 1, d) }}>{p.w}{j < ps.length - 1 ? " " : ""}</span>; })}</div>; })}
  </div>; };
export const Velo: React.FC = () => { const t = useCurrentFrame() / FPS, z = esc("cierre").ini; return <><AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(5,8,9,.58) 0%, rgba(5,8,9,.44) 11%, rgba(5,8,9,0) 20%)", opacity: 1 - rampa(t, z - 0.4, z) }} /><AbsoluteFill style={{ opacity: 1 - rampa(t, z - 0.3, z + 0.1), background: "linear-gradient(to bottom, rgba(5,8,9,0) 50%, rgba(5,8,9,.26) 60%, rgba(5,8,9,.50) 69%, rgba(5,8,9,.46) 76%, rgba(5,8,9,.16) 86%, rgba(5,8,9,.14) 100%)" }} /></>; };
